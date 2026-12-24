"""Music + SFX (no voice) for video9 football quiz. 30.0 s, 44.1k/16-bit stereo, pure numpy."""
import numpy as np, wave, sys, os
SR=44100; DUR=30.0; N=int(SR*DUR)
L=np.zeros(N); R=np.zeros(N); rng=np.random.default_rng(9)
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
beat=.5
def semi(f,n): return f*2**(n/12)
def whistle(d=.5):
    t=tt(d); f=2850+140*np.sin(2*np.pi*34*t)+120*(t/d)
    x=np.sin(2*np.pi*np.cumsum(f)/SR)+.3*np.sin(4*np.pi*np.cumsum(f)/SR)
    x+=bandpass(rng.standard_normal(len(t)),2000,5500)*.35
    return x*np.minimum(1,t/.02)*np.minimum(1,(d-t)/.05)*.5
def snare(g=1.0):
    d=.18; t=tt(d); n=bandpass(rng.standard_normal(len(t)),1200,7000)*env(d,.001,22)
    return (n*.9+np.sin(2*np.pi*190*t)*np.exp(-t*30)*.5)*g
def blip(f,d=.15):
    t=tt(d); return np.sin(2*np.pi*f*t)*env(d,.002,22)*.45
def trombone(f0,f1,d,vib=5.0):
    t=tt(d); f=(f0+(f1-f0)*(t/d)**1.5)*(1+.012*np.sin(2*np.pi*vib*t)*np.minimum(1,t/.15))
    ph=2*np.pi*np.cumsum(f)/SR; w=np.sin(np.pi*np.minimum(1,t/d*1.0))  # wah: open then close
    x=sum(np.sin(k*ph)/k*np.exp(-k/(1+4*w)) for k in range(1,12))
    return x*np.minimum(1,t/.03)*np.minimum(1,(d-t)/.04)*.55
def qnote(d=.9):  # question-mark: rising curve
    t=tt(d); f=440*2**(1.1*(t/d)**2); x=np.sin(2*np.pi*np.cumsum(f)/SR)+.25*np.sin(4*np.pi*np.cumsum(f)/SR)
    return x*np.minimum(1,t/.05)*np.minimum(1,(d-t)/.08)*.35
def laugh(d=1.8):
    t=tt(d); n=bandpass(rng.standard_normal(len(t)),350,3200)
    am=np.clip(np.sin(2*np.pi*5.5*t),0,1)**.8*np.minimum(1,t/.1)*np.exp(-np.maximum(0,t-.9)*1.5)
    return n*am*1.6
def guitar_stab(f,d=.3):
    t=tt(d); x=sum(np.sin(2*np.pi*f*k*t)/k*(1 if k<5 else .5) for k in range(1,8)); return np.tanh(2*x)*env(d,.002,9)*.4
# --- 0-4 stadium stomp-stomp-clap
for k in range(4):
    b=k*1.0
    add(kick(),b,.9); add(kick(),b+.25,.8); add(clap(),b+.5,.9); add(clap(),b+.5,.0)
    add(tuba(55,.3),b,.5)
add(whistle(.45),.3,.8,pan=.2)
add(riser(1.0),1.0,.55); add(boom(1.2),2.0,1.0); add(brass(110,.9),2.0,.9); add(brass(165,.9),2.0,.7); add(brass(220,.9),2.0,.6)
add(cheer(1.4),.5,.25); add(clapburst(8,1.0),2.6,.3)
# --- 4-10 quiz tension
t=4.0
while t<8.0-1e-6: add(tick(2000,.2),t,1.0,pan=.5); t+=.5
while t<10.0-1e-6: add(tick(2400,.25),t,1.0,pan=.5); t+=.25
for i in range(12):  # pulsing bass (eighths) on A / Bb
    tb=4.0+i*.5; f=55 if (i//4)%2==0 else 58.3
    add(bass(f,.22),tb,.8); add(bass(f,.2),tb+.25,.45)
for f,tp in ((110,4),(116.5,6),(110,8)):
    add(pad(f,2.2),tp,1.2,pan=-.2); add(pad(f*1.5,2.2),tp,.8,pan=.2); add(pad(f*2.4,2.2),tp,.5)
for f,tp in zip((880,1046.5,1318.5,1568),(5.0,5.6,6.2,6.8)): add(blip(f),tp,.7,pan=(-.5 if tp<6 else .5))
# snare roll rising 7.6-10
ts=7.6; k=0
while ts<9.95:
    g=.2+.9*((ts-7.6)/2.4)**1.5; add(snare(1),ts,g); ts+=max(.04,.25*(1-(ts-7.6)/2.9)**2.2)
add(riser(1.2),8.8,.5); add(cup(),9.9,.6)
# --- 10-14 cocky riff
riff=[(10.5,0,.25),(10.75,0,.25),(11.0,3,.5),(11.5,0,.25),(11.75,5,.25),(12.0,7,.5),(12.5,5,.25),(12.75,3,.25),(13.0,0,.5),(13.5,-2,.25),(13.75,0,.25)]
for tr,n,d in riff:
    add(brass(semi(220,n),.35+d),tr,.9,pan=-.2); add(guitar_stab(semi(220,n)/2,.3),tr,.7,pan=.3)
for k in range(8):
    tb=10.5+k*.5 if False else 10.0+k*.5
    if tb>=10.0: add(kick(),tb,.6 if k%2==0 else .0)
    add(hat(False),tb,.35); add(bass(55 if k<5 else 73.4,.3),tb,.55)
for k in range(1,8,2): add(clap(),10.0+k*.5,.4)
for tb in (10.5,11.5,12.5,13.5): add(cheer(.5),tb,.05)
add(whoosh(.5),10.0,.3); add(boom(.8),10.5,.5)
# --- 14-18 suspense hush
for f,tp in ((110,14),(103.8,16)):
    add(pad(f,2.2),tp,.7,pan=-.3); add(pad(f*1.5,2.2),tp,.5,pan=.3)
for k in range(8): add(kick(),14.0+k*.5 if False else 14.2+k*1.0,.18) if k<4 else None
for tb in (14.2,15.2,16.2,17.2): add(bass(55,.4),tb+.5,.35)
add(qnote(.9),14.8,1.0,pan=.1); add(blip(784,.12),15.95,.8,pan=.1)
t=15.0
while t<17.3: add(tick(1500,.07),t,1.0,pan=-.4); t+=.5
add(riser(.9),16.4,.35)
add(ding(2093,1.2),17.3,.7); add(ding(3136,1.0),17.34,.4); add(sparkle(1.0),17.3,.4)
# --- 18-22 reveal
for tr,f0,f1,d in ((18.4,233,220,.27),(18.68,220,207,.27),(18.96,207,196,.27),(19.24,196,150,.34)):
    add(trombone(f0,f1,d),tr,.95,pan=-.2)
add(snare(1),18.3,.25)
for k,f in enumerate((1046.5,1318.5,1568,2093,2637)): add(ding(f,1.4),19.6+k*.04,.55)
add(boom(1.2),19.6,.9); add(cheer(2.2),19.6,.95); add(clapburst(14,1.6),19.7,.5)
add(sparkle(2.6),19.6,1.1,pan=.3); add(sparkle(2.4),19.9,.8,pan=-.4)
for f in (523.3,659.3,784): add(brass(f,.8),19.6,.6)
chant=[0,.5,1.0,1.25,1.5]
for rep in range(2):
    for o in chant:
        tc=20.4+rep*2.0+o
        if tc<22.0: add(clap(),tc,.8,pan=.2*(1 if o else -1)); add(kick(),tc,.6 if o in(0,1.0) else .0)
# --- 22-25 celebratory groove
for i in range(6):
    tg=22.0+i*beat; pan=-.4 if i%2 else .4
    if tg>=22.0: pass
for i in range(int(3/beat)):
    tg=22.0+i*beat; pan=-.4 if i%2 else .4
    add(kick(),tg,.7 if i%2==0 else 0); 
    if i%2==1: add(clap(),tg,.5)
    add(hat(False),tg,.3); add(hat(True),tg+beat/2,.2)
    add(bass(bl_ := [130.8,130.8,196,130.8,174.6,174.6,196,196][i%8]/2,beat*.45),tg,.8)
    add(marimba([523.3,659.3,784,659.3,698.5,880,784,659.3][i%8]),tg+beat/4,.75,pan=pan)
    add(bell([1046.5,1318.5,1568][i%3],.5),tg+beat/2,.15,pan=-pan)
add(laugh(1.8),22.2,.7); add(laugh(1.0),23.9,.35,pan=.3)
# --- 25-30 calm friendly end
for i in range(10):
    tg=25.0+i*beat; pan=-.4 if i%2 else .4
    if i%2==0: add(kick(),tg,.35)
    if i%4==2: add(woodblock(1000),tg,.35)
    add(hat(False),tg,.12)
    add(bass([130.8,130.8,196,130.8,174.6,174.6,196,196][i%8]/2,beat*.45),tg,.55)
    add(marimba([523.3,659.3,784,659.3,698.5,880,784,659.3][i%8],.3),tg+beat/4,.5,pan=-pan*.7)
    if i%2==0: add(bell([523.3,659.3,784,659.3,698.5,880,784,659.3][i%8]*2,.8),tg,.1,pan=.4)
for f in (1046.5,1318.5,1568,2093): add(ding(f,1.0),29.0,.5)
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
