# ═════════════ apec-card story (shared EN/ES; LANG set by the project) ═════════════
# Generic designs only: no official logos, real card artwork or game/brand marks are drawn. The card is labelled SAMPLE.
TX = {
    'en': dict(dyk='DID YOU KNOW?', line='LONG LINE', lane='APEC LANE', exec_='NOT ONLY CEOs', goods='GOODS', serv='SERVICES', inv='INVEST',
               trade='TRADE OF GOODS', biz='= BUSINESS', coll='MY COLLECTION', tour='= TOURISM', only='BUSINESS ONLY', yrs='5 YRS',
               fast='FAST LANE ONLY', visa='VISA', work='WORK', tip='PRO TIP', tax='+10% TAX', resale='RESALE', follow='+ FOLLOW', sample='SAMPLE'),
    'es': dict(dyk='¿SABÍAS ESTO?', line='FILA LARGA', lane='APEC LANE', exec_='NO SOLO CEOs', goods='BIENES', serv='SERVICIOS', inv='INVERSIÓN',
               trade='COMERCIO', biz='= NEGOCIOS', coll='MI COLECCIÓN', tour='= TURISMO', only='SOLO NEGOCIOS', yrs='5 AÑOS',
               fast='SOLO CARRIL RÁPIDO', visa='VISA', work='TRABAJO', tip='TIP', tax='+10% IMPUESTO', resale='REVENTA', follow='+ SEGUIR', sample='MUESTRA'),
}[LANG]

def scaled(sp, k): return sp.resize((max(1, int(sp.width * k)), max(1, int(sp.height * k))), Image.NEAREST)
def jp(img, s_, cx, y, col=(255, 255, 255), font=None):
    font = font or FJ; w_ = int(font.getlength(s_)); T(img, s_, cx - w_ // 2, y, col, font, INK)

@functools.lru_cache(None)
def abtc():
    w, h = 168, 100; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 7, fill=(250, 246, 242), outline=(60, 40, 50))
    for k in range(14): d.line([(2, 6 + k * 7), (14, k * 7)], fill=(250, 200, 190))          # guilloche-ish stripe
    for k in range(10): d.arc([w - 60 + k * 2, h - 36 + k, w + 20, h + 20], 180, 270, fill=(190, 226, 240))
    T(im, 'APEC', 8, 6, (210, 30, 40), F16, None); im.alpha_composite(flag('us', 18, 12), (78, 8))
    gx, gy = 146, 14; d.ellipse([gx - 11, gy - 11, gx + 11, gy + 11], fill=(50, 120, 210), outline=(30, 60, 130))
    d.polygon([(gx - 7, gy - 6), (gx - 1, gy - 8), (gx + 1, gy - 2), (gx - 4, gy + 2)], fill=(90, 190, 90)); d.polygon([(gx + 3, gy + 1), (gx + 8, gy - 1), (gx + 7, gy + 7), (gx + 3, gy + 8)], fill=(90, 190, 90))
    CT(im, 'BUSINESS TRAVEL CARD', 28, (210, 30, 40), F8, None, cx=w // 2)
    d.line([(8, 39), (w - 9, 39)], fill=(210, 30, 40))
    d.rectangle([8, 44, 39, 79], fill=(200, 210, 226)); im.alpha_composite(avatar(), (9, 45))
    T(im, 'UNITED STATES', 46, 45, (30, 50, 120), F8, None); T(im, 'NAME', 46, 57, (120, 120, 130), F8, None); T(im, 'IRVING', 86, 57, (30, 30, 40), F8, None)
    sw = tw(TX['sample']) + 10; d.rectangle([46, 70, 46 + sw, 84], outline=(210, 30, 40), width=2); T(im, TX['sample'], 51, 74, (210, 30, 40), F8, None)
    return finish(im)

@functools.lru_cache(None)
def ge_card():
    w, h = 140, 88; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 7, fill=(28, 44, 96), outline=(10, 14, 40)); d.rounded_rectangle([0, 0, w - 1, 22], 7, fill=(236, 240, 250)); d.rectangle([0, 12, w - 1, 22], fill=(236, 240, 250))
    im.alpha_composite(flag('us', 18, 12), (6, 5)); T(im, 'TRUSTED', 30, 4, (28, 44, 96), F8, None); T(im, 'TRAVELER', 30, 13, (28, 44, 96), F8, None)
    CT(im, 'GLOBAL', 34, (255, 255, 255), F16, None, cx=w // 2); CT(im, 'ENTRY', 54, (255, 214, 90), F16, None, cx=w // 2)
    return finish(im)

@functools.lru_cache(None)
def tcard(hue=0):
    art = [(90, 170, 240), (240, 120, 90), (130, 200, 120), (190, 130, 230)][hue % 4]
    im = Image.new('RGBA', (22, 30), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, 21, 29], 2, fill=(250, 214, 60), outline=(90, 70, 20))
    d.rectangle([3, 4, 18, 15], fill=art); d.polygon([(10, 6), (12, 10), (16, 10), (13, 13), (14, 15), (10, 13), (7, 15), (8, 13), (5, 10), (9, 10)], fill=(255, 250, 220))
    for k in range(3): d.line([(4, 19 + k * 3), (17 - k * 3, 19 + k * 3)], fill=(140, 120, 70))
    return im

@functools.lru_cache(None)
def pack(hue=0):
    col = [(70, 120, 230), (230, 70, 90), (60, 180, 130), (240, 160, 40)][hue % 4]
    im = Image.new('RGBA', (20, 32), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rectangle([0, 3, 19, 28], fill=col, outline=shade(col, .55))
    for x in range(0, 20, 3): d.point((x, 1), fill=shade(col, .8)); d.point((x + 1, 30), fill=shade(col, .8)); d.line([(x, 2), (x, 3)], fill=shade(col, .8)); d.line([(x, 28), (x, 29)], fill=shade(col, .8))
    d.ellipse([5, 9, 14, 18], fill=(255, 236, 140)); d.line([(3, 23), (16, 23)], fill=(255, 255, 255)); d.line([(2, 4), (2, 27)], fill=shade(col, 1.35))
    return im

@functools.lru_cache(None)
def cart(hue=0):
    lab = [(230, 80, 80), (80, 150, 230), (250, 200, 60), (120, 200, 120)][hue % 4]
    im = Image.new('RGBA', (22, 26), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.polygon([(0, 0), (17, 0), (21, 4), (21, 25), (0, 25)], fill=(150, 150, 160), outline=(70, 70, 80))
    d.rectangle([3, 5, 18, 18], fill=lab); d.rectangle([5, 7, 16, 12], fill=shade(lab, 1.35)); d.line([(3, 22), (18, 22)], fill=(110, 110, 120))
    return im

@functools.lru_cache(None)
def handheld():
    im = Image.new('RGBA', (52, 28), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, 51, 27], 9, fill=(90, 96, 116), outline=(30, 30, 44))
    d.rectangle([14, 4, 37, 23], fill=(30, 34, 44)); d.rectangle([16, 6, 35, 21], fill=(110, 200, 220)); d.rectangle([20, 12, 30, 15], fill=(255, 240, 160))
    d.rectangle([5, 12, 10, 14], fill=(30, 30, 44)); d.rectangle([6, 11, 8, 16], fill=(30, 30, 44))
    d.ellipse([41, 8, 45, 12], fill=(230, 70, 80)); d.ellipse([44, 14, 48, 18], fill=(250, 200, 60))
    return finish(im)

@functools.lru_cache(None)
def shop_bg():
    img = vgrad(W, H, [(0, (40, 26, 70)), (1, (70, 40, 96))]); d = ImageDraw.Draw(img)
    d.rectangle([0, 52, W, 70], fill=(230, 50, 80)); jp(img, 'ゲーム・カード', 135, 54, (255, 255, 255))
    for side in (0, 1):
        x0 = 6 if side == 0 else 168
        for r in range(5):
            y = 96 + r * 42; d.rectangle([x0, y + 30, x0 + 96, y + 34], fill=(190, 190, 210)); d.rectangle([x0, y - 4, x0 + 96, y + 30], fill=(54, 34, 84))
            for j in range(4):
                sp = [pack, tcard, cart][(r + j + side) % 3]((r + j) % 4); img.alpha_composite(sp, (x0 + 4 + j * 24, y + 30 - sp.height))
    addglow(img, 135, 60, 90, (255, 120, 160), .15)
    d.rectangle([0, 300, W, H], fill=(120, 116, 136)); [d.line([(0, y), (W, y)], fill=(108, 104, 124)) for y in range(306, H, 12)]
    return img

@functools.lru_cache(None)
def lane_bg():
    img = airport().copy(); d = ImageDraw.Draw(img)
    d.rectangle([0, 196, W, 300], fill=(204, 210, 222)); d.rectangle([0, 262, W, 300], fill=(190, 198, 210))
    for x in (8, 128): d.line([(x + 10, 196), (x + 10, 214)], fill=(60, 60, 70), width=2); d.line([(x + 110, 196), (x + 110, 214)], fill=(60, 60, 70), width=2)
    d.rectangle([4, 214, 128, 246], fill=(30, 32, 44)); jp(img, '入国審査', 66, 216, (255, 255, 255), FJ12); CT(img, 'IMMIGRATION', 234, (200, 204, 220), F8, None, cx=66)
    d.rectangle([138, 214, 262, 246], fill=(20, 50, 140)); CT(img, 'APEC', 218, (255, 255, 255), F16, None, cx=200); CT(img, 'FAST TRACK', 236, (255, 214, 90), F8, None, cx=200)
    for x in range(10, 128, 16): d.rectangle([x, 300, x + 2, 330], fill=(150, 156, 170))
    d.line([(10, 304), (128, 304)], fill=(40, 90, 200), width=2); d.line([(133, 250), (133, H)], fill=(150, 156, 170), width=2)
    return img

def queue(img, t, x0=16, x1=120, n=5, tired=True):
    kinds = ['worker', 'cw2', 'tour1', 'cw1', 'tour2', 'cw3']
    for k in range(n):
        x = x0 + (x1 - x0) * k / max(1, n - 1); sp = scaled(guy(kinds[k % 6], 'stand', 'tired' if tired else 'neutral'), .62)
        bob = 1 if int(t * 2 + k) % 2 else 0; put(img, sp, int(x - sp.width // 2), FT - sp.height + 2 - bob)

@functools.lru_cache(None)
def receipt():
    w, h = 84, 104; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = [(0, 0), (w - 1, 0), (w - 1, h - 6)] + [(w - 1 - k * 7, h - 6 + (3 if k % 2 else 0)) for k in range(13)] + [(0, h - 6)]
    d.polygon(pts, fill=(255, 255, 250), outline=(90, 90, 100)); CT(im, 'RECEIPT', 6, (40, 40, 60), F8, None, cx=w // 2)
    for k in range(4): d.line([(8, 22 + k * 10), (w - 30, 22 + k * 10)], fill=(170, 170, 180)); T(im, '¥', w - 22, 18 + k * 10, (60, 60, 80), F8, None)
    d.line([(8, 64), (w - 9, 64)], fill=(90, 90, 100)); CT(im, 'TAX FREE', 72, (40, 150, 80), F8, None, cx=w // 2)
    return finish(im)

def stampbg(img, text, cx, cy, t, t0, col=(220, 30, 40), rot=-10):
    if t < t0: return
    sc = 1 + 1.2 * (1 - eo(seg(t, t0, t0 + .2))); w = tw(text, F16) + 16; im = Image.new('RGBA', (w, 28), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([1, 1, w - 2, 26], fill=(255, 250, 244), outline=col, width=3); T(im, text, 8, 6, col, F16, None)
    im = im.resize((int(w * sc), int(28 * sc)), Image.NEAREST).rotate(rot, resample=Image.NEAREST, expand=True); put(img, im, cx - im.width // 2, cy - im.height // 2)

def S1(t):
    a = LN[1]['a']; c1 = ch(1, 1); img = lane_bg().copy()
    if t < c1:
        tag(img, TX['dyk'], 126, 120, pop(t, a + .05), font=F16 if len(TX['dyk']) <= 13 else F8)
        stand(img, guy('irving', 'handup', 'happy'), 196, FT)
        return img, 172
    queue(img, t)
    chip(img, TX['line'], 66, 262, 1.0 if t >= c1 + .6 else 0, (255, 220, 220))
    put_c(img, abtc(), 126, 108, pop(t, c1 + .2))
    stand(img, guy('irving', 'handup', 'happy'), 196, FT)
    return img, 172

def S2(t):
    a = LN[2]['a']; c1, c2 = ch(2, 1), ch(2, 2)
    if t < c1:
        img = board_bg((226, 234, 248), (196, 210, 236)); addglow(img, 126, 116, 90, (255, 255, 255), .4)
        put_c(img, abtc(), 126, 116, pop(t, a + .05) * 1.2); chip(img, 'ABTC', 126, 186, 1.0 if t >= a + .8 else 0, (255, 236, 150))
        stand(img, guy('irving', 'stand', 'happy'), 126, FT)
        return img, 206
    img = lane_bg().copy(); queue(img, t)
    x = 230 - 40 * eio(seg(t, c1, c1 + 2.0)); stand(img, guy('irving', 'walk' if t < c1 + 2.0 else 'stand', 'happy', int(t * 8)), int(x) - 18, FT)
    sparkle(img, 200, 226, .6 + .4 * math.sin(t * 6))
    if t >= c2:
        for k, name in enumerate(('NARITA', 'HANEDA', 'KANSAI')):
            if t >= c2 + k * .5: chip(img, name, 126, 110 + k * 22, 1.0, (255, 255, 255))
    else:
        tag(img, TX['lane'], 126, 120, pop(t, c1 + .3), c1=(170, 200, 255), c2=(60, 100, 220), tc=(255, 255, 255))
    return img, 170

def tile(img, cx, cy, label, kind, a):
    if a <= 0: return
    im = Image.new('RGBA', (76, 70), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, 75, 69], 8, fill=(255, 255, 255), outline=(40, 40, 60), width=2)
    if kind == 0:
        d.polygon([(22, 22), (38, 14), (54, 22), (38, 30)], fill=(214, 170, 110)); d.polygon([(22, 22), (38, 30), (38, 48), (22, 40)], fill=(180, 130, 76)); d.polygon([(38, 30), (54, 22), (54, 40), (38, 48)], fill=(200, 150, 90))
    elif kind == 1:
        d.ellipse([22, 12, 54, 44], fill=(90, 110, 160)); d.ellipse([31, 21, 45, 35], fill=(255, 255, 255))
        for k in range(8): ang = k * math.pi / 4; d.rectangle([38 + math.cos(ang) * 17 - 3, 28 + math.sin(ang) * 17 - 3, 38 + math.cos(ang) * 17 + 3, 28 + math.sin(ang) * 17 + 3], fill=(90, 110, 160))
    else:
        for k in range(4): d.ellipse([24, 36 - k * 6, 46, 44 - k * 6], fill=(250, 200, 60), outline=(170, 120, 20))
        d.line([(46, 40), (52, 30), (56, 34), (62, 18)], fill=(40, 170, 90), width=3); d.polygon([(62, 14), (66, 22), (58, 20)], fill=(40, 170, 90))
    CT(im, label, 54, (40, 40, 60), F8, None, cx=38); im = finish(im)
    put_c(img, im, cx, cy, a)

def S3(t):
    a = LN[3]['a']; c1 = ch(3, 1); img = board_bg((236, 236, 246), (208, 210, 232))
    if t < c1:
        stand(img, guy('boss', 'stand', 'neutral'), 70, FT); stand(img, guy('irving', 'stand', 'happy'), 186, FT)
        tag(img, TX['exec_'], 126, 120, pop(t, a + .1), c1=(255, 236, 150), c2=(250, 190, 70), font=F16 if len(TX['exec_']) <= 13 else F8)
        return img, 206
    for k, (lab, kind) in enumerate(((TX['goods'], 0), (TX['serv'], 1), (TX['inv'], 2))): tile(img, 46 + k * 80, 124, lab, kind, pop(t, c1 + .4 + k * .8))
    stand(img, guy('irving', 'stand', 'happy'), 126, FT)
    return img, 206

def S4(t):
    a = LN[4]['a']; c1 = ch(4, 1); img = shop_bg().copy()
    if t < c1:
        items = [(scaled(tcard(0), 2), 54), (scaled(cart(1), 2), 126), (scaled(handheld(), 1.3), 200)]
        for k, (sp, x) in enumerate(items):
            t0 = a + .6 + k * 1.1
            if t >= t0: d = ImageDraw.Draw(img); d.rounded_rectangle([x - 34, 92, x + 34, 158], 8, fill=(255, 255, 255), outline=INK, width=2); put_c(img, sp, x, 125, pop(t, t0))
    else:
        tag(img, TX['trade'], 126, 112, pop(t, c1), c1=(255, 236, 150), c2=(250, 190, 70), font=F8 if len(TX['trade']) > 9 else F16)
        tag(img, TX['biz'], 126, 150, pop(t, c1 + 1.6), c1=(170, 255, 170), c2=(70, 200, 110), tc=(10, 60, 20))
        if t >= c1 + 1.6: check(img, 238, 150, 9)
    stand(img, guy('irving', 'hold', 'happy'), 186, FT, False)
    bx = Image.new('RGBA', (34, 26), (0, 0, 0, 0)); bd = ImageDraw.Draw(bx); bd.rectangle([0, 0, 33, 25], fill=(200, 150, 90), outline=(110, 70, 40)); bd.rectangle([0, 0, 33, 6], fill=(220, 172, 110))
    put(img, finish(bx), 186 - 17, FT - 86)
    return img, 222

def S5(t):
    a = LN[5]['a']; c1 = ch(5, 1); img = home().copy(); d = ImageDraw.Draw(img)
    d.rectangle([12, 90, 122, 220], fill=(70, 50, 40), outline=(40, 26, 20), width=3)
    for r in range(3):
        d.rectangle([16, 126 + r * 32, 118, 129 + r * 32], fill=(110, 80, 60))
        for j in range(4): img.alpha_composite([tcard, cart, tcard, pack][(r + j) % 4](r + j), (20 + j * 25, 126 + r * 32 - [30, 26, 30, 32][(r + j) % 4]))
    if t < c1:
        tag(img, TX['coll'], 186, 112, pop(t, a + .1), c1=(255, 200, 220), c2=(240, 110, 150), tc=(90, 10, 40), font=F8)
        stand(img, guy('irving', 'stand', 'happy'), 186, FT)
    else:
        tag(img, TX['tour'], 186, 112, pop(t, c1), c1=(255, 220, 220), c2=(226, 60, 60), tc=(255, 255, 255), font=F8 if len(TX['tour']) > 9 else F16)
        stampbg(img, TX['only'], 130, 190, t, c1 + 2.2)
        stand(img, guy('irving', 'stand', 'neutral'), 186, FT)
    return img, 222

def S6(t):
    a = LN[6]['a']; c1 = ch(6, 1); img = board_bg((226, 234, 248), (196, 210, 236))
    if t < c1:
        put_c(img, ge_card(), 126, 118, pop(t, a + .1))
        stand(img, guy('irving', 'stand', 'neutral'), 126, FT)
        return img, 206
    put_c(img, abtc(), 126, 96, pop(t, c1))
    tag(img, '$70', 66, 168, pop(t, c1 + .9), c1=(170, 255, 170), c2=(70, 200, 110), tc=(10, 60, 20), font=F16)
    if t >= c1 + 2.2: calendar(img, 190, 168, TX['yrs'], '5', col=(20, 50, 140))
    stand(img, guy('irving', 'stand', 'happy'), 126, FT)
    return img, 214

def S7(t):
    a = LN[7]['a']; c1 = ch(7, 1); img = lane_bg().copy()
    stand(img, guy('irving', 'stand', 'neutral' if t < c1 else 'shock'), 196, FT)
    tag(img, TX['fast'], 126, 112, pop(t, a + .6), c1=(170, 200, 255), c2=(60, 100, 220), tc=(255, 255, 255), font=F8)
    if t >= c1:
        for k, s_ in enumerate((TX['visa'], TX['work'])):
            t0 = c1 + .2 + k * 1.4
            if t >= t0: x = 70 + k * 112; tag(img, s_, x, 152, pop(t, t0), c1=(255, 255, 255), c2=(226, 232, 244), tc=(40, 40, 60), font=F8); xmark(img, x + tw(s_) // 2 + 14, 152, 7)
    return img, 196

def S8(t):
    a = LN[8]['a']; c1 = ch(8, 1); img = shop_bg().copy()
    if t < c1:
        tag(img, TX['tip'], 126, 120, pop(t, a + .05), c1=(255, 236, 150), c2=(250, 190, 70))
    else:
        put_c(img, receipt(), 80, 130, pop(t, c1))
        if t >= c1 + 1.4: d = ImageDraw.Draw(img); d.line([(44, 158), (116, 140)], fill=(226, 40, 40), width=4)
        chip(img, TX['resale'], 80, 192, 1.0 if t >= c1 + .5 else 0, (255, 236, 150))
        tag(img, TX['tax'], 186, 120, pop(t, c1 + 3.0), c1=(255, 220, 220), c2=(226, 60, 60), tc=(255, 255, 255), font=F8)
    stand(img, guy('irving', 'stand', 'happy' if t < c1 else 'neutral'), 186, FT)
    return img, 222

def S9(t):
    a = LN[9]['a']; c1 = ch(9, 1); img = outro_bg().copy()
    addglow(img, 126, 170, 120, (255, 255, 255), .18)
    wink = (a + 1.2 <= t < a + 1.8) or t >= c1 + 1.0
    zoom = eo(seg(t, a - .16, a + .5)); sp = closeup('wink' if wink else 'happy')
    if zoom < 1: sp = scaled(sp, .6 + .4 * zoom)
    put(img, sp, 126 - sp.width // 2, 285 - sp.height)
    if wink: sparkle(img, 126 + 34, 112, 1)
    d = ImageDraw.Draw(img); d.rectangle([0, 285, W, 289], fill=(206, 32, 46)); d.rectangle([0, 289, W, 293], fill=(255, 255, 255))
    tag(img, TX['follow'], 126, 340, pop(t, a + .8), c1=(255, 255, 255), c2=(226, 232, 244), tc=(0, 45, 128))
    if t > DUR - .9: img = fade(img, seg(t, DUR - .9, DUR - .1))
    return img, 300

SCENES = [(f's{i}', globals()[f'S{i}'], i) for i in range(1, 10)]
