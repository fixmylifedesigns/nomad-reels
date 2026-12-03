"""Tighten ElevenLabs lines (pauses -> 0.28 s, tempo x1.08), lay them on one timeline, find phrase spans -> voice.wav + timeline.json"""
import subprocess, numpy as np, json, soundfile as sf, sys
VO = sys.argv[1]; SR = 48000; FR = 480; TEMPO = 1.08; MAXP = .28; GAP = .32; LEAD = .45
CH = {1: ['¿Sabías esto?', 'En Japón, la cena de Navidad es un cubo de KFC.'], 2: ['Aquí la Navidad no es una fiesta religiosa.', 'Solo cerca del 1% de los japoneses es cristiano.'], 3: ['La Nochebuena es noche de citas, más romántica que San Valentín.', 'Así que lo hicimos al estilo japonés: gorros de Santa y pollo frito.'], 4: ['¿Cómo empezó esto?', 'KFC abrió en Japón en 1970.', 'En 1974 lanzó su campaña de Navidad: ¡Kurisumasu ni wa Kentakkii! ¡Kentucky para Navidad!'], 5: ['La historia dice que unos extranjeros no encontraban pavo,', 'y compraron pollo frito.', 'El gerente al que le dan el crédito admitió después que le decía a la gente que era una tradición occidental. No lo era.'], 6: ['Pero funcionó.', 'Hoy la gente reserva con semanas de anticipación, y las filas pueden durar hasta 2 horas.', 'El 24 de diciembre es el día más fuerte de KFC Japón, unas 10 veces un día normal.'], 7: ['Las tiendas de conveniencia también se unieron.', '7-Eleven y FamilyMart venden combos de pollo navideño que puedes reservar.', 'El combo fiesta de FamilyMart trae 9 piezas de pollo por unos 3,100 yenes.'], 8: ['Súmale un pastel navideño de fresas,', 'y esa es la Navidad en Japón.'], 9: ['Si te gustan videos como este, sígueme.', 'Tu nómada digital dominicano favorito.']}
NL = 9
def load(f):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f, '-af', f'atempo={TEMPO}', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()
out, tl, t = [], [], LEAD
out.append(np.zeros(int(LEAD * SR), np.float32))
for i in range(1, NL + 1):
    x = load(f'{VO}/L{i:02d}.mp3'); n = len(x) // FR; x = x[:n * FR]
    e = np.sqrt((x.reshape(n, FR) ** 2).mean(1)); on = e > .01
    idx = np.where(on)[0]; x = x[idx[0] * FR:(idx[-1] + 1) * FR]; on = on[idx[0]:idx[-1] + 1]
    # find runs of silence; keep MAXP of each long one, crossfade the cut
    keep = np.ones(len(on), bool); segs = []; s0 = 0; k = 0; maxf = int(MAXP * SR / FR)
    while k < len(on):
        if not on[k]:
            j = k
            while j < len(on) and not on[j]: j += 1
            if (j - k) * FR / SR > .3:
                segs.append((s0, k)); s0 = j
                if j - k > maxf: keep[k + maxf // 2:j - maxf // 2] = False
            k = j
        else: k += 1
    segs.append((s0, len(on)))
    newpos = np.cumsum(keep) - 1  # frame index in output for kept frames
    y = x.reshape(-1, FR)[keep].reshape(-1)
    spans = [(t + newpos[a] * FR / SR, t + (newpos[b - 1] + 1) * FR / SR) for a, b in segs]
    chunks = CH[i]
    if len(spans) != len(chunks):  # fall back: split the whole line by characters
        a, b = spans[0][0], spans[-1][1]; L = sum(len(c) for c in chunks); acc = 0; spans = []
        for c in chunks: spans.append((a + (b - a) * acc / L, a + (b - a) * (acc + len(c)) / L)); acc += len(c)
        print('line', i, 'fallback')
    tl.append(dict(line=i, a=round(t, 3), b=round(t + len(y) / SR, 3), chunks=[dict(text=c, a=round(s[0], 3), b=round(s[1], 3)) for c, s in zip(chunks, spans)]))
    out.append(y); out.append(np.zeros(int(GAP * SR), np.float32)); t += len(y) / SR + GAP
v = np.concatenate(out); v = np.concatenate([v, np.zeros(int(1.6 * SR), np.float32)])
sf.write('voice.wav', v, SR, subtype='FLOAT')
json.dump(dict(dur=round(len(v) / SR, 3), lines=tl), open('timeline.json', 'w'), indent=1, ensure_ascii=False)
for L in tl: print(L['line'], L['a'], L['b'], len(L['chunks']))
print('total', round(len(v) / SR, 2))
