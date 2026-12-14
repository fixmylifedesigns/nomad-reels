#!/usr/bin/env python3
"""Score + SFX for E-TICKET RECONECTANDO, mixed under the ElevenLabs voice -> mix.wav (48 kHz stereo float)."""
import json, os, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000; TLJ = json.load(open(os.path.join(HERE, 'timeline.json'))); DUR = TLJ['dur']; N = int(DUR * SR)
LN = {L['line']: L for L in TLJ['lines']}
rng = np.random.default_rng(7)
MUS = np.zeros((N, 2)); SFX = np.zeros((N, 2)); SEND = np.zeros(N)
NM = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def m(n):
    if not isinstance(n, str): return n
    k = NM[n[0]]; i = 1
    while n[i] in '#b': k += 1 if n[i] == '#' else -1; i += 1
    return k + 12 * (int(n[i:]) + 1)
def hz(n): return 440 * 2 ** ((m(n) - 69) / 12)
def tt(d): return np.arange(int(d * SR)) / SR
def lp(x, f): return sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
def hp(x, f): return sosfilt(butter(2, f, 'high', fs=SR, output='sos'), x)
def bp(x, a, b): return sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x)
def noise(d): return rng.standard_normal(int(d * SR))
def rel(x, d, r=.06): t = np.arange(len(x)) / SR; return x * np.clip((d + r - t) / r, 0, 1)
def place(buf, x, t, g=1., pan=0., send=.15):
    s = int(t * SR)
    if s >= N or s < 0 or not len(x): return
    x = x[:N - s]; l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    buf[s:s + len(x), 0] += x * g * l * 1.414; buf[s:s + len(x), 1] += x * g * r * 1.414; SEND[s:s + len(x)] += x * g * send
# instruments
def epiano(n, d, v=.6):
    f = hz(n); t = tt(d + .4); I = 1.8 * np.exp(-t * 8) + .3
    return rel((np.sin(2 * np.pi * f * t + I * np.sin(2 * np.pi * f * t)) * np.exp(-t * 2) + .18 * np.sin(2 * np.pi * f * 7 * t) * np.exp(-t * 30)), d, .2) * v
def pluck(n, d=.3, v=.6):
    f = hz(n); t = tt(d); return (np.sin(2 * np.pi * f * t) + .4 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 14) * v
def bass(n, d, v=.7):
    f = hz(n); t = tt(d + .08); y = np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t) * np.exp(-t * 6); return rel(lp(y, 700) * (.6 + .4 * np.exp(-t * 5)), d) * v
def pad(n, d, v=.35, cut=1500):
    f = hz(n); t = tt(d + .6); y = sum(2 * ((f * (1 + dd) * t + rng.random()) % 1) - 1 for dd in (-.006, 0, .007)) / 3
    return lp(y, cut) * np.clip(t / .4, 0, 1) * np.clip((d + .6 - t) / .6, 0, 1) * v
def glock(n, d=1.2, v=.4):
    f = hz(n); t = tt(d); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 3) + .3 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 9)) * v
def kick(): t = tt(.3); f = 50 + 110 * np.exp(-t * 30); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 10)
def snare(): t = tt(.2); return bp(noise(.2), 1200, 7000) * np.exp(-t * 20) * .8 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 25) * .5
def hat(d=.04): t = tt(d); return hp(noise(d), 7000) * np.exp(-t / (d / 4))
def shaker(): t = tt(.08); return bp(noise(.08), 4000, 10000) * np.sin(np.pi * t / .08) ** 2

BPM = 104; B = 60 / BPM
# chords per bar (F major, playful); tense section in D minor during the arrest
PROG = [('C', ['C3', 'E3', 'G3', 'B3'], 'C2'), ('Am', ['A2', 'C3', 'E3', 'G3'], 'A1'), ('F', ['F2', 'A2', 'C3', 'E3'], 'F1'), ('G', ['G2', 'B2', 'D3', 'F3'], 'G1')]
TENSE = [('Dm', ['D3', 'F3', 'A3'], 'D2'), ('Bb', ['Bb2', 'D3', 'F3'], 'Bb1'), ('Gm', ['G2', 'Bb2', 'D3'], 'G1'), ('A', ['A2', 'C#3', 'E3'], 'A1')]
HOOK = ['E5', 'G5', 'C6', 'B5', 'G5', 'E5', 'D5', '.', 'C5', 'E5', 'G5', 'A5', 'G5', 'E5', '.', '.']
t_tense0, t_tense1 = 1e9, 1e9
bar = 0; t = 0.0
while t < DUR - 1.5:
    tense = t_tense0 <= t < t_tense1; P = (TENSE if tense else PROG)[bar % 4]; _, ch, root = P
    if tense:
        for i, n in enumerate(ch): place(MUS, pad(n, 4 * B, .3, 900), t, .12, -.4 + .4 * i)
        place(MUS, bass(root, 2 * B, .8), t, .4); place(MUS, bass(root, 1.5 * B, .7), t + 2 * B, .36)
        for k in range(8): place(MUS, pluck(m(ch[k % 3]) + 24, .18, .5), t + k * B / 2, .05, (-.5, .5)[k % 2])
        place(MUS, kick(), t, .35); place(MUS, kick(), t + 2.5 * B, .3)
        for k in range(4): place(MUS, hat(), t + k * B + B / 2, .05, .3)
    else:
        for bt, d in ((0, 1.2), (1.5, .4), (2, 1.2), (3.5, .4)):
            for i, n in enumerate(ch): place(MUS, epiano(n, d * B, .55), t + bt * B + i * .006, .07, -.3 + .2 * i, .2)
        for bt, iv, d in ((0, 0, .9), (1, 12, .4), (1.5, 7, .4), (2, 0, .9), (3, 12, .4), (3.5, 7, .4)): place(MUS, bass(m(root) + iv, d * B, .7), t + bt * B, .4, 0, .03)
        for k in range(8):
            place(MUS, shaker(), t + k * B / 2, .05, -.4);
            if k % 2: place(MUS, hat(), t + k * B / 2, .05, .3)
        place(MUS, kick(), t, .45); place(MUS, kick(), t + 2 * B, .4); place(MUS, snare(), t + B, .18, -.1, .1); place(MUS, snare(), t + 3 * B, .18, -.1, .1)
        if bar % 4 >= 2 or bar < 2:  # plucky hook, every other phrase
            for k, n in enumerate(HOOK[(bar % 2) * 8:(bar % 2) * 8 + 8]):
                if n != '.': place(MUS, pluck(n, .25, .55), t + k * B / 2, .07, .25, .25)
    t += 4 * B; bar += 1
# final sting
for i, n in enumerate(['C5', 'E5', 'G5', 'C6']): place(MUS, glock(n, 2.0, .5), DUR - 1.4 + i * .06, .12, -.3 + .2 * i, .4)

# SFX
EV = json.load(open(os.path.join(HERE, 'events.json')))['ev']
def chirp(f0, f1, d, k=8): t = tt(d); f = np.linspace(f0, f1, len(t)); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * k)
def whoosh(d=.6):
    x = noise(d); t = tt(d); y = np.zeros_like(x)
    for i in range(0, len(x), 1200):
        fc = 300 + 4000 * i / len(x); y[i:i + 1200] = bp(x[max(0, i - 3600):i + 1200], fc * .7, min(fc * 1.4, 20000))[-len(x[i:i + 1200]):]
    return y * np.sin(np.pi * t / d) ** 2
def tear():
    d = .45; t = tt(d); x = bp(noise(d), 1500, 9000) * (np.abs(np.sin(2 * np.pi * 38 * t + 3 * np.sin(2 * np.pi * 7 * t))) ** 3); return x * np.clip(1 - t / d, 0, 1) * 1.4
def ring(d):
    t = tt(d); g = (np.sin(2 * np.pi * 20 * t) > 0) * ((t % .5) < .32); return (np.sin(2 * np.pi * 1400 * t) + np.sin(2 * np.pi * 1750 * t)) * .5 * g
def siren(d):
    t = tt(d); f = 750 + 250 * np.sign(np.sin(2 * np.pi * 1.3 * t)); y = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .3 + np.sin(2 * np.pi * np.cumsum(f) / SR) * .5
    return lp(y, 2500) * np.clip(t / .3, 0, 1) * np.clip((d - t) / .5, 0, 1)
def gong():
    t = tt(3.0); return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) * a for f, k, a in ((110, .9, 1), (166, 1.2, .6), (232, 1.6, .5), (317, 2.2, .3), (431, 3, .2))) * np.clip(t / .01, 0, 1)
def thud(): t = tt(.25); return np.sin(2 * np.pi * np.cumsum(90 * np.exp(-t * 8) + 40) / SR) * np.exp(-t * 14) + lp(noise(.25), 400) * np.exp(-t * 30) * .5
def buzz(): t = tt(.45); return lp(np.sign(np.sin(2 * np.pi * 110 * t)) + np.sign(np.sin(2 * np.pi * 116 * t)), 2400) * .4 * np.clip((.45 - t) / .05, 0, 1)
def crowdbed(d):
    x = bp(noise(d), 300, 3000); t = tt(d); return x * (.6 + .4 * np.sin(2 * np.pi * .7 * t) ** 2) * np.clip(t / .3, 0, 1) * np.clip((d - t) / .4, 0, 1)
for e in EV:
    t, k, d = e['t'], e['type'], e.get('d', 1.0)
    if k == 'pop': place(SFX, chirp(400, 1400, .12, 20), t, .18, .2)
    elif k == 'whoosh': place(SFX, whoosh(.6), t - .25, .2)
    elif k == 'slurp':
        y = bp(noise(.5), 600, 2400) * (np.abs(np.sin(2 * np.pi * 9 * tt(.5))) ** 2) * np.sin(np.pi * tt(.5) / .5); place(SFX, y, t, .35)
    elif k == 'crowd': place(SFX, crowdbed(d), t, .08, 0, .2)
    elif k == 'machine':
        tm = tt(d); y = lp(np.sign(np.sin(2 * np.pi * 55 * tm)), 300) * .5 + (np.sin(2 * np.pi * 2.5 * tm) > .95) * hp(noise(d), 3000) * .3
        place(SFX, y * np.clip(tm / .3, 0, 1) * np.clip((d - tm) / .3, 0, 1), t, .12)
    elif k == 'steps':
        for i in range(int(d / .3)): place(SFX, lp(noise(.06), 900) * np.exp(-tt(.06) * 60), t + i * .3, .3, (-.2, .2)[i % 2])
    elif k == 'sick': place(SFX, chirp(500, 180, .6, 3) * (1 + .3 * np.sin(2 * np.pi * 12 * tt(.6))), t, .12)
    elif k == 'fizz': place(SFX, hp(noise(1.2), 4000) * np.exp(-tt(1.2) * 2.5) * (1 + .5 * (rng.random(int(1.2 * SR)) > .995)), t, .25, .2)
    elif k == 'ding': place(SFX, glock('E6', 1.2, .8), t, .2, 0, .4)
    elif k == 'think':
        for i, n in enumerate(['C6', 'D6', 'E6']): place(SFX, glock(n, .8, .4), t + i * .09, .1, .3, .4)
    elif k == 'chime':
        for i, n in enumerate(['C6', 'E6', 'G6', 'C7']): place(SFX, glock(n, 1.0, .5), t + i * .08, .12, -.4 + .25 * i, .5)
    elif k == 'boom': place(SFX, thud(), t, .45)
    elif k == 'fanfare':
        for i, n in enumerate(['C5', 'E5', 'G5', 'C6']): place(SFX, pluck(n, .5, .7), t + i * .09, .14, 0, .3); place(SFX, glock(n.replace('5', '6'), 1.0, .4), t + i * .09, .08, .2, .4)
    elif k == 'can':
        place(SFX, hp(noise(.25), 2500) * np.exp(-tt(.25) * 14), t, .25, .2); place(SFX, chirp(2200, 1800, .05, 60), t, .2)
    elif k == 'gulp':
        for i in range(3): place(SFX, chirp(260, 140, .14, 18), t + i * .3, .25)
    elif k == 'marker':
        y = bp(noise(d), 2000, 6000) * (np.sin(2 * np.pi * 7 * tt(d)) > 0); place(SFX, y, t, .1, -.2)
    elif k == 'buzz': place(SFX, buzz(), t, .2)
    elif k == 'bubbles':
        for i in range(int(d * 4)): place(SFX, chirp(600 + rng.random() * 900, 1400 + rng.random() * 900, .06, 40), t + i / 4 + rng.random() * .1, .07, rng.uniform(-.6, .6), .3)
    elif k == 'type':
        for i in range(int(d / .09)): place(SFX, hp(noise(.02), 2500) * np.exp(-tt(.02) * 250), t + i * .09 + rng.uniform(0, .03), .14, rng.uniform(-.3, .3))
    elif k == 'spin':
        for i in range(int(d / .25)): place(SFX, glock('A5' if i % 2 else 'E5', .3, .4), t + i * .25, .07, (-.3, .3)[i % 2], .3)
    elif k == 'poof': place(SFX, lp(noise(.35), 1500) * np.exp(-tt(.35) * 9) + np.pad(chirp(900, 300, .25, 10), (0, 4800)) * .4, t, .3)
    elif k == 'down':
        for i, f in enumerate((880, 660, 440, 220)): place(SFX, chirp(f, f * .97, .16, 12) * np.sign(np.sin(2 * np.pi * f * tt(.16))) * .3, t + i * .14, .2)
    elif k == 'blips':
        for i in range(int(d / .3)): place(SFX, chirp(1800, 2200, .05, 60), t + i * .3, .06, (-.5, .5)[i % 2])
    elif k == 'crawl':
        for i in range(int(d / .07)): place(SFX, hp(noise(.012), 4000) * np.exp(-tt(.012) * 400), t + i * .07, .05, .1)
    elif k == 'laugh':
        for i in range(int(d / .18)):
            f0 = 260 + 40 * (i % 3); y = lp(np.sign(np.sin(2 * np.pi * np.cumsum(np.linspace(f0 * 1.2, f0, int(.12 * SR))) / SR)), 1800) * np.sin(np.pi * tt(.12) / .12)
            place(SFX, y, t + i * .18, .07, (-.4, .4)[i % 2])

# reverb, voice, ducking
ir_t = tt(1.6); IR = np.stack([lp(rng.standard_normal(len(ir_t)), 5000) * np.exp(-ir_t / .3) for _ in range(2)], 1); IR /= np.abs(IR).sum(0) ** .5 * 30
wet = np.stack([fftconvolve(SEND, IR[:, c])[:N] for c in range(2)], 1)
vo, vsr = sf.read(os.path.join(HERE, 'voice.wav')); vo = vo[:N]; vo = np.pad(vo, (0, N - len(vo)))
vo = hp(vo, 80); vo = vo / np.abs(vo).max() * .9
env = np.abs(vo); win = int(.15 * SR); env = np.convolve(env, np.ones(win) / win, 'same'); act = np.clip(env / .03, 0, 1)
duck = 1 - .55 * lp(act, 3)
music = (MUS + wet * .8) * duck[:, None]
MG, SG = float(os.environ.get('MG', .3)), float(os.environ.get('SG', .6))
bgm = music * MG + SFX * SG * duck[:, None] ** .3
spk = act > .5
print('voice over music+sfx (speech only): %.1f dB' % (10 * np.log10((vo[spk] ** 2).mean() / (bgm[spk].mean(1) ** 2).mean())))
print('music alone: %.1f dB, sfx alone: %.1f dB' % (10 * np.log10((vo[spk] ** 2).mean() / ((music[spk].mean(1) * MG) ** 2).mean()), 10 * np.log10((vo[spk] ** 2).mean() / ((SFX[spk].mean(1) * SG) ** 2).mean() + 1e-12)))
mix = bgm + np.stack([vo, vo], 1) * 1.0
t = tt(DUR)[:N]; mix *= np.clip((DUR - .05 - t) / .6, 0, 1)[:, None]
mix /= np.abs(mix).max() / .95
sf.write(os.path.join(HERE, 'mix.wav'), mix.astype(np.float32), SR, subtype='FLOAT')
print('ok', mix.shape)
