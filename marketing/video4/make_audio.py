"""Synthesises the soundtrack for video4 (no external audio needed).
Cue times match scene.html. Output: audio.wav (44.1 kHz stereo, 30 s)."""
import numpy as np, wave, sys
SR = 44100
DUR = 43.5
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


# ---------- cue times (match scene.html) ----------
R0=[2.7,10.5,19.9]; TC=[5.1,14.3,23.8]; TR=[7.9,17.1,26.6]; CD=[0,.96,1.80]
T_B,T_E=30.2,36.3
BPM=126; beat=60/BPM

# hook: low drone + riser + whoosh into round 1
t=tt(2.8); drone=(np.sin(2*np.pi*55*t)+.6*np.sin(2*np.pi*55.4*t)+.3*np.sin(2*np.pi*82.4*t))*.12
add(drone*np.minimum(1,t/.2)*(1-np.clip((t-2.5)/.3,0,1)),0)
add(riser(2.6),0.1,.55)
for tb in (.2,.7,1.2,1.7,2.2): add(pop(500+120*int(tb*2)),tb,.45)
# tense/upbeat bed under the rounds
bass_line=[110,110,130.8,110,98,98,123.5,98]; arp=[220,261.6,329.6,261.6,196,246.9,293.7,246.9]
def groove(a,b,g=1.0,full=True):
    tg=a;i=0
    while tg<b-.01:
        s=i%8
        if i%2==0: add(kick(),tg,.7*g)
        if full and i%4==2: add(clap(),tg,.5*g)
        add(hat(False),tg,.45*g); add(hat(True),tg+beat/2,.3*g)
        add(bass(bass_line[s],beat*.9),tg,.8*g)
        add(pluck(arp[s]*2,.3),tg+beat/2,.7*g,pan=(.5 if s%2 else -.5))
        tg+=beat;i+=1
groove(2.7,T_B,.55,False)
# round starts
for k,r0 in enumerate(R0):
    add(whoosh(.5,True),r0-.25,.7); add(boom(.9),r0,.5)
# trap round: buzzer + low sting
add(np.sign(np.sin(2*np.pi*110*tt(.6)))*np.exp(-tt(.6)*5)*.3,R0[2]+.02)
add(bass(65.4,1.2)*1.6,R0[2]); add(bass(61.7,1.2)*1.6,R0[2]+.6)
# tick-tock + countdown beeps
for k,(tc,tr) in enumerate(zip(TC,TR)):
    tk=tc-1.0
    while tk<tr-.1:
        up=int(round((tk-tc+1.0)/.25))%2==0
        tt_=tt(.05); add(np.sin(2*np.pi*(1800 if up else 1300)*tt_)*env(.05,.001,60)*.3,tk,1.0)
        tk+=.25
    for j,c in enumerate(CD):
        add(np.sin(2*np.pi*(880 if j<2 else 1175)*tt(.22))*env(.22,.002,10)*.4,tc+c,1.0)
    add(riser(.9),tr-.9,.45)
# reveal: ding chord, cheer, pops
for k,tr in enumerate(TR):
    for f,dl in ((1046.5,0),(1318.5,.07),(1568,.14),(2093,.21)): add(bell(f,1.4),tr+dl,.8)
    add(boom(.6),tr,.5); add(cheer(2.2),tr+.05,.5)
    for j in range(5): add(pop(500+100*j),tr+.15+j*.08,.4,pan=(j%2)-.5)
# bridge/end: upbeat major groove
bass_line=[130.8,130.8,196,130.8,174.6,174.6,220,174.6]; arp=[261.6,329.6,392,329.6,349.2,440,523.3,440]
groove(T_B,43.3,1.0,True)
t=tt(13.0); pad=sum(np.sin(2*np.pi*f*t) for f in (261.6,329.6,392))*.035
add(pad*np.minimum(1,t/1.0)*(1-np.clip((t-12.2)/.8,0,1)),T_B)
add(whoosh(.5,True),T_B-.25,.7); add(boom(1.4),T_B,.9)
for k,f in enumerate((1318.5,1568,1975.5,2637)): add(bell(f,1.2)*.5,T_B+.02+k*.09)
add(pop(600),T_B+.35,.8); add(pop(700),T_B+.5,.7)
add(whoosh(.5,True),T_E-.25,.7); add(boom(1.5),T_E,1.0)
for f in (523.3,659.3,784,1046.5):
    t=tt(4.0); add(np.sin(2*np.pi*f*t)*np.exp(-t*1.0)*.10,T_E)
for k,a in enumerate((T_E+1.4,T_E+1.7,T_E+2.0)): add(pop(800+100*k),a,.8)
add(bell(1568,1.2),T_E+3.4,.7); add(bell(2093,1.2),T_E+3.5,.6)

# ---------- master ----------
fade=np.ones(N); fi=int(.03*SR); fo=int(.8*SR)
fade[:fi]=np.linspace(0,1,fi); fade[-fo:]=np.linspace(1,0,fo)
L*=fade; R*=fade
pk=max(np.abs(L).max(),np.abs(R).max()); g=.89/pk
out=np.stack([np.tanh(L*g*1.1),np.tanh(R*g*1.1)],1)
out=(out/max(1e-9,np.abs(out).max())*.89*32767).astype(np.int16)
with wave.open(sys.argv[1] if len(sys.argv)>1 else 'audio.wav','wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes())
print('audio ok',N/SR,'s')
