#!/usr/bin/env python3
"""BMP reel renderer: 1920x1080 two-tile source -> 720x1280 branded reel.
Usage: python3 render.py reel.json
Brand 'bmp' = the Breakthrough Moment look (black #0C0C0C, orange #FF9200, Montserrat 800/600).
"""
import json, sys, os, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 720, 1280, 24
FD = '/home/claude/fonts'
FONTS = {
    'ms800': f'{FD}/fontsource-montserrat/files/montserrat-latin-800-normal.woff',
    'ms700': f'{FD}/fontsource-montserrat/files/montserrat-latin-700-normal.woff',
    'ms600': f'{FD}/fontsource-montserrat/files/montserrat-latin-600-normal.woff',
}
_fc = {}
def font(key, size):
    k = (key, size)
    if k not in _fc: _fc[k] = ImageFont.truetype(FONTS[key], size)
    return _fc[k]

BRANDS = {
    'bmp': dict(bg=(12, 12, 12), text=(255, 255, 255), muted=(150, 150, 150), accent=(255, 146, 0), acc_text=(12, 12, 12), soft=(255, 146, 0),
                display='ms800', ui='ms600', ui_b='ms800', ui_l='ms600', mono='ms600',
                cap='ms800', cap_size=40, hook_size=58, card_big=130, dot=True, sp=4),
}

# ---------- layout geometry ----------
TOP = (0, 600)          # split: guest region y0,y1
SEAM = (600, 680)       # captions band
BOT = (680, 1280)       # host region
HOOK_PANEL = (110, 440) # hook card zone (below IG top UI)
HOOK_WIN = (450, 1280)  # speaker window under the hook card


def crop_resize(tile, cx, cy, out_w, out_h, scale_w, face_y_frac, zoom=1.0):
    th, tw = tile.shape[:2]
    cw = scale_w / zoom
    ch = cw * out_h / out_w
    if ch > th:
        ch = th; cw = ch * out_w / out_h
    x0 = min(max(cx - cw / 2, 0), tw - cw)
    y0 = min(max(cy - ch * face_y_frac, 0), th - ch)
    c = tile[int(y0):int(y0 + ch), int(x0):int(x0 + cw)]
    return cv2.resize(c, (out_w, out_h), interpolation=cv2.INTER_AREA if cw > out_w else cv2.INTER_CUBIC)


def text_size(d, txt, f):
    b = d.textbbox((0, 0), txt, font=f)
    return b[2] - b[0], b[3] - b[1], b[0], b[1]


def draw_center(d, y, txt, f, fill, stroke=0, stroke_fill=None, sp=0):
    if not sp:
        w, h, ox, oy = text_size(d, txt, f)
        d.text(((W - w) / 2 - ox, y - oy), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
        return w, h
    ws = [d.textlength(ch, font=f) for ch in txt]
    w = sum(ws) + sp * (len(txt) - 1)
    _, h, ox, oy = text_size(d, txt, f)
    x = (W - w) / 2
    for ch, cw in zip(txt, ws):
        d.text((x, y - oy), ch, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
        x += cw + sp
    return w, h


def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3


class Reel:
    def __init__(self, cfg):
        self.c = cfg
        self.B = BRANDS[cfg['brand']]
        self.faces = cfg['faces']; self.tsplit = False; self.src_t = 0; self.seg_ab = (0, 1e9)  # {'kaz': guest [cx,cy,fh], 'zac': host [...]} in tile coords

    def tile(self, src, who):
        if self.c.get('track') and who == 'kaz':
            f, _ = self.gface()
            t = src[:, :960] if self.tsplit else src
        else:
            t = src[:, :960] if who == 'kaz' else src[:, 960:]
        wb = self.c.get('wb', {}).get(who)
        if wb:
            t = np.clip(t.astype(np.float32) * np.array(wb, np.float32), 0, 255).astype(np.uint8)
        return t

    def gface(self):
        tr = self.c.get('track')
        if not tr: return self.faces['kaz'], 600
        fx = self.c.get('fixed')
        if fx:  # fixed crop per source layout, decided from the current frame itself
            mode = getattr(self, 'fmode', 'alex')
            self.tsplit = mode == 'split'
            f = list(fx['split'] if self.tsplit else fx['alex'])
            src = getattr(self, 'cur_src', None)
            if src is not None:  # live face on this frame, smoothed; snap on layout change or cut
                if not hasattr(self, 'yn'):
                    self.yn = cv2.FaceDetectorYN.create('/home/claude/models/yunet.onnx', '', (480, 270), 0.6)
                sw = src.shape[1] // 2 if self.tsplit else src.shape[1]
                im = cv2.resize(src[:, :sw], (sw // 4, src.shape[0] // 4))
                self.yn.setInputSize((im.shape[1], im.shape[0])); _, d = self.yn.detect(cv2.cvtColor(im, cv2.COLOR_RGB2BGR))
                key = (mode, getattr(self, 'seg_ab', None))
                if d is not None and len(d):
                    b = max(d, key=lambda z: z[2] * z[3]); cx = (b[0] + b[2] / 2) * 4; cy = (b[1] + b[3] / 2) * 4
                    if getattr(self, 'skey', None) != key or not hasattr(self, 'scx'):
                        self.scx, self.scy = cx, cy
                    else:
                        self.scx += (cx - self.scx) * 0.12; self.scy += (cy - self.scy) * 0.12
                    self.skey = key
                if getattr(self, 'skey', None) == key: f[0], f[1] = self.scx, self.scy
            if self.tsplit and fx.get('split_minx'): f[0] = max(f[0], fx['split_minx'] + f[2] * 1.4 / 2)  # keep the tile logo out
            return f, f[2] * 1.4
        t = self.src_t; a, b = getattr(self, 'seg_ab', (0, 1e9))
        inn = [x for x in tr if a - 0.05 <= x[0] <= b + 0.05] or tr
        lo = [x for x in inn if x[0] <= t]; hi = [x for x in inn if x[0] > t]
        if lo and hi:
            p, q = lo[-1], hi[0]; w = (t - p[0]) / max(q[0] - p[0], 1e-3)
            cx, cy, fh = [p[j] + (q[j] - p[j]) * w for j in (1, 2, 3)]; sp = p[4] if len(p) > 4 else 0
        else:
            x = (lo or hi)[-1 if lo else 0]; cx, cy, fh = x[1:4]; sp = x[4] if len(x) > 4 else 0
        self.tsplit = sp >= 0.5
        return [cx, cy, fh], max(520, min(1100 if not self.tsplit else 700, fh * 1.45))

    def compose_shot(self, src, shot, zoom):
        B = self.B
        if self.c.get('fixed'):
            sm = cv2.resize(src, (96, 54)).astype(np.int16)  # RGB
            L = (sm[:, :48, 2] - sm[:, :48, 0]).mean(); R = (sm[:, 48:, 2] - sm[:, 48:, 0]).mean()
            self.fmode = 'zac' if L < 5 and R < 5 else ('split' if R < 5 else 'alex')
            self.cur_src = src
        out = np.zeros((H, W, 3), np.uint8); out[:] = B['bg']
        fk, fz = self.faces['kaz'], self.faces['zac']
        if shot == 'split':
            h = TOP[1] - TOP[0]
            out[TOP[0]:TOP[1]] = crop_resize(self.tile(src, 'kaz'), fk[0], fk[1], W, h, 860, 0.46, zoom)
            h2 = BOT[1] - BOT[0]
            out[BOT[0]:BOT[1]] = crop_resize(self.tile(src, 'zac'), fz[0], fz[1], W, h2, 960, 0.45, zoom)
        elif shot in ('kaz', 'zac'):
            f = fk if shot == 'kaz' else fz
            cw = self.c.get('full_w', 600)
            if shot == 'kaz' and self.c.get('track'): f, cw = self.gface()
            out[:] = crop_resize(self.tile(src, shot), f[0], f[1], W, H, cw, 0.40, zoom)
        elif shot.startswith('hook'):
            who = shot.split('_')[1]
            f = fk if who == 'kaz' else fz
            cw = 760
            if who == 'kaz' and self.c.get('track'): f, cw = self.gface(); cw *= 1.25
            h = HOOK_WIN[1] - HOOK_WIN[0]
            out[HOOK_WIN[0]:HOOK_WIN[1]] = crop_resize(self.tile(src, who), f[0], f[1], W, h, cw, 0.40, zoom)
        return out

    def caption_layer(self, d, t, shot, card_on):
        B = self.B
        pg = None
        for p in self.pages:
            if p['t0'] <= t < p['t1']: pg = p; break
        if not pg: return
        if card_on: y = 1150
        elif shot == 'split': y = (SEAM[0] + SEAM[1]) / 2
        elif shot.startswith('hook'): y = 1110
        else: y = {'kaz': 1092, 'zac': 1092}.get(shot, 960)
        f = font(B['cap'], B['cap_size'])
        words = pg['words']
        sizes = [text_size(d, w['disp'], f) for w in words]
        gap = 14
        total = sum(s[0] for s in sizes) + gap * (len(words) - 1)
        x = (W - total) / 2
        hmax = max(text_size(d, 'HIG', f)[1], 1)
        for w, s in zip(words, sizes):
            active = w['t0'] <= t < w['t1'] or (w is words[-1] and t >= w['t0'])
            if active:
                pad = 9
                d.rounded_rectangle([x - pad, y - hmax / 2 - pad, x + s[0] + pad, y + hmax / 2 + pad], radius=8, fill=B['accent'] + (255,))
                d.text((x - s[2], y - hmax / 2 - s[3]), w['disp'], font=f, fill=B['acc_text'])
            else:
                d.text((x - s[2], y - hmax / 2 - s[3]), w['disp'], font=f, fill=B['text'], stroke_width=3, stroke_fill=(0, 0, 0))
            x += s[0] + gap

    def hook_layer(self, d, t):
        hk = self.c['hook']
        if t >= hk['until']: return
        B = self.B
        a = ease(t / 0.25)
        lines = hk['lines']
        hs = B['hook_size']
        while hs > 36 and max(text_size(d, ln + '.', font(B['display'], hs))[0] for ln in lines) > 640: hs -= 2
        f = font(B['display'], hs)
        y = HOOK_PANEL[0] + 120 + (1 - a) * 20
        if hk.get('kicker'):
            draw_center(d, y - 6, hk['kicker'], font(B['mono'], 20), B['soft'], sp=B.get('sp', 0))
            y += 46
        for i, ln in enumerate(lines):
            w, h = draw_center(d, y, ln, f, B['text'])
            if B.get('dot') and i == len(lines) - 1 and not ln.endswith(('?', '!', '.')):
                tw, th, ox, oy = text_size(d, ln, f)
                d.text(((W + tw) / 2 + 2 - ox, y - oy), '.', font=f, fill=B['accent'])
            y += h + 22

    def label_layer(self, d, t, shot):
        B = self.B
        for lb in self.c['labels']:
            if lb['t'] <= t < lb['t'] + lb['dur']:
                who = lb['who']
                if shot == 'split': y = TOP[1] - 72 if who == 'kaz' else BOT[0] + 8
                else: y = lb.get('y_full', {'kaz': 150, 'zac': 828}.get(who, 828))
                if shot not in ('split', who): continue
                sp = B.get('sp', 0) // 2
                f1 = font(B['ui_b'], 28); f2 = font(B['ui_l'], 18)
                w1, h1, *_ = text_size(d, lb['name'], f1); w2, h2, *_ = text_size(d, lb['role'], f2); w2 += sp * len(lb['role'])
                a = ease((t - lb['t']) / 0.2)
                if lb.get('who') == 'zac':
                    f1 = font(B['ui_b'], 36); f2 = font(B['ui_l'], 20)
                    _, h1, *_ = text_size(d, lb['name'], f1)
                    draw_center(d, y, lb['role'], f2, B['accent'] + (int(255 * a),), sp=sp, stroke=2, stroke_fill=(0, 0, 0, int(255 * a)))
                    draw_center(d, y + 32, lb['name'], f1, B['text'] + (int(255 * a),), stroke=3, stroke_fill=(0, 0, 0, int(255 * a)))
                else:
                    draw_center(d, y + 12, lb['name'], f1, B['text'] + (int(255 * a),), stroke=3, stroke_fill=(0, 0, 0, int(255 * a)))
                    draw_center(d, y + 18 + h1, lb['role'], f2, B['soft'] + (int(255 * a),), sp=sp, stroke=2, stroke_fill=(0, 0, 0, int(255 * a)))

    def card_active(self, t):
        for cd in self.c['cards']:
            if cd['t'] <= t < cd['t'] + cd['dur']: return cd
        return None

    def card_frame(self, cd, t):
        B = self.B
        img = Image.new('RGB', (W, H), B['bg'])
        d = ImageDraw.Draw(img, 'RGBA')
        lt = t - cd['t']
        off = int(lt * 18) % 60
        for gx in range(-60 + off, W, 60): d.line([(gx, 0), (gx, H)], fill=B['text'] + (10,))
        for gy in range(-60 + off, H, 60): d.line([(0, gy), (W, gy)], fill=B['text'] + (10,))
        a = ease(lt / 0.22)
        big = cd['big']
        lines = big.split('\n')
        sz = cd.get('size', B['card_big'] if len(lines) == 1 else 104)
        while sz > 40 and max(text_size(d, ln, font(B['display'], sz))[0] for ln in lines) > 640: sz -= 4
        fb = font(B['display'], sz)
        lh = text_size(d, 'HIG', fb)[1]
        y0 = cd.get('y', 470) - (len(lines) - 1) * (lh + 18) / 2 + (1 - a) * 30 - 14 * (lt / max(cd['dur'], 0.1))
        if cd.get('kicker'):
            draw_center(d, y0 - 70, cd['kicker'], font(B['mono'], 24), B['soft'] + (int(255 * a),), sp=B.get('sp', 0))
        yy0 = y0
        for li, ln in enumerate(lines):
            w, h = draw_center(d, yy0, ln, fb, B['text'] + (int(255 * a),))
            if li == len(lines) - 1 and B.get('dot') and not ln.endswith(('%', '.', '?', '!')):
                tw, th, ox, oy = text_size(d, ln, fb)
                d.text(((W + tw) / 2 + 2 - ox, yy0 - oy), '.', font=fb, fill=B['accent'] + (int(255 * a),))
            yy0 += lh + 18
        h = yy0 - y0 - 18
        if cd.get('small'):
            yy = y0 + h + 60
            for ln in cd['small'].split('\n'):
                ww, hh = draw_center(d, yy, ln, font(B['ui'], 30), B['soft'] + (int(255 * a),), sp=B.get('sp', 0))
                yy += hh + 14
        return img

    def endcard(self, last_rgb, t):
        B = self.B
        img = cv2.GaussianBlur(last_rgb, (0, 0), 22)
        img = (img.astype(np.float32) * 0.35).astype(np.uint8)
        im = Image.fromarray(img); d = ImageDraw.Draw(im, 'RGBA')
        a = ease(t / 0.25)
        y = 470 + (1 - a) * 20
        ol = self.c.get('open_loop')
        if ol:
            draw_center(d, 250 + (1 - a) * 20, 'IN THE FULL EPISODE', font(B['ui_l'], 20), B['accent'] + (int(255 * a),), sp=B.get('sp', 0))
            osz = 46
            while osz > 28 and max(text_size(d, ln, font(B['display'], osz))[0] for ln in ol) > 620: osz -= 2
            fo = font(B['display'], osz); yo = 292 + (1 - a) * 20
            for ln in ol:
                ww, hh = draw_center(d, yo, ln, fo, B['text'] + (int(255 * a),), stroke=2, stroke_fill=(0, 0, 0, int(255 * a)))
                yo += hh + 14
        draw_center(d, y, 'COMMENT', font(B['ui_b'], 34), B['text'] + (int(255 * a),), sp=B.get('sp', 0))
        fb = font(B['display'], 96)
        w, h, ox, oy = text_size(d, 'PODCAST', fb)
        bx0, by0 = (W - w) / 2 - 30, y + 62
        d.rounded_rectangle([bx0, by0, bx0 + w + 60, by0 + h + 44], radius=14, fill=B['accent'] + (int(255 * a),))
        d.text(((W - w) / 2 - ox, by0 + 22 - oy), 'PODCAST', font=fb, fill=B['acc_text'] + (int(255 * a),))
        draw_center(d, by0 + h + 80, 'TO GET THE FULL VIDEO' if self.c.get('open_loop') else self.c.get('end_line', 'FOR THE FULL EPISODE'), font(B['ui'], 26), B['text'] + (int(230 * a),), sp=B.get('sp', 0))
        draw_center(d, 1090, 'THE BREAKTHROUGH MOMENT PODCAST', font(B['mono'], 18), B['soft'] + (int(255 * a),), sp=B.get('sp', 0))
        return np.array(im)

    def build_pages(self):
        words = self.c['words']
        pages, cur = [], []
        def flush():
            if cur: pages.append({'words': list(cur)}); cur.clear()
        for w in words:
            disp = w['t'].upper().strip(',.?!;:"')
            if disp in ('~', ''): continue
            disp = self.c.get('disp_fix', {}).get(disp, disp)
            w = dict(w, disp=disp)
            if cur and (len(cur) >= 3 or sum(len(x['disp']) for x in cur) + len(disp) > 15 or w['t0'] - cur[-1]['t1'] > 0.35 or w.get('seg') != cur[-1].get('seg')):
                flush()
            cur.append(w)
            if w['t'].rstrip().endswith(('.', '?', '!', ',')): flush()
        flush()
        merged = []
        for p in pages:
            if merged:
                q = merged[-1]
                dur = p['words'][0]['t0'] - q['words'][0]['t0']
                if dur < 0.5 and len(q['words']) + len(p['words']) <= 3 and sum(len(w['disp']) for w in q['words'] + p['words']) <= 18 and q['words'][0].get('seg') == p['words'][0].get('seg'):
                    q['words'] += p['words']; continue
            merged.append(p)
        pages = merged
        for p in pages: p['t0'] = p['words'][0]['t0']
        for i, p in enumerate(pages):
            nxt = pages[i + 1]['t0'] if i + 1 < len(pages) else p['words'][-1]['t1'] + 0.3
            p['t1'] = min(nxt, p['words'][-1]['t1'] + 0.6)
            if p['t1'] - p['t0'] < 0.5: p['t1'] = min(p['t0'] + 0.5, nxt) if i + 1 < len(pages) else p['t0'] + 0.5
            for j, w in enumerate(p['words']):
                w['t1'] = p['words'][j + 1]['t0'] if j + 1 < len(p['words']) else p['t1']
        self.pages = pages

    def render(self):
        c = self.c
        self.build_pages()
        segs = c['segments']
        out_dir = c['out_dir']; os.makedirs(out_dir, exist_ok=True)
        src = c['source']
        asm = f"{out_dir}/assembled.mov"
        lst = open(f"{out_dir}/segs.txt", 'w'); auds = []
        for i, s in enumerate(segs):
            a, b = s['a'] / 1000, s['b'] / 1000
            d = b - a
            af = []
            if s.get('join_in', True): af.append(f"afade=t=in:st=0:d={s.get('fi', 0.025 if i == 0 else 0.008)}")
            if s.get('join_out', True): af.append(f"afade=t=out:st={max(d - s.get('fo', 0.008), 0):.3f}:d={s.get('fo', 0.008)}")
            p = f"{out_dir}/seg{i:02d}.mov"
            # video: exact frame count per segment on the cumulative 24 fps grid (no A/V drift)
            cum0 = sum((x['b'] - x['a']) / 1000 for x in segs[:i]); nfr = int(round((cum0 + d) * FPS)) - int(round(cum0 * FPS))
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', f'{a:.3f}', '-i', src, '-t', f'{d + 0.25:.3f}', '-an', '-vf', f'fps={FPS},tpad=stop_mode=clone:stop=6',
                            '-frames:v', str(nfr), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', p], check=True)
            lst.write(f"file '{p}'\n")
            # audio: exact sample count per segment, joined in numpy (the concat demuxer shifts audio by container durations)
            ns0 = int(round(cum0 * 48000)); ns = int(round((cum0 + d) * 48000)) - ns0
            raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{a:.3f}', '-i', src, '-t', f'{d + 0.1:.3f}', '-vn', '-af', ','.join([f'atrim=end={d:.4f}'] + af),
                                  '-ac', '2', '-ar', '48000', '-f', 's16le', '-'], capture_output=True, check=True).stdout
            x = np.frombuffer(raw, np.int16).reshape(-1, 2)[:ns]
            if len(x) < ns: x = np.vstack([x, np.zeros((ns - len(x), 2), np.int16)])
            auds.append(x)
        lst.close()
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', f"{out_dir}/segs.txt", '-c', 'copy', asm], check=True)
        awav = f"{out_dir}/audio.wav"
        import wave
        with wave.open(awav, 'wb') as wv:
            wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(48000); wv.writeframes(np.vstack(auds).tobytes())
        tl, t = [], 0.0
        for s in segs:
            d = (s['b'] - s['a']) / 1000
            tl.append((t, t + d, s['shot'], s.get('zoom', 1.0))); t += d
        body = t
        END = 3.6 if c.get('open_loop') else 2.8
        total = body + END
        nframes_body = int(round(body * FPS))
        dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', asm, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
        master = f"{out_dir}/{c['name']}_master_noaudio.mp4"
        enc = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', master], stdin=subprocess.PIPE)
        last = None; fsz = 1920 * 1080 * 3; last_raw = None
        for fz_ in c.get('freeze', []):
            if 'src' in fz_:
                cp = cv2.VideoCapture(src); cp.set(cv2.CAP_PROP_POS_MSEC, fz_['src'] * 1000); ok, im = cp.read()
                if ok: fz_['img'] = (cv2.cvtColor(im, cv2.COLOR_BGR2RGB), fz_['src'])
        meta = []
        for fi in range(nframes_body):
            raw = dec.stdout.read(fsz)
            if len(raw) < fsz: raw = last_raw
            last_raw = raw
            srcf = np.frombuffer(raw, np.uint8).reshape(1080, 1920, 3)
            tt = fi / FPS
            for fz_ in c.get('freeze', []):
                if 'ref' in fz_ and abs(tt - fz_['ref']) < 0.5 / FPS: fz_['img'] = (srcf.copy(), self.src_t)
            fzon = next((fz_ for fz_ in c.get('freeze', []) if fz_['t0'] <= tt < fz_['t1'] and 'img' in fz_), None)
            shot, zoom = 'split', 1.0
            for si_, (t0, t1, sh, zm) in enumerate(tl):
                if t0 <= tt < t1: shot, zoom = sh, zm; self.src_t = segs[si_]['a'] / 1000 + (tt - t0); self.seg_ab = (segs[si_]['a'] / 1000, segs[si_]['b'] / 1000); break
            if shot.startswith('hook') and tt >= self.c['hook']['until']: shot = shot.split('_')[1]
            if fzon:
                srcf = fzon['img'][0]; keep_t = self.src_t; keep_ab = self.seg_ab; self.src_t = fzon['img'][1]; self.seg_ab = (self.src_t - 0.5, self.src_t + 0.5)
                zoom = 1.0 + 0.06 * (tt - fzon['t0']) / max(fzon['t1'] - fzon['t0'], 0.1)
            cd = self.card_active(tt)
            if cd:
                frame = self.card_frame(cd, tt)
            else:
                frame = Image.fromarray(self.compose_shot(srcf, shot, zoom))
            if fzon: self.src_t = keep_t; self.seg_ab = keep_ab
            d = ImageDraw.Draw(frame, 'RGBA')
            if not cd:
                self.hook_layer(d, tt)
                self.label_layer(d, tt, shot)
            self.caption_layer(d, tt, shot, bool(cd))
            enc.stdin.write(np.array(frame).tobytes())
            if not cd: last = self.compose_shot(srcf, shot, zoom)
            if fi % 24 == 0: meta.append((round(tt, 2), shot, cd['big'] if cd else ''))
        for fi in range(int(round(END * FPS))):
            enc.stdin.write(self.endcard(last, fi / FPS).tobytes())
        enc.stdin.close(); enc.wait(); dec.terminate()
        final = f"{out_dir}/{c['name']}.mp4"
        af = (f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo,apad=pad_dur={END}[sp];"
              f"anoisesrc=color=pink:amplitude=1:duration={total:.3f}:sample_rate=48000,lowpass=f=3000,volume=-66dB,aformat=channel_layouts=stereo[rt];"
              f"[sp][rt]amix=inputs=2:normalize=0:duration=first,afade=t=out:st={total - 0.6:.3f}:d=0.6,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', master, '-i', awav, '-filter_complex', af, '-map', '0:v', '-map', '[a]',
                        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', f'{total:.3f}', final], check=True)
        json.dump({'body': body, 'total': total, 'timeline': tl, 'pages': [{'t0': p['t0'], 't1': p['t1'], 'text': ' '.join(w['disp'] for w in p['words'])} for p in self.pages], 'meta': meta},
                  open(f"{out_dir}/{c['name']}_meta.json", 'w'), indent=1)
        print('rendered', final, round(total, 2))


if __name__ == '__main__':
    Reel(json.load(open(sys.argv[1]))).render()
