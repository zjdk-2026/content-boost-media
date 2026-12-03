"""Podcast Tour Challenge reel look, matched to ZAC_20261112_podcast-tour-day8_v2:
- DAY N/30 pill top left with a progress bar, on every frame
- white hook card on the chest (below the chin), 2 charcoal lines + 1 orange line, orange tag pill on its bottom edge
- full-screen cutaways on an orange-to-dark gradient (no stripes: Clean Frame rule 4)
- dark rounded overlay cards with an orange border, below the chin
- end card: blurred last frame, white comment bubble "Z  Comment / TOUR" + orange "Sending it now" pill
Captions are NOT burned in (Submagic)."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import core, mg
from core import W, H, ORANGE, CHAR, WHITE, font
from mg import Scene, E_pop, E_fade, E_draw, icon, chip, label, paste

AX, AY = 0.50, 0.36
CAP_Y = 1450
SFX_VOL = 0.13
CAPTIONS = False
DARKC = (24, 22, 22)
RED = (255, 21, 0)
ACC = RED
INK = (17, 17, 17)

# ---------------------------------------------------------------- background (orange top -> near black)
_bg = None
def tour_bg():
    global _bg
    if _bg is None:
        y = np.linspace(0, 1, H)[:, None]
        top = np.array([196, 92, 18], np.float32); mid = np.array([110, 48, 14], np.float32); bot = np.array([26, 22, 22], np.float32)
        k1 = np.clip(y / 0.5, 0, 1); k2 = np.clip((y - 0.5) / 0.5, 0, 1)
        col = np.where(y < 0.5, top + (mid - top) * k1, mid + (bot - mid) * k2)
        arr = np.repeat(col[:, None, :], W, axis=1).reshape(H, W, 3)
        _bg = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert('RGBA')
    return _bg.copy()
mg.bg = tour_bg

# ---------------------------------------------------------------- persistent day pill + hook
CFG = {'day': 9, 'hook': ('', '', '', ''), 'hook_end': 3.2}

def _day_pill(img):
    if not CFG.get('day'):
        return
    d = ImageDraw.Draw(img)
    txt = f"DAY {CFG['day']}/30"
    f = font(34, 'ExtraBold')
    tw = d.textlength(txt, font=f)
    x0, y0 = 92, 262
    d.rounded_rectangle((x0, y0, x0 + tw + 40, y0 + 50), radius=23, fill=(255, 255, 255, 245))
    d.text((x0 + 20 + tw / 2, y0 + 25), txt, font=f, fill=ACC, anchor='mm')
    bw = tw + 40; by = y0 + 62
    d.rounded_rectangle((x0, by, x0 + bw, by + 7), radius=3, fill=(255, 255, 255, 230))
    d.rounded_rectangle((x0, by, x0 + max(8, bw * CFG['day'] / 30), by + 7), radius=3, fill=ACC)

def hook_card(l1, l2, l3, tag):
    f = font(64, 'Black')
    tmp = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    sz = 64
    while sz > 40 and max(tmp.textlength(x, font=font(sz, 'Black')) for x in (l1, l2, l3) if x) > 760:
        sz -= 2
    f = font(sz, 'Black')
    lines = [x for x in (l1, l2, l3) if x]
    lh = int(sz * 1.18)
    cw = int(max(tmp.textlength(x, font=f) for x in lines) + 120)
    ch = lh * len(lines) + 90
    L = Image.new('RGBA', (cw + 20, ch + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    d.rounded_rectangle((10, 6, cw + 10, ch + 6), radius=36, fill=(0, 0, 0, 60))
    d.rounded_rectangle((10, 0, cw + 10, ch), radius=36, fill=WHITE)
    for i, ln in enumerate(lines):
        col = ACC if i == len(lines) - 1 else INK
        d.text(((cw + 20) / 2, 45 + lh * i + lh / 2), ln, font=f, fill=col, anchor='mm')
    if tag:
        ft = font(32, 'ExtraBold'); tw = d.textlength(tag, font=ft)
        cx = (cw + 20) / 2
        d.rounded_rectangle((cx - tw / 2 - 26, ch - 24, cx + tw / 2 + 26, ch + 26), radius=25, fill=ACC)
        d.text((cx, ch + 1), tag, font=ft, fill=WHITE, anchor='mm')
    return L

_hook_img = {}
def draw_hook_tour(img, t, *a, **k):
    _day_pill(img)
    l1, l2, l3, tag = CFG['hook']
    te = CFG['hook_end']
    if t > te + 0.25 or not l1: return
    key = CFG['hook']
    if key not in _hook_img: _hook_img[key] = hook_card(l1, l2, l3, tag)
    L = _hook_img[key]
    s, al = mg.pop(t + 0.0, 0.22) if t < 0.3 else (1.0, 1.0)
    if t > te: al = max(0, 1 - (t - te) / 0.25)
    paste(img, L, W / 2, CFG.get('card_top', 1150) + L.size[1] / 2 - 10, s, al)

core.draw_hook = draw_hook_tour
import sys as _sys
for _m in ('render', '__main__'):
    if _m in _sys.modules and hasattr(_sys.modules[_m], 'draw_hook'):
        _sys.modules[_m].draw_hook = draw_hook_tour

# ---------------------------------------------------------------- overlay card (below chin)
def ov_card(t0, t1, title, chips=(), y=None, sfx='pop'):
    """dark card with orange border, anchored by its TOP edge (below the chin). chips flow into rows."""
    tmp = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    fT = font(56, 'ExtraBold')
    while tmp.textlength(title, font=fT) > 840 and fT.size > 34: fT = font(fT.size - 2, 'ExtraBold')
    ch_imgs = [chip(c, 50, WHITE, ACC, pad=30) for c, _ in chips]
    rows, cur, cw = [], [], 0
    for i, im in enumerate(ch_imgs):
        if cur and cw + 24 + im.size[0] > 840:
            rows.append(cur); cur, cw = [], 0
        cur.append(i); cw += (24 if cw else 0) + im.size[0]
    if cur: rows.append(cur)
    roww = [sum(ch_imgs[i].size[0] for i in r) + 24 * (len(r) - 1) for r in rows]
    w = int(max(tmp.textlength(title, font=fT) + 110, (max(roww) if roww else 0) + 110, 600))
    h = 140 + 100 * len(rows)
    top = CFG.get('card_top', 1150) if y is None else y
    cy = top + h / 2
    L = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    d.rounded_rectangle((0, 6, w - 1, h + 5), radius=30, fill=(0, 0, 0, 55))
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=30, fill=(255, 255, 255, 250))
    d.text((w / 2, 72), title, font=fT, fill=INK, anchor='mm')
    els = [E_pop(L, W / 2, cy, 0.0)]
    sx = [(0, sfx)]
    for ri, r in enumerate(rows):
        x = W / 2 - roww[ri] / 2
        for i in r:
            im = ch_imgs[i]; c, tt = chips[i]
            at = max(0.04, tt - t0)
            els.append(E_pop(im, x + im.size[0] / 2, top + 175 + 100 * ri, at)); sx.append((at, 'pop'))
            x += im.size[0] + 24
    return Scene('ov', t0, max(0.8, t1 - t0), els, sfx=sx)

# ---------------------------------------------------------------- full screen cut
def mic_icon(s=1.0):
    S = int(300 * s); L = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    A = (255, 178, 70)
    d.rounded_rectangle((S*0.36, S*0.08, S*0.64, S*0.56), radius=int(S*0.14), fill=A)
    d.arc((S*0.26, S*0.30, S*0.74, S*0.70), 0, 180, fill=A, width=int(S*0.04))
    d.line((S/2, S*0.70, S/2, S*0.86), fill=A, width=int(S*0.04))
    d.rounded_rectangle((S*0.34, S*0.84, S*0.66, S*0.90), radius=6, fill=A)
    return L

def cut_scene(t0, t1, title, items, title_y=None, ic=None, y=None):
    """plain test: no full-screen cutaway; same words as an overlay card over the face video."""
    t0 = min(tt for _, tt, _s in items) - 0.08
    return ov_card(t0, t1, title, [(txt, tt) for txt, tt, st in items], y=y)

# ---------------------------------------------------------------- end card
def end_card_frames(last_rgb, secs=2.8, fps=24, keyword='TOUR', sent='Sending it now'):
    base = last_rgb.filter(ImageFilter.GaussianBlur(26))
    base = Image.blend(base, Image.new('RGB', base.size, (0, 0, 0)), 0.55)
    # bubble
    bw, bh = 640, 170
    B = Image.new('RGBA', (bw, bh + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(B)
    d.rounded_rectangle((0, 0, bw - 1, bh), radius=40, fill=WHITE)
    d.polygon([(70, bh - 4), (125, bh - 4), (60, bh + 38)], fill=WHITE)
    d.ellipse((40, bh / 2 - 48, 136, bh / 2 + 48), fill=ACC)
    d.text((88, bh / 2), 'Z', font=font(52, 'Black'), fill=WHITE, anchor='mm')
    d.text((170, 54), 'Comment', font=font(34, 'SemiBold'), fill=(90, 90, 96), anchor='lm')
    d.text((168, 112), keyword, font=font(76, 'Black'), fill=ACC, anchor='lm')
    S = chip(sent + '     ', 40, WHITE, ACC, pad=34)
    sd = ImageDraw.Draw(S); sw_, sh_ = S.size
    cx, cy = sw_ - 58, sh_ / 2
    sd.line([(cx - 12, cy), (cx - 3, cy + 9), (cx + 13, cy - 10)], fill=WHITE, width=6)
    frames = []
    n = int(secs * fps)
    for i in range(n):
        t = i / fps
        a = min(1, t / 0.3)
        im = Image.blend(last_rgb, base, a).convert('RGBA')
        _day_pill(im)
        s, al = mg.pop(t - 0.15, 0.25)
        paste(im, B, W / 2, 900, s, al)
        s2, al2 = mg.pop(t - 0.9, 0.22)
        paste(im, S, W / 2 + 60, 1110, s2, al2)
        frames.append(im.convert('RGB'))
    return frames

def end_card_challenge(last_rgb, secs=2.8, fps=24, keyword='BOOKED'):
    """Testimonial end card (Zac, 3 Dec 2026): FREE 3 DAY CHALLENGE / Get Fully Booked on Podcasts / Comment BOOKED."""
    base = last_rgb.filter(ImageFilter.GaussianBlur(26))
    base = Image.blend(base, Image.new('RGB', base.size, (0, 0, 0)), 0.6)
    P = chip('FREE 3 DAY CHALLENGE', 50, WHITE, ACC, pad=40)
    tmp = ImageDraw.Draw(Image.new('RGBA', (1, 1))); f2 = font(54, 'ExtraBold')
    txt = 'Get Fully Booked on Podcasts'
    tw = int(tmp.textlength(txt, font=f2)) + 40
    T = Image.new('RGBA', (tw, 100), (0, 0, 0, 0)); td = ImageDraw.Draw(T)
    td.text((tw / 2 + 2, 53), txt, font=f2, fill=(0, 0, 0, 150), anchor='mm'); td.text((tw / 2, 50), txt, font=f2, fill=WHITE, anchor='mm')
    bw, bh = 640, 170
    B = Image.new('RGBA', (bw, bh + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(B)
    d.rounded_rectangle((0, 0, bw - 1, bh), radius=40, fill=WHITE)
    d.polygon([(70, bh - 4), (125, bh - 4), (60, bh + 38)], fill=WHITE)
    d.ellipse((40, bh / 2 - 48, 136, bh / 2 + 48), fill=ACC)
    d.text((88, bh / 2), 'Z', font=font(52, 'Black'), fill=WHITE, anchor='mm')
    d.text((170, 54), 'Comment', font=font(34, 'SemiBold'), fill=(90, 90, 96), anchor='lm')
    d.text((168, 112), keyword, font=font(76, 'Black'), fill=ACC, anchor='lm')
    frames = []
    for i in range(int(secs * fps)):
        t = i / fps; a = min(1, t / 0.3)
        im = Image.blend(last_rgb, base, a).convert('RGBA')
        s, al = mg.pop(t - 0.15, 0.25); paste(im, P, W / 2, 760, s, al)
        s, al = mg.pop(t - 0.45, 0.25); paste(im, T, W / 2, 880, s, al)
        s, al = mg.pop(t - 0.8, 0.25); paste(im, B, W / 2, 1090, s, al)
        frames.append(im.convert('RGB'))
    return frames
