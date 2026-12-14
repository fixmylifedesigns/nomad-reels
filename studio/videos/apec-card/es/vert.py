#!/usr/bin/env python3
"""APEC BUSINESS TRAVEL CARD — 32-bit vertical (9:16), Spanish explainer. Native 270x480 full colour, 30 fps, scaled 4x to 1080x1920.
  python3 vert.py still 3.0 12.5 ...   -> stills/t_*.png
  python3 vert.py scene <name> ...      -> scenes/<name>.mp4
  python3 vert.py events                -> events.json
"""
import sys, os, math, json, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ENGINE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'engine')); sys.path.insert(0, ENGINE)
from film import vgrad, put, glow, addglow, finish, fade, gradtext, sparkle, winimg, win, cloud_spr, clamp, seg, eo, eio, lerp, mixc, shade, hsh, F8, F16, F24

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 270, 480, 30
TL = json.load(open(os.path.join(HERE, 'timeline.json'))); DUR = TL['dur']
LN = {L['line']: L for L in TL['lines']}
def ch(i, k): return LN[i]['chunks'][k]['a']          # start time of chunk k of line i
FJ = ImageFont.truetype(os.path.join(ENGINE, 'DotGothic16-Regular.ttf'), 16)
FJ32 = ImageFont.truetype(os.path.join(ENGINE, 'DotGothic16-Regular.ttf'), 32)
FJ12 = ImageFont.truetype(os.path.join(ENGINE, 'DotGothic16-Regular.ttf'), 12)
INK = (16, 12, 28)

def T(img, s, x, y, col=(255, 255, 255), font=F8, ol=INK, w=1):
    d = ImageDraw.Draw(img); d.fontmode = '1'
    if ol is not None:
        for dx in range(-w, w + 1):
            for dy in range(-w, w + 1):
                if dx or dy: d.text((x + dx, y + dy), s, font=font, fill=ol)
    d.text((x, y), s, font=font, fill=col)
def tw(s, font=F8): return int(round(font.getlength(s)))
def CT(img, s, y, col=(255, 255, 255), font=F8, ol=INK, w=1, cx=W // 2): T(img, s, cx - tw(s, font) // 2, y, col, font, ol, w)

# ═════════════ characters (front view, 32-bit chibi) ═════════════
SKIN, SKINS, SKINH = (246, 206, 172), (214, 162, 132), (255, 228, 204)
KINDS = {
    'worker': dict(suit=(44, 56, 104), hair='spiky', hc=(28, 24, 36), tie=(214, 36, 52), shirt=(244, 246, 252)),
    'boss': dict(suit=(96, 96, 112), hair='bald', hc=(150, 150, 160), tie=(36, 90, 170), shirt=(244, 246, 252), glasses=True, stache=True, wide=True),
    'cw1': dict(suit=(66, 66, 78), hair='side', hc=(92, 60, 40), tie=(40, 120, 80), shirt=(236, 240, 250)),
    'cw2': dict(suit=(84, 58, 92), hair='long', hc=(40, 30, 36), tie=None, shirt=(250, 236, 240)),
    'cw3': dict(suit=(50, 74, 70), hair='bob', hc=(60, 40, 30), tie=None, shirt=(240, 248, 244), glasses=True),
    'agent': dict(suit=(32, 140, 150), hair='bob', hc=(34, 28, 40), tie=None, shirt=(250, 250, 250), headset=True),
    'cop': dict(suit=(32, 44, 100), hair='cap', hc=(24, 24, 40), tie=(24, 24, 60), shirt=(150, 190, 236)),
    'monk': dict(suit=(232, 124, 44), hair='bald', hc=None, tie=None, shirt=None, robe=True),
    'pres': dict(suit=(34, 34, 44), hair='slick', hc=(30, 26, 34), tie=(236, 120, 40), shirt=(250, 250, 250), glasses=True),
    'partner': dict(suit=(236, 122, 160), hair='long', hc=(80, 46, 36), tie=None, shirt=None, casual=True),
    'friend': dict(suit=(70, 160, 96), hair='side', hc=(50, 36, 30), tie=None, shirt=None, casual=True),
    'surgeon': dict(suit=(64, 168, 150), hair='scrubcap', hc=(52, 150, 132), tie=None, shirt=None, casual=True, mask=True),
    'harima': dict(suit=(146, 104, 66), hair='side', hc=(26, 22, 30), tie=(170, 40, 50), shirt=(244, 246, 252), glasses=True),
    'mxdoc': dict(suit=(236, 236, 242), hair='side', hc=(40, 30, 26), tie=(40, 90, 160), shirt=(190, 220, 250), stache=True),
    'runner': dict(suit=(222, 52, 52), hair='spiky', hc=(34, 26, 30), tie=None, shirt=None, casual=True, headband=True),
    'tour1': dict(suit=(70, 140, 210), hair='side', hc=(236, 196, 96), tie=None, shirt=None, casual=True),
    'tour2': dict(suit=(244, 200, 64), hair='long', hc=(214, 112, 52), tie=None, shirt=None, casual=True),
    'factory': dict(suit=(236, 238, 244), hair='scrubcap', hc=(240, 242, 248), tie=None, shirt=None, casual=True, mask=True),
}
K = 1.25
def s(v): return int(round(v * K))

@functools.lru_cache(None)
def guy(kind, pose='stand', expr='neutral', f=0, look=0, blush=False):
    P = KINDS[kind]; suit = P['suit']; sS, sH = shade(suit, .72), shade(suit, 1.3)
    Wd, Hd = s(56), s(104); im = Image.new('RGBA', (Wd, Hd), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx = Wd // 2; bw = 16 if P.get('wide') else 13
    walk = pose == 'walk'; ph = f % 4; bob = -s(1) if walk and ph in (1, 3) else 0
    lift = {0: (s(3), 0), 2: (0, s(3))}.get(ph, (0, 0)) if walk else (0, 0)
    # legs + shoes
    if not P.get('robe'):
        pants = shade(suit, .85) if not P.get('casual') else (60, 70, 110)
        for side, lf in ((-1, lift[0]), (1, lift[1])):
            x0 = cx + side * s(4) - s(3)
            d.rectangle([x0, s(70) + bob, x0 + s(6), s(96) - lf], fill=pants)
            d.line([(x0 + s(6), s(72)), (x0 + s(6), s(95) - lf)], fill=shade(pants, .7))
            d.rounded_rectangle([x0 - s(1), s(95) - lf, x0 + s(7), s(100) - lf], s(2), fill=(30, 24, 30))
            d.line([(x0, s(96) - lf), (x0 + s(4), s(96) - lf)], fill=(90, 84, 100))
    # long hair behind
    if P['hair'] == 'long':
        d.rounded_rectangle([cx - s(15), s(14) + bob, cx + s(15), s(54) + bob], s(8), fill=P['hc'])
    # body
    top, bot = s(36) + bob, s(73) + bob
    if P.get('robe'):
        d.polygon([(cx - s(14), top), (cx + s(14), top), (cx + s(19), s(99)), (cx - s(19), s(99))], fill=suit)
        d.polygon([(cx + s(6), top), (cx + s(14), top), (cx + s(19), s(99)), (cx + s(9), s(99))], fill=sS)
        d.line([(cx - s(10), top + s(2)), (cx + s(8), s(70))], fill=shade(suit, .6), width=s(3))
        d.line([(cx - s(12), s(80)), (cx + s(12), s(80))], fill=sH)
    else:
        d.rounded_rectangle([cx - s(bw), top, cx + s(bw), bot], s(7), fill=suit)
        d.rounded_rectangle([cx + s(bw - 6), top + s(3), cx + s(bw), bot], s(5), fill=sS)
        d.line([(cx - s(bw - 4), top + s(6)), (cx - s(bw - 4), bot - s(8))], fill=sH)
        if P['shirt'] and not P.get('casual'):
            d.polygon([(cx - s(6), top), (cx + s(6), top), (cx, top + s(15))], fill=P['shirt'])
            d.line([(cx - s(6), top), (cx - s(1), top + s(15))], fill=shade(suit, .55), width=2); d.line([(cx + s(6), top), (cx + s(1), top + s(15))], fill=shade(suit, .55), width=2)
            if P['tie']:
                d.polygon([(cx - s(2), top + s(1)), (cx + s(2), top + s(1)), (cx + s(3), top + s(14)), (cx, top + s(18)), (cx - s(3), top + s(14))], fill=P['tie'])
                d.line([(cx - s(1), top + s(3)), (cx - s(1), top + s(12))], fill=shade(P['tie'], 1.4))
            for by in (top + s(20), top + s(28)): d.point((cx, by), fill=shade(suit, .5))
        elif P.get('collar'):
            d.polygon([(cx - s(8), top - s(1)), (cx, top + s(5)), (cx - s(3), top + s(8))], fill=shade(suit, 1.18), outline=shade(suit, .6))
            d.polygon([(cx + s(8), top - s(1)), (cx, top + s(5)), (cx + s(3), top + s(8))], fill=shade(suit, 1.18), outline=shade(suit, .6))
            d.line([(cx, top + s(6)), (cx, bot - s(2))], fill=shade(suit, .75))
            for by in (top + s(12), top + s(20), top + s(28)): d.point((cx + 1, by), fill=(240, 240, 240))
        elif P.get('casual'):
            d.arc([cx - s(8), top - s(6), cx + s(8), top + s(6)], 20, 160, fill=shade(suit, .6), width=2)
        if P.get('bag'):
            ol_ = (96, 96, 62); d.line([(cx + s(9), top), (cx - s(5), bot - s(6))], fill=shade(ol_, .7), width=s(4)); d.line([(cx + s(9), top), (cx - s(5), bot - s(6))], fill=ol_, width=s(2))
            d.rounded_rectangle([cx - s(15), bot - s(10), cx + s(1), bot + s(3)], s(4), fill=ol_, outline=shade(ol_, .6))
            d.line([(cx - s(14), bot - s(7)), (cx - s(4), bot - s(9))], fill=shade(ol_, .7)); d.line([(cx - s(12), bot - s(2)), (cx, bot - s(4))], fill=shade(ol_, 1.25))
        if kind == 'cop':
            d.rectangle([cx + s(5), top + s(5), cx + s(10), top + s(10)], fill=(236, 200, 70))
            d.rectangle([cx - s(bw), bot - s(8), cx + s(bw), bot - s(5)], fill=(20, 20, 30))
        if P.get('wide'): d.ellipse([cx - s(12), top + s(14), cx + s(12), bot + s(2)], fill=suit); d.arc([cx - s(12), top + s(14), cx + s(12), bot + s(2)], 300, 60, fill=sS, width=s(2))
    # arms
    def arm(x0, y0, x1, y1, col=suit):
        if P.get('short'):
            mx, my_ = x0 + (x1 - x0) * .4, y0 + (y1 - y0) * .4
            d.line([(mx, my_), (x1, y1)], fill=SKINS, width=s(6)); d.line([(mx, my_), (x1, y1)], fill=SKIN, width=s(4))
            for u in (.6, .72, .84): d.point((int(x0 + (x1 - x0) * u), int(y0 + (y1 - y0) * u)), fill=(60, 80, 90)); d.point((int(x0 + (x1 - x0) * u) + 1, int(y0 + (y1 - y0) * u) + 1), fill=(150, 70, 60))
            d.line([(x0, y0), (mx, my_)], fill=shade(col, .6), width=s(8)); d.line([(x0, y0), (mx, my_)], fill=col, width=s(6))
            d.ellipse([x1 - s(3), y1 - s(3), x1 + s(3), y1 + s(3)], fill=SKIN); return
        d.line([(x0, y0), (x1, y1)], fill=shade(col, .6), width=s(7)); d.line([(x0, y0), (x1, y1)], fill=col, width=s(5))
        d.ellipse([x1 - s(3), y1 - s(3), x1 + s(3), y1 + s(3)], fill=SKIN)
    sh = top + s(5); L, R = cx - s(bw) + s(1), cx + s(bw) - s(1)
    swing = {0: s(4), 2: -s(4)}.get(ph, 0) if walk else 0
    if pose in ('stand', 'walk'): arm(L, sh, L - s(3), s(64) + bob + swing); arm(R, sh, R + s(3), s(64) + bob - swing)
    elif pose == 'yell': arm(L, sh, L - s(10), s(18) + (s(2) if f % 2 else 0)); arm(R, sh, R + s(10), s(18) + (0 if f % 2 else s(2)))
    elif pose == 'hold': arm(L, sh, cx - s(6), s(56) + bob); arm(R, sh, cx + s(6), s(56) + bob)
    elif pose == 'phone':
        arm(L, sh, L - s(3), s(64) + bob); arm(R, sh, cx + s(13), s(24) + bob)
        d.rounded_rectangle([cx + s(11), s(14) + bob, cx + s(17), s(27) + bob], s(1), fill=(34, 34, 44)); d.rectangle([cx + s(12), s(16) + bob, cx + s(16), s(24) + bob], fill=(120, 200, 255))
    elif pose == 'cross': arm(L, sh, cx + s(6), s(52) + bob); arm(R, sh, cx - s(6), s(54) + bob)
    elif pose == 'handup': arm(L, sh, L - s(3), s(64) + bob); arm(R, sh, R + s(8), s(22) + bob)
    elif pose == 'block': arm(L, sh, L - s(16), sh + s(6)); arm(R, sh, R + s(16), sh + s(6))
    # neck + head
    d.rectangle([cx - s(4), s(32) + bob, cx + s(4), s(38) + bob], fill=SKINS)
    hx0, hx1, hy0, hy1 = cx - s(15), cx + s(15), s(5) + bob, s(37) + bob
    d.ellipse([hx0 - s(2), s(19) + bob, hx0 + s(4), s(27) + bob], fill=SKINS); d.ellipse([hx1 - s(4), s(19) + bob, hx1 + s(2), s(27) + bob], fill=SKINS)
    d.ellipse([hx0, hy0, hx1, hy1], fill=SKINS); d.ellipse([hx0 + s(1), hy0, hx1 - s(1), hy1 - s(2)], fill=SKIN)
    face = (255, 150, 140) if expr == 'angry' else (160, 210, 120) if expr == 'sick' else None
    if face: d.ellipse([hx0 + s(4), hy0 + s(14), hx1 - s(4), hy1 - s(3)], fill=mixc(SKIN, face, .55))
    d.ellipse([hx0 + s(5), hy0 + s(3), hx0 + s(14), hy0 + s(10)], fill=SKINH)
    # hair
    hc, hs = P['hc'], P['hair']
    if hs == 'spiky':
        d.chord([hx0 - s(1), hy0 - s(3), hx1 + s(1), hy0 + s(22)], 180, 360, fill=hc)
        for (a, b, c_) in [((hx0, hy0 + s(10)), (hx0 + s(4), hy0 - s(5)), (hx0 + s(10), hy0 + s(4))), ((hx0 + s(8), hy0 + s(3)), (hx0 + s(15), hy0 - s(7)), (hx0 + s(20), hy0 + s(3))),
                           ((hx0 + s(18), hy0 + s(3)), (hx1 - s(2), hy0 - s(5)), (hx1, hy0 + s(10)))]:
            d.polygon([a, b, c_], fill=hc)
        d.polygon([(hx0 + s(2), hy0 + s(8)), (hx1 - s(2), hy0 + s(8)), (hx1 - s(4), hy0 + s(13)), (cx + s(4), hy0 + s(10)), (cx - s(2), hy0 + s(14)), (hx0 + s(6), hy0 + s(11))], fill=hc)
        d.line([(hx0 + s(6), hy0 + s(1)), (cx, hy0 - s(2))], fill=shade(hc, 2.4))
    elif hs == 'bald':
        d.arc([hx0 + s(4), hy0 + s(1), hx1 - s(4), hy0 + s(16)], 200, 300, fill=SKINH, width=s(2))
        if hc: d.rectangle([hx0 - s(1), hy0 + s(11), hx0 + s(3), hy0 + s(20)], fill=hc); d.rectangle([hx1 - s(3), hy0 + s(11), hx1 + s(1), hy0 + s(20)], fill=hc)
    elif hs == 'side':
        d.chord([hx0 - s(1), hy0 - s(2), hx1 + s(1), hy0 + s(22)], 180, 360, fill=hc)
        d.polygon([(hx0, hy0 + s(10)), (hx1, hy0 + s(6)), (hx1, hy0 + s(13)), (cx - s(4), hy0 + s(10)), (hx0 + s(3), hy0 + s(14))], fill=hc)
    elif hs == 'fade':
        d.chord([hx0, hy0 - s(2), hx1, hy0 + s(14)], 180, 360, fill=hc); fc = mixc(hc, SKINS, .55)
        d.rectangle([hx0, hy0 + s(5), hx0 + s(3), hy0 + s(15)], fill=fc); d.rectangle([hx1 - s(3), hy0 + s(5), hx1, hy0 + s(15)], fill=fc)
        d.line([(hx0 + s(5), hy0 + s(1)), (cx - s(2), hy0 - s(1))], fill=shade(hc, 2.6))
    elif hs == 'slick':
        d.chord([hx0 - s(1), hy0 - s(2), hx1 + s(1), hy0 + s(18)], 180, 360, fill=hc); d.arc([hx0 + s(4), hy0 - s(1), hx1 - s(4), hy0 + s(10)], 200, 330, fill=shade(hc, 3))
    elif hs in ('long', 'bob'):
        d.chord([hx0 - s(2), hy0 - s(3), hx1 + s(2), hy0 + s(24)], 180, 360, fill=hc)
        d.rectangle([hx0 - s(2), hy0 + s(9), hx0 + s(3), hy0 + (s(30) if hs == 'bob' else s(26))], fill=hc); d.rectangle([hx1 - s(3), hy0 + s(9), hx1 + s(2), hy0 + (s(30) if hs == 'bob' else s(26))], fill=hc)
        d.polygon([(hx0 + s(2), hy0 + s(8)), (hx1 - s(2), hy0 + s(8)), (hx1 - s(3), hy0 + s(13)), (hx0 + s(3), hy0 + s(13))], fill=hc)
        d.arc([hx0 + s(4), hy0, hx1 - s(4), hy0 + s(12)], 200, 320, fill=shade(hc, 2.2))
    elif hs == 'scrubcap':
        d.chord([hx0 - s(2), hy0 - s(4), hx1 + s(2), hy0 + s(20)], 180, 360, fill=hc); d.rectangle([hx0 - s(1), hy0 + s(7), hx1 + s(1), hy0 + s(11)], fill=shade(hc, .85))
        d.arc([hx0 + s(4), hy0 - s(2), hx1 - s(4), hy0 + s(10)], 200, 320, fill=shade(hc, 1.25), width=2)
    elif hs == 'cap':
        d.chord([hx0 - s(2), hy0 - s(4), hx1 + s(2), hy0 + s(18)], 180, 360, fill=(32, 44, 100)); d.rectangle([hx0 - s(1), hy0 + s(7), hx1 + s(1), hy0 + s(11)], fill=(20, 26, 60))
        d.rectangle([cx - s(3), hy0 - s(1), cx + s(3), hy0 + s(4)], fill=(236, 200, 70)); d.chord([cx - s(9), hy0 + s(8), cx + s(14), hy0 + s(15)], 0, 180, fill=(16, 20, 44))
    # face
    ey = hy0 + s(17); lx = look * s(2); el, er = cx - s(6) + lx, cx + s(6) + lx
    ink = (24, 18, 30)
    for ex in (el, er):
        if expr in ('happy',) or (expr == 'wink' and ex == er): d.arc([ex - s(3), ey - s(1), ex + s(3), ey + s(4)], 200, 340, fill=ink, width=2)
        elif expr in ('tired', 'closed'): d.line([(ex - s(3), ey + s(1)), (ex + s(3), ey + s(1))], fill=ink, width=2)
        elif expr == 'shock':
            d.ellipse([ex - s(3), ey - s(3), ex + s(3), ey + s(3)], fill=(255, 255, 255)); d.ellipse([ex - s(1), ey - s(1), ex + s(1), ey + s(1)], fill=ink)
        else:
            d.rounded_rectangle([ex - s(1.5), ey - s(2.5), ex + s(1.5), ey + s(2.5)], s(1), fill=ink); d.point((ex - s(1) + 1, ey - s(1.5)), fill=(255, 255, 255))
    if expr == 'tired':
        for ex in (el, er): d.line([(ex - s(3), ey + s(3)), (ex + s(3), ey + s(3))], fill=(170, 130, 150))
    if expr == 'angry':
        d.line([(el - s(4), ey - s(6)), (el + s(3), ey - s(3))], fill=ink, width=s(2)); d.line([(er + s(4), ey - s(6)), (er - s(3), ey - s(3))], fill=ink, width=s(2))
    elif expr in ('sad', 'tired'):
        d.line([(el - s(3), ey - s(4)), (el + s(3), ey - s(6))], fill=ink, width=2); d.line([(er + s(3), ey - s(4)), (er - s(3), ey - s(6))], fill=ink, width=2)
    else:
        d.line([(el - s(3), ey - s(6)), (el + s(3), ey - s(6))], fill=shade(hc or SKINS, .9), width=2) if hs != 'bald' else None
        d.line([(er - s(3), ey - s(6)), (er + s(3), ey - s(6))], fill=shade(hc or SKINS, .9), width=2) if hs != 'bald' else None
    if P.get('glasses'):
        for ex in (el, er): d.rounded_rectangle([ex - s(4.5), ey - s(4), ex + s(4.5), ey + s(4)], s(2), outline=(40, 40, 60), width=2)
        d.line([(el + s(4.5), ey), (er - s(4.5), ey)], fill=(40, 40, 60), width=2); d.point((el + s(2), ey - s(2)), fill=(255, 255, 255))
    my = hy0 + s(25)
    if P.get('beard'):
        bc = (30, 22, 22); d.chord([hx0 + s(1), hy0 + s(10), hx1 - s(1), hy1 + s(5)], 0, 180, fill=bc)
        d.rectangle([hx0 + s(1), hy0 + s(12), hx0 + s(4), hy0 + s(22)], fill=bc); d.rectangle([hx1 - s(4), hy0 + s(12), hx1 - s(1), hy0 + s(22)], fill=bc)
        d.rounded_rectangle([cx - s(5), my - s(2), cx + s(5), my + s(3)], s(2), fill=SKINS); d.rectangle([cx - s(1), my + s(4), cx + s(1), my + s(6)], fill=SKINS)
        d.line([(cx - s(6), my - s(3)), (cx + s(6), my - s(3))], fill=bc, width=s(2))
    if P.get('earbud'): d.ellipse([hx1 - s(2), s(21) + bob, hx1 + s(2), s(25) + bob], fill=(20, 20, 24))
    if P.get('stache'): d.polygon([(cx - s(6), my - s(3)), (cx + s(6), my - s(3)), (cx + s(4), my), (cx, my - s(1)), (cx - s(4), my)], fill=(110, 100, 110))
    if expr in ('shock',): d.ellipse([cx - s(3), my - s(1), cx + s(3), my + s(5)], fill=(120, 30, 50))
    elif expr in ('angry', 'yell'):
        o = s(1) if f % 2 else 0; d.chord([cx - s(6), my - s(2) - o, cx + s(6), my + s(7) + o], 0, 180, fill=(120, 30, 50)); d.rectangle([cx - s(5), my + s(1) - o, cx + s(5), my + s(2) - o], fill=(255, 255, 255))
    elif expr in ('happy', 'wink'): d.chord([cx - s(6), my - s(3), cx + s(6), my + s(5)], 0, 180, fill=(140, 40, 60)); d.chord([cx - s(4), my + s(1), cx + s(4), my + s(5)], 0, 180, fill=(240, 120, 130))
    elif expr in ('sad', 'tired'): d.arc([cx - s(4), my, cx + s(4), my + s(6)], 200, 340, fill=ink, width=2)
    elif expr == 'talk' and f % 2: d.ellipse([cx - s(2.5), my - s(1), cx + s(2.5), my + s(3)], fill=(120, 30, 50))
    else: d.line([(cx - s(3), my + s(1)), (cx + s(3), my + s(1))], fill=ink, width=2)
    if blush or expr in ('happy', 'wink'):
        for bx in (el - s(3), er + s(1)): d.ellipse([bx - s(1), my - s(5), bx + s(3), my - s(3)], fill=(255, 160, 160))
    if expr in ('sad', 'tired', 'shock', 'sick'): d.polygon([(hx1 - s(3), hy0 + s(8)), (hx1 - s(5), hy0 + s(13)), (hx1 - s(1), hy0 + s(13))], fill=(150, 210, 255))
    if P.get('mask'):
        d.rounded_rectangle([cx - s(10), hy1 - s(5), cx + s(10), hy1 + s(2)], s(3), fill=(176, 222, 240)); d.line([(cx - s(8), hy1 - s(2)), (cx + s(8), hy1 - s(2))], fill=(140, 190, 214))
    if P.get('headband'):
        d.rectangle([hx0 + s(1), hy0 + s(9), hx1 - s(1), hy0 + s(12)], fill=(250, 250, 250)); d.rectangle([cx - s(2), hy0 + s(9), cx + s(2), hy0 + s(12)], fill=(222, 52, 52))
    if P.get('headset'):
        d.arc([hx0 - s(1), hy0 - s(2), hx1 + s(1), hy0 + s(30)], 180, 360, fill=(40, 40, 50), width=s(2))
        d.rounded_rectangle([hx0 - s(3), hy0 + s(15), hx0 + s(2), hy0 + s(24)], s(2), fill=(40, 40, 50)); d.line([(hx0, hy0 + s(23)), (cx - s(5), my + s(1))], fill=(40, 40, 50), width=2)
    if P.get('scarf'):
        d.rounded_rectangle([cx - s(11), s(33) + bob, cx + s(11), s(40) + bob], s(3), fill=(206, 32, 46)); d.rectangle([cx + s(3), s(38) + bob, cx + s(8), s(52) + bob], fill=(186, 26, 40))
    if P.get('santa'):
        R_ = (214, 34, 44); d.polygon([(hx0 + s(1), hy0 + s(5)), (cx - s(5), hy0 - s(3)), (cx + s(7), hy0 - s(4)), (hx1 + s(6), hy0 + s(3)), (hx1 + s(3), hy0 + s(7)), (hx1 - s(1), hy0 + s(5))], fill=R_)
        d.line([(cx - s(2), hy0 - s(2)), (hx1 + s(4), hy0 + s(4))], fill=shade(R_, 1.25), width=2)
        d.rounded_rectangle([hx0 - s(2), hy0 + s(3), hx1 + s(2), hy0 + s(9)], s(3), fill=(250, 250, 250)); d.ellipse([hx1 + s(2), hy0 + s(2), hx1 + s(9), hy0 + s(9)], fill=(250, 250, 250))
    return finish(im, rim=None)

@functools.lru_cache(None)
def kneel(kind='worker', f=0):
    """Dogeza bow, side view facing right; f toggles head down/up."""
    P = KINDS[kind]; suit = P['suit']; im = Image.new('RGBA', (s(86), s(46)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); up = s(3) if f else 0
    d.rounded_rectangle([s(4), s(26), s(34), s(42)], s(6), fill=shade(suit, .85)); d.rounded_rectangle([s(2), s(38), s(16), s(44)], s(2), fill=(30, 24, 30))
    d.polygon([(s(14), s(24)), (s(56), s(26) - up), (s(58), s(38) - up), (s(16), s(40))], fill=suit); d.line([(s(20), s(26)), (s(54), s(28) - up)], fill=shade(suit, 1.3))
    d.line([(s(52), s(34) - up), (s(76), s(42))], fill=shade(suit, .6), width=s(7)); d.line([(s(52), s(34) - up), (s(76), s(42))], fill=suit, width=s(5)); d.ellipse([s(73), s(38), s(80), s(44)], fill=SKIN)
    d.ellipse([s(54), s(22) - up, s(78), s(44) - up], fill=SKINS); d.ellipse([s(55), s(22) - up, s(76), s(42) - up], fill=SKIN)
    d.chord([s(50), s(18) - up, s(76), s(44) - up], 120, 300, fill=P['hc'])
    return finish(im)

# ═════════════ props ═════════════
@functools.lru_cache(None)
def letter(scale=1.0, torn=False):
    w, h = int(30 * scale), int(44 * scale); im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.fontmode = '1'
    d.rectangle([0, 0, w - 1, h - 1], fill=(250, 250, 244)); d.rectangle([w - 4, 0, w - 1, h - 1], fill=(222, 222, 214))
    font = FJ12 if scale < 1.6 else FJ
    for k, c in enumerate('退職届'):
        cw = font.getlength(c); d.text(((w - cw) / 2 - 1, 4 * scale + k * (font.size + 1)), c, font=font, fill=(30, 26, 34))
    return finish(im, ol=(60, 56, 70))

@functools.lru_cache(None)
def desk(w=120):
    im = Image.new('RGBA', (w, 64), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([2, 16, w - 3, 26], fill=(176, 128, 84)); d.line([(2, 16), (w - 3, 16)], fill=(214, 166, 116)); d.rectangle([6, 26, w - 7, 63], fill=(140, 98, 64)); d.line([(w // 2, 28), (w // 2, 63)], fill=(110, 76, 50))
    for y in (36, 50): d.rectangle([w // 2 + 8, y, w // 2 + 16, y + 2], fill=(214, 180, 120))
    d.rectangle([w - 46, -10 + 10, w - 14, 14], fill=(40, 44, 56)); d.rectangle([w - 44, 2, w - 16, 12], fill=(90, 170, 230)); d.rectangle([w - 32, 14, w - 28, 16], fill=(40, 44, 56))
    for k in range(4): d.rectangle([10 + k, 4 - k * 3 + 6, 34 + k, 15 - k * 3], fill=(250, 250, 244), outline=(200, 200, 190))
    return finish(im, ol=(50, 34, 30))

def phone_scr(w, h, t, mode):
    """App screens. mode: 'app' (quit button), 'price', 'calls', 'incoming'"""
    im = vgrad(w, h, [(0, (252, 246, 236)), (1, (236, 228, 214))]); d = ImageDraw.Draw(im); d.fontmode = '1'
    if mode in ('app', 'price'):
        d.rectangle([0, 0, w, 26], fill=(232, 76, 60)); d.text(((w - FJ.getlength('退職代行')) / 2, 4), '退職代行', font=FJ, fill=(255, 255, 255))
        CT(im, 'RESIGNATION', 32, (120, 100, 90), ol=None, cx=w // 2); CT(im, 'AGENCY', 42, (120, 100, 90), ol=None, cx=w // 2)
        bx, by, r = w // 2, 92, 30; press = mode == 'app' and t > 0
        addglow(im, bx, by, 44, (255, 80, 60), .45 + .25 * math.sin(t * 6))
        d.ellipse([bx - r, by - r + 4, bx + r, by + r + 4], fill=(150, 30, 30)); dy = 3 if press else 0
        d.ellipse([bx - r, by - r + dy, bx + r, by + r + dy], fill=(226, 44, 44)); d.ellipse([bx - r + 6, by - r + 4 + dy, bx + r - 18, by - 4 + dy], fill=(255, 120, 110))
        d.text((bx - FJ.getlength('辞めます') / 2, by - 8 + dy), '辞めます', font=FJ, fill=(255, 255, 255))
        CT(im, 'QUIT FOR ME', by + r + 12, (60, 50, 60), ol=None, cx=w // 2)
        if mode == 'price':
            win(im, 8, h - 64, w - 16, 52, c1=(255, 236, 150), c2=(250, 196, 80)); CT(im, 'FULL-TIME', h - 56, (110, 60, 20), ol=None, cx=w // 2)
            CT(im, '¥22,000', h - 42, (40, 26, 20), F16, None, cx=w // 2)
    elif mode == 'calls':
        d.rectangle([0, 0, w, 22], fill=(40, 44, 60)); CT(im, 'MISSED CALLS', 7, (255, 255, 255), ol=None, cx=w // 2)
        n = int(clamp(t * 6, 1, 14))
        for k in range(min(n, 6)):
            y = 30 + k * 24; d.rounded_rectangle([6, y, w - 7, y + 20], 4, fill=(255, 255, 255), outline=(220, 210, 200))
            d.ellipse([10, y + 4, 22, y + 16], fill=(226, 60, 60)); T(im, 'BOSS', 28, y + 7, (40, 30, 40), ol=None); T(im, f'{9 + k}:0{k}', w - 46, y + 7, (150, 140, 140), ol=None)
        d.rounded_rectangle([w // 2 - 26, h - 34, w // 2 + 26, h - 14], 9, fill=(226, 60, 60)); CT(im, f'x{n}', h - 28, (255, 255, 255), ol=None, cx=w // 2)
    elif mode == 'incoming':
        im = vgrad(w, h, [(0, (40, 46, 90)), (1, (20, 20, 40))]); d = ImageDraw.Draw(im); d.fontmode = '1'
        CT(im, 'INCOMING CALL', 24, (200, 210, 255), ol=None, cx=w // 2)
        r = 24 + int(4 * math.sin(t * 10)); addglow(im, w // 2, 82, r + 14, (120, 220, 160), .5)
        d.ellipse([w // 2 - 22, 60, w // 2 + 22, 104], fill=(70, 190, 120)); d.text((w // 2 - FJ.getlength('代行') / 2, 74), '代行', font=FJ, fill=(255, 255, 255))
        CT(im, 'ANOTHER', 118, (255, 255, 255), ol=None, cx=w // 2); CT(im, 'RESIGNATION', 130, (255, 255, 255), ol=None, cx=w // 2); CT(im, 'AGENCY', 142, (255, 255, 255), ol=None, cx=w // 2)
        for k, c in enumerate(((226, 60, 60), (60, 200, 110))): d.ellipse([w // 2 - 50 + k * 70, h - 46, w // 2 - 20 + k * 70, h - 16], fill=c)
    return im

def phone(img, cx, cy, w, h, t, mode, tilt=0):
    dev = Image.new('RGBA', (w + 12, h + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(dev)
    d.rounded_rectangle([0, 0, w + 11, h + 29], 12, fill=(24, 24, 32)); d.rounded_rectangle([2, 2, w + 9, h + 27], 11, outline=(80, 84, 100))
    dev.alpha_composite(phone_scr(w, h, t, mode), (6, 15)); d.rounded_rectangle([w // 2 - 6, 5, w // 2 + 18, 9], 2, fill=(50, 50, 60))
    dev = finish(dev)
    if tilt: dev = dev.rotate(tilt, resample=Image.NEAREST, expand=True)
    addglow(img, cx, cy, int(max(w, h) * .75), (120, 160, 255), .25); put(img, dev, cx - dev.width // 2, cy - dev.height // 2)

def bubble(img, x, y, lines, tail=(0, 1), col=(255, 255, 255), tc=(30, 24, 40), font=F8, t0=None, t=None):
    if t0 is not None and t < t0: return
    k = eo(seg(t, t0, t0 + .15)) if t0 is not None else 1
    lh = font.size + 4; bw = max(tw(l, font) for l in lines) + 14; bh = lh * len(lines) + 10
    bx, by = int(x - bw / 2), int(y - bh - 6 * k + 6)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([bx - 1, by - 1, bx + bw, by + bh], 6, fill=INK); d.rounded_rectangle([bx, by, bx + bw - 1, by + bh - 1], 6, fill=col)
    tx = x + tail[0] * 12; d.polygon([(tx - 5, by + bh - 2), (tx + 5, by + bh - 2), (tx + tail[0] * 8, by + bh + 7)], fill=col)
    for i, l in enumerate(lines): T(img, l, bx + (bw - tw(l, font)) // 2, by + 6 + i * lh, tc, font, None)

def burst(img, cx, cy, r, t, col=(255, 230, 90), n=12):
    d = ImageDraw.Draw(img)
    for k in range(n):
        a = k / n * 6.283 + t * 2; rr = r * (1 + .25 * math.sin(t * 20 + k))
        d.line([(cx + math.cos(a) * r * .55, cy + math.sin(a) * r * .55), (cx + math.cos(a) * rr, cy + math.sin(a) * rr)], fill=col, width=2)

def shreds(img, cx, cy, u, seed=1):
    rng = np.random.default_rng(seed); d = ImageDraw.Draw(img)
    for k in range(26):
        vx, vy = rng.normal(0, 70), rng.uniform(-110, -30); g = 160
        x, y = cx + vx * u, cy + vy * u + .5 * g * u * u; r = rng.uniform(0, 6.28) + u * rng.uniform(-8, 8)
        w_, h_ = rng.integers(3, 7), rng.integers(4, 9); c, s_ = math.cos(r), math.sin(r)
        pts = [(x + c * a - s_ * b, y + s_ * a + c * b) for a, b in ((-w_ / 2, -h_ / 2), (w_ / 2, -h_ / 2), (w_ / 2, h_ / 2), (-w_ / 2, h_ / 2))]
        d.polygon(pts, fill=(250, 250, 244) if k % 3 else (222, 222, 214), outline=(90, 86, 100))

def tag(img, s_, cx, cy, sc=1.0, c1=(255, 236, 140), c2=(255, 180, 60), tc=(60, 30, 10), font=F16):
    if sc <= 0: return
    w, h = tw(s_, font) + 22, font.size + 14
    im = vgrad(w, h, [(0, c1), (1, c2)]); m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], 6, fill=255); im.putalpha(m)
    T(im, s_, 11, 7, tc, font, None); im = finish(im, ol=(70, 40, 20))
    if sc != 1: im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.NEAREST)
    put(img, im, cx - im.width // 2, cy - im.height // 2)

def pop(t, t0, d=.25): u = seg(t, t0, t0 + d); return 0 if t < t0 else (1 + .35 * math.sin(u * math.pi)) if u < 1 else 1

def momuri_sign(img, cx, cy, sc=1.0):
    w, h = tw('もう無理', FJ32) + 26, 46
    im = vgrad(w, h, [(0, (255, 170, 80)), (1, (236, 110, 40))]); m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], 8, fill=255); im.putalpha(m)
    d = ImageDraw.Draw(im); d.fontmode = '1'; d.text((14, 6), 'もう無理', font=FJ32, fill=(120, 40, 10)); d.text((13, 5), 'もう無理', font=FJ32, fill=(255, 255, 255))
    im = finish(finish(im, ol=(110, 40, 10)), ol=(255, 240, 220))
    if sc != 1: im = im.resize((int(im.width * sc), int(im.height * sc)), Image.NEAREST)
    put(img, im, cx - im.width // 2, cy - im.height // 2)

# ═════════════ backgrounds ═════════════
@functools.lru_cache(None)
def office(mode='night', momuri=False):
    img = vgrad(W, 300, [(0, (236, 228, 210)), (1, (214, 202, 180))]); full = Image.new('RGBA', (W, H)); full.paste(img, (0, 0)); img = full; d = ImageDraw.Draw(img)
    # ceiling lights
    for x in (30, 135, 240):
        d.rectangle([x - 26, 4, x + 26, 9], fill=(250, 252, 255)); addglow(img, x, 8, 34, (255, 255, 240), .4)
    # windows
    sky = [(0, (16, 18, 52)), (.6, (40, 34, 90)), (1, (110, 60, 110))] if mode == 'night' else [(0, (110, 170, 240)), (1, (200, 226, 250))] if mode == 'day' else [(0, (90, 120, 210)), (.55, (255, 160, 140)), (1, (255, 220, 160))]
    wn = vgrad(W - 20, 110, sky); img.alpha_composite(wn, (10, 26)); rng = np.random.default_rng(3)
    x = 10
    while x < W - 10:
        bw_ = int(rng.integers(14, 30)); bh = int(rng.integers(30, 90)); col = (30, 30, 66) if mode == 'night' else (150, 170, 200) if mode == 'day' else (120, 100, 150)
        d.rectangle([x, 136 - bh, min(x + bw_, W - 10), 136], fill=col)
        for wy in range(136 - bh + 4, 132, 6):
            for wx in range(x + 3, min(x + bw_, W - 10) - 2, 5):
                if rng.random() < (.35 if mode == 'night' else .15): d.rectangle([wx, wy, wx + 1, wy + 2], fill=(255, 214, 130) if mode == 'night' else (230, 240, 255))
        x += bw_ + 2
    for mx_ in range(10, W, 64): d.rectangle([mx_ - 2, 26, mx_ + 2, 136], fill=(200, 196, 190))
    d.rectangle([6, 22, W - 7, 26], fill=(250, 248, 240)); d.rectangle([6, 136, W - 7, 142], fill=(250, 248, 240)); d.line([(6, 142), (W - 7, 142)], fill=(170, 160, 150))
    if momuri: momuri_sign(img, W // 2, 172)
    else:
        d.rectangle([20, 154, 92, 196], fill=(170, 140, 100)); d.rectangle([23, 157, 89, 193], fill=(214, 186, 140))
        for k, c in enumerate(((255, 250, 200), (220, 240, 255), (255, 220, 230), (230, 255, 220))): d.rectangle([28 + (k % 2) * 30, 161 + (k // 2) * 16, 50 + (k % 2) * 30, 174 + (k // 2) * 16], fill=c)
        d.rectangle([180, 160, 250, 196], fill=(60, 110, 180)); d.ellipse([207, 167, 223, 183], fill=(250, 250, 255))
    # cubicles
    d.rectangle([0, 226, W, 300], fill=(150, 160, 176)); d.rectangle([0, 222, W, 228], fill=(196, 204, 216))
    for x in range(-10, W, 66): d.rectangle([x, 226, x + 3, 300], fill=(120, 128, 146))
    for x in (30, 120, 210): d.rectangle([x, 204, x + 30, 222], fill=(40, 44, 56)); d.rectangle([x + 2, 206, x + 28, 218], fill=(80, 150, 210) if mode != 'night' else (70, 120, 200))
    # floor
    fl = vgrad(W, 180, [(0, (176, 180, 186)), (1, (214, 216, 220))]); img.alpha_composite(fl, (0, 300)); d.line([(0, 300), (W, 300)], fill=(120, 124, 134))
    y, g = 304, 4
    while y < H: d.line([(0, y), (W, y)], fill=(160, 164, 172)); y += g; g += 3
    for xx in range(-400, W + 400, 34): d.line([(W / 2 + (xx - W / 2) * .3, 300), (xx, H)], fill=(160, 164, 172))
    return img

@functools.lru_cache(None)
def street(mode='night'):
    sky = {'night': [(0, (10, 8, 36)), (.5, (40, 26, 80)), (1, (150, 70, 120))], 'day': [(0, (90, 160, 240)), (1, (220, 236, 252))],
           'dawn': [(0, (60, 80, 170)), (.5, (240, 150, 150)), (1, (255, 220, 160))]}[mode]
    img = vgrad(W, H, sky); d = ImageDraw.Draw(img); d.fontmode = '1'
    if mode == 'night':
        rng = np.random.default_rng(9)
        for _ in range(60): d.point((int(rng.integers(0, W)), int(rng.integers(0, 160))), fill=(220, 220, 255))
    if mode == 'dawn': addglow(img, W // 2, 250, 90, (255, 240, 200), .9, 1.4)
    # road
    d.polygon([(W / 2 - 14, 250), (W / 2 + 14, 250), (W + 60, H), (-60, H)], fill=(70, 70, 84) if mode == 'night' else (120, 120, 130))
    for k in range(8): y0 = 256 + k * k * 3.2; d.polygon([(W / 2 - 1 - k * .4, y0), (W / 2 + 1 + k * .4, y0), (W / 2 + 2 + k * .8, y0 + 2 + k * 1.5), (W / 2 - 2 - k * .8, y0 + 2 + k * 1.5)], fill=(240, 240, 230))
    # building rows both sides with perspective
    walls = [(90, 62, 90), (70, 80, 110), (120, 70, 70), (90, 90, 120), (140, 100, 70)] if mode == 'night' else [(230, 200, 170), (200, 210, 230), (240, 170, 150), (220, 220, 200), (250, 220, 180)]
    NE = [(255, 70, 160), (60, 230, 255), (255, 214, 80), (120, 255, 150)]
    for side in (-1, 1):
        for k in range(6, -1, -1):
            z = 1 / (1 + k * .55); xn = W / 2 + side * (16 + 118 * z); xf = W / 2 + side * (16 + 118 / (1 + (k + 1) * .55))
            top = 250 - 230 * z; bot = 250 + 230 * z * .99; col = walls[(k + (side > 0) * 2) % len(walls)]
            d.polygon([(xn, top), (xf, 250 - 230 / (1 + (k + 1) * .55)), (xf, 250 + 230 / (1 + (k + 1) * .55) * .5), (xn, bot * .5 + 125)], fill=col)
            if k < 4:
                sx = xn - side * 10 * z; sh_ = 70 * z; c = NE[k % 4]
                d.rectangle([min(sx, sx - side * 12 * z), top + 20 * z, max(sx, sx - side * 12 * z), top + 20 * z + sh_], fill=(20, 14, 30) if mode == 'night' else (250, 250, 250), outline=c)
                if mode == 'night': addglow(img, int(sx - side * 6 * z), int(top + 20 * z + sh_ / 2), int(18 * z) + 4, c, .35)
    # poles + wires
    for side in (-1, 1):
        px = W / 2 + side * 120; d.rectangle([px - 3, 40, px + 2, 380], fill=(40, 36, 46)); d.rectangle([px - 14, 60, px + 13, 63], fill=(40, 36, 46))
    for k in range(3): d.line([(0, 70 + k * 8), (W / 2, 96 + k * 6), (W, 70 + k * 8)], fill=(30, 26, 40))
    # sidewalk
    d.polygon([(-60, H), (W / 2 - 14, 250), (W / 2 - 30, 250), (-60, 380)], fill=(130, 126, 140) if mode != 'night' else (60, 56, 76))
    d.polygon([(W + 60, H), (W / 2 + 14, 250), (W / 2 + 30, 250), (W + 60, 380)], fill=(130, 126, 140) if mode != 'night' else (60, 56, 76))
    return img

@functools.lru_cache(None)
def temple():
    img = vgrad(W, H, [(0, (250, 180, 120)), (.45, (255, 214, 170)), (.6, (200, 220, 200)), (1, (160, 180, 150))]); d = ImageDraw.Draw(img)
    addglow(img, 200, 120, 60, (255, 240, 210), .7, 1.4); d.ellipse([186, 106, 214, 134], fill=(255, 246, 220))
    for x, h_ in ((0, 120), (60, 150), (200, 140), (240, 110)): d.ellipse([x - 50, 300 - h_, x + 50, 300 + 40], fill=(70, 120, 80)); d.ellipse([x - 40, 300 - h_ + 8, x + 30, 300], fill=(90, 150, 90))
    d.rectangle([0, 290, W, H], fill=(170, 160, 140)); d.polygon([(W / 2 - 30, 290), (W / 2 + 30, 290), (W / 2 + 90, H), (W / 2 - 90, H)], fill=(206, 196, 176))
    for y in range(300, H, 14): d.line([(W / 2 - 30 - (y - 290) * .3, y), (W / 2 + 30 + (y - 290) * .3, y)], fill=(180, 170, 150))
    # torii
    R, RS, BK = (226, 56, 40), (170, 30, 24), (30, 24, 30)
    for x in (52, 210): d.rectangle([x, 96, x + 12, 300], fill=R); d.rectangle([x + 9, 96, x + 12, 300], fill=RS); d.rectangle([x - 3, 286, x + 15, 300], fill=BK)
    d.polygon([(14, 70), (W - 14, 70), (W - 4, 60), (4, 60)], fill=BK); d.rectangle([22, 70, W - 22, 84], fill=R); d.line([(22, 84), (W - 22, 84)], fill=RS, width=2)
    d.rectangle([36, 104, W - 36, 114], fill=R); d.rectangle([W // 2 - 10, 84, W // 2 + 10, 104], fill=R); d.rectangle([W // 2 - 7, 87, W // 2 + 7, 101], fill=(40, 30, 30))
    for x in (22, 236):
        d.rectangle([x, 320, x + 14, 330], fill=(140, 136, 130)); d.rectangle([x + 3, 300, x + 11, 320], fill=(170, 166, 158)); d.polygon([(x - 4, 300), (x + 18, 300), (x + 7, 290)], fill=(140, 136, 130))
    return img

@functools.lru_cache(None)
def home():
    img = vgrad(W, H, [(0, (54, 44, 80)), (1, (80, 62, 96))]); d = ImageDraw.Draw(img)
    win_ = vgrad(110, 120, [(0, (230, 170, 120)), (1, (255, 226, 180))]); img.alpha_composite(win_, (140, 60))
    addglow(img, 200, 120, 70, (255, 220, 170), .5); d.rectangle([136, 56, 254, 184], outline=(240, 230, 220), width=4); d.line([(195, 56), (195, 184)], fill=(240, 230, 220), width=3)
    d.rectangle([0, 300, W, H], fill=(120, 86, 70)); [d.line([(0, y), (W, y)], fill=(100, 70, 58)) for y in range(306, H, 12)]
    d.rounded_rectangle([10, 300, 160, 360], 8, fill=(80, 110, 170)); d.rounded_rectangle([10, 288, 70, 312], 8, fill=(240, 240, 250))
    d.rectangle([200, 260, 250, 300], fill=(150, 100, 70)); d.ellipse([214, 232, 236, 262], fill=(255, 220, 150)); addglow(img, 225, 245, 26, (255, 220, 150), .6)
    return img

@functools.lru_cache(None)
def park():
    img = vgrad(W, H, [(0, (110, 180, 246)), (1, (220, 240, 252))]); d = ImageDraw.Draw(img)
    for x in (40, 200): d.rectangle([x - 4, 160, x + 4, 300], fill=(110, 80, 60)); d.ellipse([x - 54, 70, x + 54, 190], fill=(250, 180, 200)); d.ellipse([x - 40, 80, x + 30, 160], fill=(255, 214, 226))
    d.rectangle([0, 290, W, H], fill=(110, 180, 90)); [d.point((int(hsh(k, 1) * W), int(300 + hsh(k, 2) * 180)), fill=(80, 150, 70)) for k in range(200)]
    for k in range(18): d.ellipse([int(hsh(k, 7) * W), int(296 + hsh(k, 8) * 170), int(hsh(k, 7) * W) + 3, int(296 + hsh(k, 8) * 170) + 2], fill=(255, 200, 220))
    return img

def skyline(t):
    img = vgrad(W, H, [(0, (8, 6, 30)), (.5, (36, 24, 80)), (.85, (180, 80, 130)), (1, (60, 26, 70))]); d = ImageDraw.Draw(img); rng = np.random.default_rng(5)
    for _ in range(70): d.point((int(rng.integers(0, W)), int(rng.integers(0, 200))), fill=(230, 230, 255))
    x = -6
    while x < W:
        w_ = int(rng.integers(14, 40)); h_ = int(rng.integers(120, 300)); top = H - h_; c = (34, 26, 70) if rng.random() < .5 else (54, 40, 96)
        d.rectangle([x, top, x + w_, H], fill=c)
        for wy in range(top + 5, H - 4, 6):
            for wx in range(x + 3, x + w_ - 3, 5):
                if rng.random() < .3: d.rectangle([wx, wy, wx + 1, wy + 2], fill=(255, 214, 130) if rng.random() < .85 else (140, 220, 255))
        x += w_ + 2
    tx = 196
    for y in range(90, 300):
        hw = int(3 + (y - 90) * .09); d.point((tx - hw, y), fill=(255, 120, 80)); d.point((tx + hw, y), fill=(255, 120, 80))
        if y % 8 == 0: d.line([(tx - hw, y), (tx + hw, y)], fill=(230, 90, 60))
    d.rectangle([tx - 9, 150, tx + 9, 156], fill=(255, 220, 200)); d.line([(tx, 60), (tx, 90)], fill=(255, 120, 80))
    addglow(img, tx, 62, 6, (255, 60, 60), .9 if int(t * 2) % 2 else .3)
    return img

def floor_shadow(img, cx, y, w=40):
    sh = Image.new('RGBA', (w, 8), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([0, 0, w - 1, 7], fill=(0, 0, 0, 70)); put(img, sh, int(cx - w / 2), int(y - 4))
def stand(img, sp, cx, feet, sh=True):
    if sh: floor_shadow(img, cx, feet, int(sp.width * .8))
    put(img, sp, cx - sp.width // 2, feet - sp.height + 2)

# ═════════════ e-ticket story ═════════════
KINDS.update({
    'irving': dict(suit=(84, 128, 204), hair='fade', hc=(26, 20, 22), tie=None, shirt=None, casual=True, beard=True, collar=True, bag=True, short=True, earbud=True),
    'traveler': dict(suit=(40, 150, 170), hair='long', hc=(44, 30, 26), tie=None, shirt=None, casual=True),
    'dev': dict(suit=(60, 64, 90), hair='side', hc=(30, 24, 30), tie=None, shirt=None, casual=True, glasses=True),
})
FT = 370; HAND = 58
LOGO_S = Image.open(os.path.join(HERE, 'logo_104.png')).convert('RGBA'); LOGO_L = Image.open(os.path.join(HERE, 'logo_200.png')).convert('RGBA')
FIELDS = [('NAME', 'JUAN PEREZ'), ('PASSPORT', 'RD1234567'), ('FLIGHT', 'AB 123'), ('ADDRESS', 'SANTO DOMINGO')]

def form_scr(w, h, filled, focus=-1, t=0, checks=False, typing=None):
    """filled: how many fields have values (float allows partial typing of the next)."""
    im = Image.new('RGBA', (w, h), (250, 250, 252, 255)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, 36], fill=(255, 255, 255)); put(im, LOGO_S, (w - LOGO_S.width) // 2, 4); d.line([(0, 36), (w, 36)], fill=(206, 32, 52), width=2)
    for i, (lab, val) in enumerate(FIELDS):
        y = 44 + i * 34; T(im, lab, 6, y, (90, 96, 120), F8, None)
        box = [5, y + 10, w - 6, y + 26]; foc = i == focus
        d.rectangle(box, fill=(255, 255, 255), outline=(0, 45, 128) if foc else (190, 196, 210), width=2 if foc else 1)
        n = len(val) if i < int(filled) else int(len(val) * (filled - int(filled))) if i == int(filled) else 0
        txt = val[:n]; T(im, txt, 9, y + 14, (30, 30, 40), F8, None)
        if foc and int(t * 3) % 2 == 0: d.line([(10 + tw(txt), y + 13), (10 + tw(txt), y + 22)], fill=(0, 45, 128), width=1)
        if checks and n == len(val): d.line([(w - 18, y + 18), (w - 14, y + 22), (w - 9, y + 13)], fill=(40, 170, 80), width=2)
    d.rounded_rectangle([12, h - 26, w - 13, h - 8], 4, fill=(0, 45, 128)); CT(im, 'SUBMIT', h - 21, (255, 255, 255), F8, None, cx=w // 2)
    return im

def reconnect_over(im, t, k=1.0):
    ov = Image.new('RGBA', im.size, (10, 14, 40, int(170 * k))); im = im.copy(); im.alpha_composite(ov); d = ImageDraw.Draw(im)
    cx, cy = im.width // 2, im.height // 2 - 10
    for j in range(8):
        a = j / 8 * 6.283 + t * 6; c = int(255 * ((j + int(t * 8)) % 8) / 8)
        d.ellipse([cx + math.cos(a) * 14 - 3, cy + math.sin(a) * 14 - 3, cx + math.cos(a) * 14 + 3, cy + math.sin(a) * 14 + 3], fill=(c, c, 255))
    CT(im, 'RECONNECTING', cy + 26, (255, 255, 255), F8, None, cx=cx); CT(im, '.' * (1 + int(t * 3) % 3), cy + 38, (255, 255, 255), F8, None, cx=cx)
    return im

def chat_scr(w, h, t):
    im = Image.new('RGBA', (w, h), (236, 229, 220, 255)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, 28], fill=(30, 120, 100)); T(im, 'CHAT', 10, 10, (255, 255, 255), F8, None)
    for i, (txt, mine) in enumerate((('My flight?', True), ('AB 123', False), ('Thanks!', True))):
        if t < i * .5: continue
        bw = tw(txt) + 12; x = w - bw - 6 if mine else 6; y = 40 + i * 26
        d.rounded_rectangle([x, y, x + bw, y + 18], 5, fill=(214, 248, 196) if mine else (255, 255, 255)); T(im, txt, x + 6, y + 5, (30, 30, 40), F8, None)
    return im

def device(img, cx, cy, scr, tilt=0, glowc=(120, 160, 255)):
    w, h = scr.size; dev = Image.new('RGBA', (w + 12, h + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(dev)
    d.rounded_rectangle([0, 0, w + 11, h + 29], 12, fill=(24, 24, 32)); d.rounded_rectangle([2, 2, w + 9, h + 27], 11, outline=(80, 84, 100))
    dev.alpha_composite(scr, (6, 15)); d.rounded_rectangle([w // 2 - 6, 5, w // 2 + 18, 9], 2, fill=(50, 50, 60)); dev = finish(dev)
    if tilt: dev = dev.rotate(tilt, resample=Image.NEAREST, expand=True)
    addglow(img, cx, cy, int(max(w, h) * .7), glowc, .22); put(img, dev, cx - dev.width // 2, cy - dev.height // 2)

@functools.lru_cache(None)
def airport():
    img = vgrad(W, H, [(0, (226, 232, 240)), (1, (200, 208, 220))]); d = ImageDraw.Draw(img)
    sky = vgrad(W - 16, 150, [(0, (90, 160, 236)), (1, (190, 222, 250))]); img.alpha_composite(sky, (8, 40))
    d.rectangle([8, 168, W - 8, 190], fill=(120, 130, 140)); d.line([(8, 180), (W - 8, 180)], fill=(240, 240, 200))
    # parked plane
    d.ellipse([60, 120, 230, 160], fill=(250, 250, 252)); d.polygon([(200, 126), (240, 96), (250, 96), (226, 134)], fill=(0, 45, 128)); d.rectangle([90, 150, 190, 156], fill=(206, 32, 52))
    for x in range(80, 200, 10): d.ellipse([x, 132, x + 5, 137], fill=(90, 150, 220))
    d.polygon([(110, 148), (150, 148), (130, 170)], fill=(220, 224, 232))
    for x in range(8, W, 64): d.rectangle([x - 2, 40, x + 2, 190], fill=(150, 156, 170))
    d.rectangle([0, 34, W, 40], fill=(150, 156, 170)); d.rectangle([0, 190, W, 196], fill=(150, 156, 170))
    d.line([(186, 34), (186, 46)], fill=(60, 60, 70), width=2); d.line([(240, 34), (240, 46)], fill=(60, 60, 70), width=2)
    d.rectangle([152, 46, 262, 86], fill=(24, 26, 36)); T(img, 'DEPARTURES', 160, 52, (255, 200, 60), F8, None)
    for k in range(2): T(img, ['AB 123  A4', 'CD 456  B2'][k], 160, 64 + k * 10, (250, 250, 250), F8, None)
    d.rectangle([0, 262, W, 300], fill=(190, 198, 210)); d.rectangle([0, 300, W, H], fill=(214, 218, 226))
    y, g = 304, 4
    while y < H: d.line([(0, y), (W, y)], fill=(196, 200, 210)); y += g; g += 3
    for x in range(8, 140, 26): d.rounded_rectangle([x, 270, x + 22, 290], 4, fill=(40, 90, 150))
    return img

@functools.lru_cache(None)
def server_spr():
    im = Image.new('RGBA', (56, 90), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, 55, 89], 4, fill=(54, 60, 80))
    for k in range(5):
        y = 6 + k * 16; d.rectangle([5, y, 50, y + 11], fill=(30, 34, 48)); d.ellipse([8, y + 3, 13, y + 8], fill=(80, 230, 120)); d.rectangle([18, y + 4, 44, y + 6], fill=(90, 100, 130))
    return finish(im)

@functools.lru_cache(None)
def hand_phone(state='ok'):
    im = Image.new('RGBA', (14, 22), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, 13, 21], 3, fill=(24, 24, 32))
    d.rectangle([2, 3, 11, 18], fill=(250, 250, 252) if state == 'ok' else (255, 200, 80) if state == 'spin' else (60, 64, 80)); d.rectangle([2, 3, 11, 5], fill=(0, 45, 128) if state == 'ok' else (60, 64, 80))
    return finish(im)

@functools.lru_cache(None)
def mini_phone(state='ok'):
    im = Image.new('RGBA', (36, 64), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, 35, 63], 6, fill=(24, 24, 32))
    d.rectangle([3, 7, 32, 55], fill=(250, 250, 252) if state != 'off' else (60, 64, 80)); put(im, LOGO_S.resize((28, 8), Image.BOX), 4, 9) if state != 'off' else None
    if state == 'ok':
        for k in range(3): d.rectangle([6, 22 + k * 10, 29, 27 + k * 10], outline=(150, 160, 190))
    return finish(im)

def link(img, x0, x1, y, t, state='ok'):
    d = ImageDraw.Draw(img)
    if state == 'ok':
        d.line([(x0, y), (x1, y)], fill=(80, 220, 255), width=3); addglow(img, (x0 + x1) // 2, y, 30, (80, 220, 255), .25)
        for k in range(4):
            u = (t * .8 + k / 4) % 1; d.rectangle([x0 + (x1 - x0) * u - 3, y - 7, x0 + (x1 - x0) * u + 3, y - 3], fill=(255, 230, 80))
            u2 = (t * .8 + k / 4 + .5) % 1; d.rectangle([x1 - (x1 - x0) * u2 - 3, y + 3, x1 - (x1 - x0) * u2 + 3, y + 7], fill=(160, 255, 160))
    elif state == 'broken':
        m = (x0 + x1) // 2; d.line([(x0, y), (m - 14, y + 4)], fill=(120, 130, 150), width=3); d.line([(m + 14, y - 4), (x1, y)], fill=(120, 130, 150), width=3)
        d.line([(m - 9, y - 9), (m + 9, y + 9)], fill=(226, 40, 40), width=4); d.line([(m + 9, y - 9), (m - 9, y + 9)], fill=(226, 40, 40), width=4)
    else:  # reconnecting: dashes marching
        for x in range(x0, x1, 10):
            if (x // 10 + int(t * 8)) % 2: d.line([(x, y), (x + 6, y)], fill=(255, 200, 80), width=3)

def chip(img, s_, cx, cy, a=1.0, col=(255, 255, 255)):
    if a <= 0: return
    w, h = tw(s_) + 10, 14; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle([0, 0, w - 1, h - 1], 5, fill=col + (255,), outline=INK)
    T(im, s_, 5, 3, (30, 30, 40), F8, None)
    if a < 1: im = Image.fromarray((np.array(im) * [1, 1, 1, a]).astype(np.uint8), 'RGBA')
    put(img, im, cx - w // 2, cy - h // 2)

@functools.lru_cache(None)
def bug_spr(f=0):
    im = Image.new('RGBA', (26, 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k in range(3):
        o = 2 if (k + f) % 2 else 0; d.line([(8 + k * 5, 10), (4 + k * 5, 19 - o)], fill=(30, 20, 20), width=2); d.line([(8 + k * 5, 10), (4 + k * 5, 1 + o)], fill=(30, 20, 20), width=2)
    d.ellipse([4, 4, 22, 16], fill=(60, 170, 70)); d.line([(13, 4), (13, 16)], fill=(30, 90, 40)); d.ellipse([19, 6, 26, 14], fill=(40, 40, 40)); d.point((23, 8), fill=(255, 255, 255))
    return finish(im)

def S1(t):
    img = airport().copy(); stand(img, guy('irving', 'hold', 'neutral'), 50, FT); put(img, hand_phone(), 43, 296)
    d = ImageDraw.Draw(img); d.rounded_rectangle([70, FT - 44, 92, FT - 4], 3, fill=(206, 32, 52)); d.line([(81, FT - 44), (81, FT - 56)], fill=(60, 60, 70), width=2)
    filled = clamp((t - .4) / 1.6, 0, 1) * 2
    device(img, 160, 186, form_scr(116, 200, filled, focus=int(min(filled, 1.99)), t=t))
    return img, 336

def S2(t):
    c1 = ch(2, 1); img = airport().copy(); stand(img, guy('irving', 'hold', 'neutral' if t < c1 else 'happy'), 50, FT); put(img, hand_phone(), 43, 296)
    if t < c1:
        device(img, 160, 186, form_scr(116, 200, 2, focus=2, t=t)); tag(img, '?', 210, 140, pop(t, LN[2]['a'] + .4), font=F24)
    else:
        u = eo(seg(t, c1, c1 + .35)); scr = form_scr(116, 200, 2, focus=2, t=t); ch_ = chat_scr(116, 200, t - c1 - .3)
        comb = Image.new('RGBA', (116, 200)); comb.alpha_composite(scr, (int(-116 * u), 0)); comb.alpha_composite(ch_, (int(116 * (1 - u)), 0))
        device(img, 160, 186, comb, glowc=(120, 230, 160))
    return img, 336

def S3(t):
    c1, c2, c3 = ch(3, 1), ch(3, 2), ch(3, 3); img = airport().copy()
    stand(img, guy('irving', 'hold', 'neutral' if t < c2 else 'shock'), 50, FT); put(img, hand_phone('ok' if t < c1 or t >= c2 else 'spin'), 43, 296)
    if t < c1:
        u = eo(seg(t, LN[3]['a'], LN[3]['a'] + .35)); comb = Image.new('RGBA', (116, 200)); comb.alpha_composite(chat_scr(116, 200, 9), (int(116 * u), 0)); comb.alpha_composite(form_scr(116, 200, 2, 2, t), (int(-116 * (1 - u)), 0)); device(img, 160, 186, comb)
    elif t < c2: device(img, 160, 186, reconnect_over(form_scr(116, 200, 2, 2, t), t, seg(t, c1, c1 + .2)), glowc=(255, 200, 80))
    else:
        device(img, 160, 186, form_scr(116, 200, 0, 0, t), glowc=(255, 120, 120))
        if t >= c3: tag(img, 'START OVER', 160, 78, pop(t, c3), c1=(255, 120, 120), c2=(220, 40, 40), tc=(255, 255, 255))
    return img, 336

def S4(t):
    c1 = ch(4, 1); img = vgrad(W, H, [(0, (232, 238, 248)), (1, (200, 212, 232))]); d = ImageDraw.Draw(img)
    card = Image.new('RGBA', (224, 76), (255, 255, 255, 255)); put(card, LOGO_L, 12, 10); put(img, finish(card, ol=(0, 45, 128)), W // 2 - 112, 64)
    if t < c1 + .6: tag(img, 'WHY?', W // 2, 166, pop(t, LN[4]['a'] + .2), c1=(255, 255, 255), c2=(220, 226, 240), tc=(0, 45, 128))
    else: tag(img, 'WEBSOCKET', W // 2, 166, pop(t, c1 + .6), c1=(120, 230, 255), c2=(40, 150, 220), tc=(10, 30, 70), font=F16)
    stand(img, guy('irving', 'stand', 'neutral' if t < c1 else 'shock'), 124, FT)
    return img, 206

def diagram(img, t, state, label=None):
    put(img, mini_phone('ok' if state != 'off' else 'off'), 40, 188); put(img, server_spr(), 168, 172)
    CT(img, 'YOUR PHONE', 262, (40, 40, 60), F8, None, cx=58); CT(img, 'SERVER', 272, (40, 40, 60), F8, None, cx=196)
    link(img, 80, 166, 220, t, state)

def S5(t):
    c1 = ch(5, 1); img = vgrad(W, H, [(0, (236, 242, 250)), (1, (206, 218, 236))]); diagram(img, t, 'ok')
    d = ImageDraw.Draw(img)   # handset icon = "a call"
    hx, hy = 132, 150; d.rounded_rectangle([hx - 16, hy - 6, hx + 16, hy + 2], 4, fill=(40, 170, 90)); d.rectangle([hx - 16, hy - 6, hx - 10, hy + 8], fill=(40, 170, 90)); d.rectangle([hx + 10, hy - 6, hx + 16, hy + 8], fill=(40, 170, 90))
    tag(img, 'OPEN CALL', W // 2, 110, pop(t, LN[5]['a'] + .6), font=F8)
    if t >= c1:
        tag(img, 'LIVE', W // 2, 316, pop(t, c1), c1=(255, 255, 255), c2=(230, 230, 236), tc=(206, 32, 52))
        if int(t * 2) % 2: d.ellipse([86, 310, 94, 318], fill=(226, 40, 40))
    return img, 72

def S6(t):
    c1, c2 = ch(6, 1), ch(6, 2); img = vgrad(W, H, [(0, (236, 242, 250)), (1, (206, 218, 236))])
    if t < c1:
        diagram(img, t, 'ok'); u = eo(seg(t, LN[6]['a'] + .3, c1))
        k_ = .5 - .3 * u; sp = form_scr(116, 200, 2, 2, t).resize((int(116 * k_), int(200 * k_)), Image.BOX); put(img, finish(sp), 126 - sp.width // 2, 322 + int(20 * u) - sp.height // 2)
        tag(img, 'YOU SWITCH APPS', W // 2, 124, pop(t, LN[6]['a'] + .3), font=F8)
        return img, 72
    state = 'ok' if t < c2 else 'broken'; diagram(img, t, state); d = ImageDraw.Draw(img)
    d.rectangle([44, 150, 52, 176], fill=(40, 40, 60)); d.rectangle([60, 150, 68, 176], fill=(40, 40, 60))            # pause
    d.rectangle([92, 156, 116, 170], outline=(40, 40, 60), width=2); d.rectangle([116, 160, 119, 166], fill=(40, 40, 60)); d.rectangle([95, 159, 101, 167], fill=(226, 60, 60))   # battery
    tag(img, 'PAUSED', 64, 128, pop(t, c1 + .2), font=F8)
    if t >= c2: tag(img, 'DISCONNECTED', W // 2, 316, pop(t, c2), c1=(255, 120, 120), c2=(220, 40, 40), tc=(255, 255, 255))
    return img, 72

def S7(t):
    c1, c2 = ch(7, 1), ch(7, 2); img = vgrad(W, H, [(0, (236, 242, 250)), (1, (206, 218, 236))]); u = t - c1
    diagram(img, t, 'reconnect' if t < c1 + .8 else 'ok')
    if t < c1: tag(img, 'RECONNECTING', W // 2, 316, pop(t, LN[7]['a'] + .2), c1=(255, 236, 150), c2=(250, 190, 70))
    else:
        for k, (lab, _) in enumerate(FIELDS[:3]):
            a = 1 - clamp((u - 1.0 - k * .25) / .4); chip(img, lab, 112 + k * 18, 196 - k * 22, a)
            if 0 < a < 1: sparkle(img, 112 + k * 18, 196 - k * 22, a)
    if t >= c2:
        d = ImageDraw.Draw(img); d.rectangle([20, 300, 130, 350], fill=(255, 255, 255), outline=(40, 40, 60), width=2); T(img, 'SAVED ON', 26, 306, (90, 96, 120), F8, None); T(img, 'YOUR PHONE:', 26, 318, (90, 96, 120), F8, None)
        T(img, 'EMPTY', 46, 332, (220, 40, 40), F8, None)
    return img, 72

def S8(t):
    c1, c2 = ch(8, 1), ch(8, 2); img = vgrad(W, H, [(0, (40, 34, 70)), (1, (24, 20, 44))])
    device(img, 135, 190, form_scr(116, 200, 0, 0, t), glowc=(255, 120, 120))
    bx = int(60 + ((t - LN[8]['a']) * 30) % 150); put(img, bug_spr(int(t * 8) % 2), bx, 222 + int(math.sin(t * 3) * 20))
    tag(img, 'BUG', 135, 64, pop(t, LN[8]['a']), c1=(150, 255, 150), c2=(60, 180, 80), tc=(10, 50, 20), font=F16)
    if t >= c1: tag(img, 'STATE NOT SAVED', 135, 318, pop(t, c1), font=F8)
    return img, 346

def S9(t):
    c1, c2 = ch(9, 1), ch(9, 2); img = office('night').copy()
    stand(img, guy('dev', 'stand', 'neutral' if t < c2 else 'happy'), 60, FT, False); put(img, desk(120), 0, FT - 26)
    code = Image.new('RGBA', (156, 92), (24, 26, 40, 255)); cd = ImageDraw.Draw(code); cd.rectangle([0, 0, 155, 12], fill=(50, 54, 80))
    for k, c in enumerate(((255, 90, 90), (255, 200, 60), (90, 220, 120))): cd.ellipse([4 + k * 9, 3, 10 + k * 9, 9], fill=c)
    lines = [('// save as you', (120, 130, 160)), ('// type', (120, 130, 160)), ("localStorage", (120, 200, 255)), (" .setItem(", (255, 200, 90)), ("  'eticket',", (160, 230, 140)), ("  data)", (230, 230, 240))]
    n = int(clamp((t - c1) * 9, 0, len(lines))) if t >= c1 else 0
    for k, (s_, c) in enumerate(lines[:n]): T(code, s_, 6, 16 + k * 12, c, F8, None)
    if t < c1: T(code, 'THE FIX', 6, 40, (255, 236, 150), F8, None)
    put(img, finish(code, ol=(10, 10, 20)), 57, 60)
    if t >= c2: device(img, 178, 292, form_scr(116, 200, 4, -1, t, checks=True).resize((70, 120), Image.NEAREST), glowc=(120, 255, 160)); tag(img, 'RESTORED', 178, 206, pop(t, c2 + .4), c1=(170, 255, 170), c2=(70, 200, 110), tc=(10, 60, 20), font=F8)
    return img, 166

def S10(t):
    c1 = ch(10, 1); img = airport().copy(); stand(img, guy('irving', 'stand', 'happy'), 50, FT)
    card = Image.new('RGBA', (150, 120), (255, 255, 255, 255)); cd = ImageDraw.Draw(card); T(card, 'BEFORE YOU START', 8, 8, (0, 45, 128), F8, None)
    base = LN[10]['a'] + .4
    for k, lab in enumerate(('PASSPORT', 'FLIGHT', 'ADDRESS')):
        y = 30 + k * 26; cd.rectangle([10, y, 24, y + 14], outline=(40, 40, 60), width=2); T(card, lab, 32, y + 4, (30, 30, 40), F8, None)
        if t > base + k * .9: cd.line([(12, y + 7), (16, y + 12), (23, y + 2)], fill=(40, 170, 80), width=3)
    if t < c1: put(img, finish(card, ol=(0, 45, 128)), 104, 66)
    else:
        d = ImageDraw.Draw(img); cx_, cy_ = 170, 140; d.rounded_rectangle([cx_ - 18, cy_ - 18, cx_ + 18, cy_ + 18], 8, fill=(30, 120, 100)); T(img, 'APP', cx_ - 12, cy_ - 4, (255, 255, 255), F8, None)
        d.ellipse([cx_ - 26, cy_ - 26, cx_ + 26, cy_ + 26], outline=(226, 40, 40), width=4); d.line([(cx_ - 18, cy_ - 18), (cx_ + 18, cy_ + 18)], fill=(226, 40, 40), width=4)
        tag(img, 'DON\'T SWITCH APPS', 128, 316, pop(t, c1 + .2), c1=(255, 120, 120), c2=(220, 40, 40), tc=(255, 255, 255), font=F8)
    return img, 206

def S11(t):
    img = airport().copy(); u = t - LN[11]['a']
    stand(img, guy('irving', 'handup', 'happy'), 124, FT)
    tag(img, 'HAPPEN TO YOU?', W // 2, 112, pop(t, LN[11]['a'] + .1), c1=(255, 255, 255), c2=(220, 226, 240), tc=(0, 45, 128))
    if u > 1.2:
        d = ImageDraw.Draw(img); cx_, cy_ = 194, 262; d.ellipse([cx_ - 18, cy_ - 14, cx_ + 18, cy_ + 14], fill=(255, 255, 255), outline=INK, width=2); d.polygon([(cx_ - 8, cy_ + 10), (cx_ - 16, cy_ + 22), (cx_, cy_ + 12)], fill=(255, 255, 255))
        for k in range(3): d.ellipse([cx_ - 10 + k * 9, cy_ - 2, cx_ - 6 + k * 9, cy_ + 2], fill=(60, 60, 80))
    if u > .6: ImageDraw.Draw(img).rounded_rectangle([72, 132, 198, 160], 4, fill=(255, 255, 255), outline=(150, 156, 170)); CT(img, 'INDEPENDENT', 136, (70, 76, 100), F8, None, cx=W // 2); CT(img, 'EXPLAINER', 148, (70, 76, 100), F8, None, cx=W // 2)
    return img, 206

@functools.lru_cache(None)
def closeup(expr):
    sp = guy('irving', 'stand', expr); sp = sp.crop((0, 0, sp.width, 78)); return sp.resize((sp.width * 3, sp.height * 3), Image.NEAREST)

@functools.lru_cache(None)
def outro_bg():
    img = vgrad(W, H, [(0, (14, 40, 110)), (1, (8, 18, 52))]); d = ImageDraw.Draw(img)
    for k in range(16):
        a = k / 16 * 6.283; d.polygon([(126, 170), (126 + math.cos(a) * 400, 170 + math.sin(a) * 400), (126 + math.cos(a + .2) * 400, 170 + math.sin(a + .2) * 400)], fill=(22, 54, 132) if k % 2 else (16, 44, 118))
    return img

def S12(t):
    a = LN[12]['a']; c1 = ch(12, 1); img = outro_bg().copy()
    addglow(img, 126, 170, 120, (255, 255, 255), .18)
    wink = (a + .9 <= t < a + 1.5) or t >= c1 + 1.0
    zoom = eo(seg(t, a - .16, a + .5)); sp = closeup('wink' if wink else 'happy')
    if zoom < 1: sp = sp.resize((max(1, int(sp.width * (.6 + .4 * zoom))), max(1, int(sp.height * (.6 + .4 * zoom)))), Image.NEAREST)
    put(img, sp, 126 - sp.width // 2, 285 - sp.height)
    if wink: sparkle(img, 126 + 34, 112, 1)
    d = ImageDraw.Draw(img); d.rectangle([0, 285, W, 289], fill=(206, 32, 52)); d.rectangle([0, 289, W, 293], fill=(255, 255, 255))
    if t >= c1: tag(img, '+ SEGUIR', 126, 340, pop(t, c1 + .2), c1=(255, 255, 255), c2=(226, 232, 244), tc=(0, 45, 128))
    if t > DUR - .9: img = fade(img, seg(t, DUR - .9, DUR - .1))
    return img, 300

# ═════════════ license story ═════════════
def flag(kind, w=24, h=16):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if kind == 'us':
        for k in range(7): d.rectangle([0, k * h / 7, w, (k + 1) * h / 7], fill=(200, 30, 50) if k % 2 == 0 else (255, 255, 255))
        d.rectangle([0, 0, w * .45, h * .55], fill=(30, 50, 120))
        for y in range(2, int(h * .55) - 1, 3):
            for x in range(2, int(w * .45) - 1, 3): d.point((x, y), fill=(255, 255, 255))
    elif kind == 'es':
        d.rectangle([0, 0, w, h], fill=(198, 11, 30)); d.rectangle([0, h * .25, w, h * .75], fill=(255, 196, 0))
    elif kind == 'dr':
        cx, cy = w // 2, h // 2; d.rectangle([0, 0, cx, cy], fill=(0, 45, 128)); d.rectangle([cx, 0, w, cy], fill=(206, 17, 38))
        d.rectangle([0, cy, cx, h], fill=(206, 17, 38)); d.rectangle([cx, cy, w, h], fill=(0, 45, 128))
        d.rectangle([cx - 1, 0, cx + 1, h], fill=(255, 255, 255)); d.rectangle([0, cy - 1, w, cy + 1], fill=(255, 255, 255)); d.rectangle([cx - 2, cy - 2, cx + 2, cy + 2], fill=(40, 120, 60))
    elif kind == 'ar':
        d.rectangle([0, 0, w, h], fill=(116, 172, 223)); d.rectangle([0, h / 3, w, 2 * h / 3], fill=(255, 255, 255)); d.ellipse([w / 2 - 2, h / 2 - 2, w / 2 + 2, h / 2 + 2], fill=(246, 180, 14))
    elif kind == 'co':
        d.rectangle([0, 0, w, h], fill=(252, 209, 22)); d.rectangle([0, h / 2, w, 3 * h / 4], fill=(0, 56, 147)); d.rectangle([0, 3 * h / 4, w, h], fill=(206, 17, 38))
    elif kind == 'pe':
        d.rectangle([0, 0, w, h], fill=(217, 16, 35)); d.rectangle([w / 3, 0, 2 * w / 3, h], fill=(255, 255, 255))
    d.rectangle([0, 0, w - 1, h - 1], outline=(30, 30, 40)); return im

@functools.lru_cache(None)
def avatar():
    sp = guy('irving', 'stand', 'neutral'); sp = sp.crop((10, 0, sp.width - 10, 60)); return sp.resize((30, 34), Image.BOX)

LIC = {'us': ('USA', 'DRIVER LICENSE', (40, 70, 150), (236, 240, 250)), 'es': ('ESPAÑA', 'PERMISO', (30, 60, 150), (250, 228, 234)),
       'dr': ('REP. DOM.', 'LICENCIA', (0, 45, 128), (232, 240, 252)), 'learn': ('REP. DOM.', 'APRENDIZAJE', (226, 150, 20), (255, 246, 214)),
       'tie': ('ESPAÑA', 'RESIDENCIA', (150, 40, 60), (246, 236, 220))}

@functools.lru_cache(None)
def card(kind):
    head, sub, hc, bg = LIC[kind]; w, h = 120, 76
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, w - 1, h - 1], 6, fill=bg, outline=(40, 40, 60))
    d.rounded_rectangle([0, 0, w - 1, 18], 6, fill=hc); d.rectangle([0, 10, w - 1, 18], fill=hc)
    fk = {'us': 'us', 'es': 'es', 'dr': 'dr', 'learn': 'dr', 'tie': 'es'}[kind]; im.alpha_composite(flag(fk, 18, 12), (5, 3))
    T(im, head, 28, 6, (255, 255, 255), F8, None); d.rectangle([6, 26, 37, 61], fill=(200, 210, 226)); im.alpha_composite(avatar(), (7, 27))
    L1, L2 = {'us': ('DRIVER', 'LICENSE'), 'es': ('PERMISO', ''), 'dr': ('LICENCIA', ''), 'learn': ('APRENDI-', 'ZAJE'), 'tie': ('RESIDEN-', 'CIA')}[kind]
    T(im, L1, 42, 26, hc, F8, None); T(im, L2, 42, 36, hc, F8, None)
    for k in range(3): d.rectangle([42, 48 + k * 7, 42 + (66, 50, 58)[k], 51 + k * 7], fill=(170, 176, 196))
    return finish(im)

@functools.lru_cache(None)
def idp():
    w, h = 84, 100; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, w - 1, h - 1], 4, fill=(150, 150, 140), outline=(50, 50, 50))
    d.rectangle([6, 0, 9, h], fill=(120, 120, 112)); CT(im, 'PERMISO', 16, (255, 255, 255), F8, None, cx=w // 2 + 4); CT(im, 'INTER-', 28, (255, 255, 255), F8, None, cx=w // 2 + 4); CT(im, 'NACIONAL', 40, (255, 255, 255), F8, None, cx=w // 2 + 4)
    d.ellipse([w // 2 - 10, 56, w // 2 + 18, 84], outline=(230, 230, 220), width=2); d.line([(w // 2 - 6, 70), (w // 2 + 14, 70)], fill=(230, 230, 220))
    return finish(im)

@functools.lru_cache(None)
def passport(kind):
    w, h = 74, 72; col = {'us': (30, 44, 90), 'dr': (20, 40, 110)}[kind]
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, w - 1, h - 1], 4, fill=col, outline=(10, 10, 20))
    CT(im, 'PASSPORT' if kind == 'us' else 'PASAPORTE', 8, (230, 200, 110), F8, None, cx=w // 2) if kind == 'us' else CT(im, 'PASA-', 6, (230, 200, 110), F8, None, cx=w // 2)
    if kind == 'dr': CT(im, 'PORTE', 16, (230, 200, 110), F8, None, cx=w // 2)
    d.ellipse([w // 2 - 11, 28, w // 2 + 11, 50], outline=(230, 200, 110), width=2); im.alpha_composite(flag(kind, 18, 12), (w // 2 - 9, 33))
    CT(im, 'USA' if kind == 'us' else 'RD', 56, (230, 200, 110), F8, None, cx=w // 2)
    return finish(im)

def stamp(img, text, cx, cy, t, t0, col=(220, 30, 40), rot=12):
    if t < t0: return
    sc = 1 + 1.2 * (1 - eo(seg(t, t0, t0 + .2))); w = tw(text, F16) + 16; im = Image.new('RGBA', (w, 28), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([1, 1, w - 2, 26], outline=col, width=3); T(im, text, 8, 6, col, F16, None)
    im = im.resize((int(w * sc), int(28 * sc)), Image.NEAREST).rotate(rot, resample=Image.NEAREST, expand=True); put(img, im, cx - im.width // 2, cy - im.height // 2)

def arrow(img, x0, x1, y, col=(60, 70, 100), u=1.0):
    d = ImageDraw.Draw(img); xe = x0 + (x1 - x0) * u; d.line([(x0, y), (xe, y)], fill=col, width=4)
    if u > .9: d.polygon([(x1 + 6, y), (x1 - 4, y - 7), (x1 - 4, y + 7)], fill=col)

def xmark(img, cx, cy, r=10, col=(226, 40, 40)):
    d = ImageDraw.Draw(img); d.line([(cx - r, cy - r), (cx + r, cy + r)], fill=col, width=5); d.line([(cx + r, cy - r), (cx - r, cy + r)], fill=col, width=5)

def check(img, cx, cy, r=10, col=(40, 180, 80)):
    d = ImageDraw.Draw(img); d.ellipse([cx - r - 3, cy - r - 3, cx + r + 3, cy + r + 3], fill=(255, 255, 255), outline=col, width=2)
    d.line([(cx - r * .6, cy), (cx - r * .15, cy + r * .5), (cx + r * .65, cy - r * .5)], fill=col, width=4)

def put_c(img, sp, cx, cy, sc=1.0):
    if sc <= 0: return
    if sc != 1: sp = sp.resize((max(1, int(sp.width * sc)), max(1, int(sp.height * sc))), Image.NEAREST)
    put(img, sp, int(cx - sp.width / 2), int(cy - sp.height / 2))

@functools.lru_cache(None)
def spain_bg():
    img = vgrad(W, H, [(0, (120, 190, 240)), (.55, (250, 222, 170)), (1, (230, 200, 150))]); d = ImageDraw.Draw(img)
    for x0, w_, h_, c in ((0, 86, 210, (236, 214, 176)), (84, 96, 240, (246, 196, 150)), (178, 92, 200, (232, 226, 206))):
        top = 300 - h_; d.rectangle([x0, top, x0 + w_, 300], fill=c); d.rectangle([x0, top, x0 + w_, top + 5], fill=shade(c, .8))
        for ry in range(top + 18, 280, 34):
            for rx in range(x0 + 10, x0 + w_ - 16, 26):
                d.rectangle([rx, ry, rx + 13, ry + 20], fill=(70, 100, 130)); d.rectangle([rx - 2, ry + 20, rx + 15, ry + 22], fill=(60, 60, 70))
                for k in range(0, 18, 4): d.line([(rx - 1 + k, ry + 14), (rx - 1 + k, ry + 20)], fill=(60, 60, 70))
    d.rectangle([0, 300, W, H], fill=(196, 180, 160)); d.rectangle([0, 300, W, 304], fill=(170, 150, 130))
    for y in range(312, H, 12): d.line([(0, y), (W, y)], fill=(184, 168, 148))
    for px in (24, 236):   # palms
        d.line([(px, 300), (px + 4, 210)], fill=(130, 96, 60), width=5)
        for a in range(6): an = a / 6 * 6.283; d.line([(px + 4, 210), (px + 4 + math.cos(an) * 26, 210 + math.sin(an) * 12 + 6)], fill=(40, 130, 60), width=4)
    return img

@functools.lru_cache(None)
def school_bg():
    img = vgrad(W, H, [(0, (232, 236, 226)), (1, (206, 212, 200))]); d = ImageDraw.Draw(img)
    d.rectangle([20, 78, 250, 186], fill=(40, 70, 60), outline=(120, 90, 60), width=4)
    d.rectangle([60, 54, 210, 74], fill=(206, 32, 52)); CT(img, 'AUTOESCUELA', 60, (255, 255, 255), F8, None, cx=135)
    d.rectangle([0, 300, W, H], fill=(176, 150, 120));
    for x in range(0, W, 30): d.line([(x, 300), (x, H)], fill=(160, 134, 104))
    return img

@functools.lru_cache(None)
def dr_bg():
    img = vgrad(W, H, [(0, (70, 170, 240)), (.6, (190, 232, 250)), (1, (240, 230, 190))]); d = ImageDraw.Draw(img)
    d.ellipse([200, 50, 240, 90], fill=(255, 236, 120)); addglow(img, 220, 70, 40, (255, 240, 150), .4)
    for x0, w_, h_, c in ((0, 70, 120, (250, 160, 170)), (66, 78, 150, (120, 210, 200)), (140, 66, 110, (255, 214, 110)), (202, 68, 140, (170, 200, 250))):
        top = 300 - h_; d.rectangle([x0, top, x0 + w_, 300], fill=c); d.rectangle([x0, top, x0 + w_, top + 4], fill=shade(c, .8))
        for rx in range(x0 + 10, x0 + w_ - 14, 22): d.rectangle([rx, top + 22, rx + 12, top + 40], fill=(60, 90, 110))
    d.rectangle([70, 160, 140, 178], fill=(0, 45, 128)); CT(img, 'TRÁNSITO', 165, (255, 255, 255), F8, None, cx=105)
    d.rectangle([0, 300, W, H], fill=(150, 150, 150)); d.rectangle([0, 300, W, 306], fill=(220, 220, 210))
    for x in range(0, W, 40): d.rectangle([x, 336, x + 20, 339], fill=(250, 250, 240))
    for px in (14, 250):
        d.line([(px, 300), (px - 4, 196)], fill=(130, 96, 60), width=5)
        for a in range(6): an = a / 6 * 6.283; d.line([(px - 4, 196), (px - 4 + math.cos(an) * 26, 196 + math.sin(an) * 12 + 6)], fill=(30, 140, 60), width=4)
    return img

def board_bg(c0=(232, 238, 248), c1=(204, 214, 234)): return vgrad(W, H, [(0, c0), (1, c1)])

@functools.lru_cache(None)
def car(col=(206, 32, 52)):
    im = Image.new('RGBA', (70, 34), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([2, 12, 68, 28], 5, fill=col); d.polygon([(16, 12), (24, 2), (48, 2), (58, 12)], fill=col)
    d.polygon([(20, 12), (26, 5), (35, 5), (35, 12)], fill=(170, 220, 250)); d.polygon([(38, 12), (38, 5), (47, 5), (54, 12)], fill=(170, 220, 250))
    for x in (16, 54): d.ellipse([x - 7, 22, x + 7, 34], fill=(30, 30, 36)); d.ellipse([x - 3, 26, x + 3, 32], fill=(170, 170, 180))
    d.rectangle([62, 16, 68, 20], fill=(255, 240, 160)); return finish(im)

def calendar(img, cx, cy, top, big, col=(206, 32, 52), font=F24):
    w, h = 74, 66; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, w - 1, h - 1], 4, fill=(255, 255, 255), outline=(40, 40, 60))
    d.rounded_rectangle([0, 0, w - 1, 18], 4, fill=col); d.rectangle([0, 10, w - 1, 18], fill=col); CT(im, top, 6, (255, 255, 255), F8, None, cx=w // 2)
    CT(im, big, 30 if font == F24 else 34, (30, 30, 40), font, None, cx=w // 2); put(img, finish(im), cx - w // 2, cy - h // 2)

def bar(img, x, y, label, pct, u):
    d = ImageDraw.Draw(img); T(img, label, x, y, (40, 40, 60), F8, None); d.rectangle([x, y + 12, x + 110, y + 26], fill=(255, 255, 255), outline=(40, 40, 60), width=2)
    p = pct * u; d.rectangle([x + 2, y + 14, x + 2 + 106 * p / 100, y + 24], fill=(226, 120, 40)); T(img, f'{int(round(p))}%', x + 116, y + 15, (40, 40, 60), F8, None)

def S1(t):
    c1 = ch(1, 1); img = spain_bg().copy(); a = LN[1]['a']
    stand(img, guy('irving', 'hold', 'neutral' if t < c1 else 'shock'), 126, FT)
    put_c(img, card('us'), 126, 112, pop(t, a + .3))
    if t >= c1: tag(img, 'MALAS NOTICIAS', 126, 172, pop(t, c1), c1=(255, 120, 120), c2=(220, 40, 40), tc=(255, 255, 255))
    return img, 206

def S2(t):
    a = LN[2]['a']; c1 = ch(2, 1); img = board_bg()
    tag(img, 'SIN ACUERDO', 126, 70, pop(t, a + .2), c1=(255, 120, 120), c2=(220, 40, 40), tc=(255, 255, 255))
    put_c(img, card('us'), 64, 140, .8); put_c(img, card('es'), 204, 140, pop(t, a + .5) * .8)
    arrow(img, 112, 150, 140, u=eo(seg(t, a + .7, a + 1.2)))
    if t >= a + 1.3: xmark(img, 131, 140, 10)
    if t >= c1: stand(img, guy('irving', 'cross', 'neutral'), 126, FT)
    else: stand(img, guy('irving', 'stand', 'neutral'), 126, FT)
    return img, 206

def S3(t):
    a = LN[3]['a']; c1, c2 = ch(3, 1), ch(3, 2); img = school_bg().copy()
    if t < c1: tag(img, 'DESDE CERO', 135, 132, pop(t, a + .1), font=F8)
    else:
        for k, lab in enumerate(('AUTOESCUELA', 'EXAMEN TEÓRICO', 'EXAMEN PRÁCTICO')):
            t0 = c1 + k * .7
            if t >= t0: chip(img, lab, 135, 104 + k * 30, 1.0)
            if t >= t0 + .3: check(img, 222 if k else 230, 104 + k * 30, 6, col=(226, 150, 30))
    stand(img, guy('irving', 'stand', 'sick' if t >= c2 else 'neutral'), 190, FT)
    if t >= c2:
        u = eo(seg(t, c2 + .2, c2 + 1.4)); bar(img, 12, 236, 'TEÓRICO', 51, u); bar(img, 12, 276, 'PRÁCTICO', 51, u)
        T(img, 'APRUEBAN A LA 1RA', 12, 318, (90, 96, 120), F8, None)
    return img, 206

def S4(t):
    a = LN[4]['a']; c1 = ch(4, 1); img = board_bg((236, 236, 240), (210, 210, 220))
    put_c(img, idp(), 78, 120, pop(t, a + .1)); put_c(img, card('us'), 190, 120, pop(t, a + .4) * .8)
    if t < c1: tag(img, 'NO TE SALVA', 135, 60, pop(t, a + .6), font=F8)
    else:
        put_c(img, card('tie'), 70, 270, pop(t, c1) * .8)
        m = int(clamp((t - c1 - .8) / 2.6) * 6); calendar(img, 182, 262, 'MESES', f'{max(1, m)}', col=(150, 40, 60))
        if m >= 6:
            stamp(img, 'VENCIDO', 135, 120, t, c1 + 3.5)
    return img, 206

def S5(t):
    a = LN[5]['a']; c1, c2 = ch(5, 1), ch(5, 2); img = outro_bg().copy()
    if t < c1:
        tag(img, 'EL TRUCO', 126, 110, pop(t, a + .1), font=F16); stand(img, guy('irving', 'handup', 'happy'), 126, FT)
        return img, 206
    put_c(img, card('dr'), 66, 112, pop(t, c1) * .8); put_c(img, card('es'), 196, 112, pop(t, c1 + .6) * .8)
    arrow(img, 116, 150, 112, col=(255, 255, 255), u=eo(seg(t, c1 + .4, c1 + .9)))
    if t >= c1 + 1.0: check(img, 133, 112, 9)
    if t >= c2: tag(img, 'SIN EXAMEN', 126, 168, pop(t, c2 + .2), c1=(170, 255, 170), c2=(70, 200, 110), tc=(10, 60, 20)); T(img, 'CARRO Y MOTO (B, A)', 50, 190, (220, 228, 250), F8, None)
    stand(img, guy('irving', 'stand', 'happy'), 126, FT)
    return img, 230

def S6(t):
    a = LN[6]['a']; c1 = ch(6, 1); img = board_bg((248, 236, 226), (230, 212, 200))
    if t < c1:
        put_c(img, passport('us'), 84, 120, pop(t, a + .2)); put_c(img, passport('dr'), 168, 120, pop(t, a + .5))
        tag(img, 'DOBLE CIUDADANÍA', 126, 62, pop(t, a + .8), font=F8)
        stand(img, guy('irving', 'stand', 'happy'), 126, FT)
        return img, 206
    cardw = Image.new('RGBA', (170, 128), (255, 255, 255, 255)); cd = ImageDraw.Draw(cardw); T(cardw, 'LISTA DE ESPAÑA', 8, 8, (0, 45, 128), F8, None); cd.line([(8, 20), (160, 20)], fill=(200, 206, 220))
    for k, (fk, nm) in enumerate((('dr', 'REP. DOMINICANA'), ('ar', 'ARGENTINA'), ('co', 'COLOMBIA'), ('pe', 'PERÚ'))):
        if t >= c1 + k * .45: cardw.alpha_composite(flag(fk, 21, 14), (8, 28 + k * 24)); T(cardw, nm, 36, 32 + k * 24, (30, 30, 40), F8, None)
    put(img, finish(cardw, ol=(0, 45, 128)), 50, 60)
    T(img, '+ MÁS PAÍSES', 82, 196, (90, 96, 120), F8, None)
    stand(img, guy('irving', 'stand', 'happy'), 126, FT)
    return img, 222

def S7(t):
    a = LN[7]['a']; c1, c2 = ch(7, 1), ch(7, 2); img = dr_bg().copy()
    if t < c1:
        scr = Image.new('RGBA', (116, 200), (250, 250, 252, 255)); sd = ImageDraw.Draw(scr); sd.rectangle([0, 0, 116, 24], fill=(0, 45, 128)); CT(scr, 'EXAMEN TEÓRICO', 9, (255, 255, 255), F8, None, cx=58)
        for k in range(4):
            y = 36 + k * 34; T(scr, f'Q{k + 1}', 8, y, (90, 96, 120), F8, None)
            for j in range(3): sd.rectangle([30 + j * 26, y - 2, 48 + j * 26, y + 10], outline=(150, 160, 190))
            if t >= a + .4 + k * .45: sd.rectangle([32 + ((k * 2) % 3) * 26, y, 46 + ((k * 2) % 3) * 26, y + 8], fill=(40, 170, 80))
        device(img, 168, 124, scr.resize((62, 106), Image.BOX))
        stand(img, guy('irving', 'hold', 'neutral'), 60, FT); put(img, hand_phone(), 53, 296)
    elif t < c2:
        put_c(img, card('learn'), 160, 120, pop(t, c1)); stand(img, guy('irving', 'handup', 'happy'), 60, FT)
        tag(img, 'PERMISO DE APRENDIZAJE', 135, 186, pop(t, c1 + .3), font=F8)
    else:
        n = int(clamp((t - c2) / 2.0) * 14) + 1; calendar(img, 76, 104, 'DÍA', f'{n}', col=(0, 45, 128))
        if n >= 15:
            x = int(-60 + eo(seg(t, c2 + 2.1, c2 + 3.3)) * 230); put(img, car(), x, 300)
            tag(img, 'EXAMEN PRÁCTICO', 160, 164, pop(t, c2 + 2.2), c1=(170, 255, 170), c2=(70, 200, 110), tc=(10, 60, 20), font=F8)
        else: stand(img, guy('irving', 'stand', 'neutral'), 190, FT)
    return img, 206

def S8(t):
    a = LN[8]['a']; c1, c2 = ch(8, 1), ch(8, 2); img = board_bg()
    if t < c1:
        tag(img, 'OJO', 126, 110, pop(t, a + .05), c1=(255, 236, 150), c2=(250, 190, 70)); stand(img, guy('irving', 'stand', 'neutral'), 126, FT)
        return img, 206
    d = ImageDraw.Draw(img); d.line([(16, 150), (236, 150)], fill=(60, 70, 100), width=4)
    for x in (44, 126, 208): d.ellipse([x - 5, 145, x + 5, 155], fill=(60, 70, 100))
    CT(img, 'ANTES', 214, (40, 170, 80), F8, None, cx=44); CT(img, 'DESPUÉS', 214, (220, 40, 40), F8, None, cx=208)
    put_c(img, card('dr'), 44, 100, pop(t, c1) * .55); check(img, 44, 196, 8)
    put_c(img, card('tie'), 126, 100, pop(t, c1 + .5) * .55); CT(img, 'RESIDENCIA', 186, (150, 40, 60), F8, None, cx=126); CT(img, 'EN ESPAÑA', 198, (150, 40, 60), F8, None, cx=126)
    if t >= c2: put_c(img, card('dr'), 208, 100, pop(t, c2) * .55); xmark(img, 208, 196, 8)
    stand(img, guy('irving', 'stand', 'neutral' if t < c2 else 'shock'), 126, FT)
    return img, 238

def S9(t):
    a = LN[9]['a']; c1, c2 = ch(9, 1), ch(9, 2); img = outro_bg().copy()
    addglow(img, 126, 170, 120, (255, 255, 255), .18)
    wink = (c1 + 1.0 <= t < c1 + 1.6) or t >= c2 + 1.0
    zoom = eo(seg(t, a - .16, a + .5)); sp = closeup('wink' if wink else 'happy')
    if zoom < 1: sp = sp.resize((max(1, int(sp.width * (.6 + .4 * zoom))), max(1, int(sp.height * (.6 + .4 * zoom)))), Image.NEAREST)
    put(img, sp, 126 - sp.width // 2, 285 - sp.height)
    if wink: sparkle(img, 126 + 34, 112, 1)
    d = ImageDraw.Draw(img); d.rectangle([0, 285, W, 289], fill=(198, 11, 30)); d.rectangle([0, 289, W, 293], fill=(255, 196, 0))
    if t >= c1: tag(img, '+ SEGUIR', 126, 340, pop(t, c1 + .6), c1=(255, 255, 255), c2=(226, 232, 244), tc=(0, 45, 128))
    if t > DUR - .9: img = fade(img, seg(t, DUR - .9, DUR - .1))
    return img, 300

LANG = 'es'
KEYS = {'japón.','japón,','saltarte','fila','inmigración','apec','business','travel','card.','carriles','rápidos','narita,','haneda','kansai.','ejecutivo.','negocios','real,','bienes,','servicios','inversiones.','pokémon,','cartas','juegos','retro','consolas','revender,','comercio','bienes.','negocios.','colección?','turismo,','puramente','estadounidense,','global','entry.','70','dólares','cinco','años,','pasaporte.','detalle:','carril','rápido.','visa,','trabajar','tip','revendedores:','revender','tax-free','10%','impuesto.','sígueme.','nómada','digital','dominicano'}
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scenes.py'), encoding='utf-8').read())

def span(i):
    a = 0.0 if i == 1 else LN[i]['a'] - .16; b = DUR if i == len(SCENES) else LN[i + 1]['a'] - .16; return a, b


# ═════════════ captions (2–3 word pops, key words in yellow) ═════════════
KEY = {k.strip('.,?!¿¡:"…').strip("'") for k in KEYS}
def groups():
    out = []
    for L in TL['lines']:
        for c in L['chunks']:
            words = c['text'].split(); gs, cur = [], []
            for w_ in words:
                if cur and len(' '.join(cur + [w_])) > 13: gs.append(cur); cur = []
                cur.append(w_)
            if cur: gs.append(cur)
            tot = sum(len(' '.join(g)) + 1 for g in gs); acc = 0
            for g in gs:
                n = len(' '.join(g)) + 1; a = c['a'] + (c['b'] - c['a']) * acc / tot; acc += n; b = c['a'] + (c['b'] - c['a']) * acc / tot
                out.append((a, b, g))
    return out
GROUPS = groups()
def caption(img, t, y):
    g = next((g for g in GROUPS if g[0] <= t < g[1] + .12), None)
    if not g: return
    words = g[2]; line = ' '.join(words); x = max(10, 126 - tw(line, F16) // 2); k = seg(t, g[0], g[0] + .08); yy = y + int(3 * (1 - k))
    for w_ in words:
        key = w_.lower().strip('.,?!¿¡:"…').strip("'") in KEY or any(ch_.isdigit() for ch_ in w_)
        T(img, w_, x, yy, (255, 226, 60) if key else (255, 255, 255), F16, INK, 2); x += tw(w_ + ' ', F16)

def frame_at(t):
    for name, fn, i in SCENES:
        a, b = span(i)
        if a <= t < b or (i == len(SCENES) and t >= a):
            img, cy = fn(t); break
    # quick pixel-dissolve in at each scene start
    if i > 1 and t - a < .12:
        prev = SCENES[i - 2][1](a - 1 / FPS)[0]; m = (np.random.default_rng(int(t * 100)).random((H, W)) < (t - a) / .12)
        arr = np.where(m[..., None], np.array(img), np.array(prev)); img = Image.fromarray(arr.astype(np.uint8), 'RGBA')
    caption(img, t, cy)
    solid = clamp((t - LN[9]['a'] - 1.0) / .4)
    wm = Image.new('RGBA', (W, 14), (0, 0, 0, 0)); T(wm, '@fixmylifenyc', 2, 3, (255, 255, 255), F8, INK)
    al = .38 + .62 * solid; wm = Image.fromarray((np.array(wm) * [1, 1, 1, al]).astype(np.uint8), 'RGBA'); img = img.copy(); img.alpha_composite(wm, (8, 364))
    if os.environ.get('SAFE'):
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        d.rectangle([0, 0, W, 51], fill=(255, 0, 0, 90)); d.rectangle([0, 379, W, H], fill=(255, 0, 0, 90)); d.rectangle([233, 250, W, 378], fill=(255, 0, 0, 90))
        img = img.copy(); img.alpha_composite(ov)
    return img

def render_scene(name):
    _, fn, i = next(x for x in SCENES if x[0] == name); a, b = span(i)
    os.makedirs(os.path.join(HERE, 'scenes'), exist_ok=True)
    out = os.path.join(HERE, 'scenes', name + '.mp4'); tmp = os.path.join(HERE, 'scenes', name + '.tmp.mp4')
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-vf', 'scale=1080:1920:flags=neighbor', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-tune', 'animation', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    n0, n1 = round(a * FPS), round(b * FPS)
    for k in range(n0, n1): ff.stdin.write(frame_at(k / FPS).convert('RGB').tobytes())
    ff.stdin.close()
    if ff.wait() == 0: os.replace(tmp, out); print(name, n1 - n0, 'frames')

def events():
    ev = []
    def add(k, t, **o): ev.append(dict(type=k, t=round(t, 3), **o))
    A = lambda i: LN[i]['a']
    add('chime', A(1) + .05); add('pop', A(1) + .05); add('whoosh', ch(1, 1) + .2); add('fanfare', ch(1, 1) + .4); add('ding', ch(1, 1) + .6)
    add('pop', A(2) + .05); add('ding', A(2) + .8); add('whoosh', ch(2, 1)); add('pop', ch(2, 1) + .3)
    for k in range(3): add('pop', ch(2, 2) + k * .5)
    add('pop', A(3) + .1); add('buzz', A(3) + .5)
    for k in range(3): add('pop', ch(3, 1) + .4 + k * .8)
    for k in range(3): add('pop', A(4) + .6 + k * 1.1)
    add('pop', ch(4, 1)); add('ding', ch(4, 1) + 1.6); add('chime', ch(4, 1) + 1.6)
    add('pop', A(5) + .1); add('buzz', ch(5, 1)); add('boom', ch(5, 1) + 2.2)
    add('pop', A(6) + .1); add('pop', ch(6, 1)); add('ding', ch(6, 1) + .9); add('pop', ch(6, 1) + 2.2)
    add('pop', A(7) + .6); add('buzz', ch(7, 1) + .2); add('buzz', ch(7, 1) + 1.6)
    add('chime', A(8) + .05); add('pop', A(8) + .05); add('pop', ch(8, 1)); add('pop', ch(8, 1) + .5); add('buzz', ch(8, 1) + 1.4); add('pop', ch(8, 1) + 3.0)
    add('whoosh', A(9) - .1); add('fanfare', A(9) + .2); add('pop', A(9) + .8); add('ding', A(9) + 1.2); add('ding', ch(9, 1) + 1.0)
    return sorted(ev, key=lambda e: e['t'])

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'still':
        os.makedirs(os.path.join(HERE, 'stills'), exist_ok=True)
        for s_ in sys.argv[2:]: frame_at(float(s_)).convert('RGB').resize((W * 2, H * 2), Image.NEAREST).save(os.path.join(HERE, 'stills', f't_{s_}.png'))
    elif cmd == 'scene':
        for n in sys.argv[2:]: render_scene(n)
    elif cmd == 'events':
        json.dump(dict(dur=DUR, ev=events()), open(os.path.join(HERE, 'events.json'), 'w'))
