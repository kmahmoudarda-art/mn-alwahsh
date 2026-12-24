"""Soundtrack for video3 (family rivalry): bouncy comedic groove + cartoon SFX. Output audio.wav (26.5 s)."""
import numpy as np, wave, sys
SR=44100; DUR=26.5; N=int(SR*DUR)
L=np.zeros(N); R=np.zeros(N); rng=np.random.default_rng(5)
def add(sig,t0,gain=1.0,pan=0.0):
    i=int(t0*SR)
    if i>=N: return
    j=min(N,i+len(sig)); s=sig[:j-i]*gain
    L[i:j]+=s*(1-max(0,pan)); R[i:j]+=s*(1+min(0,pan))
def tt(d): return np.arange(int(d*SR))/SR
def env(d,a=.005,dec=8.0):
    t=tt(d); return np.minimum(1,t/a)*np.exp(-t*dec)
def bandpass(x,lo,hi):
    f=np.fft.rfft(x); fr=np.fft.rfftfreq(len(x),1/SR); f[(fr<lo)|(fr>hi)]=0; return np.fft.irfft(f,len(x))
def kick():
    t=tt(.3); f=48+100*np.exp(-t*30); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*10)*1.0
def hat(o=False):
    d=.2 if o else .05; n=np.diff(rng.standard_normal(int(SR*d)),prepend=0); return n*env(d,.001,14 if o else 40)*.3
def clap():
    d=.14; n=bandpass(rng.standard_normal(int(SR*d)),1000,6000); return n*env(d,.002,24)*1.0
def marimba(freq,d=.35):
    t=tt(d); x=np.sin(2*np.pi*freq*t)+.35*np.sin(2*np.pi*4*freq*t)*np.exp(-t*30); return x*env(d,.002,9)*.45
def bass(freq,d=.25):
    t=tt(d); x=np.sin(2*np.pi*freq*t)+.3*np.sin(4*np.pi*freq*t); return x*env(d,.004,8)*.6
def bell(freq,d=1.2):
    t=tt(d); x=np.sin(2*np.pi*freq*t)+.5*np.sin(2*np.pi*2.76*freq*t)*np.exp(-t*6); return x*env(d,.002,3.2)*.5
def boing(f0=300,d=.45):
    t=tt(d); f=f0*(1+.9*np.exp(-t*7))*(1+.12*np.sin(2*np.pi*14*t)*np.exp(-t*5))
    return np.sin(2*np.pi*np.cumsum(f)/SR)*env(d,.004,6)*.7
def buzzer(d=.6):
    t=tt(d); return (np.sign(np.sin(2*np.pi*110*t))*.6+np.sign(np.sin(2*np.pi*116*t))*.4)*env(d,.005,3.5)*.5
def whoosh(d=.45):
    n=rng.standard_normal(int(SR*d)); y=np.zeros_like(n); a=0
    for i in range(len(n)):
        k=i/len(n); a+=(.02+.5*k*k)*(n[i]-a); y[i]=a
    return y*np.sin(np.pi*np.linspace(0,1,len(n)))**1.5*5
def cheer(d=2.2):
    n=bandpass(rng.standard_normal(int(SR*d)),400,3800); t=tt(d)
    e=np.minimum(1,t/.25)*np.exp(-np.maximum(0,t-.9)*1.9); out=n*(.75+.25*np.sin(2*np.pi*9*t))*e*2.0
    for _ in range(6):
        s=rng.random()*(d-.8); f0=500+rng.random()*500; tw=tt(.5); f=f0+500*np.sin(np.pi*tw/.5)
        w=np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*tw/.5)*.12; i=int(s*SR); out[i:i+len(w)]+=w
    return out
def pop(freq=700):
    t=tt(.12); f=freq*(1+1.5*np.exp(-t*40)); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*35)*.5
def tick(): 
    t=tt(.04); return np.sin(2*np.pi*1800*t)*np.exp(-t*90)*.3
def boom(d=1.2):
    t=tt(d); f=38+140*np.exp(-t*9); x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*2.8)
    return x+bandpass(rng.standard_normal(len(t)),60,2500)*np.exp(-t*7)*.6
def trombone(f0=220,d=.9): # sad wah-wah
    t=tt(d); f=f0*(1-.25*np.clip(t/d,0,1)); x=sum(np.sin(2*np.pi*np.cumsum(f)/SR*k)/k for k in (1,2,3))
    return x*env(d,.03,1.8)*.25*(.7+.3*np.sin(2*np.pi*6*t))

# ---- groove: C major bounce, 124 BPM
BPM=124; beat=60/BPM
bl=[130.8,130.8,196,130.8, 174.6,174.6,196,196]    # C C G C | F F G G (8th-note walk)
mel=[523.3,659.3,784,659.3, 698.5,880,784,659.3, 587.3,784,880,784, 659.3,523.3,587.3,523.3]
tg=0.0; i=0
while tg<26.0:
    amp=min(1,.55+tg/3) if tg<3 else 1
    if i%2==0: add(kick(),tg,.7*amp)
    if i%4==2: add(clap(),tg,.45*amp)
    add(hat(False),tg,.45); add(hat(True),tg+beat/2,.3)
    add(bass(bl[i%8],beat*.45),tg,.8*amp); add(bass(bl[(i+1)%8]*(1 if i%2 else 2),beat*.3),tg+beat/2,.5*amp)
    add(marimba(mel[i%16]),tg+beat/4,.7*amp,pan=(-.4 if i%2 else .4))
    add(marimba(mel[(i+3)%16]*.5,.2),tg+beat*.75,.4*amp,pan=.3)
    tg+=beat; i+=1
# ---- SFX cues (match scene.html / make_voice.py)
for a in (.3,4.3,9.5,12.6): add(boing(330),a,.8,pan=-.3 if a in (4.3,9.5,12.6) else .3)
add(boing(220),7.0,.8,.3); add(boing(240),14.0,.8,.3); add(boing(240),23.0,.8,.3)
for a in (6.5,9.1,12.1,16.6): add(whoosh(.45),a-.1,.5)
add(boom(.8),7.2,.8); add(buzzer(.6),7.2,.9); add(trombone(220,.9),7.8,.9)   # trap
add(boom(.5),9.9,.5)
for f,d in ((1046.5,0),(1318.5,.07),(1568,.14)): add(bell(f,1.2),11.2+d,.8)  # steal ding
for k in range(8): add(tick(),12.8+k*.17,.8)                                  # score counting
add(cheer(2.4),12.6,.6); add(cheer(2.2),14.5,.5); add(bell(1568,1.2),14.2,.6)
for k in range(7): add(pop(500+90*k),12.7+k*.09,.4,pan=(k%2)-.5)
add(boom(1.4),16.7,.9)
for f in (523,659,784,1047):
    t=tt(2.5); add(np.sin(2*np.pi*f*t)*np.exp(-t*1.2)*.08,16.7)
for a,k in ((20.2,0),(21.0,1),(21.9,2)): add(pop(800+100*k),a,.8)
add(bell(2093,1.5),23.3,.5)
fade=np.ones(N); fi=int(.03*SR); fo=int(.6*SR); fade[:fi]=np.linspace(0,1,fi); fade[-fo:]=np.linspace(1,0,fo)
L*=fade; R*=fade
g=.89/max(np.abs(L).max(),np.abs(R).max())
out=np.stack([np.tanh(L*g*1.1),np.tanh(R*g*1.1)],1)
out=(out/max(1e-9,np.abs(out).max())*.89*32767).astype(np.int16)
with wave.open(sys.argv[1] if len(sys.argv)>1 else 'audio.wav','wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes())
print('audio ok',N/SR)
