"""Tighten ElevenLabs lines (pauses -> 0.28 s, tempo x1.08), lay them on one timeline, find phrase spans -> voice.wav + timeline.json"""
import subprocess, numpy as np, json, soundfile as sf, sys
VO = sys.argv[1]; SR = 48000; FR = 480; TEMPO = 1.08; MAXP = .28; GAP = .32; LEAD = .45
CH = {1: ['¿Sabías esto?', 'Si eres de uno de estos países, puedes tener pasaporte europeo en solo 2 años.'], 2: ['Normalmente, España pide 10 años de residencia legal para pedir la nacionalidad.', 'Pero si eres latinoamericano de nacimiento, son solo 2.'], 3: ['Lo mismo aplica para Brasil, Portugal, Filipinas, Andorra, Guinea Ecuatorial y los sefardíes.'], 4: ['¿Y para qué sirve?', 'Con el pasaporte español eres ciudadano de la Unión Europea.', 'Puedes vivir, trabajar y estudiar en cualquiera de sus 27 países, sin visa.'], 5: ['Además, entras sin visa a 186 destinos.', 'Más que con el pasaporte de Estados Unidos.'], 6: ['Y lo mejor:', 'no tienes que renunciar a tu nacionalidad.', 'Te quedas con los dos pasaportes.'], 7: ['Las reglas:', '2 años de residencia legal y continua en España, justo antes de aplicar.', 'El tiempo de turista no cuenta.'], 8: ['También pasas el CCSE, un examen sobre la Constitución y la cultura de España.', 'Si hablas español, no necesitas el examen de idioma.', 'La respuesta puede tardar de 1 a 2 años.'], 9: ['Un americano, en cambio, necesita 10 años.', 'Yo soy dominicano, así que lo voy a intentar con mi mudanza a España.'], 10: ['Si quieres ver si funciona, sígueme.', 'Tu nómada digital dominicano favorito.']}
NL = 10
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
