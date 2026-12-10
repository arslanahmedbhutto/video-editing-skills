# Original soft bed: warm electric-piano chords, pad, plucked arpeggio, sub. Written from scratch here.
import os, wave
import numpy as np
SP = os.getcwd()   # writes music.wav here
SR = 44100; BPM = 92; BEAT = 60 / BPM; BAR = BEAT * 4; DUR = 60
N = int(SR * DUR)
L = np.zeros(N + SR * 4); R = np.zeros(N + SR * 4)
rng = np.random.default_rng(7)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def put(sig, t, pan=0.0):
    i = int(t * SR); e = min(len(L), i + len(sig))
    if i >= len(L): return
    L[i:e] += sig[:e - i] * (1 - pan) * .5 * 2 ** .5
    R[i:e] += sig[:e - i] * (1 + pan) * .5 * 2 ** .5
def ep(m, d, v):  # electric piano: fundamental + soft bell partials, each decaying at its own rate
    n = int(d * SR); t = np.arange(n) / SR; f = hz(m)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 1.1)
    s += .35 * np.sin(2 * np.pi * f * 2.002 * t) * np.exp(-t * 2.6)
    s += .10 * np.sin(2 * np.pi * f * 4.01 * t) * np.exp(-t * 7)
    a = np.minimum(t / .006, 1); rel = np.minimum((d - t) / .12, 1)
    return s * a * rel * v * (1 + .05 * np.sin(2 * np.pi * 4.6 * t))
def pad(m, d, v):
    n = int(d * SR); t = np.arange(n) / SR; f = hz(m)
    s = sum(np.sin(2 * np.pi * f * (1 + dt) * t + p) for dt, p in [(-.003, 0), (0, 1.1), (.003, 2.3)]) / 3
    env = np.minimum(t / .7, 1) * np.minimum((d - t) / .7, 1)
    return s * env * v
def pluck(m, d, v):
    n = int(d * SR); t = np.arange(n) / SR; f = hz(m)
    s = (np.sin(2 * np.pi * f * t) + .25 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 6.5)
    return s * np.minimum(t / .003, 1) * np.minimum((d - t) / .05, 1) * v
def sub(m, d, v):
    n = int(d * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * hz(m) * t) * np.minimum(t / .02, 1) * np.minimum((d - t) / .08, 1) * np.exp(-t * .5) * v
# Fmaj7 - Am7 - Dm9 - Bbmaj7: warm, optimistic loop
prog = [([53, 60, 64, 69], 41), ([57, 60, 64, 67], 45), ([50, 57, 60, 65], 38), ([58, 62, 65, 69], 46)]
arp = [[72, 76, 79, 81, 79, 76, 72, 69], [69, 72, 76, 79, 76, 72, 69, 67], [69, 72, 74, 77, 74, 72, 69, 65], [70, 74, 77, 81, 77, 74, 70, 69]]
t = 0.0; b = 0
while t < DUR:
    ch, bs = prog[b % 4]
    for k, m in enumerate(ch):
        put(ep(m, BAR * .98, .17), t + k * .012 + rng.uniform(0, .004), pan=-.2 + k * .13)
        put(pad(m + 12, BAR * 1.15, .035), t, pan=.3 - k * .2)
    put(ep(ch[2] + 12, BEAT * 1.4, .07), t + BEAT * 2.5, pan=.15)
    put(sub(bs, BEAT * 1.9, .2), t); put(sub(bs, BEAT * 1.4, .15), t + BEAT * 2.5)
    for k, m in enumerate(arp[b % 4]):
        sw = .018 if k % 2 else 0
        put(pluck(m, BEAT * .9, .085 * (1 if k % 4 == 0 else .72)), t + k * BEAT / 2 + sw, pan=.45 if k % 2 else -.45)
    t += BAR; b += 1
# soft room reverb
ir_n = int(SR * 1.4); tir = np.arange(ir_n) / SR
irL = rng.normal(size=ir_n) * np.exp(-tir * 4.2); irR = rng.normal(size=ir_n) * np.exp(-tir * 4.2)
irL /= np.sqrt((irL ** 2).sum()); irR /= np.sqrt((irR ** 2).sum())
fl = len(L) + ir_n
wetL = np.fft.irfft(np.fft.rfft(L, fl) * np.fft.rfft(irL, fl), fl)[:len(L)]
wetR = np.fft.irfft(np.fft.rfft(R, fl) * np.fft.rfft(irR, fl), fl)[:len(R)]
oL, oR = L + wetL * .28, R + wetR * .28
# gentle low-pass for warmth
def lp(x, fc):
    a = 1 - np.exp(-2 * np.pi * fc / SR); y = np.zeros_like(x); s = 0.0
    for i in range(len(x)):
        s += a * (x[i] - s); y[i] = s
    return y
oL, oR = lp(oL, 6500), lp(oR, 6500)
st = np.stack([oL[:N], oR[:N]]); st = st / np.abs(st).max() * .89
np.save(os.path.join(SP, "music.npy"), st.astype(np.float32))
with wave.open(os.path.join(SP, "music.wav"), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st.T * 32767).astype(np.int16).tobytes())
print("music ok", st.shape, "rms", float(np.sqrt((st ** 2).mean())))
