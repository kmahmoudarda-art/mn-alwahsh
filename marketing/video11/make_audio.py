"""Sound bed (music + SFX, no voice) for video11: monster attacks city, laughs, wins trivia. 23.500 s, 44.1k/16-bit stereo, pure numpy."""
import numpy as np, wave, os
SR=44100; DUR=23.5; N=int(round(SR*DUR))
L=np.zeros(N); R=np.zeros(N); rng=np.random.default_rng(11)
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

# ---- 0-4.2 eerie night
add(pad(110,4.4),0,.5,pan=-.3); add(pad(116.5,4.4),0,.4,pan=.3); add(pad(164.8,4.4),0,.2)
for tc in (.3,.9,1.5,2.0,2.7,3.3,3.8): add(cricket(),tc,.5+.2*rng.random(),pan=float(rng.uniform(-.7,.7)))
# rumble from 2.5
t=tt(1.7); add(lp(noise(1.7),120)*6*(t/1.7)**2,2.5,.8)
add(np.sin(2*np.pi*38*t)*(t/1.7)**2,2.5,.5)
for tb,g in ((2.9,.25),(3.4,.35),(3.8,.5)): add(thud(.4),tb,g)
add(riser(.4,.5),3.8,.4)
# ---- 4.2 roar + footsteps
add(boom(1.6),4.2,1.0); add(roar(1.6),4.2,.9); add(whoosh(.3),4.1,.4)
for k,tf in enumerate(np.arange(4.9,7.2,.7)):
    add(boom(.4),tf,.55,pan=.25*(-1)**k); add(lp(noise(.2),400)*env(.2,.002,20)*5,tf,.4)
laugh(5.6,.25)
# ---- 7.2-11.2 chaos
add(crash(1.0),7.2,.9); add(glass(.5),7.25,.7,pan=-.3)
for tg,p in ((7.9,.4),(8.4,-.5),(9.7,.3),(10.2,-.2),(10.6,.5)): add(glass(.4),tg,.45,pan=p)
add(whoosh(.7),8.6,.7,pan=-.5); add(whoosh(.5),8.85,.6,pan=.5); add(crash(.9),9.0,.9); add(thud(.5),9.0,1.0)
for k in range(10):
    add(bp(noise(.08),500,5000)*env(.08,.001,40),7.6+rng.random()*3.4,.4,pan=float(rng.uniform(-.8,.8)))
add(crash(.7),10.5,.6); add(boom(.8),10.9,.6)
laugh(7.6,.22); laugh(10.0,.22)
bl=[55,55,65.4,55,73.4,55,65.4,49]
for i in range(16):
    tb=7.2+i*.25
    add(bass(bl[i%8],.22),tb,.5); 
    if i%4==0: add(kick(),tb,.4)
    if i%4==2: add(clap(),tb,.25)
mel=[0,4,7,4,9,7,4,2]
for i in range(16): add(marimba(semi(440,mel[i%8]),.2),7.2+i*.25+.125,.35,pan=.3*(-1)**i)
# ---- 11.2 record scratch + sneaky pizz
t=tt(.45); f=900*np.exp(-t*5)+80; sc=np.sin(2*np.pi*np.cumsum(f*(1+.3*np.sin(2*np.pi*25*t)))/SR)
add((sc*.5+bp(noise(.45),800,6000)*.6)*np.minimum(1,(.45-t)/.05)*np.exp(-t*2),11.2,.7)
add(boom(.5),11.2,.3)
sn=[(11.9,98),(12.15,110),(12.4,123.5),(12.65,131),(12.9,123.5),(13.15,110),(13.4,98),(13.65,87.3),(13.9,98)]
for tp,f in sn: add(pizz(f,.2),tp,.7,pan=-.2)
for tp in (12.0,12.5,13.0,13.5): add(marimba(784 if tp%1 else 659.3,.15),tp+.125,.2,pan=.35)
# ---- 14.2-18.4 fanfare
add(riser(2.0,.5),14.2,.3)
for k,(tf,notes,d) in enumerate(((14.4,(261.6,329.6,392),.35),(14.8,(261.6,329.6,392),.35),(15.2,(293.7,349.2,440),.35),
        (15.8,(329.6,392,523.3),.8),(16.8,(392,493.9,587.3),.3))):
    for f in notes: add(brass(f,d),tf,.55,pan=.1)
add(boom(.8),14.4,.4); add(boom(.8),15.8,.5)
for f in (523.3,659.3,784): add(brass(f,1.6),17.0,.5)
add(boom(1.0),17.0,.5); add(pad(261.6,2.2),16.4,.4)
# victory ding + cheer at 16.5
add(ding(1568,1.8),16.5,.8); add(ding(2093,1.6),16.54,.5); add(ding(2637,1.4),16.58,.4)
add(cheer(1.8),16.5,.5); add(sparkle(2.0),16.5,.7,pan=.3); add(sparkle(1.6),16.9,.5,pan=-.4)
# ---- 18.4-23.5 outro groove
beat=.5; ch=[(261.6,329.6,392),(220,261.6,329.6),(174.6,220,261.6),(196,247,392)]
for i in range(10):
    tb=18.4+i*beat
    add(kick(),tb,.7); add(hat(),tb+.25,.35); add(hat(),tb,.2)
    if i%2==1: add(clap(),tb,.45)
    cr=ch[(i//2)%4]; add(bass(cr[0]/4,.4),tb,.7)
    for k,f in enumerate(cr): add(pluck(f,.3),tb+.25*(k%2),.3,pan=(k-1)*.3)
mel=[(18.9,659.3),(19.15,784),(19.4,880),(19.65,784),(19.9,659.3),(20.4,587.3),(20.9,659.3),(21.15,784),(21.4,1046.5),(21.65,880),(21.9,784)]
for tm,f in mel: add(marimba(f,.4),tm,.6,pan=.2)
add(pad(261.6,3.0),19.0,.35)
add(bell(1046.5,1.5),22.3,.8); add(bell(1318.5,1.5),22.3,.5); add(bell(1568,1.5),22.3,.5); add(sparkle(1.0),22.3,.5)

x=np.stack([L,R],1)
# duck under voice-over windows
t=np.arange(N)/SR; duck=np.ones(N)
for a,b in ((0.2,4.2),(4.4,7.2),(7.4,10.9),(11.4,13.0),(14.4,18.4),(18.9,22.7)):
    m=np.clip(np.minimum(t-a+.08,b-t+.08)/.08,0,1)
    duck*=1-.6*m
x*=duck[:,None]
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
for b in range(0,24,5):
    seg=a[b*SR:min(N,(b+5)*SR)]; print(f'RMS {b}-{min(b+5,23.5)}s: {20*np.log10(np.sqrt((seg**2).mean())):.1f} dBFS')
