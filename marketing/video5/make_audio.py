"""Synthesises the soundtrack for video1 (no external audio needed).
Cue times match scene.html. Output: audio.wav (44.1 kHz stereo, 30 s)."""
import numpy as np, wave, sys
SR = 44100
DUR = 34.0
N = int(SR * DUR)
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(11)

def add(sig, t0, gain=1.0, pan=0.0):
    i = int(t0 * SR)
    if i >= N: return
    j = min(N, i + len(sig))
    s = sig[: j - i] * gain
    L[i:j] += s * (1 - max(0, pan)); R[i:j] += s * (1 + min(0, pan))

def tt(d): return np.arange(int(d * SR)) / SR
def env(d, a=.005, dec=8.0):
    t = tt(d); return np.minimum(1, t / a) * np.exp(-t * dec)

def bandpass(x, lo, hi):
    f = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR)
    f[(fr < lo) | (fr > hi)] = 0
    return np.fft.irfft(f, len(x))

def kick():
    t = tt(.32); f = 45 + 110 * np.exp(-t * 28)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) * 1.1
def hat(o=False):
    d = .22 if o else .05; n = rng.standard_normal(int(SR * d)); n = np.diff(n, prepend=0)
    return n * env(d, .001, 40 if not o else 14) * .35
def clap():
    d = .16; n = bandpass(rng.standard_normal(int(SR * d)), 1000, 6000)
    return n * env(d, .002, 22) * 1.2
def bass(freq, d=.22):
    t = tt(d); x = sum(np.sin(2 * np.pi * freq * k * t) / k for k in (1, 2, 3))
    return x * env(d, .004, 9) * .5
def pluck(freq, d=.3):
    t = tt(d); x = np.sin(2 * np.pi * freq * t) + .4 * np.sin(2 * np.pi * 2 * freq * t) + .2 * np.sin(2 * np.pi * 3 * freq * t)
    return x * env(d, .002, 12) * .22
def bell(freq, d=1.2):
    t = tt(d); x = np.sin(2 * np.pi * freq * t) + .5 * np.sin(2 * np.pi * 2.76 * freq * t) * np.exp(-t * 6)
    return x * env(d, .002, 3.2) * .5
def thump(g=1.0):
    t = tt(.28); f = 70 + 50 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14) * g
def boom(d=1.4):
    t = tt(d); f = 38 + 140 * np.exp(-t * 9)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.6)
    n = bandpass(rng.standard_normal(len(t)), 60, 2500) * np.exp(-t * 7) * .8
    return (x + n) * 1.0
def whoosh(d=.7, up=True):
    n = rng.standard_normal(int(SR * d)); t = tt(d)
    y = np.zeros_like(n); a = 0.0
    for i in range(len(n)):
        k = i / len(n); k = k if up else 1 - k
        c = .02 + .5 * k * k
        a += c * (n[i] - a); y[i] = a
    sh = np.sin(np.pi * np.linspace(0, 1, len(t))) ** 1.5
    return y * sh * 5
def riser(d):
    t = tt(d); n = rng.standard_normal(len(t)); y = np.zeros_like(n); a = 0
    for i in range(len(n)):
        c = .01 + .4 * (i / len(n)) ** 2; a += c * (n[i] - a); y[i] = a
    f = 200 * (1 + 5 * (t / d) ** 2)
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * .25
    return (y * 4 + tone) * (t / d) ** 1.6
def cheer(d=2.0):
    n = bandpass(rng.standard_normal(int(SR * d)), 400, 3800); t = tt(d)
    am = .75 + .25 * np.sin(2 * np.pi * 9 * t + rng.random() * 6)
    e = np.minimum(1, t / .25) * np.exp(-np.maximum(0, t - .9) * 1.9)
    out = n * am * e * 2.2
    for _ in range(7):  # whoops
        s = rng.random() * (d - .8); f0 = 500 + rng.random() * 500
        tw = tt(.5); f = f0 + 500 * np.sin(np.pi * tw / .5)
        w = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tw / .5) * .12
        i = int(s * SR); out[i:i + len(w)] += w
    return out
def pop(freq=700):
    t = tt(.12); f = freq * (1 + 1.5 * np.exp(-t * 40))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 35) * .5

# ---------- dark intro bed (0-8.3) ----------
t = tt(8.4)
drone = (np.sin(2 * np.pi * 55 * t) + .6 * np.sin(2 * np.pi * 55.4 * t) + .3 * np.sin(2 * np.pi * 82.4 * t)) * .11
drone *= (0.7 + .3 * np.sin(2 * np.pi * .35 * t)) * np.minimum(1, t / .4) * (1 - np.clip((t - 8.0) / .4, 0, 1))
add(drone, 0, 1.0)

# heartbeat (lub-dub) 0 - 4.2
bt = 0.0
while bt < 4.2:
    add(thump(.9), bt); add(thump(.6), bt + .24)
    bt += .86
# countdown beeps
for k, tb in enumerate((1.2, 2.2, 3.2)):
    t = tt(.16); add(np.sin(2 * np.pi * (880 if k < 2 else 1040) * t) * env(.16, .002, 16) * .35, tb)
add(riser(1.1), 3.2, .5)
# S2 sting + trap + ding
add(boom(.8), 4.3, .55)
add(bass(98, .5) * 1.4, 4.3); add(bass(92.5, .6) * 1.4, 4.75)
add(boom(1.6), 5.4, 1.0); add(riser(.2) * 0, 5.4)
t = tt(.5); add(np.sign(np.sin(2 * np.pi * 120 * t)) * np.exp(-t * 6) * .25, 5.4)     # buzzer
for f, dl in ((1046.5, 0), (1318.5, .07), (1568, .14)): add(bell(f, 1.4), 6.4 + dl, .8)
# S3
add(whoosh(.6, True), 8.15, .7); add(pop(600), 9.0, .8)
add(riser(.7), 9.0, .6); add(boom(1.8), 9.7, 1.1)
for k, f in enumerate((1318.5, 1568, 1975.5, 2637)): add(bell(f, 1.2) * .5, 9.72 + k * .09)

# ---------- groove from 9.7 to 27.3 ----------
BPM = 112; beat = 60 / BPM
bass_line = [110, 110, 130.8, 110, 98, 98, 123.5, 98]  # Am - Am - C - Am | G
arp = [220, 261.6, 329.6, 261.6, 196, 246.9, 293.7, 246.9]
tg = 9.7; i = 0
while tg < 26.7:
    s = i % 8
    if i % 2 == 0: add(kick(), tg, .8)
    if i % 4 == 2: add(clap(), tg, .55)
    add(hat(False), tg, .5); add(hat(True), tg + beat / 2, .35)
    add(bass(bass_line[s], beat * .9), tg, .9)
    add(pluck(arp[s] * 2, .3), tg + beat / 2, .8, pan=(.5 if s % 2 else -.5))
    tg += beat; i += 1
# gentle pad
t = tt(17.6)
pad = sum(np.sin(2 * np.pi * f * t) for f in (220, 261.6, 329.6)) * .035
pad *= np.minimum(1, t / 1.5) * (1 - np.clip((t - 16.8) / .8, 0, 1))
add(pad, 9.7)

# ---------- feature beats ----------
for k in range(5):
    tb = 11.8 + 2.1 * k
    add(whoosh(.35, True), tb - .12, .5); add(pop(500 + 60 * k), tb + .25, .7)
# ---------- payoff ----------
add(boom(.8), 22.3, .35)                                  # tense low note
add(whoosh(.45, False), 22.95, .7)                        # gasp (shock)
add(boom(1.0), 23.6, .6); add(cheer(2.6), 23.6, .6)       # cheer
for k in range(7): add(pop(500 + 90 * k), 23.7 + k * .09, .45, pan=(k % 2) * 1.0 - .5)
add(cheer(2.0), 25.3, .4); add(bell(1568, 1.2), 25.3, .6); add(bell(2093, 1.2), 25.4, .5)
# ---------- end card ----------
add(boom(1.6), 26.7, 1.0)
for f in (440, 554.4, 659.3, 880):
    t = tt(4.0); add(np.sin(2 * np.pi * f * t) * np.exp(-t * 1.0) * .10, 26.7)
[add(pop(800 + 100 * k), a, .8) for k, a in enumerate((27.8, 28.1, 28.4))]

# ---------- master ----------
fade = np.ones(N); fi = int(.03 * SR); fo = int(.5 * SR)
fade[:fi] = np.linspace(0, 1, fi); fade[-fo:] = np.linspace(1, 0, fo)
L *= fade; R *= fade
pk = max(np.abs(L).max(), np.abs(R).max())
g = .89 / pk
out = np.stack([np.tanh(L * g * 1.1), np.tanh(R * g * 1.1)], 1)
out = (out / max(1e-9, np.abs(out).max()) * .89 * 32767).astype(np.int16)
with wave.open(sys.argv[1] if len(sys.argv) > 1 else 'audio.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes())
print('audio ok', N / SR, 's')
