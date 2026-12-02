"""Tighten ElevenLabs lines (pauses -> 0.28 s, tempo x1.08), lay them on one timeline, find phrase spans -> voice.wav + timeline.json"""
import subprocess, numpy as np, json, soundfile as sf, sys
VO = sys.argv[1]; SR = 48000; FR = 480; TEMPO = 1.08; MAXP = .28; GAP = .32; LEAD = .45
CH = {1: ['Did you know?', "If you're from one of these countries, you can get a European passport in just 2 years."], 2: ['Normally, Spain asks for 10 years of legal residence before you can apply for citizenship.', "But if you were born a citizen of a Latin American country, it's only 2."], 3: ['The same goes for Brazil, Portugal, the Philippines, Andorra, Equatorial Guinea and Sephardic Jews.'], 4: ['Why does it matter?', 'A Spanish passport makes you a citizen of the European Union.', 'You can live, work and study in any of its 27 countries, no visa needed.'], 5: ['It also gets you into 186 destinations without a visa.', "That's more than a U.S. passport."], 6: ['And the best part:', "you don't have to give up your original nationality.", 'You keep both passports.'], 7: ['The rules:', '2 years of legal, continuous residence in Spain, right before you apply.', "Time as a tourist doesn't count."], 8: ["You also pass the CCSE, a test on Spain's constitution and culture.", 'Spanish speakers skip the language exam.', 'The decision can take 1 to 2 years after you apply.'], 9: ['Americans, by comparison, need 10 years.', "I'm Dominican, so I'm trying this with my move to Spain."], 10: ['If you want to see if it works out, follow me.', 'Your favorite Dominican digital nomad.']}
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
