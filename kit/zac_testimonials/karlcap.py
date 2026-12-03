"""KARL look (Zac's Submagic 'Karl 2', studied 3 Dec 2026): Gabarito Medium, uppercase, white, small soft shadow,
no stroke, no highlight, no box, no emoji, no punctuation, up to 6 words shown at once on max 2 lines, centred."""
import re
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import core, mg, render
from core import W
GAB = '/home/claude/reels/tools/Gabarito.ttf'
_fc = {}
def gab(size, wt='Medium'):
    k = (size, wt)
    if k not in _fc:
        f = ImageFont.truetype(GAB, size); f.set_variation_by_name(wt); _fc[k] = f
    return _fc[k]
SIZE = 62
def _fix(t): return re.sub(r'[.,!?:;"]+', '', t).upper()
def text_block(lines, f, gap=1.18):
    tmp = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    lw = [tmp.textlength(l, font=f) for l in lines]; lh = int(f.size * gap)
    w = int(max(lw)) + 40; h = lh * len(lines) + 40
    L = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for i, l in enumerate(lines): d.text((w / 2, 20 + lh * i + lh / 2), l, font=f, fill=(0, 0, 0, 200), anchor='mm')
    sh = L.filter(ImageFilter.GaussianBlur(4))
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0)); out.alpha_composite(sh, (0, 3))
    d = ImageDraw.Draw(out)
    for i, l in enumerate(lines): d.text((w / 2, 20 + lh * i + lh / 2), l, font=f, fill=(255, 255, 255, 255), anchor='mm')
    return out
def split2(words):
    s = ' '.join(words)
    if len(words) <= 2 or len(s) <= 18: return [s]
    best = None
    for i in range(1, len(words)):
        a, b = ' '.join(words[:i]), ' '.join(words[i:]); sc = abs(len(a) - len(b))
        if best is None or sc < best[0]: best = (sc, [a, b])
    return best[1]
_cache = {}
_G = {}
def grad(h=820, a=205):
    k=(h,a)
    if k not in _G:
        import numpy as np
        al=(np.linspace(1,0,h)**1.6*a).astype('uint8')
        g=Image.new('RGBA',(W,h),(0,0,0,0)); g.putalpha(Image.fromarray(np.repeat(al[:,None],W,1)))
        _G[k]=g
    return _G[k]
def E_grad(fade=0.2):
    def f(layer,p):
        g=grad(); a=min(1,max(0,p/fade))
        if a<0.99: g=g.copy(); g.putalpha(g.split()[3].point(lambda v:int(v*a)))
        layer.alpha_composite(g,(0,0))
    return f
def draw_captions(img, pages, t, kw, topic, y=1640):
    pg = next((p for p in pages if p['s'] <= t < p['e']), None)
    if not pg: return
    key = id(pg)
    if key not in _cache:
        ws = [x for x in (_fix(w['disp']) for w in pg['words']) if x]
        _cache[key] = text_block(split2(ws), gab(SIZE))
    L = _cache[key]
    img.alpha_composite(L, (int(W / 2 - L.size[0] / 2), int(y - L.size[1] / 2)))
render.paginate = lambda ow: core.paginate(ow, maxw=6, maxc=30)
core.draw_captions = draw_captions; render.draw_captions = draw_captions

HOOK = {'lines': (), 'tag': '', 'end': 3.4, 'y': 300}
_hk = {}
def draw_hook(img, t, *a, **k):
    if not HOOK['lines'] or t > HOOK['end'] + 0.25: return
    if 'L' not in _hk:
        A = text_block(list(HOOK['lines']), gab(84, 'Bold'), gap=1.1)
        B = text_block([HOOK['tag']], gab(38, 'Medium')) if HOOK['tag'] else None
        w = max(A.size[0], B.size[0] if B else 0); h = A.size[1] + (B.size[1] if B else 0)
        L = Image.new('RGBA', (w, h), (0, 0, 0, 0)); L.alpha_composite(A, ((w - A.size[0]) // 2, 0))
        if B: L.alpha_composite(B, ((w - B.size[0]) // 2, A.size[1] - 10))
        _hk['L'] = L
    L = _hk['L']; al = 1.0
    if t < 0.2: al = t / 0.2
    if t > HOOK['end']: al = max(0, 1 - (t - HOOK['end']) / 0.25)
    g = grad()
    if al < 0.99: g = g.copy(); g.putalpha(g.split()[3].point(lambda v: int(v * al)))
    img.alpha_composite(g, (0, 0))
    mg.paste(img, L, W / 2, HOOK['y'] + L.size[1] / 2, 1.0, al)
core.draw_hook = draw_hook; render.draw_hook = draw_hook

def kcard(t0, t1, title, words, y=330):
    """plain type keyword card: small label + big words, white with shadow, no box."""
    els = [E_grad(), mg.E_pop(text_block([title], gab(40, 'Medium')), W / 2, y, 0.0)]
    yy = y + 70
    for txt, tt in words:
        L = text_block([txt], gab(80, 'Bold')); els.append(mg.E_pop(L, W / 2, yy + L.size[1] / 2 - 10, max(0.04, tt - t0))); yy += L.size[1] - 18
    return mg.Scene('ov', t0, max(0.8, t1 - t0), els, sfx=[(0, 'pop')])

# ---- v2 keyword card (Zac, 3 Dec: easier to read, more impact)
class KScene(mg.Scene):
    def __init__(self, *a, band=(150, 700), **k):
        super().__init__(*a, **k); self.kband = band
    def render(self, img, t):
        p = t - self.start
        a = min(1, p / 0.18) * (1 if p < self.dur - 0.15 else max(0, (self.dur - p) / 0.15))
        y0, y1 = self.kband
        reg = img.crop((0, y0, W, y1)).filter(ImageFilter.GaussianBlur(22))
        reg = Image.blend(reg, Image.new('RGBA', reg.size, (8, 8, 10, 255)), 0.55)
        import numpy as np
        h = y1 - y0; edge = 70
        m = np.ones(h); m[:edge] = np.linspace(0, 1, edge); m[-edge:] = np.linspace(1, 0, edge)
        mask = Image.fromarray((np.repeat(m[:, None], W, 1) * 255 * a).astype('uint8'))
        img.paste(reg, (0, y0), mask)
        super().render(img, t)

def kcard2(t0, t1, title, words, y=230):
    from PIL import ImageDraw as _D
    lab = text_block([title], gab(50, 'SemiBold'))
    bar = Image.new('RGBA', (120, 10), (0, 0, 0, 0)); _D.Draw(bar).rounded_rectangle((0, 0, 119, 9), radius=5, fill=(255, 21, 0, 255))
    els = [mg.E_pop(lab, W / 2, y, 0.0), mg.E_pop(bar, W / 2, y + 48, 0.05)]
    yy = y + 85
    for txt, tt in words:
        L = text_block([txt], gab(126, 'Black')); els.append(mg.E_slam(L, W / 2, yy + L.size[1] / 2 - 20, max(0.04, tt - t0))); yy += L.size[1] - 40
    band = (max(0, y - 120), int(yy + 70))
    return KScene('ov', t0, max(0.8, t1 - t0), els, sfx=[(0, 'pop')] + [(max(0.04, tt - t0), 'pop') for _, tt in words[1:]], band=band)

def kcard3(t0, t1, title, words, y=230, size=126, tag=None, stagger=0.0):
    """v3: auto-fit big words to 960 px, optional small tag under, optional stagger for hooks."""
    from PIL import ImageDraw as _D
    tmp = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    while size > 60 and max(tmp.textlength(w, font=gab(size, 'Black')) for w, _ in words) > 960: size -= 4
    els = []
    yy = y
    if title:
        lab = text_block([title], gab(50, 'SemiBold'))
        bar = Image.new('RGBA', (120, 10), (0, 0, 0, 0)); _D.Draw(bar).rounded_rectangle((0, 0, 119, 9), radius=5, fill=(255, 21, 0, 255))
        els += [mg.E_pop(lab, W / 2, y, 0.0), mg.E_pop(bar, W / 2, y + 48, 0.05)]
        yy = y + 85
    sfx = [(0, 'pop')]
    for i, (txt, tt) in enumerate(words):
        at = max(0.04, (tt - t0) if tt is not None else 0.1 + i * stagger)
        L = text_block([txt], gab(size, 'Black')); els.append(mg.E_slam(L, W / 2, yy + L.size[1] / 2 - 20, at)); yy += L.size[1] - int(size * 0.32)
        if i: sfx.append((at, 'pop'))
    if tag:
        T = text_block([tag], gab(40, 'Medium')); els.append(mg.E_pop(T, W / 2, yy + 30, 0.3 + len(words) * stagger)); yy += 60
    band = (max(0, y - 120), int(yy + 70))
    return KScene('ov', t0, max(0.8, t1 - t0), els, sfx=sfx, band=band)
