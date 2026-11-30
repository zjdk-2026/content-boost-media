#!/usr/bin/env python3
"""Build the Jaydon reel config from episode word times: map to export time, snap cuts to quiet frames,
tighten long pauses, gaze guard, map words to output time."""
import json, subprocess, numpy as np

import sys
G = sys.argv[1]
D = f'/home/claude/{G}'
PL = json.load(open(f'{D}/plan.json'))
BLOCKS = [tuple(b) for b in PL['blocks']]
BLEN = PL['blen']

def conv(v):
    for (s, o), L in zip(BLOCKS, BLEN):
        if s - 5 <= v <= s + L + 5: return v - s + o
    raise ValueError(v)

allw = {}
for w in json.load(open(f'{D}/words.json')):
    if not w['text'] or w['text'] == '~': continue
    allw[(w['startMs'], w['text'])] = {'a': w['startMs'], 'b': w['endMs'], 't': w['text'], 'zac': 'zac' in w.get('speaker', '').lower()}
words = sorted(allw.values(), key=lambda w: w['a'])
def tryconv(v):
    try: return conv(v)
    except ValueError: return None
words = [w for w in words if tryconv(w['a']) is not None and tryconv(w['b']) is not None]
for w in words: w['ea'], w['eb'] = conv(w['a']), conv(w['b'])

pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{D}/source.mp4', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
x = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
fr = 160; n = len(x) // fr
E = 20 * np.log10(np.sqrt((x[:n * fr].reshape(n, fr) ** 2).mean(1)) + 1e-9)
LOG0 = []
def db(ms): i = int(ms / 10); return E[min(max(i, 0), n - 1)]
# onset snap: a word whose start sits in silence moves to the next speech onset (Riverside times drift up to ~0.4 s)
for w in words:
    if max(db(w['ea'] + d) for d in range(0, 90, 10)) < -50:
        for d in range(0, 700, 10):
            if db(w['ea'] + d) > -40:
                sh = d - 20; w['ea'] += sh; w['eb'] = max(w['eb'] + sh, w['ea'] + 120); w['a'] += sh; w['b'] += sh; LOG0.append(f"onset-snap {w['t']} +{sh}"); break
def quietest(lo, hi):
    lo, hi = int(lo), int(hi)
    if hi - lo < 20: return (lo + hi) // 2, db((lo + hi) / 2)
    best = min(range(lo, hi, 10), key=db)
    return best, db(best)

FACES = json.load(open(f'{D}/faces.json'))
GAZE = f'{D}/zac_gaze.json'
GAZE_EXCLUDE = PL.get('gaze_exclude', [])
LOG = []
OVR = {}
FINAL = json.load(open(f'{D}/final.json')) if __import__('os').path.exists(f'{D}/final.json') else {}
FINAL = {int(k): v for k, v in FINAL.items()}
FINAL.update({int(k): v for k, v in PL.get('final', {}).items()})

MIXED = len(set(w['zac'] for w in words)) < 2
WHO = {}
def span(v_from, v_to):
    ws = [w for w in words if v_from - 1 <= w['a'] < v_to - 1]
    who = WHO.get((v_from, v_to))
    if who and not MIXED:
        ws2 = [w for w in ws if w['zac'] == (who == 'zac')]
        if ws2: ws = ws2
    return ws

def pieces_for(v_from, v_to, max_gap=450, keep=140):
    ws = span(v_from, v_to)
    assert ws, (v_from, v_to)
    idx0 = words.index(ws[0]); idx1 = words.index(ws[-1])
    prev_end = words[idx0 - 1]['eb'] if idx0 > 0 and words[idx0 - 1]['eb'] <= ws[0]['ea'] else ws[0]['ea'] - 250
    next_st = words[idx1 + 1]['ea'] if idx1 + 1 < len(words) and words[idx1 + 1]['ea'] >= ws[-1]['eb'] else ws[-1]['eb'] + 250
    a, da = quietest(max(prev_end - 120, ws[0]['ea'] - 300), ws[0]['ea'] + 40)
    b, dbb = quietest(ws[-1]['eb'] - 40, min(next_st + 120, ws[-1]['eb'] + 300))
    a, b = OVR.get(a, a), OVR.get(b, b)
    LOG.append(f"cut {a}/{b}: in {da:.0f} dB, out {dbb:.0f} dB  [{ws[0]['t']} .. {ws[-1]['t']}]")
    out, cur_a = [], a
    for w1, w2 in zip(ws, ws[1:]):
        gap = w2['ea'] - w1['eb']
        if gap > max_gap:
            c1, d1 = quietest(w1['eb'], w1['eb'] + keep)
            c2, d2 = quietest(w2['ea'] - keep, w2['ea'])
            if c1 - cur_a < 800: c1 = cur_a + 800
            if c2 - c1 < 120: continue
            out.append([cur_a, c1]); cur_a = c2
            LOG.append(f"tighten {w1['t']}|{w2['t']} gap {gap}")
    out.append([cur_a, b])
    return out, ws

def build(name, brand, plan, hook, labels, cards, end_line):
    segs = []; SPAN = {}
    for si, (vf, vt, shots) in enumerate(plan):
        ps, ws = pieces_for(vf, vt)
        SPAN[si] = set(id(w) for w in ws)
        for (a, b) in ps:
            cuts = [a] + [conv(vms) for vms, s in shots[1:] if a + 250 < conv(vms) < b - 250] + [b]
            for ci in range(len(cuts) - 1):
                ca, cb = cuts[ci], cuts[ci + 1]
                sh = shots[0][1]
                for vms, s in shots:
                    if conv(vms) <= ca + 250: sh = s
                segs.append({'a': ca, 'b': cb, 'shot': sh, 'zoom': 1.0, 'join_in': ci == 0, 'join_out': ci == len(cuts) - 2, 'seg': si})
    # energy pass: split quiet runs >= 450 ms inside a segment, keep 160 ms each side
    new = []
    for s in segs:
        cur = dict(s); i0 = int(s['a'] / 10); i1 = int(s['b'] / 10)
        q = [E[i] < -45 for i in range(i0, i1)]
        runs, st = [], None
        for k, v in enumerate(q + [False]):
            if v and st is None: st = k
            if not v and st is not None:
                if k - st >= 55 and st > 0 and k < len(q): runs.append(((i0 + st) * 10, (i0 + k) * 10))
                st = None
        for (r0, r1) in runs:
            c1, c2 = max(r0 + 160, cur['a'] + 800), r1 - 160
            if c2 - c1 < 100 or s['b'] - c2 < 800: continue
            new.append(dict(cur, b=c1, join_out=True)); LOG.append(f"energy-tighten {r0}-{r1}")
            cur = dict(cur, a=c2, join_in=True)
        new.append(cur)
    # host gaze guard
    GZ = json.load(open(GAZE))
    for s in new:
        bad = [t for t, v, sc, h in GZ if s['a'] / 1000 - 0.25 <= t <= s['b'] / 1000 + 0.25 and (v is None or v >= 0.600 or sc < 0.6)]
        bad = bad or any(s['a'] < e1 and s['b'] > e0 for e0, e1 in GAZE_EXCLUDE)
        if bad and s['shot'] in ('split', 'zac', 'hook_zac'):
            LOG.append(f"gaze-guard {s['a']}-{s['b']} {s['shot']} -> guest"); s['shot'] = {'hook_zac': 'hook_kaz'}.get(s['shot'], 'kaz')
    # trim quiet heads/tails to <= 150 ms
    for s in new:
        a, bb = s['a'], s['b']
        k = int(a / 10)
        while k < int(bb / 10) and E[k] < -50: k += 1
        if k * 10 - a > 150: s['a'] = k * 10 - 150
        k = int(bb / 10) - 1
        while k > int(s['a'] / 10) and E[k] < -50: k -= 1
        if bb - (k + 1) * 10 > 150: s['b'] = (k + 1) * 10 + 150
    # final join snap to quiet frames (< -45 dB)
    def snap_in(a):
        if db(a) < -45: return a
        for d in range(10, 260, 10):
            if db(a - d) < -45: return a - d
            if d <= 120 and db(a + d) < -45: return a + d
        return a
    def snap_out(b):
        if db(b) < -45: return b
        for d in range(10, 260, 10):
            if db(b + d) < -45: return b + d
            if d <= 120 and db(b - d) < -45: return b - d
        return b
    for s in new:
        if s['join_in']: s['a'] = snap_in(s['a'])
        if s['join_out']: s['b'] = snap_out(s['b'])
        s['a'], s['b'] = FINAL.get(s['a'], s['a']), FINAL.get(s['b'], s['b'])
        if s['join_out'] and db(s['b']) > -45: s['fo'] = 0.035; LOG.append(f"voiced out {s['b']} {db(s['b']):.0f} dB -> 35 ms fade")
        if s['join_in'] and db(s['a']) > -45: s['fi'] = 0.02; LOG.append(f"voiced in {s['a']} {db(s['a']):.0f} dB -> 20 ms fade")
    # drop tiny silent pieces (< 0.3 s with no speech)
    new = [s for s in new if s['b'] - s['a'] > 20 and not (s['b'] - s['a'] < 300 and max(db(m) for m in range(s['a'], s['b'], 10)) < -45)]
    for (r0, r1) in PL.get('remove', []):
        out = []
        for sg in new:
            if sg['a'] < r0 and sg['b'] > r1:
                out.append(dict(sg, b=r0, join_out=True, nomerge=1)); out.append(dict(sg, a=r1, join_in=True, nomerge=1)); LOG.append(f"removed {r0}-{r1}")
            else: out.append(sg)
        new = out
    # merge pause-split pieces of the same line when either half is under 0.8 s (keep the pause instead)
    merged = []
    for s in new:
        if merged:
            p = merged[-1]
            if p['seg'] == s['seg'] and s['seg'] != 0 and not s.get('nomerge') and p['b'] - p['a'] < 800 and s['b'] - s['a'] >= 800 and p['a'] + 800 <= s['a'] - 100:
                LOG.append(f"stretch {p['a']}-{p['b']} to 800 ms"); p['b'] = p['a'] + 800; merged.append(dict(s)); continue
            if p['seg'] == s['seg'] and s['seg'] != 0 and not s.get('nomerge') and 0 <= s['a'] - p['b'] < 1000 and min(p['b'] - p['a'], s['b'] - s['a']) < 800:
                LOG.append(f"merge {p['a']}-{p['b']} + {s['a']}-{s['b']}"); p['b'] = s['b']; p['join_out'] = s['join_out']; p['fo'] = s.get('fo', 0.008); continue
        merged.append(dict(s))
    new = merged
    # first piece starts right at speech (no silent lead-in)
    k = new[0]['a']
    while k < new[0]['b'] - 200 and db(k) < -40: k += 10
    if k - new[0]['a'] > 150: LOG.append(f"lead-in trim {new[0]['a']} -> {k - 120}"); new[0]['a'] = k - 120
    # short pieces inherit the previous look; every audio join gets a visible change
    for k in range(1, len(new)):
        p, s = new[k - 1], new[k]
        if s['b'] - s['a'] < 800: s['shot'], s['zoom'] = p['shot'], p['zoom']
        elif s['join_in'] and (s['shot'], s['zoom']) == (p['shot'], p['zoom']): s['zoom'] = 1.07 if p['zoom'] == 1.0 else 1.0
        elif not s['join_in'] and s['shot'] == p['shot']: s['zoom'] = p['zoom']
    if new[0]['b'] - new[0]['a'] < 800 and len(new) > 1: new[0]['shot'] = new[1]['shot'] if not new[1]['shot'].startswith('hook') else new[0]['shot']
    segs = new; outw = []; t = 0.0; DONE = set()
    for s in segs:
        first = True
        for w in words:
            ov = min(w['eb'], s['b']) - max(w['ea'], s['a'])
            if id(w) in SPAN[s['seg']] and (s['seg'], id(w)) not in DONE and ov > 0 and (ov >= 0.5 * (w['eb'] - w['ea']) or ov >= 150):
                DONE.add((s['seg'], id(w)))
                ea = w['ea']
                if first:  # first word of a piece starts at the real speech onset
                    k = s['a']
                    while k < ea and db(k) < -40: k += 10
                    if k < ea - 60: ea = k
                    first = False
                outw.append({'t': w['t'], 't0': round(t + (max(ea, s['a']) - s['a']) / 1000, 3), 't1': round(t + (min(w['eb'], s['b']) - s['a']) / 1000, 3), 'seg': s['seg']})
        t += (s['b'] - s['a']) / 1000
    k = 0; ow = []
    while k < len(outw):
        w = outw[k]
        NUM = {'one': '1', 'two': '2', 'three': '3', 'four': '4', 'five': '5', 'six': '6', 'seven': '7', 'eight': '8', 'nine': '9'}
        if k + 2 < len(outw) and w['t'].lower().strip(',.') == 'twenty' and outw[k + 1]['t'].lower().strip(',.') == 'twenty' and outw[k + 2]['t'].lower().strip(',.?') in NUM:
            nx = outw[k + 2]['t']; ow.append(dict(w, t='202' + NUM[nx.lower().strip(',.?')] + nx[len(nx.rstrip(',.?')):], t1=outw[k + 2]['t1'])); k += 3; continue
        if k + 1 < len(outw) and w['t'].lower().strip(',.') == 'twenty' and outw[k + 1]['t'].lower().strip(',.') == 'twenty':
            ow.append(dict(w, t='2020' + outw[k + 1]['t'][6:], t1=outw[k + 1]['t1'])); k += 2; continue
        ow.append(w); k += 1
    outw = ow
    def otime(v, last=False):
        ea = conv(v); tt = 0.0; hits = []
        for s in segs:
            if s['a'] <= ea < s['b']: hits.append(round(tt + (ea - s['a']) / 1000, 3))
            tt += (s['b'] - s['a']) / 1000
        if not hits: raise ValueError(v)
        return hits[-1] if last else hits[0]
    for l in labels:
        if 'v' in l: l['t'] = otime(l.pop('v'))
    keep = []
    for c in cards:
        try:
            if 'v' in c and c['v'] is not None: c['t'] = otime(c.pop('v'), c.pop('last', False))
            else: c.pop('v', None); c.pop('last', None)
            keep.append(c)
        except ValueError as e: LOG.append(f"card dropped (not in cut) {c['big']} {e}")
    cards[:] = keep
    # cards: never leave a shot under 0.8 s after a card, never flash before the end card
    bounds, tt = [], 0.0
    for sg in segs: tt += (sg['b'] - sg['a']) / 1000; bounds.append(round(tt, 3))
    for c in cards:
        end = c['t'] + c['dur']
        nxt = min([b for b in bounds if b > end + 1e-3], default=tt)
        if nxt - end < 0.8: LOG.append(f"card {c['big']} {c['dur']} -> {round(nxt - c['t'], 3)}"); c['dur'] = round(nxt - c['t'], 3)
    cs = sorted(cards, key=lambda c: c['t'])
    for a_, b_ in zip(cs, cs[1:]):
        gap = b_['t'] - (a_['t'] + a_['dur'])
        if 0 < gap < 0.8: a_['dur'] = round(b_['t'] - a_['t'], 3); LOG.append(f"card {a_['big']} joined to next card")
    co = sum((sg['b'] - sg['a']) / 1000 for sg in segs if sg['seg'] == 0)
    hook['until'] = max(3.2, round(co, 3)); LOG.append(f"hook until {hook['until']}")
    tt = 0.0; eff = []
    for sg in segs:
        sh = sg['shot'].split('_')[1] if sg['shot'].startswith('hook') and tt >= hook['until'] else sg['shot']
        eff.append(sh); sg['_t0'] = tt; tt += (sg['b'] - sg['a']) / 1000
    for k in range(1, len(segs)):
        p, sg = segs[k - 1], segs[k]
        if sg['join_in'] and eff[k] == eff[k - 1] and sg['zoom'] == p['zoom'] and sg['b'] - sg['a'] >= 800:
            sg['zoom'] = 1.07 if p['zoom'] == 1.0 else 1.0; LOG.append(f"post-hook zoom flip seg {k}")
            for j in range(k + 1, len(segs)):
                if segs[j]['join_in']: break
                segs[j]['zoom'] = sg['zoom']
    cards.sort(key=lambda c: c['t'])
    for i in range(1, len(cards)):
        pe = cards[i - 1]['t'] + cards[i - 1]['dur']
        if cards[i]['t'] < pe + 0.05:
            room = cards[i]['t'] - cards[i - 1]['t']
            if room >= 2.0: cards[i - 1]['dur'] = round(room, 3); LOG.append(f"card {cards[i - 1]['big']} trimmed to {room:.2f}")
            else: LOG.append(f"card {cards[i]['big']} pushed {cards[i]['t']} -> {pe + 0.05:.2f}"); cards[i]['t'] = round(pe + 0.05, 3)
    frz = [(f['t0'], f['t1']) for f in PL.get('freeze', [])]
    for l in labels:
        if l.get('who') == 'zac':
            continue
        lt = max(hook['until'] + 0.05, l.get('t', 0) if PL.get('label_at_v') else 0)
        def busy(x):
            return any(c['t'] < x + l['dur'] and x < c['t'] + c['dur'] for c in cards) or any(a < x + l['dur'] and x < b for a, b in frz)
        while busy(lt) and lt < tt - l['dur']: lt += 0.1
        if abs(lt - l['t']) > 0.01: LOG.append(f"label {l['t']} -> {lt:.2f}")
        l['t'] = round(lt, 2)
    # blink holds: plan 'blinks' = [[src_a, src_b, src_clean]] in export seconds -> freeze in output time
    for ba, bb, bc in PL.get('blinks', []):
        tt2 = 0.0
        for sg in segs:
            a_, b_ = sg['a'] / 1000, sg['b'] / 1000
            lo, hi = max(a_, ba), min(b_, bb)
            if lo < hi:
                PL.setdefault('freeze', []).append({'t0': round(tt2 + lo - a_, 3), 't1': round(tt2 + hi - a_, 3), 'src': bc})
                LOG.append(f"blink hold {lo:.2f}-{hi:.2f} src {bc} -> out {tt2 + lo - a_:.2f}")
            tt2 += b_ - a_
    cfg = {'disp_fix': PL.get('disp_fix', {}), 'name': name, 'brand': brand, 'source': f'{D}/source.mp4', 'out_dir': f'{D}/out/{name}',
           'faces': FACES, 'full_w': PL.get('full_w', 700), 'segments': segs, 'words': outw, 'freeze': PL.get('freeze', []), 'fixed': PL.get('fixed'), 'open_loop': PL.get('open_loop'), 'wb': PL.get('wb', {}), 'track': json.load(open(f'{D}/track.json')) if __import__('os').path.exists(f'{D}/track.json') else None, 'hook': hook, 'labels': labels, 'cards': cards, 'end_line': end_line}
    json.dump(cfg, open(f'{D}/{name}.json', 'w'), indent=1)
    print(name, 'body', round(t, 2), 's, segments', len(segs), 'total', round(t + 2.8, 2))


K, S = 'kaz', 'split'
plan = []; acc = 0
for i, p in enumerate(PL['pieces']):
    WHO[(p['from'], p['to'])] = p.get('who', 'guest')
    hookish = acc < 3400
    shots = p.get('shots') or [[p['from'], 'hook_kaz' if hookish else p.get('shot', K)]]
    plan.append((p['from'], p['to'], [tuple(x) for x in shots]))
    acc += p['to'] - p['from']
if not PL['label'].get('v'):
    body = [p for p in PL['pieces'] if p.get('role') not in ('cold', 'question')]
    PL['label']['v'] = body[0]['from'] + 300
def split2(t):
    ws = t.split(); best = None
    for k in range(1, len(ws)):
        a, b = ' '.join(ws[:k]), ' '.join(ws[k:]); sc = abs(len(a) - len(b))
        if best is None or sc < best[0]: best = (sc, a, b)
    return [best[1], best[2]] if best else [t]
hk = PL['hook']
lines = hk.get('lines') or (split2(hk['line'].rstrip('.')) if len(hk['line']) > 18 else [hk['line'].rstrip('.')])
for c in PL['cards']:
    if '\n' not in c['big'] and len(c['big']) > 13 and len(c['big'].split()) > 1: c['big'] = '\n'.join(split2(c['big']))
FC = json.load(open(f'{D}/faces.json'))['kaz']
chin = (FC[1] + 0.5 * FC[2]) * 1280 / 1080
label = dict(who='kaz', name=PL['label']['name'], role=PL['label']['role'], dur=2.5, y_full=PL.get('label_y', int(min(960, max(880, chin + 45)))), v=PL['label'].get('v'))
labels_all = [label]
if PL.get('zac_label'):
    FZ = json.load(open(f'{D}/faces.json'))['zac']
    zl = PL['zac_label']
    labels_all.append(dict(who='zac', name=zl.get('name', 'ZAC DEANE'), role=zl.get('role', 'THE BREAKTHROUGH QUESTION'), dur=zl.get('dur', 2.0), y_full=zl.get('y', int(512 + 0.5 * FZ[2] * 720 / PL.get('full_w', 600) + 40)), v=zl['v']))
cards = [dict(v=None if 't' in c else c.get('v'), **({'t': c['t']} if 't' in c else {}), dur=c.get('dur', 2.2), big=c['big'], **({'small': c['small']} if c.get('small') else {}), **({'last': True} if c.get('last') else {})) for c in PL['cards']]
build(PL['name'], 'bmp', plan, {'kicker': hk['kicker'], 'lines': lines, 'until': 3.4}, labels_all, cards, 'FOR THE FULL EPISODE')
print('\n'.join(LOG0 + LOG))
