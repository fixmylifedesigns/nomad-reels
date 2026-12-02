#!/usr/bin/env python3
"""NEW FILE: VALENCIA — 32-bit edition. Osaka -> Valencia, two travellers and a black Shiba.
Native 480x270 full colour, 30 fps, scaled 4x (nearest) to 1920x1080.
  python3 film.py still 6.0 13.5 ...   -> stills/t_*.png (1920x1080)
  python3 film.py scene osaka           -> scenes/osaka.mp4
  python3 film.py events                -> events.json (sound cues)
"""
import sys, os, math, json, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 480, 270, 30
F8 = ImageFont.truetype(os.path.join(HERE, 'PressStart2P-Regular.ttf'), 8)
F16 = ImageFont.truetype(os.path.join(HERE, 'PressStart2P-Regular.ttf'), 16)
F24 = ImageFont.truetype(os.path.join(HERE, 'PressStart2P-Regular.ttf'), 24)
FJ = ImageFont.truetype(os.path.join(HERE, 'DotGothic16-Regular.ttf'), 16)

SCENES = [('title', 0.0, 3.5), ('osaka', 3.5, 10.5), ('flight', 10.5, 16.5), ('valencia', 16.5, 24.0), ('save', 24.0, 30.0)]
DUR = 30.0
CPS = 30  # typing speed
LINES = [dict(who='hero', a=4.3, b=7.4, text='Last night in Osaka. Everything we own fits in two bags.'),
         dict(who='mate', a=11.4, b=15.6, text='Fourteen hours in the air. One very patient Shiba.'),
         dict(who='hero', a=18.5, b=21.1, text='Hola, Valencia. New town, same party.')]
T_VISA, T_WAN1, T_LVUP, T_WAN2 = 7.7, 8.5, 21.3, 21.75

# ───────────── helpers ─────────────
def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def seg(t, a, b): return clamp((t - a) / (b - a))
def eo(u): u = clamp(u); return 1 - (1 - u) ** 3
def eio(u): u = clamp(u); return 4 * u ** 3 if u < .5 else 1 - (-2 * u + 2) ** 3 / 2
def lerp(a, b, u): return a + (b - a) * u
def mixc(a, b, u): return tuple(int(round(lerp(x, y, u))) for x, y in zip(a, b))
def shade(c, k): return tuple(max(0, min(255, int(v * k))) for v in c)
def hsh(*a): x = math.sin(sum(v * (12.9898 + 7.233 * i) for i, v in enumerate(a)) + 1.7) * 43758.5453; return x - math.floor(x)

def vgrad(w, h, stops, rgba=True):
    ys = np.linspace(0, 1, h); out = np.zeros((h, 3))
    for c in range(3): out[:, c] = np.interp(ys, [p for p, _ in stops], [col[c] for _, col in stops])
    a = np.repeat(out[:, None, :], w, 1).astype(np.uint8)
    im = Image.fromarray(a, 'RGB'); return im.convert('RGBA') if rgba else im

def put(img, spr, x, y):
    x, y = int(round(x)), int(round(y)); w, h = spr.size
    x0, y0, x1, y1 = max(0, x), max(0, y), min(img.width, x + w), min(img.height, y + h)
    if x1 <= x0 or y1 <= y0: return
    img.alpha_composite(spr.crop((x0 - x, y0 - y, x1 - x, y1 - y)), (x0, y0))

@functools.lru_cache(None)
def glow(r, col, a=1.0, p=2.0):
    y, x = np.mgrid[-r:r + 1, -r:r + 1]; d = np.sqrt(x * x + y * y) / max(r, 1)
    arr = np.zeros((2 * r + 1, 2 * r + 1, 4), np.uint8); arr[..., :3] = col
    arr[..., 3] = (np.clip(1 - d, 0, 1) ** p * 255 * a).astype(np.uint8)
    return Image.fromarray(arr, 'RGBA')
def addglow(img, x, y, r, col, a=1.0, p=2.0): put(img, glow(int(r), col, round(a, 2), p), x - int(r), y - int(r))

def text(img, s, x, y, col=(255, 255, 255), font=F8, sh=(10, 8, 30)):
    d = ImageDraw.Draw(img); d.fontmode = '1'
    if sh is not None: d.text((x + 1, y + 1), s, font=font, fill=sh)
    d.text((x, y), s, font=font, fill=col)
def tw(s, font=F8): return int(round(font.getlength(s)))
def ctext(img, s, y, col=(255, 255, 255), font=F8, sh=(10, 8, 30), cx=W // 2): text(img, s, cx - tw(s, font) // 2, y, col, font, sh)
def arrow(img, x, y, col=(255, 230, 120)):
    d = ImageDraw.Draw(img); d.polygon([(x + 1, y + 1), (x + 1, y + 7), (x + 5, y + 4)], fill=(10, 8, 30)); d.polygon([(x, y), (x, y + 6), (x + 4, y + 3)], fill=col)
def pointer(img, x, y, t):
    b = int(t * 5) % 2; d = ImageDraw.Draw(img)
    d.polygon([(x + b - 1, y - 1), (x + b - 1, y + 9), (x + b + 7, y + 4)], fill=(10, 8, 30)); d.polygon([(x + b, y), (x + b, y + 8), (x + b + 6, y + 4)], fill=(255, 255, 255))

@functools.lru_cache(None)
def winimg(w, h, a=228, c1=(52, 86, 200), c2=(12, 20, 84)):
    g = vgrad(w, h, [(0, c1), (1, c2)])
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], 5, fill=a); g.putalpha(m)
    d = ImageDraw.Draw(g)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 5, outline=(236, 240, 255, 255), width=1)
    d.rounded_rectangle([1, 1, w - 2, h - 2], 4, outline=(110, 124, 178, 255), width=1)
    d.line([(4, 2), (w - 5, 2)], fill=(150, 176, 255, 120))
    return g
def win(img, x, y, w, h, **k): put(img, winimg(int(w), int(h), **k), x, y)

def finish(spr, rim=None, rdir=(-1, -1), rk=.55, ol=(14, 10, 22)):
    a = np.array(spr).astype(np.float32); A = a[..., 3] > 0
    if rim is not None:
        nb = np.roll(np.roll(A, -rdir[1], 0), -rdir[0], 1); e = A & ~nb
        a[e, :3] = a[e, :3] * (1 - rk) + np.array(rim, np.float32) * rk
    p = np.pad(a, ((1, 1), (1, 1), (0, 0))); A = p[..., 3] > 0
    nb = np.zeros_like(A); nb[1:] |= A[:-1]; nb[:-1] |= A[1:]; nb[:, 1:] |= A[:, :-1]; nb[:, :-1] |= A[:, 1:]
    e = nb & ~A; p[e] = [*ol, 255]
    return Image.fromarray(p.astype(np.uint8), 'RGBA')

def fade(img, k, col=(0, 0, 0)):
    if k <= 0: return img
    return Image.blend(img, Image.new('RGBA', img.size, col + (255,)), clamp(k))

@functools.lru_cache(None)
def gradtext(s, font_size, cols, outline=(20, 10, 40), ol2=None):
    font = {8: F8, 16: F16, 24: F24}[font_size]
    w, h = tw(s, font) + 2, font_size + 4
    m = Image.new('L', (w, h), 0); d = ImageDraw.Draw(m); d.fontmode = '1'; d.text((1, 1), s, font=font, fill=255)
    g = vgrad(w, h, [(i / (len(cols) - 1), c) for i, c in enumerate(cols)]); g.putalpha(m)
    out = finish(g, ol=outline)
    if ol2: out = finish(out, ol=ol2)
    return out

def sparkle(img, x, y, s, col=(255, 250, 200)):
    if s <= 0: return
    addglow(img, x, y, int(4 + 6 * s), col, .7 * s)
    d = ImageDraw.Draw(img); r = int(1 + 4 * s)
    d.line([(x - r, y), (x + r, y)], fill=(255, 255, 255)); d.line([(x, y - r), (x, y + r)], fill=(255, 255, 255))

def bubble(img, x, y, s, t0, t):
    if t < t0: return
    k = eo(seg(t, t0, t0 + .15)); w, h = tw(s) + 10, 14; bx, by = x - 10, int(y - h - 4 * k)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([bx - 1, by - 1, bx + w, by + h], 4, fill=(20, 14, 30))
    d.rounded_rectangle([bx, by, bx + w - 1, by + h - 1], 4, fill=(255, 255, 255))
    d.polygon([(x - 3, by + h - 1), (x + 3, by + h - 1), (x - 2, by + h + 4)], fill=(255, 255, 255))
    text(img, s, bx + 5, by + 3, (30, 20, 40), sh=None)

# ───────────── characters ─────────────
SKIN, SKINS, SKINH = (246, 204, 170), (214, 160, 132), (255, 226, 200)
RED, REDS, REDH = (218, 38, 58), (150, 20, 40), (255, 120, 130)
PAL = {'hero': dict(top=(54, 112, 224), topS=(30, 64, 150), topH=(130, 180, 255), hair=(30, 26, 40), hairH=(84, 76, 110), pants=(62, 66, 96), pantsS=(40, 42, 64)),
       'mate': dict(top=(226, 98, 132), topS=(160, 58, 94), topH=(255, 170, 190), hair=(74, 42, 36), hairH=(140, 90, 70), pants=(48, 56, 108), pantsS=(32, 36, 74))}

@functools.lru_cache(None)
def person(who, f, k=0, rim=None):
    P = PAL[who]; s = Image.new('RGBA', (32, 52), (0, 0, 0, 0)); d = ImageDraw.Draw(s)
    bob = -1 if f in (1, 3) else 0; Y = 2 + bob; X = 12
    lf = {0: -3, 2: 3}.get(f, 0); arm = {0: 2, 2: -2}.get(f, 0)
    d.rectangle([X + 3 - lf, Y + 33, X + 5 - lf, Y + 45], fill=P['pantsS']); d.rectangle([X + 2 - lf, Y + 45, X + 6 - lf, Y + 47], fill=(52, 36, 36))
    d.rectangle([X + 3 + arm, Y + 20, X + 5 + arm, Y + 30], fill=P['topS']); d.rectangle([X + 3 + arm, Y + 31, X + 5 + arm, Y + 32], fill=SKINS)
    if who == 'mate': d.polygon([(X - 2, Y + 4), (X + 5, Y + 4), (X + 5, Y + 27), (X + 1, Y + 29), (X - 3, Y + 25)], fill=P['hair'])
    if who == 'hero':
        d.rounded_rectangle([X - 5, Y + 18, X + 3, Y + 32], 2, fill=(140, 90, 52)); d.rectangle([X - 5, Y + 20, X - 4, Y + 31], fill=(100, 62, 36))
        d.rectangle([X - 3, Y + 25, X + 1, Y + 27], fill=(176, 122, 72)); d.line([(X - 5, Y + 22), (X + 3, Y + 22)], fill=(100, 62, 36))
    d.rounded_rectangle([X + 1, Y + 17, X + 11, Y + 34], 3, fill=P['top'])
    d.rectangle([X + 1, Y + 20, X + 3, Y + 33], fill=P['topS']); d.line([(X + 9, Y + 19), (X + 9, Y + 28)], fill=P['topH'])
    if who == 'hero': d.line([(X + 6, Y + 19), (X + 6, Y + 33)], fill=P['topS'])
    d.rectangle([X + 5 + lf, Y + 33, X + 8 + lf, Y + 45], fill=P['pants']); d.line([(X + 8 + lf, Y + 34), (X + 8 + lf, Y + 44)], fill=P['pantsS'])
    d.rectangle([X + 5 + lf, Y + 45, X + 10 + lf, Y + 47], fill=(26, 22, 34)); d.point((X + 9 + lf, Y + 45), fill=(100, 100, 120))
    if who == 'mate':
        d.rounded_rectangle([X + 8 - arm, Y + 26, X + 15 - arm, Y + 35], 1, fill=(236, 218, 176))
        d.line([(X + 9 - arm, Y + 26), (X + 11 - arm, Y + 22), (X + 13 - arm, Y + 26)], fill=(170, 140, 100)); d.rectangle([X + 8 - arm, Y + 33, X + 15 - arm, Y + 35], fill=(210, 186, 140))
    d.rectangle([X + 6 - arm, Y + 19, X + 8 - arm, Y + 30], fill=P['top']); d.line([(X + 8 - arm, Y + 20), (X + 8 - arm, Y + 29)], fill=P['topH'])
    d.rectangle([X + 6 - arm, Y + 31, X + 8 - arm, Y + 32], fill=SKIN)
    d.rectangle([X + 5, Y + 14, X + 8, Y + 17], fill=SKINS)
    d.ellipse([X, Y + 1, X + 13, Y + 16], fill=SKINS); d.ellipse([X + 1, Y + 1, X + 13, Y + 15], fill=SKIN)
    d.rectangle([X + 5, Y + 8, X + 6, Y + 11], fill=SKINS)
    d.rectangle([X + 10, Y + 8, X + 11, Y + 10], fill=(24, 18, 32)); d.point((X + 11, Y + 8), fill=(255, 255, 255))
    d.line([(X + 9, Y + 6), (X + 12, Y + 6)], fill=P['hair']); d.point((X + 12, Y + 13), fill=(190, 110, 110))
    hair, hH = P['hair'], P['hairH']
    if who == 'hero':
        d.ellipse([X - 1, Y - 1, X + 12, Y + 6], fill=hair); d.rectangle([X - 1, Y + 2, X + 4, Y + 10], fill=hair)
        for poly in [[(X, Y + 2), (X + 2, Y - 4), (X + 5, Y + 1)], [(X + 4, Y), (X + 7, Y - 5), (X + 9, Y + 1)], [(X + 8, Y + 1), (X + 12, Y - 3), (X + 12, Y + 3)], [(X + 10, Y + 2), (X + 14, Y + 5), (X + 11, Y + 5)]]:
            d.polygon(poly, fill=hair)
        d.line([(X + 3, Y + 1), (X + 8, Y)], fill=hH)
        d.polygon([(X + 4, Y + 10), (X + 7, Y + 12), (X + 10, Y + 12), (X + 13, Y + 11), (X + 14, Y + 13), (X + 12, Y + 16), (X + 8, Y + 16), (X + 5, Y + 14)], fill=hair)
        d.point((X + 12, Y + 13), fill=(196, 116, 116)); d.point((X + 9, Y + 14), fill=hH)
        d.rectangle([X + 3, Y + 15, X + 12, Y + 18], fill=RED); d.line([(X + 3, Y + 18), (X + 12, Y + 18)], fill=REDS); d.point((X + 10, Y + 15), fill=REDH)
        w = [0, 1, 0, -1][k % 4]
        d.polygon([(X + 4, Y + 15), (X - 2, Y + 15 + w), (X - 8, Y + 16 + 2 * w), (X - 7, Y + 18 + w), (X - 1, Y + 18), (X + 4, Y + 18)], fill=RED)
        d.line([(X - 7, Y + 18 + w), (X - 1, Y + 18)], fill=REDS)
    else:
        d.ellipse([X - 1, Y - 1, X + 13, Y + 9], fill=hair); d.rectangle([X - 1, Y + 3, X + 3, Y + 14], fill=hair)
        d.polygon([(X + 8, Y + 1), (X + 14, Y + 3), (X + 13, Y + 7), (X + 9, Y + 5)], fill=hair)
        d.line([(X + 2, Y + 1), (X + 8, Y + 1)], fill=hH); d.point((X + 11, Y + 12), fill=(255, 150, 160)); d.rectangle([X, Y + 3, X + 1, Y + 4], fill=(255, 210, 90))
    return finish(s, rim)

BK, BKH, BKS = (34, 30, 40), (82, 76, 100), (18, 16, 24)
CR, CRS, TAN = (248, 234, 208), (212, 192, 160), (204, 132, 62)
@functools.lru_cache(None)
def shiba(f, k=0, mouth=False, rim=None):
    """Black-and-tan Shiba Inu, side view facing right. f: walk frame 0..3 or -1 standing."""
    s = Image.new('RGBA', (44, 32), (0, 0, 0, 0)); d = ImageDraw.Draw(s)
    a = round(2 * math.sin(f * math.pi / 2)) if f >= 0 else 0
    bob = (1 if f in (1, 3) else 0) if f >= 0 else 0; Y = 3 - bob; wag = [0, 1, 0, -1][k % 4]
    d.ellipse([5, 3 + Y + wag, 15, 13 + Y + wag], fill=BK); d.ellipse([8, 6 + Y + wag, 12, 10 + Y + wag], fill=CR); d.line([(7, 4 + Y + wag), (11, 3 + Y + wag)], fill=BKH)
    for lx in (12 + a, 28 - a):
        d.rectangle([lx, Y + 16, lx + 2, Y + 25 + bob], fill=BKS); d.rectangle([lx, Y + 22 + bob, lx + 2, Y + 25 + bob], fill=CRS)
    d.ellipse([8, Y + 9, 33, Y + 21], fill=BK); d.line([(13, Y + 10), (27, Y + 10)], fill=BKH); d.line([(11, Y + 12), (15, Y + 11)], fill=BKH)
    d.polygon([(25, Y + 14), (33, Y + 12), (33, Y + 19), (26, Y + 21), (17, Y + 21)], fill=CR); d.line([(17, Y + 21), (26, Y + 21)], fill=CRS)
    for lx in (14 - a, 30 + a):
        d.rectangle([lx, Y + 16, lx + 2, Y + 25 + bob], fill=BK); d.rectangle([lx, Y + 19 + bob, lx + 2, Y + 21 + bob], fill=TAN); d.rectangle([lx, Y + 22 + bob, lx + 2, Y + 25 + bob], fill=CR)
    d.ellipse([26, Y + 2, 37, Y + 13], fill=BK); d.line([(29, Y + 3), (33, Y + 3)], fill=BKH)
    d.polygon([(27, Y + 5), (28, Y - 3), (31, Y + 3)], fill=BK); d.polygon([(28, Y + 3), (28, Y), (30, Y + 3)], fill=(176, 100, 100))
    d.polygon([(31, Y + 3), (34, Y - 3), (35, Y + 4)], fill=BK); d.polygon([(32, Y + 3), (34, Y), (34, Y + 3)], fill=(176, 100, 100))
    d.ellipse([30, Y + 7, 36, Y + 13], fill=CR)
    d.polygon([(33, Y + 7), (41, Y + 8), (41, Y + 11), (34, Y + 12)], fill=CR)
    d.rectangle([40, Y + 7, 41, Y + 8], fill=(14, 12, 16)); d.line([(36, Y + 11), (40, Y + 10)], fill=CRS)
    if mouth: d.polygon([(36, Y + 11), (41, Y + 11), (38, Y + 14)], fill=(210, 80, 90))
    d.rectangle([34, Y + 5, 35, Y + 6], fill=(8, 6, 10)); d.point((35, Y + 5), fill=(255, 255, 255))
    d.line([(33, Y + 3), (34, Y + 3)], fill=TAN); d.point((36, Y + 8), fill=TAN)
    d.polygon([(28, Y + 11), (31, Y + 13), (30, Y + 16), (27, Y + 14)], fill=RED); d.point((30, Y + 15), fill=(255, 210, 80))
    return finish(s, rim)

@functools.lru_cache(None)
def portrait(who, blink=False, talk=False):
    P = PAL[who]; s = Image.new('RGBA', (46, 46), (0, 0, 0, 0)); d = ImageDraw.Draw(s); hair, hH = P['hair'], P['hairH']
    if who == 'mate': d.rectangle([7, 14, 39, 45], fill=hair)
    d.ellipse([2, 35, 44, 70], fill=P['topS']); d.ellipse([6, 36, 44, 70], fill=P['top']); d.arc([10, 38, 40, 60], 200, 320, fill=P['topH'])
    if who == 'hero':
        d.ellipse([12, 32, 34, 42], fill=REDS); d.ellipse([12, 31, 34, 40], fill=RED); d.line([(16, 33), (24, 32)], fill=REDH)
        d.polygon([(15, 38), (12, 46), (18, 46), (20, 39)], fill=REDS)
    d.rectangle([18, 27, 28, 35], fill=SKINS)
    d.ellipse([10, 5, 36, 35], fill=SKINS); d.ellipse([11, 5, 35, 33], fill=SKIN); d.ellipse([13, 8, 22, 18], fill=SKINH)
    d.ellipse([8, 17, 12, 24], fill=SKIN); d.ellipse([34, 17, 38, 24], fill=SKINS)
    if who == 'hero':
        d.chord([10, 5, 36, 36], 12, 168, fill=hair); d.rectangle([11, 16, 13, 26], fill=hair); d.rectangle([33, 16, 35, 26], fill=hair)
        d.ellipse([16, 21, 30, 29], fill=SKIN); d.polygon([(18, 28), (23, 26), (28, 28), (28, 29), (23, 28), (18, 29)], fill=hair)
        d.arc([14, 22, 32, 36], 40, 140, fill=hH)
    if who == 'hero':
        d.ellipse([8, 0, 38, 21], fill=hair); d.rectangle([8, 9, 12, 21], fill=hair); d.rectangle([34, 9, 38, 20], fill=hair)
        for poly in [[(9, 6), (11, -2), (17, 3)], [(15, 3), (21, -3), (25, 3)], [(24, 3), (31, -2), (33, 6)], [(32, 6), (40, 3), (37, 12)]]: d.polygon(poly, fill=hair)
        d.polygon([(11, 9), (35, 9), (35, 14), (31, 12), (28, 17), (25, 12), (21, 17), (18, 12), (14, 16), (11, 12)], fill=hair)
        d.line([(15, 4), (23, 2)], fill=hH); d.line([(26, 3), (31, 5)], fill=hH)
    else:
        d.ellipse([7, 1, 39, 23], fill=hair); d.rectangle([7, 11, 13, 43], fill=hair); d.rectangle([33, 11, 39, 43], fill=hair)
        d.polygon([(10, 9), (36, 9), (36, 16), (32, 14), (29, 17), (25, 13), (21, 17), (17, 13), (13, 17), (10, 15)], fill=hair)
        d.arc([12, 3, 34, 18], 200, 330, fill=hH); d.rectangle([31, 8, 34, 10], fill=(255, 210, 90))
    iris = (86, 52, 40) if who == 'hero' else (70, 40, 46)
    for ex in (16, 26):
        if blink: d.line([(ex, 22), (ex + 4, 22)], fill=(30, 20, 30))
        else:
            d.rectangle([ex, 19, ex + 4, 24], fill=(255, 255, 255)); d.rectangle([ex + 1, 19, ex + 3, 24], fill=iris)
            d.rectangle([ex + 2, 21, ex + 3, 23], fill=(20, 12, 16)); d.point((ex + 1, 20), fill=(255, 255, 255)); d.line([(ex - 1, 18), (ex + 4, 18)], fill=(30, 20, 30))
    d.line([(15, 15), (20, 15)], fill=shade(hair, .8)); d.line([(26, 15), (31, 15)], fill=shade(hair, .8))
    d.point((23, 26), fill=SKINS); d.point((23, 27), fill=SKINS)
    if talk: d.ellipse([20, 29, 26, 32], fill=(150, 50, 60))
    else: d.line([(20, 30), (26, 30)], fill=(170, 90, 90))
    if who == 'mate':
        for bx in (13, 29): d.ellipse([bx, 25, bx + 4, 27], fill=(255, 168, 176))
    return finish(s)

def party(img, x, feet, t, walking, hop=0, dog_hop=0, rim=None, mouth=False):
    f = int(t * 8) % 4 if walking else -1; k = int(t * 10) % 4
    put(img, person('mate', (f + 2) % 4 if walking else -1, k, rim), x - 30, feet - 51)
    put(img, person('hero', f, k, rim), x, feet - 51 - hop)
    put(img, shiba(int(t * 10) % 4 if walking else -1, k, mouth, rim), x + 26, feet - 30 - dog_hop)

def wrap(s, n=48):
    out, cur = [], ''
    for w_ in s.split(' '):
        if len(cur) + len(w_) + (1 if cur else 0) > n: out.append(cur); cur = w_
        else: cur = (cur + ' ' + w_) if cur else w_
    return out + [cur]

def dialog(img, L, t, top=False):
    lt = t - L['a']; k = eo(seg(lt, 0, .18)); y = int(lerp(-58, 8, k)) if top else int(lerp(H + 4, H - 60, k))
    win(img, 8, y, 464, 54)
    n = int(lt * CPS); talking = n < len(L['text'])
    blink = (t % 2.7) > 2.58
    put(img, portrait(L['who'], blink, talking and int(t * 9) % 2 == 0), 13, y + 4)
    shown = L['text'][:n]; rows = wrap(L['text']); c = 0
    for i, row in enumerate(rows):
        part = shown[c:c + len(row)]; c += len(row) + 1
        text(img, part, 70, y + 14 + i * 16)
    if not talking and int(t * 3) % 2 == 0: ImageDraw.Draw(img).polygon([(456, y + 42), (464, y + 42), (460, y + 46)], fill=(255, 255, 255))

# ───────────── OSAKA ─────────────
SIGNS = ['ラーメン', 'カラオケ', 'ホテル', '喫茶', 'たこ焼', '本屋', '居酒屋', '薬']
NEON = [(255, 70, 160), (60, 230, 255), (255, 214, 80), (120, 255, 150), (190, 110, 255), (255, 120, 70)]

@functools.lru_cache(None)
def osaka_sky():
    img = vgrad(W, H, [(0, (8, 6, 30)), (.35, (26, 18, 66)), (.58, (84, 38, 104)), (.72, (176, 72, 118)), (1, (60, 26, 70))])
    d = ImageDraw.Draw(img); rng = np.random.default_rng(3)
    for _ in range(90):
        x, y = int(rng.integers(0, W)), int(rng.integers(0, 110)); c = int(rng.integers(120, 255)); d.point((x, y), fill=(c, c, min(255, c + 30)))
    addglow(img, 404, 36, 34, (190, 190, 255), .5); d.ellipse([396, 28, 412, 44], fill=(244, 240, 220)); 
    d.ellipse([400, 30, 404, 34], fill=(220, 214, 196)); d.ellipse([405, 36, 408, 39], fill=(220, 214, 196))
    return img

@functools.lru_cache(None)
def far_plate(base=160, seed=11, PW=1200):
    img = Image.new('RGBA', (PW, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img); rng = np.random.default_rng(seed)
    for layer, (col, hmin, hmax) in enumerate([((58, 40, 104), 40, 110), ((36, 26, 74), 24, 80)]):
        x = -10
        while x < PW:
            w = int(rng.integers(16, 44)); h = int(rng.integers(hmin, hmax)); top = base - h
            d.rectangle([x, top, x + w, base], fill=col)
            for wy in range(top + 4, base - 3, 5):
                for wx in range(x + 3, x + w - 3, 4):
                    if rng.random() < (.16 if layer else .1): d.rectangle([wx, wy, wx + 1, wy + 1], fill=(255, 206, 130) if rng.random() < .8 else (140, 220, 255))
            if rng.random() < .25: d.line([(x + w // 2, top), (x + w // 2, top - 10)], fill=col)
            x += w + int(rng.integers(0, 5))
    tx = 760  # generic lattice tower
    for y in range(28, base):
        hw = int(2 + (y - 28) * .11); d.point((tx - hw, y), fill=(90, 80, 140)); d.point((tx + hw, y), fill=(90, 80, 140))
        if y % 6 == 0: d.line([(tx - hw, y), (tx + hw, y)], fill=(70, 60, 120))
    d.rectangle([tx - 8, 52, tx + 8, 57], fill=(90, 80, 140)); d.rectangle([tx - 7, 53, tx + 7, 56], fill=(80, 220, 255)); d.line([(tx, 14), (tx, 28)], fill=(90, 80, 140))
    hz = vgrad(PW, 70, [(0, (180, 70, 130)), (1, (180, 70, 130))]); hz.putalpha(Image.fromarray((np.linspace(0, 90, 70)[:, None] * np.ones((1, PW))).astype(np.uint8)))
    img.alpha_composite(hz, (0, base - 70)); return img

@functools.lru_cache(None)
def mid_plate(PW=1200):
    img = Image.new('RGBA', (PW, H), (0, 0, 0, 0)); gl = Image.new('RGBA', (PW, H), (0, 0, 0, 0))
    d, dg = ImageDraw.Draw(img), ImageDraw.Draw(gl); d.fontmode = '1'; dg.fontmode = '1'
    rng = np.random.default_rng(7); x, i = -10, 0
    walls = [(74, 52, 92), (92, 58, 72), (58, 54, 96), (88, 72, 98), (70, 46, 64), (52, 64, 88)]
    awn = [(40, 150, 140), (200, 50, 70), (40, 70, 160), (220, 150, 40), (130, 60, 160)]
    while x < PW:
        w = int(rng.integers(64, 94)); top = int(rng.integers(36, 96)); wall = walls[i % len(walls)]
        d.rectangle([x, top, x + w, 200], fill=wall); d.rectangle([x + w - 4, top, x + w, 200], fill=shade(wall, .7))
        d.rectangle([x - 1, top - 3, x + w + 1, top], fill=shade(wall, 1.35))
        for wy in range(top + 10, 156, 14):
            for wx in range(x + 8, x + w - 12, 12):
                r = rng.random(); col = (255, 212, 138) if r < .38 else (150, 220, 255) if r < .46 else (34, 28, 54)
                d.rectangle([wx, wy, wx + 6, wy + 8], fill=col); d.line([(wx, wy + 4), (wx + 6, wy + 4)], fill=shade(col, .8))
                if r < .46: dg.rectangle([wx - 1, wy - 1, wx + 7, wy + 9], fill=col + (70,))
            if rng.random() < .35: d.rectangle([x + w - 16, wy + 9, x + w - 8, wy + 13], fill=(170, 170, 190)); d.line([(x + w - 15, wy + 11), (x + w - 9, wy + 11)], fill=(110, 110, 130))
        if rng.random() < .8:
            txt = SIGNS[i % len(SIGNS)]; nc = NEON[i % len(NEON)]; sx = x + 5 if i % 2 else x + w - 28; sy = top + 10; hh = len(txt) * 16 + 8
            d.rectangle([sx, sy, sx + 21, sy + hh], fill=(18, 12, 28), outline=nc); dg.rectangle([sx - 1, sy - 1, sx + 22, sy + hh + 1], outline=nc + (255,), width=2)
            for kk, ch in enumerate(txt):
                d.text((sx + 3, sy + 3 + kk * 16), ch, font=FJ, fill=mixc(nc, (255, 255, 255), .55)); dg.text((sx + 3, sy + 3 + kk * 16), ch, font=FJ, fill=nc + (255,))
        a = awn[i % len(awn)]
        d.rectangle([x + 2, 164, x + w - 2, 171], fill=a)
        for sxx in range(x + 2, x + w - 2, 8): d.rectangle([sxx, 164, sxx + 3, 171], fill=shade(a, 1.3))
        d.line([(x + 2, 172), (x + w - 2, 172)], fill=shade(a, .5))
        d.rectangle([x + 6, 175, x + w - 6, 199], fill=(255, 206, 128)); d.rectangle([x + 6, 186, x + w - 6, 187], fill=(200, 140, 80))
        for sxx in range(x + 10, x + w - 10, 7): d.rectangle([sxx, 178, sxx + 3, 184], fill=mixc(NEON[(sxx // 7) % 6], (255, 230, 200), .4)); d.rectangle([sxx, 189, sxx + 3, 197], fill=mixc(NEON[(sxx // 7 + 2) % 6], (255, 230, 200), .5))
        dx = x + w // 2 - 6; d.rectangle([dx, 176, dx + 12, 199], fill=(60, 40, 50)); d.rectangle([dx + 1, 177, dx + 11, 199], fill=(255, 236, 190)); d.line([(dx + 6, 177), (dx + 6, 199)], fill=(90, 60, 60))
        dg.rectangle([x + 4, 172, x + w - 4, 204], fill=(255, 190, 110, 120))
        x += w + 2; i += 1
    gl = gl.filter(ImageFilter.GaussianBlur(4))
    ga = np.array(gl).astype(np.float32); glow_rgb = ga[..., :3] * (ga[..., 3:4] / 255.0) * 1.6
    return img, glow_rgb

@functools.lru_cache(None)
def lantern():
    s = Image.new('RGBA', (10, 15), (0, 0, 0, 0)); d = ImageDraw.Draw(s)
    d.rectangle([3, 0, 6, 2], fill=(30, 20, 20)); d.ellipse([0, 2, 9, 13], fill=(232, 44, 52)); d.ellipse([1, 3, 6, 11], fill=(255, 98, 92))
    for y in (5, 8, 11): d.line([(1, y), (8, y)], fill=(170, 24, 36))
    d.rectangle([3, 12, 6, 14], fill=(30, 20, 20)); return s

def osaka_frame(t, ui=True):
    lt = t - 3.5; walking = t < T_VISA - .1
    cam = 36 * min(lt, T_VISA - 3.5 - .1) + 6 * max(0, t - (T_VISA - .1))
    img = osaka_sky().copy(); d = ImageDraw.Draw(img)
    for i in range(12):
        if hsh(i, int(t * 3)) > .7: d.point((int(hsh(i, 2) * W), int(hsh(i, 5) * 100)), fill=(255, 255, 255))
    put(img, far_plate(), -int(cam * .3) - 40, 0)
    if int(t * 2) % 2: addglow(img, 760 - int(cam * .3) - 40, 14, 4, (255, 60, 60), .9)
    mp, mg = mid_plate(); ox = int(cam) + 40; put(img, mp, -ox, 0)
    arr = np.array(img).astype(np.float32)
    pulse = .9 + .1 * math.sin(t * 5)
    arr[..., :3] += mg[:, ox:ox + W] * pulse
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGBA'); d = ImageDraw.Draw(img)
    # lantern string
    sp = 40; off = -(int(cam * 1.0) % sp)
    for j in range(-1, W // sp + 2):
        x0 = j * sp + off; d.line([(x0, 112), (x0 + sp // 2, 116), (x0 + sp, 112)], fill=(20, 14, 26))
        sw = int(round(math.sin(t * 2.2 + j) * 1)); lx, ly = x0 + sp // 2 - 5 + sw, 116
        addglow(img, lx + 5, ly + 8, 14, (255, 80, 60), .45); put(img, lantern(), lx, ly)
    # ground
    d.rectangle([0, 200, W, H], fill=(30, 24, 48)); d.rectangle([0, 200, W, 203], fill=(88, 76, 120))
    for x in range(-(int(cam) % 24), W, 24): d.line([(x, 204), (x - 30, H)], fill=(40, 32, 62))
    # party
    hop = int(round(6 * math.sin(seg(t, T_VISA, T_VISA + .35) * math.pi)))
    dh = int(round(5 * math.sin(seg(t, T_WAN1, T_WAN1 + .3) * math.pi)))
    party(img, 214, 200, t, walking, hop, dh, rim=(120, 220, 255), mouth=T_WAN1 <= t < T_WAN1 + .5)
    # wet reflection of everything above the curb
    arr = np.array(img).astype(np.float32); ref = arr[199:129:-1, :, :3].copy()
    for r in range(ref.shape[0]):
        sh = int(round(2 * math.sin(r * .55 + t * 5) * min(1, r / 10))); ref[r] = np.roll(ref[r], sh, 0)
    fall = np.linspace(.55, .12, ref.shape[0])[:, None, None]
    arr[204:274, :, :3] = arr[204:274, :, :3] * (1 - fall[:66]) + ref[:66] * fall[:66] * .85
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGBA'); d = ImageDraw.Draw(img)
    # foreground utility pole (parallax 1.5)
    px = int(560 - (cam * 1.5) % 760)
    if -20 < px < W + 20:
        d.rectangle([px, 0, px + 7, H], fill=(14, 10, 20)); d.rectangle([px - 10, 30, px + 17, 33], fill=(14, 10, 20))
        for wy in (31, 40): d.line([(0, wy + 8), (px, wy), (W, wy + 10)], fill=(14, 10, 20))
    if not ui: return img
    if LINES[0]['a'] <= t < LINES[0]['b']: dialog(img, LINES[0], t)
    if t >= T_VISA:
        k = eo(seg(t, T_VISA, T_VISA + .2)); msg = 'Got SPAIN NOMAD VISA!'; ww = tw(msg) + 24
        win(img, (W - ww) // 2, int(lerp(-30, 10, k)), ww, 22); text(img, msg, (W - ww) // 2 + 12, int(lerp(-30, 10, k)) + 7, (255, 236, 120))
        sx = int(lerp(W + 4, 318, eo(seg(t, T_VISA + .2, T_VISA + .5)))); win(img, sx, 40, 152, 76)
        text(img, 'ITEMS', sx + 10, 48, (255, 220, 110))
        for j, (n, q) in enumerate([('PASSPORT', 'x2'), ('NOMAD VISA', 'NEW'), ('SHIBA LEASH', 'x1'), ('BAGS', 'x2')]):
            hi = j == 1; text(img, n, sx + 20, 62 + j * 12, (255, 255, 255) if hi else (190, 200, 230)); text(img, q, sx + 142 - tw(q), 62 + j * 12, (255, 220, 110) if hi else (150, 160, 200))
        pointer(img, sx + 8, 74, t)
        for j in range(5):
            u = (t - T_VISA) * 1.4 + j * .2; a = u * 6.28
            sparkle(img, int(232 + math.cos(a + j) * 22), int(170 + math.sin(a + j) * 18 - u * 8), max(0, 1 - abs(((u * 3) % 2) - 1) * 1.5))
        bubble(img, 276, 168 - dh, 'WAN!', T_WAN1, t)
    img = fade(img, 1 - seg(t, 3.5, 3.8))
    return fade(img, seg(t, 10.1, 10.5), (255, 255, 255))

# ───────────── TITLE ─────────────
def title_frame(t):
    img = osaka_sky().copy(); d = ImageDraw.Draw(img)
    put(img, far_plate(base=230, seed=5), -int(t * 10) - 200, 0)
    for i in range(14):
        if hsh(i, int(t * 3)) > .7: d.point((int(hsh(i, 2) * W), int(hsh(i, 5) * 100)), fill=(255, 255, 255))
    d.rectangle([0, 230, W, H], fill=(16, 10, 30))
    # logo scales in (sprite scaling)
    logo = gradtext('NEW FILE', 24, ((255, 255, 255), (255, 244, 170), (255, 196, 70), (255, 120, 50)), (30, 10, 50), (255, 80, 150))
    sc = lerp(4.0, 1.0, eo(seg(t, .3, .9)))
    if t >= .3:
        lw, lh = int(logo.width * sc), int(logo.height * sc); L = logo.resize((lw, lh), Image.NEAREST)
        lx, ly = (W - lw) // 2, 64 - (lh - logo.height) // 2
        put(img, L, lx, ly)
        if 1.1 < t < 1.8:   # shine sweep through the letters
            sx = int(lerp(lx - 40, lx + lw + 20, seg(t, 1.1, 1.7)))
            band = Image.new('RGBA', L.size, (0, 0, 0, 0)); bd = ImageDraw.Draw(band)
            bd.polygon([(sx - lx, 0), (sx - lx + 10, 0), (sx - lx - 4, lh), (sx - lx - 14, lh)], fill=(255, 255, 255, 200))
            m = np.minimum(np.array(band)[..., 3], np.array(L)[..., 3]); b2 = np.array(band); b2[..., 3] = m; put(img, Image.fromarray(b2, 'RGBA'), lx, ly)
        if t > 1.6: sparkle(img, lx + lw - 6, ly + 4, math.sin(seg(t, 1.6, 2.1) * math.pi), (255, 240, 200))
    if t > .9:
        a = seg(t, .9, 1.3)
        sub = 'OSAKA'; sub2 = 'VALENCIA'; x0 = (W - (tw(sub) + tw(sub2) + 22)) // 2
        if a > .5: text(img, sub, x0, 100, (210, 210, 255)); arrow(img, x0 + tw(sub) + 8, 100); text(img, sub2, x0 + tw(sub) + 22, 100, (210, 210, 255))
        if a > .99:
            jd = ImageDraw.Draw(img); jd.fontmode = '1'; js = '大阪からバレンシアへ'; jx = (W - tw(js, FJ)) // 2
            jd.text((jx + 1, 113), js, font=FJ, fill=(20, 10, 40)); jd.text((jx, 112), js, font=FJ, fill=(255, 170, 210))
            pill = ' 32-BIT EDITION '; pw = tw(pill) + 4; px = (W - pw) // 2
            jd.rounded_rectangle([px, 138, px + pw, 150], 5, fill=(255, 80, 150)); text(img, pill, px + 2, 141, (255, 255, 255), sh=(140, 30, 80))
    if 1.4 < t < 2.6 and int(t * 2.5) % 2 == 0: ctext(img, 'PRESS START', 186)
    if t >= 2.6:
        win(img, 186, 172, 108, 40); sel = t > 2.9
        text(img, 'NEW GAME', 210, 181, (255, 236, 120) if sel else (255, 255, 255)); text(img, 'CONTINUE', 210, 197, (120, 130, 170))
        pointer(img, 196, 181, t if not sel else 0)
        if 2.6 <= t < 2.68: img = fade(img, .7, (255, 255, 255))
    text(img, 'fixmylife 2026', 6, 258, (150, 140, 190))
    return fade(img, max(1 - t / .5, seg(t, 3.15, 3.5)))

# ───────────── FLIGHT (mode-7) ─────────────
TW_, TH_ = 1400, 560; LON0, LON1, LAT0, LAT1 = -20.0, 160.0, 72.0, 4.0
def mx(lon): return (lon - LON0) / (LON1 - LON0) * TW_
def my(lat): return (LAT0 - lat) / (LAT0 - LAT1) * TH_
OSA, VLC = (mx(135.5), my(34.7)), (mx(-0.37), my(39.47)); CTRL = (mx(68), my(66))
def route(u): return (lerp(lerp(OSA[0], CTRL[0], u), lerp(CTRL[0], VLC[0], u), u), lerp(lerp(OSA[1], CTRL[1], u), lerp(CTRL[1], VLC[1], u), u))
def heading(u):
    a, b = route(max(0, u - .004)), route(min(1, u + .004)); dx, dy = b[0] - a[0], b[1] - a[1]; n = math.hypot(dx, dy) or 1; return dx / n, dy / n

@functools.lru_cache(None)
def world_tex():
    yy, xx = np.mgrid[0:TH_, 0:TW_].astype(np.float32)
    lon = LON0 + xx / TW_ * (LON1 - LON0); lat = LAT0 - yy / TH_ * (LAT0 - LAT1)
    rng = np.random.default_rng(4)
    n1 = ndimage.gaussian_filter(rng.standard_normal((TH_, TW_)), 7); n1 /= n1.std()
    n2 = ndimage.gaussian_filter(rng.standard_normal((TH_, TW_)), 2.5); n2 /= n2.std()
    def ell(L, nk):
        m = np.zeros((TH_, TW_), bool)
        for a, b, ra, rb in L: m |= ((lon + n1 * nk - a) / ra) ** 2 + ((lat + n2 * nk * .5 - b) / rb) ** 2 < 1
        return m
    LAND = [(15, 52, 22, 9), (-4, 40, 6, 3.6), (-6, 38, 3, 2), (12, 43, 3, 2.2), (24, 40, 5, 3), (5, 47, 8, 4), (20, 63, 10, 6), (12, 62, 5, 5),
            (20, 18, 32, 14), (10, 8, 25, 10), (32, 6, 20, 8), (45, 24, 13, 9), (40, 40, 10, 4), (58, 32, 12, 7), (75, 50, 40, 15), (100, 58, 45, 11),
            (132, 62, 30, 10), (105, 34, 22, 13), (78, 20, 9, 11), (78, 12, 5, 5), (102, 15, 7, 8), (106, 10, 4, 5), (120, 46, 18, 12), (127, 37.5, 2, 3),
            (140, 59, 12, 8), (116, 28, 11, 8), (120, 25, 3, 3)]
    WATER = [(18, 36.5, 16, 3.2), (5, 39.5, 5.5, 1.8), (2, 40, 2.2, 2.2), (34, 43.5, 5.5, 2), (51, 42, 2.5, 4.5), (37, 21, 2, 7), (51, 27, 4, 2), (88, 15, 6, 6),
             (65, 15, 8, 6), (135, 40, 4, 4.5), (123, 36, 2.5, 3), (113, 15, 6, 7), (19, 58, 3, 4), (3, 56, 4, 3), (16, 43, 1.3, 2.5), (-12, 45, 6, 6)]
    ISLES = [(133, 34.3, 2.8, 1.0), (135.5, 35, 1.6, 1.2), (137.5, 36, 3.2, 1.4), (140.5, 38.8, 1.4, 2.6), (142.8, 43.4, 2.2, 1.6), (131, 32.5, 1, 1.3),
             (133.5, 33.5, 1.5, .7), (-2, 53.5, 2.5, 4), (-8, 53, 1.5, 1.6), (14, 37.5, 1.3, .6), (9, 40, .6, 1.2), (9.1, 42.2, .4, .6), (2.9, 39.6, .9, .45),
             (121, 23.7, .6, 1.5), (80.7, 7.8, .6, .9), (24.5, 35.2, 1.3, .3)]
    land = (ell(LAND, 1.4) & ~ell(WATER, .8)) | ell(ISLES, .15)
    dw = ndimage.distance_transform_edt(~land); dl = ndimage.distance_transform_edt(land)
    tex = np.zeros((TH_, TW_, 3), np.float32)
    deep, shallow = np.array([18, 44, 118]), np.array([46, 124, 186])
    k = np.clip(1 - dw / 10, 0, 1)[..., None]; tex[:] = deep * (1 - k) + shallow * k
    grid = ((np.abs((lon % 10) - 5) > 4.88) | (np.abs((lat % 10) - 5) > 4.88)) & ~land
    tex[grid] = tex[grid] * .8 + np.array([120, 170, 230]) * .2
    nm = ndimage.gaussian_filter(rng.standard_normal((TH_, TW_)), 4); nm = (nm - nm.min()) / (nm.max() - nm.min())
    green = np.array([70, 146, 72]) * (1 - (nm[..., None] > .55) * .3)
    desert = ((lat > 14) & (lat < 32) & (lon < 60)) | ((lat > 38) & (lat < 47) & (lon > 92) & (lon < 116))
    col = np.where(desert[..., None], np.array([222, 192, 124]) * (1 - nm[..., None] * .15), green)
    col = np.where((lat > 60)[..., None], np.array([124, 144, 116]), col)
    mount = nm > .72; col = np.where(mount[..., None], np.array([128, 112, 92]), col); col = np.where((nm > .8)[..., None], np.array([236, 240, 250]), col)
    tex[land] = col[land]
    beach = land & (dl < 1.6); tex[beach] = [236, 218, 164]
    img = Image.fromarray(tex.astype(np.uint8), 'RGB'); d = ImageDraw.Draw(img)
    pts = [route(i / 200) for i in range(201)]
    for i in range(0, 200, 2): d.line([pts[i], pts[i + 1]], fill=(255, 255, 255), width=5)
    for i in range(0, 200, 2): d.line([pts[i], pts[i + 1]], fill=(230, 40, 60), width=3)
    for c in (OSA, VLC):
        d.ellipse([c[0] - 7, c[1] - 7, c[0] + 7, c[1] + 7], fill=(255, 255, 255)); d.ellipse([c[0] - 5, c[1] - 5, c[0] + 5, c[1] + 5], fill=(230, 40, 60)); d.ellipse([c[0] - 2, c[1] - 2, c[0] + 2, c[1] + 2], fill=(255, 255, 255))
    return np.array(img).astype(np.float32)

@functools.lru_cache(None)
def plane_spr():
    s = Image.new('RGBA', (58, 30), (0, 0, 0, 0)); d = ImageDraw.Draw(s)
    d.polygon([(2, 16), (25, 12), (33, 12), (56, 16), (56, 18), (33, 16), (25, 16), (2, 18)], fill=(226, 230, 242)); d.line([(2, 18), (25, 16)], fill=(160, 168, 190)); d.line([(33, 16), (56, 18)], fill=(160, 168, 190))
    d.polygon([(17, 9), (26, 8), (26, 10), (17, 11)], fill=(214, 218, 232)); d.polygon([(32, 8), (41, 9), (41, 11), (32, 10)], fill=(214, 218, 232))
    for ex in (12, 39): d.ellipse([ex, 15, ex + 7, 21], fill=(196, 200, 216)); d.ellipse([ex + 2, 17, ex + 5, 20], fill=(40, 40, 56))
    d.ellipse([23, 7, 35, 21], fill=(204, 210, 226)); d.ellipse([23, 7, 33, 20], fill=(246, 248, 254))
    d.polygon([(28, 0), (30, 0), (31, 10), (27, 10)], fill=RED); d.line([(28, 1), (28, 9)], fill=REDH)
    return finish(s, ol=(20, 24, 50))

@functools.lru_cache(None)
def cloud_spr(r=24):
    s = Image.new('RGBA', (r * 4, r * 2), (0, 0, 0, 0))
    for cx, cy, rr in [(r * 1.2, r * 1.1, r * .8), (r * 2, r * .9, r), (r * 2.9, r * 1.15, r * .75)]: s.alpha_composite(glow(int(rr), (255, 255, 255), .85, 1.2), (int(cx - rr), int(cy - rr)))
    return s

FL_A, FL_B = 10.75, 16.05
def flight_frame(t, ui=True):
    tex = world_tex(); u = eio(seg(t, FL_A, FL_B)); P = route(u); fx, fy = heading(u); rx, ry = -fy, fx
    camH = 14 + 26 * eo(seg(t, 10.5, 11.6)) - 24 * eio(seg(t, 15.4, 16.4)); f = 240.0; hz = 88; plane_y = 158
    zp = camH * f / (plane_y - hz); cx_, cy_ = P[0] - fx * zp, P[1] - fy * zp
    img = vgrad(W, hz + 1, [(0, (54, 104, 214)), (.7, (130, 176, 240)), (1, (200, 220, 246))])
    ang = math.atan2(fy, fx); off = int(ang * 300)
    cl = cloud_spr(14)
    for j in range(8):
        x = ((j * 97 + off) % 600) - 60; put(img, cl, x, hz - 26 - (j % 3) * 7)
    frame = Image.new('RGBA', (W, H)); frame.paste(img, (0, 0))
    ys = np.arange(hz + 1, H, dtype=np.float32); z = camH * f / (ys - hz)
    xs = (np.arange(W, dtype=np.float32) - W / 2) / f
    wx = cx_ + fx * z[:, None] + rx * xs[None, :] * z[:, None]; wy = cy_ + fy * z[:, None] + ry * xs[None, :] * z[:, None]
    ix, iy = wx.astype(np.int32), wy.astype(np.int32); inside = (ix >= 0) & (ix < TW_) & (iy >= 0) & (iy < TH_)
    col = np.empty((len(ys), W, 3), np.float32); col[:] = [18, 44, 118]
    col[inside] = tex[iy[inside], ix[inside]]
    water = (col[..., 2] > col[..., 0] + 40)
    spark = (np.sin(wx * .9 + t * 3) * np.sin(wy * 1.1 - t * 2) > .93) & water
    col[spark] = col[spark] * .5 + 120
    fog = np.clip((z - 60) / 700, 0, 1)[:, None, None]
    col = col * (1 - fog) + np.array([200, 220, 246]) * fog
    fa = np.array(frame); fa[hz + 1:, :, :3] = col.astype(np.uint8); fa[..., 3] = 255
    frame = Image.fromarray(fa, 'RGBA')
    # passing clouds below the plane (world-space billboards)
    for j in range(40):
        q = j / 40 + hsh(j, 1) * .02; c = route(q); side = (hsh(j, 2) - .5) * 160
        px, py = c[0] + rx * side, c[1] + ry * side
        relx, rely = px - cx_, py - cy_; zz = relx * fx + rely * fy; xo = relx * rx + rely * ry
        if zz < 20 or zz > 900: continue
        sx = W / 2 + xo * f / zz; sy = hz + (camH * .55) * f / zz; sc = 26 * f / zz / 40
        if sc < .25 or sx < -100 or sx > W + 100: continue
        cs = cloud_spr(max(4, min(60, int(14 * sc))))
        a = clamp((zz - 20) / 60) * (1 - clamp((zz - 600) / 300))
        if a < 1: cs = Image.fromarray((np.array(cs) * [1, 1, 1, a]).astype(np.uint8), 'RGBA')
        put(frame, cs, sx - cs.width / 2, sy - cs.height / 2)
    # city labels
    for c, name in ((OSA, 'OSAKA'), (VLC, 'VALENCIA')):
        relx, rely = c[0] - cx_, c[1] - cy_; zz = relx * fx + rely * fy; xo = relx * rx + rely * ry
        if 25 < zz < 260:
            sx, sy = W / 2 + xo * f / zz, hz + camH * f / zz
            if -40 < sx < W + 40 and sy < H:
                ww = tw(name) + 10; win(frame, int(sx - ww / 2), int(sy - 24), ww, 16); text(frame, name, int(sx - ww / 2) + 5, int(sy - 20))
    # plane with bank
    _, hb = heading(clamp(u + .02)); h0 = heading(u)
    turn = (h0[0] * hb - h0[1] * _) * 900
    pl = plane_spr().rotate(clamp(turn, -18, 18), resample=Image.NEAREST, expand=True)
    bob = math.sin(t * 2.6) * 2; pyy = plane_y - 14 + bob - 12 * eo(seg(t, 10.5, 11.5)) * 0
    put(frame, pl, W / 2 - pl.width / 2, pyy - pl.height / 2 + 10)
    for ex in (-13, 14): addglow(frame, int(W / 2 + ex), int(pyy + 13), 5, (255, 170, 80), .8)
    if not ui: return frame
    # HUD
    win(frame, 8, 8, 236, 28); text(frame, 'OSAKA', 16, 18, (255, 236, 150)); text(frame, 'VALENCIA', 236 - tw('VALENCIA'), 18, (255, 236, 150))
    bx0, bx1 = 64, 164; d = ImageDraw.Draw(frame); d.rectangle([bx0, 20, bx1, 23], fill=(20, 26, 70)); d.rectangle([bx0, 20, int(lerp(bx0, bx1, u)), 23], fill=(255, 90, 110))
    d.polygon([(int(lerp(bx0, bx1, u)) - 3, 18), (int(lerp(bx0, bx1, u)) + 3, 21), (int(lerp(bx0, bx1, u)) - 3, 25)], fill=(255, 255, 255))
    win(frame, 346, 8, 126, 28); text(frame, 'DIST', 354, 18, (255, 236, 150)); km = f'{int(10266 * u):,} km'; text(frame, km, 464 - tw(km), 18)
    if LINES[1]['a'] <= t < LINES[1]['b']: dialog(frame, LINES[1], t)
    return fade(frame, max(1 - seg(t, 10.5, 10.8), seg(t, 16.15, 16.5)), (255, 255, 255))

# ───────────── VALENCIA ─────────────
@functools.lru_cache(None)
def val_base():
    img = vgrad(W, H, [(0, (50, 120, 226)), (.32, (110, 180, 246)), (.46, (196, 226, 250)), (1, (196, 226, 250))]); d = ImageDraw.Draw(img)
    addglow(img, 72, 40, 70, (255, 250, 220), .55, 1.5); addglow(img, 72, 40, 22, (255, 255, 240), 1, 1.2); d.ellipse([62, 30, 82, 50], fill=(255, 254, 236))
    d.rectangle([0, 116, W, 140], fill=(46, 118, 206)); d.line([(0, 116), (W, 116)], fill=(150, 210, 250))
    for y in range(118, 140, 3): d.line([(0, y), (W, y)], fill=(60, 134, 214) if y % 2 else (40, 108, 196))
    # blue-tiled dome (generic)
    d.rectangle([214, 92, 262, 128], fill=(232, 210, 170)); d.rectangle([254, 92, 262, 128], fill=(206, 182, 140))
    for wx in (220, 234, 248): d.rounded_rectangle([wx, 100, wx + 6, 114], 3, fill=(120, 90, 70))
    d.pieslice([208, 58, 268, 126], 180, 360, fill=(36, 92, 180))
    for k_ in range(-24, 28, 6): d.line([(238 + k_, 92), (238 + k_ * .35, 62)], fill=(250, 250, 255))
    for yy in (70, 80): d.arc([208, 58 + (yy - 58) // 3, 268, 126], 190, 350, fill=(250, 200, 60))
    d.chord([212, 62, 238, 120], 200, 260, fill=(90, 150, 230)); d.rectangle([234, 50, 242, 60], fill=(232, 210, 170)); d.ellipse([233, 44, 243, 52], fill=(36, 92, 180)); d.line([(238, 38), (238, 44)], fill=(250, 200, 60))
    # bell tower (generic octagonal)
    tx = 318; d.rectangle([tx, 30, tx + 26, 150], fill=(232, 204, 158)); d.rectangle([tx + 19, 30, tx + 26, 150], fill=(204, 172, 128))
    for y in range(44, 140, 16): d.rectangle([tx + 6, y, tx + 9, y + 7], fill=(110, 80, 60)); d.rectangle([tx + 15, y, tx + 17, y + 7], fill=(110, 80, 60))
    d.rectangle([tx - 3, 26, tx + 29, 30], fill=(214, 186, 140)); d.rectangle([tx + 2, 10, tx + 24, 26], fill=(232, 204, 158))
    for ax in (tx + 5, tx + 14): d.rounded_rectangle([ax, 13, ax + 6, 25], 3, fill=(80, 56, 44))
    d.polygon([(tx + 4, 10), (tx + 13, 0), (tx + 22, 10)], fill=(214, 186, 140)); d.line([(tx + 13, -4), (tx + 13, 2)], fill=(250, 200, 60))
    # facades
    fac = [(244, 226, 186), (236, 184, 140), (250, 210, 150), (226, 160, 132), (240, 220, 200), (232, 196, 120)]
    x = -8; i = 0; rng = np.random.default_rng(21)
    while x < W:
        w = int(rng.integers(50, 74)); top = int(rng.integers(118, 142)); c = fac[i % len(fac)]
        d.rectangle([x, top, x + w, 206], fill=c); d.rectangle([x + w - 3, top, x + w, 206], fill=shade(c, .85))
        d.rectangle([x - 2, top - 4, x + w + 2, top], fill=(196, 92, 60)); d.line([(x - 2, top - 4), (x + w + 2, top - 4)], fill=(230, 130, 90)); d.line([(x - 2, top), (x + w + 2, top)], fill=(150, 64, 44))
        for wy in range(top + 8, 188, 20):
            for wx in range(x + 7, x + w - 10, 14):
                d.rectangle([wx, wy, wx + 7, wy + 12], fill=(40, 96, 70)); d.line([(wx + 3, wy), (wx + 3, wy + 12)], fill=(24, 70, 50))
                d.rectangle([wx - 2, wy + 13, wx + 9, wy + 13], fill=(40, 34, 40)); d.line([(wx - 2, wy + 13), (wx - 2, wy + 9)], fill=(40, 34, 40)); d.line([(wx + 9, wy + 13), (wx + 9, wy + 9)], fill=(40, 34, 40))
                for k_ in range(wx - 1, wx + 9, 2): d.point((k_, wy + 11), fill=(40, 34, 40))
                if rng.random() < .5: d.point((wx, wy + 12), fill=(230, 60, 90)); d.point((wx + 5, wy + 12), fill=(250, 200, 60)); d.point((wx + 2, wy + 11), fill=(90, 170, 70))
        dx = x + w // 2 - 7; d.rounded_rectangle([dx, 186, dx + 14, 206], 6, fill=(110, 70, 50)); d.line([(dx + 7, 188), (dx + 7, 206)], fill=(80, 50, 36))
        x += w + 1; i += 1
    # plaza with perspective tiles
    d.rectangle([0, 206, W, H], fill=(226, 196, 156)); d.line([(0, 206), (W, 206)], fill=(180, 140, 100))
    y, gap = 208, 3
    while y < H: d.line([(0, y), (W, y)], fill=(204, 170, 128)); y += gap; gap += 2
    for xx in range(-400, W + 400, 26): d.line([(W / 2 + (xx - W / 2) * .35, 206), (xx, H)], fill=(204, 170, 128))
    return img

@functools.lru_cache(None)
def palm(h=110):
    s = Image.new('RGBA', (90, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(s)
    for y in range(20, h + 20):
        x = int(45 + math.sin((y - 20) / h * 1.6) * 6); d.line([(x - 2, y), (x + 2, y)], fill=(150, 110, 70) if (y // 4) % 2 else (120, 86, 56))
    cx_, cy_ = int(45 + math.sin(0) * 6), 22
    for a, L in [(-2.8, 40), (-2.3, 44), (-1.8, 36), (-1.2, 38), (-.7, 44), (-.25, 40), (2.6, 30), (.4, 30)]:
        pts = [(cx_ + math.cos(a) * L * u, cy_ + math.sin(a) * L * u + 18 * u * u) for u in np.linspace(0, 1, 10)]
        d.line(pts, fill=(40, 120, 60), width=5); d.line(pts, fill=(80, 170, 80), width=2)
    d.ellipse([cx_ - 5, cy_ - 3, cx_ + 5, cy_ + 6], fill=(120, 80, 40))
    return finish(s, ol=(30, 50, 30))

@functools.lru_cache(None)
def orange_tree():
    s = Image.new('RGBA', (44, 58), (0, 0, 0, 0)); d = ImageDraw.Draw(s)
    d.rectangle([20, 30, 23, 57], fill=(110, 76, 52)); d.ellipse([2, 2, 42, 38], fill=(30, 106, 54)); d.ellipse([5, 3, 36, 32], fill=(54, 140, 68)); d.ellipse([9, 5, 24, 18], fill=(96, 180, 90))
    rng = np.random.default_rng(5)
    for _ in range(11):
        x, y = int(rng.integers(6, 36)), int(rng.integers(8, 32)); d.ellipse([x, y, x + 3, y + 3], fill=(250, 140, 30)); d.point((x + 1, y + 1), fill=(255, 220, 120))
    d.rectangle([14, 52, 30, 57], fill=(150, 110, 80))
    return finish(s, ol=(30, 50, 30))

def val_frame(t, ui=True):
    img = val_base().copy(); d = ImageDraw.Draw(img)
    for j in range(5):  # soft clouds drifting
        put(img, cloud_spr(10 + j % 3 * 3), ((j * 130 + t * 6) % 620) - 80, 14 + j * 9)
    for j in range(3):  # gulls
        gx, gy = (140 + j * 60 + t * 18) % (W + 40) - 20, 30 + j * 10; k = int((t + j * .3) * 6) % 2
        d.line([(gx - 3, gy - k), (gx, gy), (gx + 3, gy - k)], fill=(40, 40, 60))
    for x in range(0, W, 3):
        if math.sin(x * .7 + t * 4) > .92: d.point((x, 119 + (x % 4) * 5), fill=(255, 255, 255))
    for x, s_ in ((96, 0), (388, 1)): put(img, orange_tree(), x - 22, 206 - 52)
    walking = t < 19.0; x = int(lerp(-70, 206, eo(seg(t, 16.9, 19.0))))
    hop = int(round(6 * math.sin(seg(t, T_LVUP, T_LVUP + .35) * math.pi)))
    dh = int(round(6 * math.sin(seg(t, T_WAN2, T_WAN2 + .3) * math.pi)))
    party(img, x, 234, t, walking, hop, dh, rim=(255, 240, 200), mouth=T_WAN2 <= t < T_WAN2 + .5)
    sway = math.sin(t * 1.3) * 1.5
    put(img, palm(120), -26 + sway, 112); put(img, palm(140), 420 - sway, 92)
    # arriving faded, colour floods outward from the party
    fl = seg(t, 17.2, 18.9)
    if fl < 1:
        a = np.array(img).astype(np.float32); g = a[..., :3] @ np.array([.3, .59, .11]); faded = g[..., None] * .72 + a[..., :3] * .28 + np.array([30, 26, 22])
        yy, xx = np.mgrid[0:H, 0:W]; r = eo(fl) * 560; dd = np.hypot(xx - max(x, 60) - 10, yy - 210)
        m = np.clip((r - dd) / 6, 0, 1)[..., None]; ring = (np.abs(dd - r) < 2)[..., None] & (r > 4)
        out = faded * (1 - m) + a[..., :3] * m; out = np.where(ring, out * .4 + 160, out)
        a[..., :3] = np.clip(out, 0, 255); img = Image.fromarray(a.astype(np.uint8), 'RGBA')
    if not ui: return img
    if LINES[2]['a'] <= t < LINES[2]['b']: dialog(img, LINES[2], t, top=True)
    if t >= T_LVUP:
        lu = gradtext('LEVEL UP!', 16, ((255, 255, 255), (255, 236, 120), (255, 150, 40)), (60, 20, 10), (255, 255, 255))
        k = seg(t, T_LVUP, T_LVUP + .3); sc = 1 + .5 * math.sin(k * math.pi); L = lu.resize((int(lu.width * sc), int(lu.height * sc)), Image.NEAREST)
        put(img, L, (W - L.width) // 2, 18 - (L.height - lu.height) // 2)
        sx = int(lerp(W + 4, 276, eo(seg(t, T_LVUP + .15, T_LVUP + .45)))); win(img, sx, 44, 196, 64)
        for j, (n, a_, b_) in enumerate([('SPANISH', 'LV 1', 'LV 2'), ('TAPAS', 'LV 0', 'LV 3'), ('SHIBA JOY', '', 'MAX')]):
            yy = 54 + j * 16; text(img, n, sx + 10, yy)
            if a_: text(img, a_, sx + 92, yy, (170, 180, 220))
            arrow(img, sx + 134, yy); text(img, b_, sx + 186 - tw(b_), yy, (255, 236, 120))
        for j in range(6):
            u = (t - T_LVUP) * 1.2 + j / 6; sparkle(img, int(x + 6 + math.cos(u * 6.28) * 30), int(196 - u * 20 % 40), max(0, math.sin(u * 9) * .9))
        bubble(img, x + 62, 202 - dh, 'WAN! WAN!', T_WAN2, t)
    if t >= 23.65: return fade(img, seg(t, 23.65, 24.0))
    return fade(img, 1 - seg(t, 16.5, 16.8), (255, 255, 255))

# ───────────── SAVE ─────────────
@functools.lru_cache(None)
def save_bg():
    b = val_frame(22.9, ui=False).filter(ImageFilter.GaussianBlur(2.2)); return fade(b, .55, (8, 10, 40))
@functools.lru_cache(None)
def thumbs():
    o = osaka_frame(6.8, ui=False).crop((120, 60, 360, 210)).resize((56, 35), Image.BOX)
    v = val_base().crop((120, 40, 420, 228)).resize((56, 35), Image.BOX)
    return finish(o, ol=(230, 236, 255)), finish(v, ol=(230, 236, 255))
@functools.lru_cache(None)
def heads():
    return [portrait('hero').resize((16, 16), Image.BOX), portrait('mate').resize((16, 16), Image.BOX), shiba(-1).crop((24, 0, 44, 18)).resize((18, 16), Image.BOX)]

def save_frame(t):
    img = save_bg().copy(); to, tv = thumbs()
    win(img, 40, 20, 120, 26); text(img, 'SAVE', 52, 30, (255, 236, 120)); text(img, 'GAME', 98, 30)
    win(img, 40, 54, 400, 124)
    for i in range(2):
        y = 62 + i * 56
        if i == 0:
            put(img, to, 74, y + 2); text(img, 'FILE 1', 140, y + 6, (255, 236, 120)); text(img, 'OSAKA', 200, y + 6)
            text(img, 'TIME  3 YRS', 140, y + 22, (180, 190, 230))
            for j, hd in enumerate(heads()): put(img, hd, 330 + j * 22, y + 14)
        else:
            saved = t >= 25.9
            if saved:
                put(img, tv, 74, y + 2); text(img, 'FILE 2', 140, y + 6, (255, 236, 120)); text(img, 'VALENCIA', 200, y + 6)
                text(img, 'TIME  0:00', 140, y + 22, (180, 190, 230))
                for j, hd in enumerate(heads()): put(img, hd, 330 + j * 22, y + 14)
            else:
                d = ImageDraw.Draw(img); d.rectangle([75, y + 3, 130, y + 37], outline=(120, 130, 180)); text(img, 'NEW FILE', 140, y + 14, (255, 255, 255) if int(t * 3) % 2 else (200, 210, 255))
    cur = 0 if t < 24.8 else 1; pointer(img, 52, 70 + cur * 56 + 8, t if t < 25.1 else 0)
    if 25.1 <= t < 25.9:
        k = seg(t, 25.15, 25.85); win(img, 150, 186, 180, 30); text(img, 'SAVING...', 162, 192); d = ImageDraw.Draw(img)
        d.rectangle([162, 204, 318, 208], fill=(20, 24, 70)); d.rectangle([162, 204, int(lerp(162, 318, k)), 208], fill=(120, 220, 255))
    if t >= 25.9:
        k = eo(seg(t, 25.9, 26.1)); win(img, 150, 186, 180, 22); ctext(img, 'SAVE COMPLETE!', 193, (255, 236, 120))
        if t < 26.3: sparkle(img, 140, 196, math.sin(seg(t, 25.9, 26.3) * math.pi))
    if t >= 26.6:
        s = 'TO BE CONTINUED...'; n = int((t - 26.6) * 16); text(img, s[:n], (W - tw(s)) // 2, 230, (255, 255, 255))
    if t >= 27.6: ctext(img, 'a fixmylife production', 252, (150, 160, 210))
    return fade(img, max(1 - seg(t, 24.0, 24.35), seg(t, 29.2, 30.0)))

RENDER = {'title': title_frame, 'osaka': osaka_frame, 'flight': flight_frame, 'valencia': val_frame, 'save': save_frame}
def frame_at(t):
    for name, a, b in SCENES:
        if a <= t < b: return RENDER[name](t)
    return save_frame(min(t, DUR - 1e-3))

def events():
    ev = []
    def add(k, t, **o): ev.append(dict(type=k, t=round(t, 3), **o))
    for L in LINES:
        for i in range(0, len(L['text']), 2):
            if L['text'][i] != ' ': add('blip', L['a'] + .18 + i / CPS, who=L['who'])
    add('logo', .3); add('shine', 1.1); add('start', 2.6); add('select', 2.9)
    add('steps', 3.6, d=T_VISA - 3.7); add('fanfare', T_VISA); add('jump', T_VISA); add('window', T_VISA + .2); add('bark', T_WAN1)
    add('whoosh', 10.15); add('engine', 10.5, d=6.0); add('whoosh', 16.1); add('land', 16.5)
    add('gulls', 17.0, d=6.5); add('flood', 17.2); add('steps', 16.9, d=2.1); add('levelup', T_LVUP); add('jump', T_LVUP); add('bark', T_WAN2); add('bark', T_WAN2 + .28)
    add('cursor', 24.8); add('select', 25.1); add('saving', 25.15, d=.7); add('complete', 25.9)
    for i in range(18): add('type', 26.6 + i / 16)
    return sorted(ev, key=lambda e: e['t'])

def render_scene(name):
    _, a, b = next(s for s in SCENES if s[0] == name)
    os.makedirs(os.path.join(HERE, 'scenes'), exist_ok=True)
    out = os.path.join(HERE, 'scenes', name + '.mp4'); tmp = os.path.join(HERE, 'scenes', name + '.tmp.mp4')
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-vf', 'scale=1920:1080:flags=neighbor', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-tune', 'animation', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    n0, n1 = round(a * FPS), round(b * FPS)
    for i in range(n0, n1): ff.stdin.write(RENDER[name](i / FPS).convert('RGB').tobytes())
    ff.stdin.close()
    if ff.wait() == 0: os.replace(tmp, out); print(name, n1 - n0, 'frames')

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'still':
        os.makedirs(os.path.join(HERE, 'stills'), exist_ok=True)
        for s in sys.argv[2:]: frame_at(float(s)).convert('RGB').resize((1920, 1080), Image.NEAREST).save(os.path.join(HERE, 'stills', f't_{s}.png'))
    elif cmd == 'scene':
        for n in sys.argv[2:]: render_scene(n)
    elif cmd == 'events':
        json.dump(dict(dur=DUR, ev=events()), open(os.path.join(HERE, 'events.json'), 'w'))
