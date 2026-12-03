import sys, json, importlib, subprocess, os, re
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, '/home/claude/reels/tools')
from core import *
import mg

WORK = '/home/claude/reels/work/'

def build(cfg):
    timed = json.load(open(WORK + cfg.NAME + '.words.json'))
    words = align(cfg.SCRIPT, timed)
    e = energy(WORK + cfg.NAME + '.wav')
    cold = trim_silence(cfg.COLD, e)
    main = trim_silence(cfg.MAIN, e, frac=getattr(cfg,'PAUSE_KEEP',None), protect=getattr(cfg,'PROTECT',()))
    tl = Timeline(cold + main, len(cold))
    ow = tl.out_words(words)
    placed = set(id(w) for w in [])
    # snap words lost to silence trimming (inside manual pieces) into nearest kept segment
    placed_keys = {(w['s'], w['disp']) for w in ow if not w['cold']}
    for w in words:
        if (w['s'], w['disp']) in placed_keys: continue
        inpiece = any(a <= (w['s'] + w['e']) / 2 <= b for a, b in cfg.MAIN)
        if inpiece:
            best = min((sg for sg in tl.segs if not sg['cold']), key=lambda sg: min(abs(sg['s'] - w['s']), abs(sg['e'] - w['e'])))
            s = min(max(w['s'], best['s']), best['e'] - 0.1)
            os_ = best['o'] + s - best['s']
            ow.append(dict(w, os=os_, oe=os_ + 0.12, seg=tl.segs.index(best), cold=False))
    ow.sort(key=lambda w: w['os'])
    # keep script order: words must appear in the order they were spoken
    order = {(w['s'], w['disp']): i for i, w in enumerate(words)}
    cold_w = [w for w in ow if w['cold']]; main_w = [w for w in ow if not w['cold']]
    main_w.sort(key=lambda w: order.get((w['s'], w['disp']), 1e9))
    for a, b in zip(main_w, main_w[1:]):
        if b['os'] < a['os'] + 0.04:
            d = b['oe'] - b['os']; b['os'] = a['os'] + 0.04; b['oe'] = max(b['oe'], b['os'] + max(0.08, d))
    ow = cold_w + main_w
    pages = paginate(ow)
    return words, tl, ow, pages

class Times:
    def __init__(self, ow):
        self.ow = [w for w in ow if not w['cold']]
    def __call__(self, phrase, nth=0, end=False, after=None):
        import difflib
        ks = [norm(x) for x in phrase.split()]
        keys = [w['key'] for w in self.ow]
        disp = [norm(w['disp']) for w in self.ow]
        def ok(i):
            return after is None or self.ow[i]['os'] >= after - 0.05
        hits = [i for i in range(len(keys) - len(ks) + 1) if ok(i) and (keys[i:i + len(ks)] == ks or disp[i:i + len(ks)] == ks)]
        if len(hits) <= nth:
            # fuzzy: match first word against display/key
            cand = [i for i in range(len(keys)) if ok(i) and (difflib.SequenceMatcher(None, disp[i], ks[0]).ratio() > 0.75 or difflib.SequenceMatcher(None, keys[i], ks[0]).ratio() > 0.75)]
            if len(cand) <= nth:
                raise KeyError(f'phrase not found: {phrase}')
            i = cand[nth]
            j = min(len(self.ow) - 1, i + len(ks) - 1)
            return self.ow[j]['oe'] if end else self.ow[i]['os']
        i = hits[nth]
        return self.ow[i + len(ks) - 1]['oe'] if end else self.ow[i]['os']

def report(cfg):
    words, tl, ow, pages = build(cfg)
    print('DURATION', tl.frames / FPS, 'cold_end', tl.cold_end)
    print('SEGMENTS', [(round(s['s'], 2), round(s['e'], 2)) for s in tl.segs])
    for p in pages:
        print(f"{p['s']:6.2f}-{p['e']:6.2f} {' '.join(w['disp'] for w in p['words'])}")
    main_text = ' '.join(w['disp'] for w in ow if not w['cold'])
    print('MAIN:', main_text)

def run(cfg, preview_times=None, out=None):
    words, tl, ow, pages = build(cfg)
    T = Times(ow)
    scenes = cfg.scenes(T, tl)
    kw = set(norm(k) for k in cfg.KW); topic = set(norm(k) for k in cfg.TOPIC)
    # punch-ins
    punches = []
    lv = [1.0, 1.10, 1.04, 1.14]
    for i, sg in enumerate(tl.segs):
        if sg['cold']:
            punches.append((sg['o'], 1.12 if i == 0 else 1.06))
        else:
            prev = tl.segs[i - 1] if i else None
            if prev is None or prev['cold'] or abs(sg['s'] - prev['e']) > 0.05:
                punches.append((sg['o'], lv[len(punches) % 4]))
    total = tl.frames
    hold = int(0.5 * FPS)

    def frame_at(fi, src_img):
        t = fi / FPS
        z = zoom_at(tl, t, punches)
        if getattr(cfg, 'WINDOW', None):
            wx, wy, ww, wh = cfg.WINDOW
            sw_, sh_ = src_img.size; cw_, ch_ = sw_ / z, sh_ / z
            x0_ = min(max(0, cfg.AX * sw_ - cw_ * cfg.AX), sw_ - cw_); y0_ = min(max(0, cfg.AY * sh_ - ch_ * cfg.AY), sh_ - ch_)
            win = src_img.resize((ww, wh), Image.BICUBIC, box=(x0_, y0_, x0_ + cw_, y0_ + ch_))
            img = Image.new('RGBA', (W, H), getattr(cfg, 'BG', (22, 22, 22, 255)))
            img.paste(win, (wx, wy))
        else:
            img = crop_zoom(src_img, z, cfg.AX, cfg.AY).convert('RGBA')
        for sc in scenes:
            if sc.kind == 'cut' and sc.active(t): sc.render(img, t)
        for sc in scenes:
            if sc.kind == 'ov' and sc.active(t): sc.render(img, t)
        draw_hook(img, t, *cfg.HOOK, t_end=tl.cold_end + 0.3)
        if getattr(cfg, 'CAPTIONS', True):
            draw_captions(img, pages, t, kw, topic, y=cfg.CAP_Y)
        return img.convert('RGB')

    if preview_times is not None:
        want = sorted(set(min(int(t * FPS), total - 1) for t in preview_times))
        got = {}
        fi = 0
        for sg in tl.segs:
            rng = range(fi, fi + sg['n'])
            if any(w in rng for w in want):
                for k, fr in enumerate(decode_segment(WORK + '../src/' + cfg.SRC, sg, *getattr(cfg, 'DEC', (1296, 2304)))):
                    if fi + k in want: got[fi + k] = frame_at(fi + k, fr)
            fi += sg['n']
        ims = [got[k].resize((360, 640)) for k in want]
        cols = 6; rows = (len(ims) + cols - 1) // cols
        sheet = Image.new('RGB', (360 * cols, 680 * rows), (0, 0, 0))
        d = ImageDraw.Draw(sheet)
        for i, (k, im) in enumerate(zip(want, ims)):
            sheet.paste(im, ((i % cols) * 360, (i // cols) * 680))
            d.text(((i % cols) * 360 + 10, (i // cols) * 680 + 645), f'{k / FPS:.2f}s', fill=(255, 255, 0), font=font(28, 'Bold'))
        sheet.save(out)
        return

    vid = WORK + cfg.NAME + '_video.mp4'
    if os.environ.get('AUDIO_ONLY'):
        return mux(cfg, tl, scenes, vid, out)
    # full render
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', vid], stdin=subprocess.PIPE)
    fi = 0
    last = None
    frz = getattr(cfg, 'FREEZE_FROM', None); frzimg = None
    for sg in tl.segs:
        for kk, fr in enumerate(decode_segment(WORK + '../src/' + cfg.SRC, sg, *getattr(cfg, 'DEC', (1296, 2304)))):
            if frz is not None:
                if sg['s'] + kk / FPS <= frz: frzimg = fr
                elif frzimg is not None: fr = frzimg
            last = frame_at(fi, fr)
            enc.stdin.write(last.tobytes()); fi += 1
            if fi % 96 == 0: print('frame', fi, '/', total, flush=True)
    for _ in range(hold):
        enc.stdin.write(last.tobytes())
    enc.stdin.close(); enc.wait()
    mux(cfg, tl, scenes, vid, out)

def mux(cfg, tl, scenes, vid, out=None):
    w48 = WORK + cfg.NAME + '_48k.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', WORK + '../src/' + cfg.SRC, '-ac', '1', '-ar', '48000', w48], check=True)
    ev = [(0.0, 'pop')]
    for sc in scenes:
        for off, kind in sc.sfx: ev.append((sc.start + off, kind))
    aud = WORK + cfg.NAME + '_mix.wav'
    build_audio(w48, tl, ev, aud, sfx_vol=cfg.SFX_VOL)
    final = out or WORK + cfg.OUT
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', vid, '-i', aud, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', final], check=True)
    print('DONE', final)

if __name__ == '__main__':
    cfg = importlib.import_module(sys.argv[1])
    mode = sys.argv[2] if len(sys.argv) > 2 else 'report'
    if mode == 'report': report(cfg)
    elif mode == 'listen':
        import asr, soundfile as sf
        words, tl, ow, pages = build(cfg)
        a, sr = sf.read(WORK + cfg.NAME + '.wav')
        v = np.concatenate([a[int(sg['s']*sr):int(sg['s']*sr)+int(sg['n']/FPS*sr)] for sg in tl.segs])
        sf.write('/tmp/listen.wav', v, sr)
        print(asr.whisper_text('/tmp/listen.wav', chunk=float(sys.argv[3]) if len(sys.argv) > 3 else 8.0))
    elif mode == 'joins':
        import asr, soundfile as sf
        words, tl, ow, pages = build(cfg)
        a, sr = sf.read(WORK + cfg.NAME + '.wav')
        v = np.concatenate([a[int(sg['s']*sr):int(sg['s']*sr)+int(sg['n']/FPS*sr)] for sg in tl.segs])
        rec = asr.whisper_rec()
        for i, sg in enumerate(tl.segs[1:], 1):
            prev = tl.segs[i-1]
            if abs(sg['s'] - prev['e']) < 0.05: continue
            o = sg['o']
            x = v[int(max(0, o - 2.2) * sr):int((o + 2.2) * sr)]
            s = rec.create_stream(); s.accept_waveform(sr, x.astype('float32')); rec.decode_stream(s)
            print(f"{o:6.2f} [{prev['e']:.2f}->{sg['s']:.2f}] {s.result.text.strip()}")
    elif mode == 'preview':
        ts = [float(x) for x in sys.argv[3].split(',')]
        run(cfg, ts, WORK + cfg.NAME + '_preview.png')
    else:
        run(cfg)
