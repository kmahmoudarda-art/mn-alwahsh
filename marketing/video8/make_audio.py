"""Music + SFX (no voice) for video8 family comedy. 30.0 s, 44.1k/16-bit stereo, pure numpy."""
import numpy as np, wave, sys, os
SR=44100; DUR=30.0; N=int(SR*DUR)
L=np.zeros(N); R=np.zeros(N); rng=np.random.default_rng(8)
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


def tuba(f=65.4,d=.5):
    t=tt(d); x=sum(np.sin(2*np.pi*f*k*t)/k for k in range(1,5)); return x*env(d,.03,5)*.5
def pad(f,d):
    t=tt(d); x=sum(np.sin(2*np.pi*f*(1+dt)*t) for dt in(-.004,0,.004))+.3*np.sin(4*np.pi*f*t)
    return x*np.minimum(1,t/.6)*np.minimum(1,(d-t)/.6)*.12
def cup():
    t=tt(.5); return (np.sin(2*np.pi*3100*t)+.5*np.sin(2*np.pi*4700*t))*env(.5,.001,14)*.5
def tsk():
    d=.07; return bandpass(rng.standard_normal(int(SR*d)),2500,7000)*env(d,.001,50)*1.2
def gasp():
    d=.45; t=tt(d); n=bandpass(rng.standard_normal(len(t)),700,3500)
    return n*np.minimum(1,t/.12)*np.exp(-np.maximum(0,t-.15)*8)*1.4
def bwoing():
    d=.6; t=tt(d); f=300*2**(2.2*np.exp(-t*7)*1.0)*(1+.04*np.sin(2*np.pi*14*t))
    x=np.sin(2*np.pi*np.cumsum(f)/SR)+.4*np.sin(4*np.pi*np.cumsum(f)/SR); return x*np.minimum(1,t/.005)*np.exp(-t*4)*.6
def scratch():
    d=.35; t=tt(d); f=900+700*np.sin(2*np.pi*5*t)*np.exp(-t*3)
    x=np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*.4+bandpass(rng.standard_normal(len(t)),1500,8000)*.5
    return x*np.minimum(1,t/.004)*np.minimum(1,(d-t)/.03)
def coin(f=1760,d=.5):
    t=tt(d); return (np.sin(2*np.pi*f*t)+np.sin(2*np.pi*f*1.5*t)*.6)*env(d,.001,9)*.5
def clapburst(n=14,span=1.6):
    out=np.zeros(int(SR*(span+.2)))
    for k in range(n):
        s=rng.random()*span; c=clap()*rng.uniform(.4,1); i=int(s*SR); out[i:i+len(c)]+=c
    return out
beat=60/120
mel=[523.3,659.3,784,659.3, 698.5,880,784,659.3, 587.3,784,880,784, 659.3,523.3,587.3,523.3]
bl=[130.8,130.8,196,130.8,174.6,174.6,196,196]
hes=[392,440,392,349.2,330,0,392,0]
tg=0.0; i=0
while tg<29.95:
    pan=-.4 if i%2 else .4
    if tg<5:
        add(bass(bl[i%8]/2,beat*.4),tg,.6)
        add(marimba(mel[i%16]),tg+beat/4,.55,pan=pan)
        add(pluck(mel[(i+5)%16],.2),tg+beat*.5,.4,pan=-pan)
        if i%2: add(woodblock(1000),tg,.2)
    elif tg<10:
        if i%2==0: add(hat(False),tg,.2)
        if hes[i%8]: add(pluck(hes[i%8]*(1 if i%3 else .5),.3),tg,.6,pan=pan)
    elif tg<15:
        if tg>=13:
            if i%2==0: add(kick(),tg,.5)
            if i%4==2: add(clap(),tg,.35)
            add(hat(False),tg,.3); add(hat(True),tg+beat/2,.2)
            add(bass(bl[i%8],beat*.45),tg,.7)
            add(marimba(mel[i%16]*1),tg+beat/4,.7,pan=pan)
            add(pluck(mel[(i+3)%16]*.5,.2),tg+beat*.75,.35,pan=-pan)
    elif tg<20:
        if i%2==0: add(kick(),tg,.6)
        if i%4==2: add(clap(),tg,.4)
        add(hat(False),tg,.35); add(hat(True),tg+beat/2,.25)
        add(bass(bl[i%8],beat*.45),tg,.8); add(bass(bl[(i+1)%8]*2,beat*.3),tg+beat/2,.4)
        add(marimba(mel[(i*3)%16]),tg+beat/4,.75,pan=pan)
        add(bell(pent_c[i%6]*2,.5) if False else bell([1046.5,1318.5,1568][i%3],.5),tg+beat/2,.15,pan=-pan)
    elif tg<25:
        if tg>=20.4:
            add(kick(),tg,.85)
            if i%2==1: add(clap(),tg,.5)
            add(hat(False),tg,.45); add(hat(True),tg+beat/2,.35); add(hat(False),tg+beat*.75,.25)
            add(bass(bl[i%8],beat*.45),tg,.85); add(bass(bl[(i+1)%8]*2,beat*.3),tg+beat/2,.5)
            add(marimba(mel[i%16]),tg+beat/4,.8,pan=pan)
            add(marimba(mel[(i+3)%16],.2),tg+beat*.75,.5,pan=.3)
            add(bell([1046.5,1318.5,1568,2093][i%4],.6),tg,.28,pan=-pan)
    else:
        if i%2==0: add(kick(),tg,.4)
        if i%4==2: add(woodblock(1000),tg,.35)
        add(hat(False),tg,.15)
        add(bass(bl[i%8],beat*.45),tg,.65)
        add(marimba(mel[i%16],.3),tg+beat/4,.55,pan=-pan*.7)
        if i%2==0: add(bell(mel[i%16]*2,.8),tg,.12,pan=.4)
    tg+=beat; i+=1
# 0-5
add(tuba(65.4,.6),2.5,.9); add(tsk(),4.0,.7)
# 5-10 ticking clock + pad
t0=5.0
while t0<10.0: add(tick(2000,.14),t0,1.0,pan=.5); t0+=.5
for f,t in ((130.8,5.0),(155.6,7.5)): add(pad(f,2.6),t,1.0,pan=-.2); add(pad(f*1.5,2.6),t,.8,pan=.2)
add(cup(),8.5,.7,pan=.3)
# 10-15
add(scratch(),10.4,.9)
# silence gap: duck everything 10.4-12.0 except sfx -> done via mask below
add(gasp(),11.4,.8); add(bwoing(),12.0,.9)
add(riser(.6),12.4,.3)
# 15-20
for k,f in enumerate((1568,1760,2093,2637)): add(coin(f,.5),15.8+k*.06,.45,pan=(k%2)-.5)
add(ding(3136,.8),15.95,.35)
add(cheer(1.8),17.0,.55); add(clapburst(14,1.6),17.0,.55)
# 20-25
add(riser(1.0),19.3,.85)
add(boom(1.0),20.4,.8)
for f in (523.3,659.3,784,1046.5): add(brass(f,.9),20.4,.9)
for f,d in ((1046.5,.28),(1318.5,.28),(1568,.28)): add(brass(f,.8),20.4+d,.8)
for f,d in ((1568,0),(2093,.08),(2637,.16)): add(bell(f,1.6),20.4+d,.55)
add(cheer(2.2),20.4,.8); add(cheer(1.4),21.8,.45); add(clapburst(18,2.0),21.0,.5)
add(sparkle(3.0),20.5,1.0,pan=.2); add(sparkle(2.5),20.9,.7,pan=-.4)
# 29.0 chime
for f in (1046.5,1318.5,1568,2093): add(ding(f,1.0),29.0,.5)
# duck groove during record-scratch stop (sudden stop) 10.4-13.0 is already empty of groove (groove starts 13)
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
