# ═════════════ eu-passport story (shared EN/ES; LANG set by the project) ═════════════
TX = {
    'en': dict(dyk='DID YOU KNOW?', yrs='YEARS', two='2 YEARS', list='THE LIST', seph='SEPHARDIC', eu='EU CITIZEN',
               live='LIVE', work='WORK', study='STUDY', ctry='COUNTRIES', vf='VISA-FREE', es='SPAIN', us='USA', src='HENLEY INDEX · JUL 2026',
               best='THE BEST PART', both='KEEP BOTH', rules='THE RULES', legal='LEGAL', cont='CONTINUOUS', tour='TOURIST',
               exam='CCSE EXAM', lang='LANGUAGE', exempt='EXEMPT', wait='WAIT', ten='10 YEARS', mine='MY TURN', follow='+ FOLLOW'),
    'es': dict(dyk='¿SABÍAS ESTO?', yrs='AÑOS', two='2 AÑOS', list='LA LISTA', seph='SEFARDÍES', eu='CIUDADANO UE',
               live='VIVIR', work='TRABAJAR', study='ESTUDIAR', ctry='PAÍSES', vf='SIN VISA', es='ESPAÑA', us='EE. UU.', src='ÍNDICE HENLEY · JUL 2026',
               best='LO MEJOR', both='LOS DOS', rules='LAS REGLAS', legal='LEGAL', cont='CONTINUA', tour='TURISTA',
               exam='EXAMEN CCSE', lang='IDIOMA', exempt='NO HACE FALTA', wait='ESPERA', ten='10 AÑOS', mine='ME TOCA', follow='+ SEGUIR'),
}[LANG]

def fl(kind, w=30, h=20):
    """Simplified pixel flags. Falls back to the license-video flag() for us/es/dr/ar/co/pe."""
    if kind in ('us', 'es', 'dr', 'ar', 'co', 'pe'): return flag(kind, w, h)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    R, Wt, B, Y, G, LB, N = (206, 17, 38), (255, 255, 255), (0, 56, 147), (252, 209, 22), (0, 135, 70), (116, 172, 223), (0, 40, 104)
    def hs(*cols):
        for k, c in enumerate(cols): d.rectangle([0, h * k / len(cols), w, h * (k + 1) / len(cols)], fill=c)
    def vs(*cols):
        for k, c in enumerate(cols): d.rectangle([w * k / len(cols), 0, w * (k + 1) / len(cols), h], fill=c)
    dot = lambda c=(240, 180, 20), r=2: d.ellipse([w / 2 - r, h / 2 - r, w / 2 + r, h / 2 + r], fill=c)
    if kind == 'bo': hs(R, Y, G)
    elif kind == 'cl': d.rectangle([0, 0, w, h], fill=R); d.rectangle([0, 0, w, h / 2], fill=Wt); d.rectangle([0, 0, w / 3, h / 2], fill=B); d.point((w / 6, h / 4), fill=Wt)
    elif kind == 'cr': hs(B, Wt, R, R, Wt, B)
    elif kind == 'cu': hs(B, Wt, B, Wt, B); d.polygon([(0, 0), (w * .45, h / 2), (0, h)], fill=R)
    elif kind == 'ec': d.rectangle([0, 0, w, h], fill=Y); d.rectangle([0, h / 2, w, 3 * h / 4], fill=B); d.rectangle([0, 3 * h / 4, w, h], fill=R); dot((120, 90, 40))
    elif kind == 'sv': hs(B, Wt, B); dot((200, 170, 60))
    elif kind == 'gt': vs(LB, Wt, LB); dot((60, 140, 70))
    elif kind == 'hn': hs(B, Wt, B); dot(B, 1)
    elif kind == 'mx': vs(G, Wt, R); dot((140, 90, 40))
    elif kind == 'ni': hs(B, Wt, B); dot((80, 160, 210), 2)
    elif kind == 'pa': d.rectangle([0, 0, w, h], fill=Wt); d.rectangle([w / 2, 0, w, h / 2], fill=R); d.rectangle([0, h / 2, w / 2, h], fill=B)
    elif kind == 'py': hs(R, Wt, B); dot((60, 120, 60))
    elif kind == 'uy':
        hs(Wt, B, Wt, B, Wt, B, Wt, B, Wt); d.rectangle([0, 0, w * .4, h * 5 / 9], fill=Wt); d.ellipse([w * .2 - 3, h * .28 - 3, w * .2 + 3, h * .28 + 3], fill=(252, 209, 22))
    elif kind == 've':
        hs(Y, B, R)
        for k in range(5): d.point((w / 2 - 6 + k * 3, h / 2 - 1 - abs(k - 2)), fill=Wt)
    elif kind == 'br': d.rectangle([0, 0, w, h], fill=G); d.polygon([(w / 2, 2), (w - 3, h / 2), (w / 2, h - 2), (3, h / 2)], fill=Y); d.ellipse([w / 2 - 5, h / 2 - 5, w / 2 + 5, h / 2 + 5], fill=N)
    elif kind == 'pt': d.rectangle([0, 0, w, h], fill=R); d.rectangle([0, 0, w * .4, h], fill=(0, 102, 0)); d.ellipse([w * .4 - 4, h / 2 - 4, w * .4 + 4, h / 2 + 4], fill=Y)
    elif kind == 'ph': hs(N, R); d.polygon([(0, 0), (w * .45, h / 2), (0, h)], fill=Wt); d.ellipse([w * .12 - 2, h / 2 - 2, w * .12 + 2, h / 2 + 2], fill=Y)
    elif kind == 'ad': vs(B, Y, R); dot((180, 120, 40))
    elif kind == 'gq': hs(G, Wt, R); d.polygon([(0, 0), (w * .3, h / 2), (0, h)], fill=(0, 115, 206))
    d.rectangle([0, 0, w - 1, h - 1], outline=(30, 30, 40)); return im

@functools.lru_cache(None)
def eu_flag(w=120, h=80):
    im = Image.new('RGBA', (w, h), (0, 51, 153, 255)); d = ImageDraw.Draw(im); cx, cy, r = w / 2, h / 2, h * .32
    for k in range(12):
        a = k / 12 * 6.283; x, y = cx + math.cos(a) * r, cy + math.sin(a) * r
        d.rectangle([x - 1, y - 3, x + 1, y + 3], fill=(255, 204, 0)); d.rectangle([x - 3, y - 1, x + 3, y + 1], fill=(255, 204, 0))
    d.rectangle([0, 0, w - 1, h - 1], outline=(20, 20, 40)); return finish(im)

@functools.lru_cache(None)
def pass_es():
    w, h = 74, 96; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); gold = (230, 200, 110)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 4, fill=(118, 26, 44), outline=(40, 8, 16))
    CT(im, 'UNIÓN', 7, gold, F8, None, cx=w // 2); CT(im, 'EUROPEA', 17, gold, F8, None, cx=w // 2); CT(im, 'ESPAÑA', 30, gold, F8, None, cx=w // 2)
    d.ellipse([w // 2 - 13, 44, w // 2 + 13, 70], outline=gold, width=2); im.alpha_composite(flag('es', 18, 12), (w // 2 - 9, 51))
    CT(im, 'PASA-', 76, gold, F8, None, cx=w // 2); CT(im, 'PORTE', 85, gold, F8, None, cx=w // 2)
    return finish(im)

def big_num(img, s_, cx, y, col=(255, 214, 60)):
    T(img, s_, cx - tw(s_, F24) // 2, y, col, F24, INK, 2)

def vbar(img, x, y, label, n, u, col, fk):
    d = ImageDraw.Draw(img); img.alpha_composite(fl(fk, 18, 12), (x, y)); T(img, label, x + 24, y + 2, (255, 255, 255), F8, INK)
    full = 150; p = full * u * n / 190
    d.rectangle([x, y + 16, x + full, y + 30], fill=(20, 30, 70), outline=(255, 255, 255)); d.rectangle([x + 2, y + 18, x + 2 + p - 4, y + 28], fill=col)
    T(img, str(int(round(n * u))), x + full + 6, y + 19, (255, 255, 255), F8, INK)

def camera_icon(img, cx, cy):
    d = ImageDraw.Draw(img); d.rounded_rectangle([cx - 18, cy - 10, cx + 18, cy + 14], 4, fill=(60, 64, 80), outline=INK)
    d.rectangle([cx - 8, cy - 15, cx + 4, cy - 10], fill=(60, 64, 80)); d.ellipse([cx - 8, cy - 6, cx + 8, cy + 10], fill=(150, 200, 240), outline=INK)

LATAM = ['dr', 'mx', 'co', 'ar', 'pe', 've', 'cl', 'ec', 'bo', 'py', 'uy', 'cu', 'cr', 'pa', 'gt', 'hn', 'sv', 'ni']
EXTRA = ['br', 'pt', 'ph', 'ad', 'gq']

def S1(t):
    a = LN[1]['a']; c1 = ch(1, 1); img = outro_bg().copy(); addglow(img, 126, 120, 110, (255, 255, 255), .15)
    if t < c1:
        tag(img, TX['dyk'], 126, 120, pop(t, a + .05), font=F16 if len(TX['dyk']) <= 13 else F8)
        stand(img, guy('irving', 'handup', 'happy'), 126, FT)
        return img, 206
    put_c(img, pass_es(), 126, 118, pop(t, c1))
    tag(img, TX['two'], 126, 184, pop(t, c1 + 1.6), c1=(255, 236, 150), c2=(250, 190, 70))
    stand(img, guy('irving', 'stand', 'happy'), 190, FT)
    return img, 214

def S2(t):
    a = LN[2]['a']; c1 = ch(2, 1); img = board_bg()
    calendar(img, 70, 120, TX['yrs'], '10', col=(150, 40, 60))
    if t >= a + 2.2: xmark(img, 70, 124, 16)
    if t >= c1:
        arrow(img, 112, 150, 120, u=eo(seg(t, c1 + .2, c1 + .6)))
        calendar(img, 196, 120, TX['yrs'], '2', col=(30, 140, 70))
        if t >= c1 + 1.6: check(img, 228, 150, 9)
    stand(img, guy('irving', 'stand', 'neutral' if t < c1 else 'happy'), 126, FT)
    return img, 206

def S3(t):
    a = LN[3]['a']; b = LN[4]['a'] - .3; img = board_bg((236, 240, 250), (210, 218, 236))
    tag(img, TX['list'], 135, 62, pop(t, a), font=F8)
    allf = LATAM + EXTRA; cols, fw, fh, gx, gy = 6, 30, 20, 37, 26; x0 = 135 - (cols * gx - 8) // 2
    for k, fk in enumerate(allf):
        x, y = x0 + (k % cols) * gx, 82 + (k // cols) * gy
        t0 = a + k * .03 if k < len(LATAM) else a + .6 + (k - len(LATAM)) * (b - a - 1.6) / len(EXTRA)
        s = pop(t, t0)
        if s <= 0: continue
        f = fl(fk, fw, fh)
        if k >= len(LATAM): ImageDraw.Draw(img).rectangle([x - 2, y - 2, x + fw + 1, y + fh + 1], outline=(255, 190, 40), width=2)
        put_c(img, f, x + fw // 2, y + fh // 2, s)
    if t >= b - .9: chip(img, TX['seph'], 135, 196, 1.0, col=(255, 236, 150))
    stand(img, guy('irving', 'stand', 'happy'), 126, FT)
    return img, 222

def S4(t):
    a = LN[4]['a']; c1, c2 = ch(4, 1), ch(4, 2); img = outro_bg().copy()
    put_c(img, eu_flag(), 126, 110, pop(t, a + .1))
    if t >= c1:
        put_c(img, pass_es(), 196, 140, pop(t, c1) * .8); tag(img, TX['eu'], 110, 176, pop(t, c1 + .5), c1=(255, 236, 150), c2=(250, 190, 70), font=F8)
    if t >= c2:
        for k, lab in enumerate((TX['live'], TX['work'], TX['study'])):
            if t >= c2 + .5 + k * .5: chip(img, lab, 64, 252 + k * 26, 1.0); check(img, 128, 252 + k * 26, 6)
        if t >= c2 + 2.2: big_num(img, '27', 64, 326); CT(img, TX['ctry'], 352, (255, 255, 255), F8, INK, cx=64)
    stand(img, guy('irving', 'stand', 'happy'), 190, FT)
    return img, 206

def S5(t):
    a = LN[5]['a']; c1 = ch(5, 1); img = outro_bg().copy()
    put_c(img, pass_es(), 64, 120, pop(t, a + .1) * .9)
    u = eo(seg(t, a + .3, a + 1.8)); big_num(img, str(int(186 * u)), 176, 92); CT(img, TX['vf'], 124, (255, 255, 255), F8, INK, cx=176)
    if t >= c1:
        v = eo(seg(t, c1, c1 + 1.0)); vbar(img, 20, 236, TX['es'], 186, v, (255, 196, 0), 'es'); vbar(img, 20, 276, TX['us'], 180, v, (150, 170, 220), 'us')
        T(img, TX['src'], 20, 318, (200, 210, 240), F8, INK)
    return img, 206

def S6(t):
    a = LN[6]['a']; c1, c2 = ch(6, 1), ch(6, 2); img = board_bg((248, 236, 226), (230, 212, 200))
    if t < c1:
        tag(img, TX['best'], 126, 120, pop(t, a + .05), c1=(255, 236, 150), c2=(250, 190, 70))
        stand(img, guy('irving', 'handup', 'happy'), 126, FT)
        return img, 206
    put_c(img, passport('dr'), 70, 120, pop(t, c1)); put_c(img, pass_es(), 190, 120, pop(t, c1 + .3) * .78)
    T(img, '+', 124, 112, (40, 40, 60), F24, None)
    if t >= c2: check(img, 230, 160, 9); tag(img, TX['both'], 126, 176, pop(t, c2 + .1), c1=(170, 255, 170), c2=(70, 200, 110), tc=(10, 60, 20), font=F8)
    stand(img, guy('irving', 'stand', 'happy'), 126, FT)
    return img, 206

def S7(t):
    a = LN[7]['a']; c1, c2 = ch(7, 1), ch(7, 2); img = spain_bg().copy()
    if t < c1:
        tag(img, TX['rules'], 126, 120, pop(t, a + .05), c1=(255, 236, 150), c2=(250, 190, 70))
        stand(img, guy('irving', 'stand', 'neutral'), 126, FT)
        return img, 206
    put_c(img, card('tie'), 70, 104, pop(t, c1) * .8)
    n = 1 if t < c1 + 1.4 else 2; calendar(img, 196, 104, TX['yrs'], str(n), col=(30, 140, 70))
    chip(img, TX['legal'], 70, 162, 1.0 if t >= c1 + .8 else 0); chip(img, TX['cont'], 186, 162, 1.0 if t >= c1 + 1.6 else 0)
    if t >= c2:
        camera_icon(img, 190, 276); xmark(img, 190, 278, 16); CT(img, TX['tour'], 300, (255, 255, 255), F8, INK, cx=190)
    stand(img, guy('irving', 'stand', 'neutral' if t < c2 else 'shock'), 70, FT)
    return img, 206

def S8(t):
    a = LN[8]['a']; c1, c2 = ch(8, 1), ch(8, 2); img = school_bg().copy()
    paper = Image.new('RGBA', (96, 110), (255, 255, 255, 255)); pd = ImageDraw.Draw(paper); T(paper, 'CCSE', 8, 8, (206, 32, 52), F16, None)
    for k in range(4):
        y = 34 + k * 18; pd.rectangle([8, y, 18, y + 10], outline=(60, 60, 80)); pd.rectangle([24, y + 3, 86, y + 6], fill=(190, 196, 210))
        if t >= a + .6 + k * .5: pd.line([(9, y + 5), (12, y + 9), (18, y + 1)], fill=(40, 170, 80), width=2)
    put(img, finish(paper, ol=(40, 40, 60)), 22, 82)
    CT(img, TX['exam'], 198, (255, 255, 255), F8, INK, cx=70)
    if t >= c1:
        chip(img, 'DELE · ' + TX['lang'], 190, 94, 1.0); tag(img, TX['exempt'], 190, 118, pop(t, c1 + .3), c1=(170, 255, 170), c2=(70, 200, 110), tc=(10, 60, 20), font=F8)
    if t >= c2: calendar(img, 196, 178, TX['wait'], '1-2', col=(0, 45, 128), font=F16)
    stand(img, guy('irving', 'stand', 'neutral'), 126, FT)
    return img, 222

def S9(t):
    a = LN[9]['a']; c1 = ch(9, 1); img = spain_bg().copy()
    put_c(img, passport('us'), 70, 104, pop(t, a + .05)); CT(img, TX['ten'], 150, (255, 120, 120), F8, INK, cx=70)
    put_c(img, passport('dr'), 196, 104, pop(t, a + .4)); CT(img, TX['two'], 150, (150, 255, 150), F8, INK, cx=196)
    if t >= c1:
        check(img, 228, 80, 8); tag(img, TX['mine'], 196, 178, pop(t, c1 + .3), c1=(170, 255, 170), c2=(70, 200, 110), tc=(10, 60, 20), font=F8)
    stand(img, guy('irving', 'handup' if t >= c1 else 'stand', 'happy' if t >= c1 else 'neutral'), 126, FT)
    return img, 206

def S10(t):
    a = LN[10]['a']; c1 = ch(10, 1); img = outro_bg().copy()
    addglow(img, 126, 170, 120, (255, 255, 255), .18)
    wink = (a + 1.2 <= t < a + 1.8) or t >= c1 + 1.0
    zoom = eo(seg(t, a - .16, a + .5)); sp = closeup('wink' if wink else 'happy')
    if zoom < 1: sp = sp.resize((max(1, int(sp.width * (.6 + .4 * zoom))), max(1, int(sp.height * (.6 + .4 * zoom)))), Image.NEAREST)
    put(img, sp, 126 - sp.width // 2, 285 - sp.height)
    if wink: sparkle(img, 126 + 34, 112, 1)
    d = ImageDraw.Draw(img); d.rectangle([0, 285, W, 289], fill=(198, 11, 30)); d.rectangle([0, 289, W, 293], fill=(255, 196, 0))
    tag(img, TX['follow'], 126, 340, pop(t, a + .8), c1=(255, 255, 255), c2=(226, 232, 244), tc=(0, 45, 128))
    if t > DUR - .9: img = fade(img, seg(t, DUR - .9, DUR - .1))
    return img, 300

SCENES = [(f's{i}', globals()[f'S{i}'], i) for i in range(1, 11)]
