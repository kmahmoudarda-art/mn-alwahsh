"""Music + SFX (no voice) for video7 travel-quiz. 30.0 s, 44.1k/16-bit stereo, pure numpy."""
import numpy as np, wave, sys, os
SR=44100; DUR=30.0; N=int(SR*DUR)
L=np.zeros(N); R=np.zeros(N); rng=np.random.default_rng(7)
def add(sig,t0,gain=1.0,pan=0.0):
    i=int(round(t0*SR))
    if i>=N or i<0: return
    j=min(N,i+len(sig)); s=sig[:j-i]*gain
    L[i:j]+=s*(1-max(0,pan)); R[i:j]+=s*(1+min(0,pan))
def tt(d): return np.arange(int(d*SR))/SR
def env(d,a=.005,dec=8.0):
    t=tt(d); return np.minimum(1,t/a)*np.exp(-t*dec)
def bandpass(x,lo,hi):
    f=np.fft.rfft(x); fr=np.fft.rfftfreq(len(x),1/SR); f[(fr<lo)|(fr>hi)]=0; return np.fft.irfft(f,len(x))
def kick():
    t=tt(.3); f=48+100*np.exp(-t*30); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*10)
def hat(o=False):
    d=.2 if o else .05; n=np.diff(rng.standard_normal(int(SR*d)),prepend=0); return n*env(d,.001,14 if o else 40)*.3
def clap():
    d=.14; n=bandpass(rng.standard_normal(int(SR*d)),1000,6000); return n*env(d,.002,24)
def marimba(freq,d=.35):
    t=tt(d); x=np.sin(2*np.pi*freq*t)+.35*np.sin(2*np.pi*4*freq*t)*np.exp(-t*30); return x*env(d,.002,9)*.45
def pluck(freq,d=.25):
    t=tt(d); x=np.sin(2*np.pi*freq*t)+.5*np.sin(4*np.pi*freq*t)*np.exp(-t*25)+.25*np.sin(6*np.pi*freq*t)*np.exp(-t*40)
    return x*env(d,.001,16)*.5
def oud(freq,d=.4):  # plucky string, slight pitch-drop attack
    t=tt(d); f=freq*(1+.01*np.exp(-t*60)); ph=2*np.pi*np.cumsum(f)/SR
    x=np.sin(ph)+.6*np.sin(2*ph)*np.exp(-t*8)+.4*np.sin(3*ph)*np.exp(-t*14)+.2*np.sin(4*ph)*np.exp(-t*20)
    return x*env(d,.001,7)*.5
def bass(freq,d=.25):
    t=tt(d); x=np.sin(2*np.pi*freq*t)+.3*np.sin(4*np.pi*freq*t); return x*env(d,.004,8)*.6
def bell(freq,d=1.2):
    t=tt(d); x=np.sin(2*np.pi*freq*t)+.5*np.sin(2*np.pi*2.76*freq*t)*np.exp(-t*6); return x*env(d,.002,3.2)*.5
def boom(d=1.2):
    t=tt(d); f=38+140*np.exp(-t*9); x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*2.8)
    return x+bandpass(rng.standard_normal(len(t)),60,2500)*np.exp(-t*7)*.6
def whoosh(d=.5,peak=.5,top=.5):
    n=rng.standard_normal(int(SR*d)); y=np.zeros_like(n); a=0
    for i in range(len(n)):
        k=i/len(n); a+=(.02+top*k*k)*(n[i]-a); y[i]=a
    sh=np.sin(np.pi*np.linspace(0,1,len(n)))**1.5
    return y*sh*5
def swoosh(d=1.4):  # airplane flyby: band noise whose centre sweeps up then down, panned by caller
    t=tt(d); n=rng.standard_normal(len(t)); y=np.zeros_like(n); a=0; k=0.0
    c=.03+.25*np.sin(np.pi*t/d)
    for i in range(len(n)):
        a+=c[i]*(n[i]-a); y[i]=a
    return y*np.sin(np.pi*t/d)**1.3*4
def riser(d=1.0):
    t=tt(d); n=bandpass(rng.standard_normal(len(t)),800,7000)*(t/d)**2*.9
    f=300*2**(t/d*3); s=np.sin(2*np.pi*np.cumsum(f)/SR)*(t/d)**2*.25
    return (n+s)*np.minimum(1,(d-t)/.02)
def cheer(d=2.0):
    n=bandpass(rng.standard_normal(int(SR*d)),500,5500); t=tt(d)
    e=np.minimum(1,t/.15)*np.exp(-np.maximum(0,t-.6)*1.9)
    out=n*(.7+.3*np.sin(2*np.pi*7*t+1))*e*1.6
    for k in range(int(d*22)):
        s=rng.random()*(d-.2); c=bandpass(rng.standard_normal(int(SR*.06)),900,5000)*env(.06,.001,60)*rng.uniform(.4,1.0)
        i=int(s*SR); out[i:i+len(c)]+=c*e[min(len(e)-1,i)]*1.2
    return out
def tick(f=1800,g=.3):
    t=tt(.04); return np.sin(2*np.pi*f*t)*np.exp(-t*90)*g
def woodblock(f=900):
    t=tt(.08); return np.sin(2*np.pi*f*t)*np.exp(-t*60)*.5
def sparkle(d=2.0):  # confetti: random high bell blips
    out=np.zeros(int(SR*d))
    for k in range(60):
        s=rng.random()*(d-.3); f=rng.choice([1568,1760,2093,2349,2637,3136,3520])
        t=tt(.25); b=np.sin(2*np.pi*f*t)*env(.25,.001,18)*rng.uniform(.3,1)
        i=int(s*SR)*1; out[i:i+len(b)]+=b*np.exp(-s*1.2)
    return out*.35
def ding(f=2093,d=1.0):
    t=tt(d); return (np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*2.76*f*t)*np.exp(-t*8)+.25*np.sin(2*np.pi*2*f*t))*env(d,.001,4)*.5
def brass(f,d=.8):  # fanfare stab: detuned saws, lowpassed by harmonic count
    t=tt(d); x=0
    for dt in (-.004,0,.004):
        ph=2*np.pi*f*(1+dt)*t; x=x+sum(np.sin(k*ph)/k for k in range(1,7))
    return x*np.minimum(1,t/.02)*np.exp(-np.maximum(0,t-.15)*3)*.18
def think_sting():  # curious rising-then-hovering "hmm?"
    out=np.zeros(int(SR*.9))
    for k,f in enumerate((392,466.2,554.4,622.3)):
        b=marimba(f,.4)*(1+.0); out[int(k*.09*SR):int(k*.09*SR)+len(b)]+=b
    t=tt(.8); v=np.sin(2*np.pi*np.cumsum(500*2**(t/.8*.5))/SR)*np.sin(np.pi*t/.8)*.18
    out[:len(v)]+=v; return out

BPM=120; beat=60/BPM
# scales
C=[261.63,293.66,329.63,349.23,392,440,493.88]
pent_c=[523.3,587.3,659.3,784,880,1046.5]
bl=[130.8,130.8,196,130.8, 174.6,174.6,196,196]
mel=[523.3,659.3,784,659.3, 698.5,880,784,659.3, 587.3,784,880,784, 659.3,523.3,587.3,523.3]
# D phrygian dominant: D Eb F# G A Bb C
ph_d=[146.83,155.56,185.0,196.0,220.0,233.08,261.63,293.66,311.13,369.99,392.0,440.0]
eg_mot=[0,1,2,1,0,1,2,3,4,3,2,1,0,1,0,0]   # idx into ph_d (D Eb F# Eb D ...)
eg_notes=[ph_d[7+0],ph_d[7+1],ph_d[7+2],ph_d[7+1], ph_d[7],ph_d[7+1],ph_d[7+2],ph_d[7+3], ph_d[7+4],ph_d[7+3],ph_d[7+2],ph_d[7+1], ph_d[7],ph_d[7+1],ph_d[7],ph_d[7]]
# hirajoshi on A: A B C E F
hira=[440,493.88,523.25,659.25,698.46]
def hf(k): return hira[k%5]*(2 if (k//5)%2 else 1)*2

tg=0.0; i=0
while tg<29.95:
    if tg<5:
        if i%2==0: add(kick(),tg,.55)
        if i%4==2: add(clap(),tg,.35)
        add(hat(False),tg,.35); add(hat(True),tg+beat/2,.2)
        add(bass(bl[i%8],beat*.45),tg,.75)
        add(marimba(mel[i%16]),tg+beat/4,.6,pan=(-.4 if i%2 else .4))
        if i%2==1: add(pluck(mel[(i+5)%16]*.5,.2),tg+beat*.75,.3,pan=.3)
    elif tg<10:
        if i%2==0: add(kick(),tg,.7)
        if i%4==2: add(clap(),tg,.4)
        add(hat(False),tg,.4); add(hat(True),tg+beat/2,.28)
        add(bass(bl[i%8],beat*.45),tg,.8); add(bass(bl[(i+1)%8]*2,beat*.3),tg+beat/2,.4)
        add(marimba(mel[(i*3)%16]*(1 if i%2 else 1.0)),tg+beat/4,.7,pan=(-.4 if i%2 else .4))
        add(bell(pent_c[i%6]*2,.5),tg+beat*.5,.12,pan=-.4 if i%2 else .4)
    elif tg<15:   # Egyptian, tabla-ish drum + drone
        d=146.83/2
        if i%4 in (0,): add(boom(.35),tg,.35)
        if i%4==2: add(woodblock(700),tg,.55)
        if i%2==1: add(woodblock(1100),tg+beat*.5,.3)
        add(hat(False),tg,.25); add(hat(False),tg+beat/2,.18)
        add(bass(d if i%4<3 else 98.0,beat*.9),tg,.7)
        add(oud(eg_notes[i%16]),tg,.8,pan=-.3 if i%2 else .3)
        add(oud(eg_notes[(i+1)%16]*(1 if i%3 else 2),.25),tg+beat*.5,.55,pan=.35 if i%2 else -.35)
    elif tg<20:   # Japanese, sparse
        if i%4==0: add(kick(),tg,.4)
        if i%4==2: add(woodblock(1300),tg,.4)
        add(hat(False),tg,.15)
        add(bass([110,110,87.3,98][(i//2)%4],beat*.9),tg,.55)
        add(bell(hf(i*2+(i//4)),1.1),tg,.5,pan=-.4 if i%2 else .4)
        if i%2==1: add(bell(hf(i*3+1)*.5,1.0),tg+beat*.5,.3,pan=.3)
    elif tg<25:   # big reveal groove
        if tg>=20.4:
            add(kick(),tg,.85)
            if i%2==1: add(clap(),tg,.5)
            add(hat(False),tg,.45); add(hat(True),tg+beat/2,.35); add(hat(False),tg+beat*.75,.25)
            add(bass(bl[i%8],beat*.45),tg,.85); add(bass(bl[(i+1)%8]*2,beat*.3),tg+beat/2,.5)
            add(marimba(mel[i%16]),tg+beat/4,.8,pan=(-.4 if i%2 else .4))
            add(marimba(mel[(i+3)%16],.2),tg+beat*.75,.5,pan=.3)
            add(bell([1046.5,1318.5,1568,2093][i%4],.6),tg,.28,pan=(.5 if i%2 else -.5))
            add(bell([1568,1318.5,1046.5,1318.5][i%4],.5),tg+beat/2,.2,pan=(-.5 if i%2 else .5))
    else:
        if i%2==0: add(kick(),tg,.5)
        if i%4==2: add(woodblock(1000),tg,.4)
        add(hat(False),tg,.2)
        add(bass(bl[i%8],beat*.45),tg,.7)
        add(marimba(mel[i%16],.3),tg+beat/4,.6,pan=(-.3 if i%2 else .3))
        if i%2==0: add(bell(mel[i%16]*2,.8),tg,.12,pan=.4)
    tg+=beat; i+=1
# ticking clock 0-3.4 under question
t0=0.0
while t0<3.5:
    add(tick(2000,.1+.08*t0/3.5),t0+.25,1.0,pan=.5); t0+=.5
add(think_sting(),3.5,.8)
# 5.0 whoosh + airplane swoosh + travel jingle
add(whoosh(.6),4.5,.7)
add(swoosh(1.5),5.0,.6,pan=-.6); add(swoosh(1.3),6.4,.35,pan=.6)
for k,f in enumerate((1046.5,1318.5,1568,2093,1568,2093,2637)): add(bell(f,.9),5.6+k*.12,.4,pan=(k%2)-.5)
add(ding(2637,1.2),8.9,.3)
# 10: Egypt entry
add(whoosh(.5),9.55,.4)
add(oud(146.83,.8),10.0,.9)
# 15 Japan entry gong-ish
add(bell(440,2.0),14.9,.6)
# lightbulb ding 17.5
add(ding(2637,1.2),17.5,.8); add(ding(3520,.8),17.56,.4); add(tick(3000,.4),17.48)
# reveal
add(riser(.9),19.3,.85)
add(boom(1.0),20.4,.8)
for f,d in ((523.3,0),(659.3,0),(784,0),(1046.5,0)): add(brass(f,.9),20.4+d,.9)
for f,d in ((1046.5,.28),(1318.5,.28),(1568,.28)): add(brass(f,.8),20.4+d,.8)
for f,d in ((1568,0),(2093,.08),(2637,.16)): add(bell(f,1.6),20.4+d,.55)
add(cheer(2.2),20.4,.8); add(cheer(1.4),21.8,.45)
add(sparkle(3.0),20.5,1.0,pan=.2); add(sparkle(2.5),20.9,.7,pan=-.4)
# final chime 29.0
for f in (1046.5,1318.5,1568,2093):
    add(ding(f,1.0),29.0,.5)
# fade
fade=np.ones(N); fi=int(.03*SR); fo=int(1.5*SR); fade[:fi]=np.linspace(0,1,fi); fade[-fo:]=np.linspace(1,0,fo)**1.5
L*=fade; R*=fade
x=np.stack([L,R],1)
x*=10**(-17/20)/np.sqrt(np.mean(x**2)); x=np.tanh(x)
x*=10**(-17/20)/np.sqrt(np.mean(x**2)); x=np.tanh(x)
x*=(10**(-3/20))/np.abs(x).max()
out=np.clip(np.round(x*32767),-32767,32767).astype(np.int16)
path=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'audio_music.wav')
with wave.open(path,'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes())
print('wrote',path,len(out)/SR)
