"""Sound bed (music + SFX, no voice) for video12: monster crashes family evening, grandma wins quiz. 34.000 s, 44.1k/16-bit stereo, pure numpy."""
import numpy as np, wave, os
SR=44100; DUR=34.0; N=int(round(SR*DUR))
L=np.zeros(N); R=np.zeros(N); rng=np.random.default_rng(12)
def add(sig,t0,gain=1.0,pan=0.0):
    i=int(round(t0*SR))
    if i>=N or i<0: return
    j=min(N,i+len(sig)); s=sig[:j-i]*gain
    L[i:j]+=s*(1-max(0,pan)); R[i:j]+=s*(1+min(0,pan))
def tt(d): return np.arange(int(d*SR))/SR
def env(d,a=.005,dec=8.0):
    t=tt(d); return np.minimum(1,t/a)*np.exp(-t*dec)
def bp(x,lo,hi):
    f=np.fft.rfft(x); fr=np.fft.rfftfreq(len(x),1/SR); f[(fr<lo)|(fr>hi)]=0; return np.fft.irfft(f,len(x))
def noise(d): return rng.standard_normal(int(SR*d))
def semi(f,n): return f*2**(n/12)
def kick():
    t=tt(.3); f=48+100*np.exp(-t*30); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*10)
def hat(): return np.diff(noise(.05),prepend=0)*env(.05,.001,40)*.3
def clap(): return bp(noise(.14),1000,6000)*env(.14,.002,24)
def bass(f,d=.25):
    t=tt(d); return (np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t))*env(d,.004,8)*.6
def pizz(f,d=.25):
    t=tt(d); return (np.sin(2*np.pi*f*t)+.5*np.sin(4*np.pi*f*t)*np.exp(-t*30))*env(d,.002,14)*.6
def pluck(f,d=.25):
    t=tt(d); x=np.sin(2*np.pi*f*t)+.5*np.sin(4*np.pi*f*t)*np.exp(-t*25)+.25*np.sin(6*np.pi*f*t)*np.exp(-t*40)
    return x*env(d,.001,16)*.5
def marimba(f,d=.3):
    t=tt(d); x=np.sin(2*np.pi*f*t)+.35*np.sin(8*np.pi*f*t)*np.exp(-t*30); return x*env(d,.002,9)*.45
def bell(f,d=1.2):
    t=tt(d); x=np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*2.76*f*t)*np.exp(-t*6); return x*env(d,.002,3.2)*.5
def ding(f,d=1.2):
    t=tt(d); x=np.sin(2*np.pi*f*t)+.3*np.sin(2*np.pi*2*f*t)*np.exp(-t*5); return x*env(d,.001,3.5)*.5
def pad(f,d=2.0):
    t=tt(d); x=0
    for dt in (-.004,0,.004): x=x+np.sin(2*np.pi*f*(1+dt)*t)
    x=x+.3*np.sin(4*np.pi*f*t)
    return x*np.minimum(1,t/(d*.4))*np.minimum(1,(d-t)/(d*.4))*.25
def brass(f,d=.5):
    t=tt(d); ph=2*np.pi*f*t; x=sum(np.sin(k*ph)/k**.8 for k in range(1,8))
    return x*np.minimum(1,t/.04)*np.exp(-np.maximum(0,t-d*.6)*6)*.25
def boom(d=1.2):
    t=tt(d); f=38+140*np.exp(-t*9); x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*2.8)
    return x+bp(noise(d),60,2500)*np.exp(-t*7)*.6
def lp(x,fc):
    f=np.fft.rfft(x); fr=np.fft.rfftfreq(len(x),1/SR); f*=1/(1+(fr/fc)**2); return np.fft.irfft(f,len(x))
def whoosh(d=.4,up=True):
    n=noise(d); t=np.linspace(0,1,len(n)); y=bp(n,200,4000)*np.sin(np.pi*t)**1.3
    return y*2.5
def riser(d=1.0,top=1.0):
    t=tt(d); n=bp(noise(d),800,7000)*(t/d)**2*.9; f=300*2**(t/d*3)
    return (n+np.sin(2*np.pi*np.cumsum(f)/SR)*(t/d)**2*.25)*top*np.minimum(1,(d-t)/.02)
def sparkle(d=1.0):
    out=np.zeros(int(SR*d))
    for k in range(int(d*30)):
        s=rng.random()*(d-.2); f=rng.choice([1568,1976,2349,2637,3136,3951]); b=bell(f,.15)*np.exp(-s*1.5)
        i=int(s*SR); out[i:i+len(b)]+=b*.5
    return out
def cheer(d=1.0):
    n=bp(noise(d),500,5500); t=tt(d); e=np.minimum(1,t/.1)*np.exp(-np.maximum(0,t-.3)*3)
    out=n*(.7+.3*np.sin(2*np.pi*7*t))*e*1.6
    for k in range(int(d*20)):
        s=rng.random()*(d-.1); c=bp(noise(.06),900,5000)*env(.06,.001,60)*rng.uniform(.4,1); i=int(s*SR)
        out[i:i+len(c)]+=c*e[min(len(e)-1,i)]
    return out
def cricket(): 
    t=tt(.5); g=(np.sin(2*np.pi*20*t)>0)*np.sin(np.pi*np.clip(t/.5,0,1))
    return np.sin(2*np.pi*4300*t)*g*.25
def roar(d=1.5):
    t=tt(d); f=(90+60*np.sin(2*np.pi*7*t)*np.exp(-t*1.5))*np.exp(-t*.5)+50
    ph=2*np.pi*np.cumsum(f)/SR; x=sum(np.sin(k*ph)/k**.7 for k in range(1,12))
    x=x*(.6+.4*np.sin(2*np.pi*30*t))+bp(noise(d),150,1800)*.6
    return x*np.minimum(1,t/.03)*np.exp(-t*1.8)*.45
def glass(d=.5):
    n=np.concatenate([bp(noise(d),3000,12000)*env(d,.001,12),np.zeros(int(.3*SR))])
    for k in range(10):
        s=rng.random()*.25; b=bell(rng.choice([2800,3500,4200,5100]),.2)*.6; i=int(s*SR); n[i:i+len(b)]+=b
    return n*.5
def crash(d=.8):
    return (bp(noise(d),100,6000)*env(d,.002,6)+boom(d)*.5)
def thud(d=.4): return boom(d)*.8
def laugh(t0,g=.3):
    # comedic "ha-ha-ha" monster laugh: low formant-ish buzz bursts
    for k in range(5):
        d=.14; t=tt(d); f=130-8*k; ph=2*np.pi*f*t*(1+.2*np.exp(-t*20))
        x=sum(np.sin(j*ph)/j for j in range(1,9))*np.minimum(1,t/.01)*np.exp(-t*8)
        x=lp(x,900)*1.2; add(x,t0+k*.22,g,pan=.1*(k%2*2-1))
def wob(f,d=.4):
    t=tt(d); ph=2*np.pi*np.cumsum(f*(1+.05*np.sin(2*np.pi*8*t)))/SR
    return (np.sin(ph)+.4*np.sin(2*ph))*env(d,.01,3)*.4


def squeak(f0,d=.18):
    t=tt(d); f=f0*(1+.5*np.sin(np.pi*t/d)); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*t/d)*.35
def boing(d=.5):
    t=tt(d); f=180*np.exp(-t*3)*(1+.5*np.sin(2*np.pi*14*t*np.exp(-t*2)))+90
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*5)*.8
def plop(d=.15):
    t=tt(d); f=500*np.exp(-t*30)+120; return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*25)
def buzzer(d=.7):
    t=tt(d); x=np.sign(np.sin(2*np.pi*110*t))*.5+np.sign(np.sin(2*np.pi*117*t))*.5
    return lp(x,1800)*np.minimum(1,t/.01)*np.minimum(1,(d-t)/.03)*.8
def tick(d=.06):
    t=tt(d); return (np.sin(2*np.pi*1800*t)+bp(noise(d),1000,5000)*.5)*env(d,.0005,70)*.6
def trombone(f,d,slide=0):
    t=tt(d); ff=f*(1-slide*t/d)*(1+.015*np.sin(2*np.pi*5.5*t)); ph=2*np.pi*np.cumsum(ff)/SR
    x=sum(np.sin(k*ph)/k**.9 for k in range(1,9)); x=lp(x,1400)
    return x*np.minimum(1,t/.05)*np.minimum(1,(d-t)/.06)*.3
def wail(d=.7):
    t=tt(d); f=(520+250*np.sin(2*np.pi*6*t))*(1-.35*t/d)+ 200*np.exp(-t*8); ph=2*np.pi*np.cumsum(f)/SR
    x=sum(np.sin(k*ph)/k for k in range(1,6)); x=lp(x,2500)
    return x*(.6+.4*np.sin(2*np.pi*11*t))*np.minimum(1,t/.03)*np.minimum(1,(d-t)/.08)*.4
def step(): return (lp(noise(.08),900)*env(.08,.001,45)*3+np.sin(2*np.pi*(300*np.exp(-tt(.08)*40)+80)*tt(.08))*env(.08,.001,40)*.6)
def murmur(d,g):
    t=tt(d); n=bp(noise(d),200,1200); m=np.abs(np.sin(2*np.pi*3.1*t+np.sin(2*np.pi*.7*t)*2))*np.abs(np.sin(2*np.pi*1.3*t+1))
    return n*m*g*np.minimum(1,t/.5)*np.minimum(1,(d-t)/.5)
def giggle(t0,g):
    for k in range(4):
        d=.09; t=tt(d); f=420+40*k; x=np.sin(2*np.pi*f*t*(1+.2*np.exp(-t*30)))*np.exp(-t*20)*np.minimum(1,t/.005)
        add(x,t0+k*.13,g,pan=.4*(-1)**k)

# ---- 0-5.6 cozy evening (A minor-ish, oud pluck)
add(pad(110,5.8),0,.5,pan=-.3); add(pad(164.8,5.8),0,.4,pan=.3); add(pad(220,5.8),0,.3)
add(murmur(5.6,1.6),0,1.0,pan=-.2); add(murmur(5.6,1.2),.3,.7,pan=.3)
for tg,p in ((1.4,-.5),(2.9,.5),(4.1,-.3)): giggle(tg,.1)
oud=[(.2,220),(.7,261.6),(1.2,329.6),(1.7,293.7),(2.4,261.6),(2.9,246.9),(3.4,220),(3.9,261.6),(4.4,329.6),(4.9,293.7),(5.2,220)]
for tp,f in oud:
    add(pluck(f,.6),tp,.7,pan=.2); add(pluck(f*2,.3),tp+.12,.25,pan=-.2)
for tb in (.2,1.7,3.2,4.7): add(bass(110,.6),tb,.5)
# ---- 5.6 wall burst
add(crash(1.2),5.6,1.0); add(boom(1.6),5.6,1.2); add(glass(.5),5.65,.6,pan=-.3); add(whoosh(.3),5.5,.5)
for k in range(14):
    add(bp(noise(.08),300,5000)*env(.08,.001,40),5.7+rng.random()*1.8,.5,pan=float(rng.uniform(-.8,.8)))
for tb in (6.3,6.7,7.4): add(thud(.4),tb,.4)
# ---- 5.8-10 bustle
bl=[55,55,82.4,55,73.4,55,65.4,73.4]
for i in range(int(4.2/.25)):
    tb=5.8+i*.25
    add(bass(bl[i%8]*(1 if i%8 else 1),.2),tb,.55)
    if i%4==0: add(kick(),tb,.35)
    if i%4==2: add(clap(),tb,.2)
for k in range(22):
    add(squeak(rng.choice([700,900,1100,1400,1800]),.14+.1*rng.random()),6.0+k*.18+rng.random()*.08,.5,pan=float(rng.uniform(-.8,.8)))
mel=[0,4,7,12,7,4,9,5]
for i in range(16): add(marimba(semi(440,mel[i%8]),.2),5.9+i*.25+.125,.3,pan=.3*(-1)**i)
add(crash(.8),8.2,.5); add(glass(.4),8.6,.4); add(thud(.5),9.2,.6); add(whoosh(.5),9.4,.5)
# ---- 10.0 boing/plop + awkward pizzicato
add(whoosh(.2,False),9.85,.4); add(boing(.6),10.0,.9); add(plop(.2),10.3,.8)
sn=[(10.8,98),(11.4,110),(11.9,87.3),(12.6,98),(13.1,82.4),(13.7,110)]
for tp,f in sn: add(pizz(f,.25),tp,.7,pan=-.2)
for tp in (11.1,12.3,13.4): add(marimba(784,.15),tp,.2,pan=.35)
# ---- 14.4-20.4 quiz tension
add(riser(3.0,.35),15.0,.3)
for i,tp in enumerate(np.arange(14.4,20.4,1.0)): add(tick(),tp,.5+.04*i,pan=.1)
for i,f in enumerate((110,130.8,146.8,164.8,185,207.7)): add(pad(f,2.2),14.4+i,.3+.04*i)
for i,(tp,f) in enumerate(zip(np.arange(14.9,20,1.0),(220,233,246.9,261.6,277.2))): add(pizz(f,.2),tp,.35)
add(riser(1.2,.5),18.9,.4)
# ---- 19.9 wrong buzzer
add(buzzer(.7),19.9,.9); add(boom(.4),19.9,.3)
# ---- 22.0 correct ding
add(ding(1568,1.8),22.0,.8); add(ding(2093,1.6),22.04,.5); add(ding(2637,1.4),22.08,.4)
add(cheer(1.4),22.05,.5); add(sparkle(1.8),22.05,.7,pan=.3); add(sparkle(1.4),22.4,.5,pan=-.4)
# ---- 24.9 sad trombone + wail
for i,(tp,f,d,sl) in enumerate(((24.9,233,.3,0),(25.2,220,.3,0),(25.5,196,.3,0),(25.8,174.6,.9,.12))):
    add(trombone(f,d,sl),tp,.8)
add(wail(.8),24.95,.7,pan=.2)
# ---- 25.4-28.2 running + wall crash
for k,tf in enumerate(np.arange(25.4,27.55,.12)):
    add(step(),tf,.5,pan=.2*(-1)**k)
add(whoosh(.5),27.1,.3)
add(crash(.9),27.6,.9); add(thud(.6),27.6,1.0)
for f in (261.6,329.6,392,523.3): add(brass(f,.55),27.9,.6,pan=.1)
add(boom(.6),27.9,.4)
# ---- 28.2-34 outro groove, 120 bpm
ch=[(261.6,329.6,392),(220,261.6,329.6),(174.6,220,261.6),(196,247,392)]
for i in range(int(5.8/.5)+1):
    tb=28.2+i*.5
    if tb>=34: break
    add(kick(),tb,.75); add(hat(),tb+.25,.35); add(hat(),tb,.2)
    if i%2==1: add(clap(),tb,.45)
    cr=ch[(i//2)%4]; add(bass(cr[0]/4,.4),tb,.7)
    for k,f in enumerate(cr): add(pluck(f,.3),tb+.25*(k%2),.3,pan=(k-1)*.3)
mel=[(28.7,659.3),(28.95,784),(29.2,880),(29.45,784),(29.7,659.3),(30.2,587.3),(30.7,659.3),(30.95,784),(31.2,1046.5),(31.45,880),(31.7,784),(32.2,659.3),(32.45,784),(32.7,880)]
for tm,f in mel: add(marimba(f,.4),tm,.6,pan=.2)
add(pad(261.6,4.0),28.4,.35)
for f in (1046.5,1318.5,1568): add(bell(f,1.1),32.9,.7); 
add(sparkle(1.0),32.9,.5)

x=np.stack([L,R],1)
t=np.arange(N)/SR; duck=np.ones(N)
for a,b in ((0.2,5.5),(5.8,10.0),(10.2,14.3),(14.6,17.3),(17.5,20.4),(20.6,25.1),(25.4,27.3),(28.5,34.0)):
    m=np.clip(np.minimum(t-a+.08,b-t+.08)/.08,0,1)
    duck*=1-.6*m
x*=duck[:,None]
sg=np.ones(N)
for a,b,g in ((10.0,20.4,2.6),(5.6,10.0,.85),(25.4,28.2,.7),(20.6,25.1,.85),(28.2,34.0,1.1)): sg[(t>=a)&(t<b)]=g
sg=np.convolve(sg,np.ones(2205)/2205,'same'); x*=sg[:,None]
x=np.tanh(1.2*x)
x*=np.clip((DUR-t)/1.0,0,1)[:,None]
x*=10**(-7/20)/np.abs(x).max()
pcm=np.round(x*32767).astype('<i2')
out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'audio_bed.wav')
with wave.open(out,'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
with wave.open(out) as w: print('dur',w.getnframes()/w.getframerate(),w.getframerate(),w.getnchannels(),w.getsampwidth()*8)
a=pcm.astype(float)/32768
print('peak dBFS',20*np.log10(np.abs(a).max()),'clipped',int((np.abs(pcm)>=32767).sum()))
for b in range(0,34,5):
    seg=a[b*SR:min(N,(b+5)*SR)]; print(f'RMS {b}-{min(b+5,34)}s: {20*np.log10(np.sqrt((seg**2).mean())):.1f} dBFS')
print('RMS total',20*np.log10(np.sqrt((a**2).mean())))
