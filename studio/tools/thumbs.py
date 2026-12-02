import sys, os
"""9:16 Reel cover. usage: thumbs.py <project_dir> <variant> <out.png>
variants: lic_es, lic_en (license-loophole), et_es, et_en (eticket-reconnecting).
Keeps title + face inside the centre 3:4 band (native y 60-420) that the Instagram profile grid shows."""
proj, which, OUTFILE = os.path.abspath(sys.argv[1]), sys.argv[2], os.path.abspath(sys.argv[3])
os.chdir(proj); sys.argv = ['x', 'none']
__file__ = os.path.join(proj, 'vert.py'); exec(open('vert.py').read().split("if __name__ == '__main__':")[0])
from PIL import Image, ImageDraw

def big_text(img, s_, cy, col, font=F24, cx=W // 2):
    T(img, s_, cx - tw(s_, font) // 2, cy, col, font, INK, 2)

def save(img, name):
    img.convert('RGB').resize((1080, 1920), Image.NEAREST).save(OUTFILE)

if which.startswith('lic'):
    es = which == 'lic_es'
    img = outro_bg().copy(); addglow(img, 135, 150, 130, (255, 255, 255), .15)
    big_text(img, '¿LICENCIA' if es else 'US LICENSE', 80, (255, 255, 255)); big_text(img, 'EN ESPAÑA?' if es else 'IN SPAIN?', 110, (255, 214, 60))
    put_c(img, card('us'), 70, 180, .78); xmark(img, 70, 180, 14)
    put_c(img, card('dr'), 200, 180, .78); check(img, 236, 202, 9)
    CT(img, 'EE. UU.' if es else 'USA', 216, (255, 255, 255), F8, INK, cx=70); CT(img, 'REP. DOM.', 216, (255, 255, 255), F8, INK, cx=200)
    tag(img, 'EL TRUCO' if es else 'THE TRICK', 135, 246, 1.0, c1=(170, 255, 170), c2=(70, 200, 110), tc=(10, 60, 20))
    sp = closeup('wink'); put(img, sp, 135 - sp.width // 2, 270); sparkle(img, 135 + 34, 270 + 52, 1)
    save(img, f'thumb-licencia-{"es" if es else "en"}.png')
else:
    img = vgrad(W, H, [(0, (34, 30, 70)), (1, (14, 12, 34))]); d = ImageDraw.Draw(img)
    for k in range(18):
        a = k / 18 * 6.283; d.polygon([(135, 250), (135 + math.cos(a) * 400, 250 + math.sin(a) * 400), (135 + math.cos(a + .17) * 400, 250 + math.sin(a + .17) * 400)], fill=(44, 38, 88) if k % 2 else (36, 32, 76))
    crd = Image.new('RGBA', (224, 76), (255, 255, 255, 255)); put(crd, LOGO_L, 12, 10); put(img, finish(crd, ol=(0, 45, 128)), 23, 72)
    en = which == 'et_en'
    big_text(img, 'FORM' if en else '¿SE BORRÓ', 160, (255, 255, 255)); big_text(img, 'ERASED?' if en else 'TODO?', 190, (255, 90, 90))
    sp = closeup('shock'); sp = sp.resize((int(sp.width * .72), int(sp.height * .72)), Image.NEAREST); put(img, sp, 4, 420 - sp.height + 40)
    device(img, 196, 332, reconnect_over(form_scr(116, 200, 0, 0, .4), .4).resize((92, 160), Image.BOX), glowc=(255, 200, 80))
    tag(img, 'BUG', 214, 236, 1.0, c1=(150, 255, 150), c2=(60, 180, 80), tc=(10, 50, 20))
    put(img, bug_spr(0), 146, 226)
    save(img, 'thumb-eticket-es.png')
