"""Tighten ElevenLabs lines (pauses -> 0.28 s, tempo x1.08), lay them on one timeline, find phrase spans -> voice.wav + timeline.json"""
import subprocess, numpy as np, json, soundfile as sf, sys
VO = sys.argv[1]; SR = 48000; FR = 480; TEMPO = 1.08; MAXP = .28; GAP = .32; LEAD = .45
CH = {1: ["You're at the airport,", "filling out the Dominican Republic's new e-ticket."],
 2: ["It asks for your flight number.", "You hop over to WhatsApp for a second to find it."],
 3: ["You come back...", "and it says: \"Reconnecting\".", "The form is empty.", "Back to square one."],
 4: ["Why does this happen?", "Everything points to the site using something called a WebSocket."],
 5: ["A WebSocket is like an open phone call between your phone and the server.", "While the call is on, everything works live."],
 6: ["But when you switch apps,", "your phone pauses the browser to save battery.", "And the call drops."],
 7: ["When you come back, the page reconnects.", "The problem is, what you typed lived in that call,", "and nothing saved it on your phone."],
 8: ["That's the bug:", "the page doesn't save the form's state.", "It reconnects, and starts blank."],
 9: ["The technical fix is simple:", "save your progress in the browser as you type,", "and restore it on reconnect."],
 10: ["Until then, have your passport, flight, and address ready before you start.", "And don't switch apps until you're done."],
 11: ["Has this happened to you?", "Tell me in the comments."],
 12: ["If you like videos like this, follow me.", "Your favorite Dominican digital nomad."]}
NL = 12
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
