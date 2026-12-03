"""Motion graphics: declarative scenes of animated elements, drawn with PIL."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from core import font, W, H, ORANGE, CHAR, WHITE, ease

GREY = (150, 150, 158)
DARK = (22, 22, 26)
_bg = None

def bg():
    global _bg
    if _bg is None:
        y, x = np.mgrid[0:H, 0:W]
        r = np.sqrt((x - W * 0.5) ** 2 + (y - H * 0.42) ** 2) / (H * 0.6)
        g = np.clip(1 - r, 0, 1) ** 2
        base = np.zeros((H, W, 3), np.float32)
        base[:] = (14, 14, 17)
        base += g[..., None] * np.array([70, 38, 6], np.float32)
        img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert('RGBA')
        d = ImageDraw.Draw(img)
        for gx in range(0, W, 90):
            d.line([(gx, 0), (gx, H)], fill=(255, 255, 255, 10))
        for gy in range(0, H, 90):
            d.line([(0, gy), (W, gy)], fill=(255, 255, 255, 10))
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        for gx in range(0, W, 90):
            od.line([(gx, 0), (gx, H)], fill=(255, 255, 255, 12))
        for gy in range(0, H, 90):
            od.line([(0, gy), (W, gy)], fill=(255, 255, 255, 12))
        img.alpha_composite(ov)
        _bg = img
    return _bg.copy()

# ------------------------------------------------------------------ icons
def icon(name, s=1.0, col=WHITE, acc=ORANGE):
    S = int(320 * s)
    L = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    k = S / 320
    def P(*xy): return [v * k for v in xy]
    lw = max(3, int(14 * k))
    if name == 'person':
        d.ellipse(P(115, 40, 205, 130), fill=col)
        d.rounded_rectangle(P(80, 145, 240, 300), radius=int(70 * k), fill=col)
    elif name == 'house':
        d.polygon(P(160, 60, 40, 170, 280, 170), fill=col)
        d.rectangle(P(70, 165, 250, 290), fill=col)
        d.rectangle(P(140, 210, 180, 290), fill=DARK)
        d.rectangle(P(200, 70, 230, 130), fill=col)
    elif name == 'heart':
        d.ellipse(P(50, 70, 165, 185), fill=col); d.ellipse(P(155, 70, 270, 185), fill=col)
        d.polygon(P(55, 145, 265, 145, 160, 270), fill=col)
    elif name == 'moon':
        d.ellipse(P(60, 50, 260, 250), fill=col)
        d.ellipse(P(120, 20, 310, 210), fill=(0, 0, 0, 0))
        L2 = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d2 = ImageDraw.Draw(L2)
        d2.ellipse(P(60, 50, 260, 250), fill=col)
        m = Image.new('L', (S, S), 255); dm = ImageDraw.Draw(m); dm.ellipse(P(125, 25, 315, 215), fill=0)
        L2.putalpha(Image.composite(L2.split()[3], Image.new('L', (S, S), 0), m))
        L = L2; d = ImageDraw.Draw(L)
        for (x, y, r) in [(250, 230, 10), (280, 160, 7), (230, 290, 6)]:
            d.ellipse(P(x - r, y - r, x + r, y + r), fill=acc)
    elif name == 'sun':
        d.ellipse(P(105, 105, 215, 215), fill=acc)
        for i in range(8):
            a = i * math.pi / 4
            d.line(P(160 + 80 * math.cos(a), 160 + 80 * math.sin(a), 160 + 125 * math.cos(a), 160 + 125 * math.sin(a)), fill=acc, width=lw)
    elif name == 'smile':
        d.ellipse(P(30, 30, 290, 290), outline=col, width=lw)
        d.ellipse(P(105, 105, 135, 140), fill=col); d.ellipse(P(185, 105, 215, 140), fill=col)
        d.arc(P(90, 120, 230, 240), 20, 160, fill=acc, width=lw)
    elif name == 'clock':
        d.ellipse(P(30, 30, 290, 290), outline=col, width=lw)
        d.line(P(160, 160, 160, 75), fill=col, width=lw); d.line(P(160, 160, 225, 190), fill=acc, width=lw)
    elif name == 'door':
        d.rounded_rectangle(P(90, 30, 230, 300), radius=int(8 * k), outline=col, width=lw)
        d.ellipse(P(195, 160, 215, 180), fill=acc)
    elif name == 'coin':
        d.ellipse(P(40, 40, 280, 280), fill=acc)
        d.ellipse(P(70, 70, 250, 250), outline=(255, 210, 140), width=lw)
        d.text((160 * k, 165 * k), '$', font=font(int(150 * k), 'Black'), fill=CHAR, anchor='mm')
    elif name == 'bulb':
        d.ellipse(P(80, 30, 240, 190), fill=acc)
        d.rectangle(P(125, 180, 195, 240), fill=acc)
        d.rectangle(P(125, 250, 195, 270), fill=col); d.rectangle(P(135, 280, 185, 295), fill=col)
    elif name == 'bowl':
        d.chord(P(40, 60, 280, 280), 0, 180, fill=acc)
        d.rectangle(P(30, 165, 290, 180), fill=col)
        for x in (110, 160, 210):
            d.arc(P(x - 25, 60, x + 25, 140), 200, 340, fill=col, width=lw // 2)
            d.arc(P(x - 25, 20, x + 25, 100), 20, 160, fill=col, width=lw // 2)
    elif name == 'store':
        d.rectangle(P(50, 130, 270, 290), fill=col)
        d.polygon(P(35, 130, 285, 130, 255, 70, 65, 70), fill=acc)
        d.rectangle(P(135, 200, 185, 290), fill=DARK)
    elif name == 'book':
        d.rounded_rectangle(P(70, 30, 250, 290), radius=int(10 * k), fill=CHAR, outline=acc, width=lw // 2)
        d.rectangle(P(70, 30, 95, 290), fill=acc)
    elif name == 'gut':
        d.arc(P(60, 60, 260, 260), 200, 520, fill=acc, width=lw)
        d.arc(P(110, 110, 210, 210), 0, 300, fill=acc, width=lw)
    return L

def xmark(d, cx, cy, r, col=ORANGE, w=14):
    d.line([(cx - r, cy - r), (cx + r, cy + r)], fill=col, width=w)
    d.line([(cx - r, cy + r), (cx + r, cy - r)], fill=col, width=w)

def tick(d, cx, cy, r, col=ORANGE, w=14):
    d.line([(cx - r, cy), (cx - r * 0.3, cy + r * 0.7), (cx + r, cy - r * 0.7)], fill=col, width=w, joint='curve')

# ------------------------------------------------------------------ element layers
def chip(txt, size=50, fg=CHAR, bgc=ORANGE, weight='ExtraBold', pad=34):
    f = font(size, weight)
    tmp = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    w = tmp.textlength(txt, font=f)
    L = Image.new('RGBA', (int(w + pad * 2), int(size * 1.7)), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    d.rounded_rectangle((0, 0, L.size[0] - 1, L.size[1] - 1), radius=L.size[1] // 2, fill=bgc)
    d.text((L.size[0] / 2, L.size[1] / 2 + 2), txt, font=f, fill=fg, anchor='mm')
    return L

def label(txt, size=90, col=WHITE, weight='Black', stroke=0):
    f = font(size, weight)
    tmp = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    bb = tmp.textbbox((0, 0), txt, font=f, anchor='lt', stroke_width=stroke)
    L = Image.new('RGBA', (bb[2] + 20, bb[3] + 20), (0, 0, 0, 0))
    ImageDraw.Draw(L).text((10, 10), txt, font=f, fill=col, anchor='lt', stroke_width=stroke, stroke_fill=(0, 0, 0))
    return L

def stamp(txt, size=70, col=ORANGE, rot=-8):
    f = font(size, 'Black')
    tmp = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    w = tmp.textlength(txt, font=f)
    L = Image.new('RGBA', (int(w + 70), int(size * 1.9)), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    d.rounded_rectangle((4, 4, L.size[0] - 5, L.size[1] - 5), radius=14, outline=col, width=9)
    d.text((L.size[0] / 2, L.size[1] / 2 + 2), txt, font=f, fill=col, anchor='mm')
    return L.rotate(rot, expand=True, resample=Image.BICUBIC)

def bubble(txt, size=46, w=620):
    f = font(size, 'Bold')
    tmp = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    words = txt.split(); lines = ['']
    for wd in words:
        t = (lines[-1] + ' ' + wd).strip()
        if tmp.textlength(t, font=f) > w - 80: lines.append(wd)
        else: lines[-1] = t
    lh = int(size * 1.3)
    hh = lh * len(lines) + 60
    L = Image.new('RGBA', (w, hh + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    d.rounded_rectangle((0, 0, w - 1, hh), radius=36, fill=WHITE)
    d.polygon([(90, hh - 2), (150, hh - 2), (95, hh + 38)], fill=WHITE)
    for i, ln in enumerate(lines):
        d.text((w / 2, 30 + lh * i + lh / 2), ln, font=f, fill=CHAR, anchor='mm')
    return L

def card(w, h, fill=(34, 34, 40, 235), outline=None):
    L = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(L).rounded_rectangle((0, 0, w - 1, h - 1), radius=34, fill=fill, outline=outline, width=5 if outline else 0)
    return L

# ------------------------------------------------------------------ compositing
def paste(img, L, cx, cy, sc=1.0, alpha=1.0, rot=0):
    if alpha <= 0.01 or sc <= 0.01: return
    if rot:
        L = L.rotate(rot, expand=True, resample=Image.BICUBIC)
    if abs(sc - 1) > 0.01:
        L = L.resize((max(1, int(L.size[0] * sc)), max(1, int(L.size[1] * sc))), Image.BICUBIC)
    if alpha < 0.99:
        L = L.copy(); L.putalpha(L.split()[3].point(lambda v: int(v * alpha)))
    img.alpha_composite(L, (int(cx - L.size[0] / 2), int(cy - L.size[1] / 2)))

def pop(p, dur=0.22, frm=0.55):
    """scale/alpha for pop-in at local time p."""
    if p < 0: return 0, 0
    k = ease(p / dur)
    over = 1 + 0.06 * math.sin(min(1, p / (dur * 1.6)) * math.pi)
    return (frm + (1 - frm) * k) * over, min(1, p / (dur * 0.6))

def slam(p, dur=0.15):
    if p < 0: return 0, 0
    k = ease(p / dur)
    return 1.7 - 0.7 * k, min(1, p / 0.06)

class Scene:
    """A graphic with timed elements. kind 'cut' = full screen, 'ov' = drawn over speaker."""
    def __init__(self, kind, start, dur, elems, sfx=None, band=None):
        self.kind, self.start, self.dur, self.elems = kind, start, dur, elems
        self.sfx = sfx or []
        self.band = band  # for ov: (y0,y1) darkened plate

    def active(self, t):
        return self.start <= t < self.start + self.dur

    def render(self, img, t):
        p = t - self.start
        if self.kind == 'cut':
            a_in = ease(p / 0.14); a_out = 1 if p < self.dur - 0.1 else max(0, (self.dur - p) / 0.1)
            layer = bg()
            for e in self.elems: e(layer, p)
            sc = 1.06 - 0.06 * a_in
            if sc != 1:
                L2 = layer.resize((int(W * sc), int(H * sc)), Image.BICUBIC)
                layer = L2.crop(((L2.size[0] - W) // 2, (L2.size[1] - H) // 2, (L2.size[0] - W) // 2 + W, (L2.size[1] - H) // 2 + H))
            a = a_in * a_out
            if a >= 0.99: img.paste(layer, (0, 0))
            else: img.alpha_composite(Image.blend(img, layer, a))
        else:
            a_out = 1 if p < self.dur - 0.15 else max(0, (self.dur - p) / 0.15)
            layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            if self.band:
                y0, y1 = self.band
                ImageDraw.Draw(layer).rounded_rectangle((60, y0, W - 60, y1), radius=40, fill=(16, 16, 20, int(215 * min(1, p / 0.15))))
            for e in self.elems: e(layer, p)
            if a_out < 0.99:
                layer.putalpha(layer.split()[3].point(lambda v: int(v * a_out)))
            img.alpha_composite(layer)

# element factories: each returns fn(layer, p)
def E_pop(L, cx, cy, at=0.0, dur=0.22):
    def f(img, p):
        s, a = pop(p - at, dur); paste(img, L, cx, cy, s, a)
    return f

def E_slam(L, cx, cy, at=0.0):
    def f(img, p):
        s, a = slam(p - at); paste(img, L, cx, cy, s, a)
    return f

def E_fade(L, cx, cy, at=0.0, rise=30):
    def f(img, p):
        q = p - at
        if q < 0: return
        k = ease(q / 0.25); paste(img, L, cx, cy + rise * (1 - k), 1, k)
    return f

def E_draw(fn, at=0.0, dur=0.3):
    """custom draw fn(d, k) where k in 0..1 progress."""
    def f(img, p):
        q = p - at
        if q < 0: return
        fn(ImageDraw.Draw(img), ease(q / dur), q)
    return f

def E_counter(a, b, cx, cy, at, dur, size=200, suffix='', col=WHITE):
    def f(img, p):
        q = p - at
        if q < 0: return
        k = ease(q / dur)
        v = int(round(a + (b - a) * k))
        ImageDraw.Draw(img).text((cx, cy), f'{v}{suffix}', font=font(size, 'Black'), fill=col, anchor='mm')
    return f
