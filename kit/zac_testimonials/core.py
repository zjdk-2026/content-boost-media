"""Core reel pipeline: alignment, EDL, captions, hook card, audio, render."""
import json, re, difflib, subprocess, math, os
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FPS = 24
W, H = 1080, 1920
ORANGE = (255, 146, 0)
CHAR = (30, 30, 34)
WHITE = (255, 255, 255)
FONT = '/home/claude/reels/tools/Montserrat.ttf'
_fc = {}

def font(size, weight='ExtraBold'):
    k = (size, weight)
    if k not in _fc:
        f = ImageFont.truetype(FONT, size)
        f.set_variation_by_name(weight)
        _fc[k] = f
    return _fc[k]

def norm(t):
    return re.sub(r"[^a-z0-9']", '', t.lower().replace('’', "'"))

# ---------------------------------------------------------------- alignment
def align(script, timed):
    """script: string with display tokens (disp|NORM allowed). timed: [[word,s,e],...]
    returns list of dict(disp, s, e, kw)"""
    toks = script.split()
    disp, keys = [], []
    forced = {}
    for t in toks:
        if '@' in t:
            t, ft = t.rsplit('@', 1); forced[len(disp)] = float(ft)
        if '|' in t:
            d, k = t.split('|', 1)
        else:
            d, k = t, t
        disp.append(d); keys.append(norm(k))
    tkeys = [norm(w[0]) for w in timed]
    sm = difflib.SequenceMatcher(None, keys, tkeys, autojunk=False)
    times = [None] * len(keys)
    for a, b, n in sm.get_matching_blocks():
        for i in range(n):
            times[a + i] = (timed[b + i][1], timed[b + i][2])
    # also fuzzy match replace blocks of equal length
    for op, a1, a2, b1, b2 in sm.get_opcodes():
        if op == 'replace':
            la, lb = a2 - a1, b2 - b1
            for i in range(la):
                j = b1 + int(i * lb / la)
                if times[a1 + i] is None:
                    times[a1 + i] = (timed[j][1], timed[j][2])
    # interpolate
    idx = [i for i, t in enumerate(times) if t]
    for i in range(len(times)):
        if times[i] is None:
            p = max([j for j in idx if j < i], default=None)
            n = min([j for j in idx if j > i], default=None)
            if p is not None and n is not None:
                k = (i - p) / (n - p)
                s = times[p][1] + (times[n][0] - times[p][1]) * k
                times[i] = (s, s + 0.18)
            elif p is not None:
                times[i] = (times[p][1], times[p][1] + 0.2)
            else:
                times[i] = (times[n][0] - 0.2, times[n][0])
    for i, ft in forced.items():
        times[i] = (ft, ft + 0.2)
    out = []
    for i, d in enumerate(disp):
        s, e = times[i]
        out.append({'disp': d, 's': s, 'e': max(e, s + 0.08), 'key': keys[i]})
    # end of each word = min(next start, own end)
    for i in range(len(out) - 1):
        if out[i + 1]['s'] > out[i]['s']:
            out[i]['e'] = min(out[i]['e'], out[i + 1]['s']) if out[i + 1]['s'] - out[i]['s'] > 0.05 else out[i]['e']
    return out

# ---------------------------------------------------------------- silence
def energy(wav):
    a, sr = sf.read(wav)
    n = int(sr * 0.01)
    m = len(a) // n
    e = 20 * np.log10(np.sqrt(np.mean(a[:m * n].reshape(m, n) ** 2, axis=1)) + 1e-9)
    return e  # per 10 ms

def trim_silence(pieces, e, thr=-35, minlen=0.30, keep=0.08, frac=None, protect=()):
    out = []
    for s, en in pieces:
        segs = [[s, en]]
        i0, i1 = int(s * 100), int(en * 100)
        run = None
        cuts = []
        for i in range(i0, min(i1, len(e))):
            if e[i] < thr:
                if run is None: run = i
            else:
                if run is not None and (i - run) / 100 >= minlen:
                    cuts.append((run / 100, i / 100))
                run = None
        res = []
        cur = s
        for a, b in cuts:
            if a - s < 0.02 or en - b < 0.02:
                continue  # edge silence handled by piece bounds
            if any(pa <= a and b <= pb for pa, pb in protect):
                continue  # keep this pause whole
            k = keep if frac is None else max(keep, (b - a) * frac / 2)
            res.append([cur, a + k]); cur = b - k
        res.append([cur, en])
        out.extend([r for r in res if r[1] - r[0] > 0.05])
    return out

# ---------------------------------------------------------------- timeline
class Timeline:
    def __init__(self, segs, cold_n):
        """segs: list of [s,e] source seconds (cold-open segs first, cold_n of them)."""
        fr = []
        self.segs = []
        t = 0
        for i, (s, e) in enumerate(segs):
            n = max(1, round((e - s) * FPS))
            self.segs.append({'s': s, 'e': s + n / FPS, 'o': t / FPS, 'n': n, 'cold': i < cold_n})
            t += n
        self.frames = t
        self.cold_end = sum(sg['n'] for sg in self.segs if sg['cold']) / FPS

    def map(self, ts, main_only=False):
        for sg in self.segs:
            if main_only and sg['cold']: continue
            if sg['s'] - 1e-3 <= ts <= sg['e'] + 1e-3:
                return sg['o'] + (ts - sg['s'])
        return None

    def out_words(self, words):
        """words placed per segment by midpoint; duplicated for cold open."""
        res = []
        for si, sg in enumerate(self.segs):
            for w in words:
                mid = (w['s'] + w['e']) / 2
                if sg['s'] <= mid < sg['e']:
                    s = sg['o'] + max(w['s'], sg['s']) - sg['s']
                    e = sg['o'] + min(w['e'], sg['e']) - sg['s']
                    res.append(dict(w, os=s, oe=max(e, s + 0.06), seg=si, cold=sg['cold']))
        res.sort(key=lambda w: w['os'])
        return res

# ---------------------------------------------------------------- captions
def paginate(ow, maxw=3, maxc=17):
    pages, cur = [], []
    for i, w in enumerate(ow):
        if cur:
            txt = ' '.join(x['disp'] for x in cur + [w])
            gap = w['os'] - cur[-1]['oe']
            brk = (len(cur) >= maxw or len(txt) > maxc or gap > 0.45
                   or re.search(r'[.,?!:;]$', cur[-1]['disp']) or w['seg'] != cur[-1]['seg'] and gap > 0.2
                   or w['cold'] != cur[-1]['cold'])
            if brk:
                pages.append(cur); cur = []
        cur.append(w)
    if cur: pages.append(cur)
    out = []
    for i, p in enumerate(pages):
        s = p[0]['os']
        e = pages[i + 1][0]['os'] if i + 1 < len(pages) else p[-1]['oe'] + 0.6
        e = min(e, p[-1]['oe'] + 0.7)
        out.append({'words': p, 's': s, 'e': e})
    return out

def clean(d):
    return re.sub(r'[.,?!:;]+$', '', d) if not d.endswith('?') else d

def draw_captions(img, pages, t, kw, topic, y=1450):
    pg = None
    for p in pages:
        if p['s'] <= t < p['e']:
            pg = p; break
    if not pg: return
    d = ImageDraw.Draw(img)
    f = font(84, 'ExtraBold')
    fb = font(94, 'ExtraBold')
    words = pg['words']
    toks = []
    for w in words:
        txt = clean(w['disp']).upper()
        txt = txt.rstrip('?') if txt.endswith('?') else txt
        active = w['os'] <= t < max(w['oe'], w['os'] + 0.12)
        isk = w['key'] in kw or w['key'] in topic
        ff = fb if active else f
        bw = d.textlength(txt, font=ff)
        toks.append((txt, ff, bw, active, isk, w['key'] in topic))
    sp = 22
    total = sum(x[2] for x in toks) + sp * (len(toks) - 1)
    # pop-in
    k = min(1, (t - pg['s']) / 0.16)
    k = 1 - (1 - k) ** 3
    sc = 0.85 + 0.15 * k
    if total + 60 > 900:
        sc *= 900 / (total + 60)
    if sc < 0.999:
        # render on temp layer then scale
        layer = Image.new('RGBA', (int(total) + 120, 220), (0, 0, 0, 0))
        _draw_tokens(layer, toks, 60, 110, sp)
        lw, lh = layer.size
        layer = layer.resize((max(1, int(lw * sc)), max(1, int(lh * sc))), Image.LANCZOS)
        img.alpha_composite(layer, (int(W / 2 - layer.size[0] / 2), int(y - layer.size[1] / 2)))
    else:
        layer = Image.new('RGBA', (int(total) + 120, 220), (0, 0, 0, 0))
        _draw_tokens(layer, toks, 60, 110, sp)
        img.alpha_composite(layer, (int(W / 2 - layer.size[0] / 2), int(y - 110)))

def _draw_tokens(layer, toks, x, cy, sp):
    d = ImageDraw.Draw(layer)
    # shadow
    sh = Image.new('RGBA', layer.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    xx = x
    for txt, ff, bw, active, isk, istopic in toks:
        sd.text((xx + 4, cy + 8), txt, font=ff, fill=(0, 0, 0, 150), anchor='lm')
        xx += bw + sp
    sh = sh.filter(ImageFilter.GaussianBlur(8))
    layer.alpha_composite(sh)
    xx = x
    for txt, ff, bw, active, isk, istopic in toks:
        if (isk and active) or istopic:
            bb = d.textbbox((xx, cy), txt, font=ff, anchor='lm')
            d.rounded_rectangle((bb[0] - 14, bb[1] - 12, bb[2] + 14, bb[3] + 12), radius=14, fill=ORANGE)
            d.text((xx, cy), txt, font=ff, fill=CHAR, anchor='lm')
        else:
            col = ORANGE if isk else WHITE
            d.text((xx, cy), txt, font=ff, fill=col, anchor='lm', stroke_width=8, stroke_fill=(0, 0, 0))
        xx += bw + sp

# ---------------------------------------------------------------- hook card
def draw_hook(img, t, l1, l2, tag, t_end):
    if t > t_end + 0.25: return
    a = min(1, t / 0.18)
    if t > t_end: a = max(0, 1 - (t - t_end) / 0.25)
    a = 1 - (1 - a) ** 2
    layer = Image.new('RGBA', (W, 520), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    sz = 58
    f1 = font(sz, 'Black'); f2 = font(40, 'Bold')
    while sz > 36 and max(d.textlength(l1, font=f1), d.textlength(l2, font=f1)) > 860:
        sz -= 2; f1 = font(sz, 'Black')
    w1 = max(d.textlength(l1, font=f1), d.textlength(l2, font=f1), d.textlength(tag, font=f2))
    bw = min(980, w1 + 110)
    x0 = (W - bw) / 2
    d.rounded_rectangle((x0 + 6, 196, x0 + bw + 6, 476), radius=34, fill=(0, 0, 0, 70))
    d.rounded_rectangle((x0, 186, x0 + bw, 466), radius=34, fill=WHITE, outline=ORANGE, width=5)
    d.text((W / 2, 250), l1, font=f1, fill=CHAR, anchor='mm')
    d.text((W / 2, 322), l2, font=f1, fill=CHAR, anchor='mm')
    d.text((W / 2, 400), tag, font=f2, fill=ORANGE, anchor='mm')
    dy = int((1 - a) * -40)
    if a < 1:
        al = layer.split()[3].point(lambda v: int(v * a))
        layer.putalpha(al)
    img.alpha_composite(layer, (0, dy))

# ---------------------------------------------------------------- SFX synth
SR = 48000
def _env(n, atk=0.002, dec=0.08):
    t = np.arange(n) / SR
    return np.minimum(1, t / atk) * np.exp(-t / dec)

def sfx(kind):
    rng = np.random.default_rng(len(kind))
    if kind == 'pop':
        n = int(0.12 * SR); t = np.arange(n) / SR
        f = 900 * np.exp(-t * 30) + 300
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.001, 0.03)
    elif kind == 'tick':
        n = int(0.05 * SR); t = np.arange(n) / SR
        x = np.sin(2 * np.pi * 2400 * t) * _env(n, 0.0005, 0.008)
    elif kind == 'thud':
        n = int(0.35 * SR); t = np.arange(n) / SR
        f = 140 * np.exp(-t * 8) + 45
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.002, 0.09)
        x += rng.normal(0, 0.15, n) * _env(n, 0.001, 0.01)
    elif kind == 'chime':
        n = int(0.9 * SR); t = np.arange(n) / SR
        x = sum(np.sin(2 * np.pi * fr * t) * a for fr, a in [(1318, .6), (1975, .3), (2637, .15)]) * _env(n, 0.003, 0.3)
    elif kind == 'coin':
        n = int(0.4 * SR); t = np.arange(n) / SR
        x = np.where(t < 0.07, np.sin(2 * np.pi * 1975 * t), np.sin(2 * np.pi * 2637 * t)) * _env(n, 0.001, 0.12)
    elif kind == 'swipe_soft':  # paper slide, very soft (not a whoosh)
        n = int(0.15 * SR)
        x = rng.normal(0, 1, n) * _env(n, 0.01, 0.04)
        x = np.convolve(x, np.ones(30) / 30, 'same')
    else:
        x = np.zeros(10)
    return (x / (np.max(np.abs(x)) + 1e-9) * 0.9).astype(np.float32)

# ---------------------------------------------------------------- audio
def build_audio(src_wav48, tl, sfx_events, out_wav, sfx_vol=0.25):
    a, sr = sf.read(src_wav48, dtype='float32')
    if a.ndim > 1: a = a.mean(axis=1)
    parts = []
    fade = int(0.012 * sr)
    for sg in tl.segs:
        x = a[int(sg['s'] * sr):int(sg['s'] * sr) + int(sg['n'] / FPS * sr)].copy()
        if len(x) < sg['n'] / FPS * sr:
            x = np.pad(x, (0, int(sg['n'] / FPS * sr) - len(x)))
        r = np.linspace(0, 1, fade)
        x[:fade] *= r; x[-fade:] *= r[::-1]
        parts.append(x)
    v = np.concatenate(parts)
    hold = int(0.5 * sr)
    v = np.concatenate([v, np.zeros(hold, np.float32)])
    s = np.zeros_like(v)
    for t, kind in sfx_events:
        x = sfx(kind)
        i = int(t * sr)
        if i < 0 or i >= len(s): continue
        j = min(len(s), i + len(x))
        s[i:j] += x[:j - i]
    pk = np.max(np.abs(s)) + 1e-9
    s = s / pk * 0.9 if pk > 0.9 else s
    base = out_wav.replace('.wav', '')
    sf.write(base + '_v.wav', v, sr)
    sf.write(base + '_s.wav', s, sr)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', base + '_v.wav', '-af',
                    'highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=8:release=120,loudnorm=I=-13:TP=-1.2:LRA=9',
                    '-ar', str(sr), '-ac', '1', base + '_vn.wav'], check=True)
    vn, _ = sf.read(base + '_vn.wav', dtype='float32')
    if len(vn) < len(s): vn = np.pad(vn, (0, len(s) - len(vn)))
    m = vn[:len(s)] + s * sfx_vol
    sf.write(base + '_raw.wav', m, sr, subtype='FLOAT')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', base + '_raw.wav', '-af', 'alimiter=limit=0.84:level=false,apad=pad_dur=0.2',
                    '-ar', '48000', '-t', f'{len(s) / sr:.3f}', out_wav], check=True)

# ---------------------------------------------------------------- frames
def ease(x):
    x = max(0.001, min(1, x))
    return 1 - (1 - x) ** 3

def zoom_at(tl, t, punches):
    """punches: list of (time, level). linear-ish settle + drift."""
    lvl, t0 = 1.0, 0.0
    for pt, pl in punches:
        if pt <= t: lvl, t0 = pl, pt
    return lvl + 0.010 * (t - t0)

def decode_segment(src, sg, sw=1296, sh=2304):
    cmd = ['ffmpeg', '-v', 'error', '-ss', f"{sg['s']:.4f}", '-i', src, '-frames:v', str(sg['n']),
           '-vf', f'scale={sw}:{sh}:flags=bicubic,eq=contrast=1.04:saturation=1.03', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    fs = sw * sh * 3
    last = None
    for i in range(sg['n']):
        b = p.stdout.read(fs)
        if len(b) < fs:
            if last is None: raise RuntimeError('decode fail')
            yield last; continue
        last = Image.frombytes('RGB', (sw, sh), b)
        yield last
    p.stdout.close(); p.wait()

def crop_zoom(fr, z, ax=0.5, ay=0.42):
    sw, sh = fr.size
    cw, ch = sw / z, sh / z
    cx, cy = ax * sw, ay * sh
    x0 = min(max(0, cx - cw * ax), sw - cw)
    y0 = min(max(0, cy - ch * ay), sh - ch)
    return fr.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
