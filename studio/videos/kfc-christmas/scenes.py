# ═════════════ kfc-christmas story (shared EN/ES; LANG set by the project) ═════════════
# Generic designs only: no real logos, mascots or store branding are drawn.
TX = {
    'en': dict(dyk='DID YOU KNOW?', dinner='XMAS DINNER', notrel='NOT RELIGIOUS', christ='CHRISTIAN', date='DATE NIGHT',
               how='HOW?', opened='OPENED', slogan='KENTUCKY FOR XMAS!', turkey='NO TURKEY', myth='MYTH', worked='IT WORKED',
               reserved='RESERVED', busiest='x10', dec24='DEC 24', conbini='CONBINI', sets='CHICKEN SETS', pcs='9 PCS',
               cake='MERRY XMAS', follow='+ FOLLOW', wait='WAIT'),
    'es': dict(dyk='¿SABÍAS ESTO?', dinner='CENA NAVIDEÑA', notrel='NO ES RELIGIOSA', christ='CRISTIANOS', date='NOCHE DE CITAS',
               how='¿CÓMO?', opened='ABRIÓ', slogan='¡KENTUCKY EN NAVIDAD!', turkey='SIN PAVO', myth='MITO', worked='FUNCIONÓ',
               reserved='RESERVADO', busiest='x10', dec24='24 DIC', conbini='CONBINI', sets='COMBOS DE POLLO', pcs='9 PIEZAS',
               cake='FELIZ NAVIDAD', follow='+ SEGUIR', wait='ESPERA'),
}[LANG]

KINDS.update({
    'irving_x': dict(KINDS['irving'], santa=True),
    'yui': dict(suit=(240, 230, 214), hair='long', hc=(26, 20, 24), tie=None, shirt=None, casual=True, scarf=True),
})
KINDS['yui_x'] = dict(KINDS['yui'], santa=True)

@functools.lru_cache(None)
def closeup_x(expr):
    sp = guy('irving_x', 'stand', expr); sp = sp.crop((0, 0, sp.width, 78)); return sp.resize((sp.width * 3, sp.height * 3), Image.NEAREST)

def snow(img, t, n=70, a=1.0):
    d = ImageDraw.Draw(img)
    for i in range(n):
        sp = 14 + (i % 5) * 7; x = (i * 37 + math.sin(t * .8 + i) * 6 + t * 4) % W; y = (i * 53 + t * sp) % H
        r = 1 if i % 3 else 2; d.rectangle([x, y, x + r, y + r], fill=(255, 255, 255, int(220 * a)))

def lights(img, t, y0=58, amp=10):
    d = ImageDraw.Draw(img); cols = [(255, 70, 70), (255, 214, 60), (90, 220, 120), (90, 170, 255)]
    pts = [(x, y0 + math.sin(x / 34) * amp) for x in range(-4, W + 6, 6)]; d.line(pts, fill=(40, 60, 40), width=1)
    for k, x in enumerate(range(6, W, 18)):
        y = y0 + math.sin(x / 34) * amp + 3; on = (k + int(t * 3)) % 3 != 0; c = cols[k % 4] if on else shade(cols[k % 4], .5)
        d.ellipse([x - 2, y - 2, x + 2, y + 3], fill=c)
        if on: addglow(img, x, int(y), 6, c, .25)

@functools.lru_cache(None)
def drumstick():
    im = Image.new('RGBA', (22, 14), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([14, 5, 19, 8], fill=(250, 244, 230)); d.ellipse([17, 3, 21, 7], fill=(250, 244, 230)); d.ellipse([17, 6, 21, 10], fill=(250, 244, 230))
    d.ellipse([0, 0, 16, 13], fill=(190, 116, 46)); d.ellipse([2, 1, 12, 8], fill=(222, 152, 70))
    for p in ((4, 4), (8, 7), (6, 10), (11, 4)): d.point(p, fill=(150, 84, 30))
    return finish(im)

@functools.lru_cache(None)
def bucket():
    w, h = 56, 64; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k in range(4): im.alpha_composite(drumstick().rotate(60 + k * 25, expand=True), (6 + k * 9, 0))
    top, bot = 16, h - 1
    for k in range(8):
        x0 = 2 + k * 6.5; x1 = x0 + 6.5; col = (206, 32, 46) if k % 2 == 0 else (250, 248, 244)
        d.polygon([(x0, top), (x1, top), (x1 - (x1 - w / 2) * .12, bot), (x0 - (x0 - w / 2) * .12, bot)], fill=col)
    d.rectangle([1, top - 2, w - 2, top + 2], fill=(240, 236, 228), outline=(60, 40, 40))
    d.rounded_rectangle([12, 32, w - 13, 48], 3, fill=(250, 248, 244), outline=(160, 30, 40))
    CT(im, 'XMAS', 37, (160, 30, 40), F8, None, cx=w // 2)
    return finish(im)

@functools.lru_cache(None)
def cake():
    w, h = 76, 54; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([2, 40, w - 3, h - 1], fill=(200, 200, 210)); d.rectangle([8, 18, w - 9, 46], fill=(252, 246, 236)); d.ellipse([8, 38, w - 9, 52], fill=(252, 246, 236))
    d.rectangle([8, 30, w - 9, 33], fill=(240, 120, 130)); d.ellipse([8, 10, w - 9, 26], fill=(255, 252, 246))
    for k in range(6):
        x = 14 + k * 9; d.ellipse([x, 9, x + 7, 17], fill=(222, 30, 50)); d.point((x + 2, 11), fill=(255, 220, 220)); d.line([(x + 3, 8), (x + 4, 10)], fill=(60, 150, 60))
    d.rectangle([34, 0, 41, 9], fill=(255, 255, 255)); d.polygon([(34, 2), (41, 2), (37, -1)], fill=(222, 30, 50))
    return finish(im)

def jp(img, s_, cx, y, col=(255, 255, 255), font=None):
    font = font or FJ; w_ = int(font.getlength(s_)); T(img, s_, cx - w_ // 2, y, col, font, INK)

def table(img, y=318):
    d = ImageDraw.Draw(img); d.rectangle([20, y, 236, y + 10], fill=(150, 96, 56)); d.rectangle([20, y, 236, y + 2], fill=(190, 130, 80))
    d.rectangle([20, y + 10, 236, y + 62], fill=(118, 72, 40))

@functools.lru_cache(None)
def shop_bg():
    img = vgrad(W, H, [(0, (120, 30, 36)), (1, (70, 18, 24))]); d = ImageDraw.Draw(img)
    for x in range(0, W, 24): d.rectangle([x, 150, x + 12, 300], fill=(150, 40, 48))
    d.rectangle([0, 145, W, 150], fill=(250, 240, 220)); d.rectangle([0, 300, W, 306], fill=(250, 240, 220))
    d.rectangle([150, 160, 250, 240], fill=(30, 40, 80), outline=(250, 240, 220), width=3); d.line([(200, 160), (200, 240)], fill=(250, 240, 220), width=2)
    d.rounded_rectangle([40, 70, 230, 110], 6, fill=(250, 244, 230), outline=(206, 32, 46), width=3)
    jp(img, 'フライドチキン', 135, 80, (206, 32, 46))
    d.ellipse([28, 170, 78, 220], outline=(40, 130, 60), width=7); d.ellipse([46, 160, 60, 172], fill=(206, 32, 46))
    d.rectangle([0, 306, W, H], fill=(90, 50, 30))
    return img

@functools.lru_cache(None)
def store_front():
    img = vgrad(W, H, [(0, (14, 18, 46)), (1, (40, 44, 80))]); d = ImageDraw.Draw(img)
    d.rectangle([0, 92, W, 300], fill=(240, 232, 214)); d.rectangle([0, 92, W, 132], fill=(206, 32, 46))
    for x in range(0, W, 20): d.polygon([(x, 132), (x + 20, 132), (x + 10, 144)], fill=(206, 32, 46) if (x // 20) % 2 == 0 else (250, 248, 244))
    jp(img, 'フライドチキン', 135, 102, (255, 255, 255))
    d.rectangle([24, 160, 116, 280], fill=(250, 220, 150), outline=(120, 90, 60), width=3); d.rectangle([150, 160, 246, 280], fill=(250, 220, 150), outline=(120, 90, 60), width=3)
    d.rectangle([0, 300, W, H], fill=(150, 150, 160)); d.rectangle([0, 300, W, 304], fill=(210, 210, 220))
    return img

@functools.lru_cache(None)
def konbini_bg():
    img = vgrad(W, H, [(0, (236, 242, 246)), (1, (214, 224, 232))]); d = ImageDraw.Draw(img)
    d.rectangle([0, 52, W, 62], fill=(40, 150, 140)); d.rectangle([0, 62, W, 68], fill=(250, 210, 60))
    for k in range(3):
        y = 150 + k * 40; d.rectangle([150, y, 262, y + 4], fill=(150, 160, 176))
        for j in range(7): d.rectangle([154 + j * 15, y - 14, 165 + j * 15, y], fill=[(240, 120, 90), (90, 170, 230), (250, 210, 80), (130, 200, 120)][(j + k) % 4])
    d.rectangle([0, 262, 140, 300], fill=(200, 206, 216)); d.rectangle([8, 228, 132, 262], fill=(250, 240, 210), outline=(150, 160, 176), width=2)
    for j in range(5): img.alpha_composite(drumstick(), (14 + j * 23, 240))
    d.rectangle([0, 300, W, H], fill=(226, 230, 236))
    for y in range(306, H, 14): d.line([(0, y), (W, y)], fill=(210, 214, 222))
    return img

@functools.lru_cache(None)
def tv_room():
    img = home().copy(); d = ImageDraw.Draw(img)
    d.rounded_rectangle([46, 74, 210, 196], 10, fill=(120, 84, 50), outline=(70, 46, 26), width=3)
    d.rounded_rectangle([58, 84, 176, 186], 12, fill=(30, 30, 40))
    for k in range(3): d.ellipse([186, 96 + k * 22, 200, 110 + k * 22], fill=(200, 190, 170), outline=(70, 46, 26))
    d.line([(100, 74), (80, 50)], fill=(40, 40, 50), width=2); d.line([(140, 74), (162, 52)], fill=(40, 40, 50), width=2)
    return img

def tv_screen(img, t):
    scr = Image.new('RGBA', (110, 94), (250, 236, 210, 255)); sd = ImageDraw.Draw(scr)
    for k in range(10): sd.line([(0, k * 10 + int(t * 20) % 10), (110, k * 10 + int(t * 20) % 10)], fill=(236, 220, 196))
    scr.alpha_composite(bucket().resize((34, 39), Image.NEAREST), (6, 48))
    T(scr, 'クリスマスには', 4, 6, (206, 32, 46), FJ12, None); T(scr, 'ケンタッキー!', 4, 22, (206, 32, 46), FJ12, None)
    T(scr, '1974', 60, 66, (60, 40, 30), F8, None)
    scr = scr.resize((110, 94), Image.NEAREST); img.alpha_composite(scr, (62, 88))

@functools.lru_cache(None)
def turkey():
    im = Image.new('RGBA', (44, 32), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([2, 20, 42, 31], fill=(230, 230, 236)); d.ellipse([4, 4, 38, 26], fill=(196, 120, 54)); d.ellipse([8, 6, 28, 18], fill=(222, 150, 80))
    d.rectangle([34, 6, 40, 10], fill=(250, 244, 230)); d.rectangle([2, 8, 8, 12], fill=(250, 244, 230))
    return finish(im)

def scaled(sp, k): return sp.resize((max(1, int(sp.width * k)), max(1, int(sp.height * k))), Image.NEAREST)

def S1(t):
    a = LN[1]['a']; c1 = ch(1, 1); img = street('night').copy(); lights(img, t); snow(img, t)
    if t < c1:
        tag(img, TX['dyk'], 126, 120, pop(t, a + .05), font=F16 if len(TX['dyk']) <= 13 else F8)
        stand(img, guy('irving', 'handup', 'happy'), 126, FT)
        return img, 206
    put_c(img, bucket(), 126, 118, pop(t, c1) * 1.4)
    tag(img, TX['dinner'], 126, 184, pop(t, c1 + 1.2), c1=(255, 236, 150), c2=(250, 190, 70), font=F8)
    stand(img, guy('irving', 'stand', 'happy'), 190, FT)
    return img, 214

def S2(t):
    a = LN[2]['a']; c1 = ch(2, 1); img = temple().copy()
    tag(img, TX['notrel'], 126, 92, pop(t, a + .2), c1=(255, 255, 255), c2=(226, 232, 244), tc=(150, 30, 40), font=F8)
    if t >= c1:
        u = eo(seg(t, c1 + .2, c1 + 1.0)); n = max(1, int(round(1 * u))) if u > 0 else 0
        d = ImageDraw.Draw(img); d.rounded_rectangle([60, 118, 200, 190], 10, fill=(255, 255, 255), outline=(40, 40, 60), width=2)
        T(img, f'~{n}%', 74, 130, (206, 32, 46), F24, None); CT(img, TX['christ'], 166, (40, 40, 60), F8, None, cx=130)
        d.rectangle([176, 128, 180, 152], fill=(150, 120, 60)); d.rectangle([170, 134, 186, 138], fill=(150, 120, 60))
    stand(img, guy('irving', 'stand', 'neutral'), 190, FT)
    return img, 214

def S3(t):
    a = LN[3]['a']; c1 = ch(3, 1); img = shop_bg().copy(); hats = t >= c1 + 1.6
    yk, ik = ('yui_x', 'irving_x') if hats else ('yui', 'irving')
    if t < c1:
        tag(img, TX['date'], 126, 130, pop(t, a + .1), c1=(255, 200, 220), c2=(240, 110, 150), tc=(90, 10, 40), font=F8)
    for k in range(6):
        u = ((t - a) * .35 + k / 6) % 1; x = 60 + k * 30 + math.sin(t * 2 + k) * 6; y = 300 - u * 160
        if u < .9: ImageDraw.Draw(img).polygon([(x, y + 3), (x - 4, y - 1), (x - 2, y - 4), (x, y - 2), (x + 2, y - 4), (x + 4, y - 1)], fill=(255, 120, 160))
    eat = int(t * 2.2) % 2
    stand(img, guy(yk, 'hold', 'happy' if eat else 'neutral'), 64, FT, False); stand(img, guy(ik, 'hold', 'happy'), 188, FT, False)
    if t >= c1 + .4:
        put(img, drumstick(), 64 - 4, FT - 92 - (4 if eat else 0)); put(img, drumstick().transpose(Image.FLIP_LEFT_RIGHT), 188 - 18, FT - 92 - (0 if eat else 4))
    table(img)
    if t >= c1 + .2: put_c(img, bucket(), 126, 300, pop(t, c1 + .2))
    if hats and t < c1 + 2.0: sparkle(img, 72, FT - 128, 1); sparkle(img, 198, FT - 128, 1)
    return img, 206

def S4(t):
    a = LN[4]['a']; c1, c2 = ch(4, 1), ch(4, 2)
    if t < c2:
        img = street('day').copy()
        if t < c1: tag(img, TX['how'], 126, 120, pop(t, a + .05))
        else:
            calendar(img, 126, 112, TX['opened'], '1970', col=(206, 32, 46), font=F16)
            put_c(img, store_front().crop((0, 92, W, 300)).resize((135, 104), Image.BOX), 126, 196, pop(t, c1 + .5) * .8)
        stand(img, guy('irving', 'stand', 'neutral'), 190 if t >= c1 else 126, FT)
        return img, 206 if t < c1 else 262
    img = tv_room().copy(); tv_screen(img, t)
    tag(img, TX['slogan'], 126, 203, pop(t, c2 + 1.4), c1=(255, 236, 150), c2=(250, 190, 70), font=F8)
    stand(img, guy('irving', 'stand', 'happy'), 190, FT)
    return img, 222

def S5(t):
    a = LN[5]['a']; c1, c2 = ch(5, 1), ch(5, 2); img = board_bg((232, 238, 248), (204, 214, 234))
    if t < c2:
        stand(img, guy('tour1', 'stand', 'sad' if t < c1 else 'happy'), 70, FT); stand(img, guy('tour2', 'stand', 'sad' if t < c1 else 'happy'), 140, FT)
        d = ImageDraw.Draw(img); d.ellipse([60, 70, 200, 170], fill=(255, 255, 255), outline=(40, 40, 60), width=2)
        d.ellipse([84, 174, 96, 184], fill=(255, 255, 255), outline=(40, 40, 60)); d.ellipse([74, 188, 82, 196], fill=(255, 255, 255), outline=(40, 40, 60))
        if t < c1: put_c(img, turkey(), 130, 112, 1.4); xmark(img, 130, 114, 18); CT(img, TX['turkey'], 146, (206, 32, 46), F8, None, cx=130)
        else: put_c(img, bucket(), 130, 120, pop(t, c1) * .9); check(img, 168, 98, 8)
        return img, 210
    stand(img, guy('boss', 'stand', 'neutral'), 126, FT)
    put_c(img, bucket(), 126, 120, .9); stamp(img, TX['myth'], 126, 120, t, c2 + 1.6, rot=-12)
    return img, 206

def S6(t):
    a = LN[6]['a']; c1, c2 = ch(6, 1), ch(6, 2); img = store_front().copy(); snow(img, t, 40)
    q = [('worker', 34), ('partner', 78), ('friend', 122), ('tour1', 166), ('irving_x', 206)]
    for k, (kind, x) in enumerate(q):
        sp = scaled(guy(kind, 'stand', 'tired' if t >= c1 and kind != 'irving_x' else 'neutral'), .78); put(img, sp, x - sp.width // 2, FT - sp.height + 2)
    if t < c1: tag(img, TX['worked'], 135, 196, pop(t, a + .1), c1=(170, 255, 170), c2=(70, 200, 110), tc=(10, 60, 20))
    elif t < c2:
        d = ImageDraw.Draw(img); d.rounded_rectangle([20, 146, 120, 196], 6, fill=(255, 255, 255), outline=(206, 32, 46), width=2)
        CT(img, TX['reserved'], 156, (206, 32, 46), F8, None, cx=70); CT(img, '12/24', 174, (40, 40, 60), F8, None, cx=70)
        d.ellipse([160, 140, 214, 194], fill=(255, 255, 255), outline=(40, 40, 60), width=3); d.line([(187, 167), (187, 148)], fill=(40, 40, 60), width=3)
        d.line([(187, 167), (200, 174)], fill=(40, 40, 60), width=3); CT(img, '2H', 200, (255, 255, 255), F16, INK, cx=187)
    else:
        calendar(img, 74, 186, TX['dec24'], '24', col=(206, 32, 46))
        tag(img, TX['busiest'], 190, 186, pop(t, c2 + .8), c1=(255, 236, 150), c2=(250, 190, 70), font=F24)
    return img, 236

def S7(t):
    a = LN[7]['a']; c1, c2 = ch(7, 1), ch(7, 2); img = konbini_bg().copy()
    d = ImageDraw.Draw(img); d.rounded_rectangle([14, 80, 136, 140], 4, fill=(255, 248, 232), outline=(206, 32, 46), width=2)
    jp(img, 'クリスマスチキン', 75, 88, (206, 32, 46), FJ12); jp(img, '予約受付中', 75, 108, (40, 40, 60), FJ12)
    if t < c1: tag(img, TX['conbini'], 196, 104, pop(t, a + .05), c1=(255, 236, 150), c2=(250, 190, 70))
    elif t < c2:
        chip(img, '7-ELEVEN', 200, 92, 1.0 if t >= c1 + .5 else 0); chip(img, 'FAMILYMART', 200, 114, 1.0 if t >= c1 + 1.0 else 0)
        tag(img, TX['sets'], 126, 186, pop(t, c1 + 1.6), font=F8)
    else:
        box = Image.new('RGBA', (90, 60), (250, 244, 230, 255)); bd = ImageDraw.Draw(box); bd.rectangle([0, 0, 89, 12], fill=(206, 32, 46))
        CT(box, TX['pcs'], 3, (255, 255, 255), F8, None, cx=45)
        for k in range(9): box.alpha_composite(drumstick(), (4 + (k % 3) * 28, 16 + (k // 3) * 14))
        put_c(img, finish(box, ol=(80, 30, 30)), 196, 112, pop(t, c2 + .2))
        tag(img, '¥3,144', 196, 166, pop(t, c2 + 1.0), c1=(255, 236, 150), c2=(250, 190, 70), font=F16)
    stand(img, guy('yui_x', 'stand', 'happy'), 70, FT); stand(img, guy('irving_x', 'stand', 'happy'), 150, FT)
    return img, 214

def S8(t):
    a = LN[8]['a']; c1 = ch(8, 1); img = street('night').copy(); lights(img, t); snow(img, t)
    put_c(img, cake(), 126, 116, pop(t, a + .1) * 1.3)
    if t >= c1: tag(img, TX['cake'], 126, 176, pop(t, c1), c1=(255, 200, 200), c2=(220, 40, 60), tc=(255, 255, 255)); jp(img, 'メリークリスマス', 126, 194, (255, 236, 150), FJ12)
    stand(img, guy('yui_x', 'handup', 'happy'), 92, FT); stand(img, guy('irving_x', 'handup', 'happy'), 168, FT)
    return img, 222

def S9(t):
    a = LN[9]['a']; c1 = ch(9, 1); img = outro_bg().copy(); snow(img, t, 50, .8)
    addglow(img, 126, 170, 120, (255, 255, 255), .18)
    wink = (a + 1.2 <= t < a + 1.8) or t >= c1 + 1.0
    zoom = eo(seg(t, a - .16, a + .5)); sp = closeup_x('wink' if wink else 'happy')
    if zoom < 1: sp = scaled(sp, .6 + .4 * zoom)
    put(img, sp, 126 - sp.width // 2, 285 - sp.height)
    if wink: sparkle(img, 126 + 34, 112, 1)
    d = ImageDraw.Draw(img); d.rectangle([0, 285, W, 289], fill=(206, 32, 46)); d.rectangle([0, 289, W, 293], fill=(40, 150, 70))
    tag(img, TX['follow'], 126, 340, pop(t, a + .8), c1=(255, 255, 255), c2=(226, 232, 244), tc=(0, 45, 128))
    if t > DUR - .9: img = fade(img, seg(t, DUR - .9, DUR - .1))
    return img, 300

SCENES = [(f's{i}', globals()[f'S{i}'], i) for i in range(1, 10)]
