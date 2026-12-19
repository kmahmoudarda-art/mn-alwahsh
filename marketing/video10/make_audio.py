"""Music + SFX (no voice) for video10 Arabic trivia promo. 22.000 s, 44.1k/16-bit stereo, pure numpy."""
import numpy as np, wave, os
SR=44100; DUR=22.0; N=int(round(SR*DUR))
L=np.zeros(N); R=np.zeros(N); rng=np.random.default_rng(10)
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
def tick(f=1800,d=.05):
    t=tt(d); return (np.sin(2*np.pi*f*t)+.4*bp(noise(d),2000,8000))*env(d,.0005,70)
def bass(f,d=.25):
    t=tt(d); return (np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t))*env(d,.004,8)*.6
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
def trombone(f0,f1,d):
    t=tt(d); f=np.linspace(f0,f1,len(t))*(1+.015*np.sin(2*np.pi*6*t)*(t/d)); ph=2*np.pi*np.cumsum(f)/SR
    x=sum(np.sin(k*ph)/k for k in range(1,7)); return x*np.minimum(1,t/.03)*np.minimum(1,(d-t)/.05)*.3
def boom(d=1.2):
    t=tt(d); f=38+140*np.exp(-t*9); x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*2.8)
    return x+bp(noise(d),60,2500)*np.exp(-t*7)*.6
def whoosh(d=.4):
    n=noise(d); t=np.linspace(0,1,len(n)); y=np.zeros_like(n); a=0.0; c=.02+.43*t
    for i in range(len(n)): a+=c[i]*(n[i]-a); y[i]=a
    return y*np.sin(np.pi*t)**1.2*5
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
def blip(f,d=.08):
    t=tt(d); return (np.sign(np.sin(2*np.pi*f*t))*.25+np.sin(2*np.pi*f*t)*.2)*env(d,.001,22)
def wobble(f,d=.4,rate=9):
    t=tt(d); ph=2*np.pi*np.cumsum(f*(1+.08*np.sin(2*np.pi*rate*t)))/SR
    return (np.sin(ph)+.4*np.sin(2*ph))*env(d,.01,3)*.4

# 0-0.4 attention hit
add(whoosh(.4),0,.55); add(boom(.8),.18,.5); add(ding(1568,.5),.2,.3)
# 0.4-3 curious suspense pad + light pulse
for f,tp in ((220,.4),(207.7,1.7)):
    add(pad(f,1.8),tp,.7,pan=-.3); add(pad(f*1.5,1.8),tp,.5,pan=.3)
for i,tb in enumerate(np.arange(.5,3.0,.5)):
    add(marimba(440 if i%2==0 else 523.3,.3),tb,.35,pan=.3*(-1)**i); add(bass(55,.25),tb,.35)
add(riser(.5,.5),2.5,.35)
# 3-9 countdown
for s in range(3,9):
    add(tick(1800 if s%2==0 else 1500),s,.5+.1*(s-3),pan=-.3); add(boom(.3),s,.08*(s-2))
for t in np.arange(7.5,9,.5): add(tick(2200,.04),t,.5,pan=.3)
for t in np.arange(8.25,9,.25): add(tick(2400,.03),t,.4,pan=.3)
for k in range(12): add(bass(55*(1+k*.03),.5),3+k*.5,.3)
for f,tp,d in ((110,3,3.0),(116.5,6,3.0)):
    add(pad(f,d),tp,.6,pan=-.3); add(pad(f*1.5,d),tp,.45,pan=.3)
add(riser(2.5,.7),6.5,.4); add(riser(1.0,.8),8.0,.5)
for i in range(6): add(hat(),3+i,.3)
# 9-12 chaotic comic bustle
sc=[0,2,4,7,9,12,-3,5]
for i in range(24):
    add(blip(semi(660,sc[int(rng.integers(len(sc)))])),9+i*.125,.55,pan=float(rng.uniform(-.6,.6)))
for k,tb in enumerate((9.0,9.75,10.5,11.25)): add(wobble(semi(220,k*2),.5,8+k*2),tb,.5,pan=.4 if k%2 else -.4)
for i in range(12):
    add(kick(),9+i*.25,.4 if i%2==0 else .0); add(hat(),9+i*.25+.125,.35); add(bass(55 if i%4<2 else 65.4,.2),9+i*.25,.45)
for tb in (9.5,10.0,10.5,11.0,11.5): add(clap(),tb,.4)
add(riser(.9,.9),11.1,.5)
# 12 reveal hit, ding 12.3, cheer sparkle
add(boom(1.4),12.0,1.0); add(whoosh(.3),11.85,.4)
for f in (220,277.2,330): add(brass(f,.8),12.0,.55)
add(ding(1568,1.6),12.3,.8); add(ding(2093,1.4),12.34,.5); add(ding(2637,1.2),12.38,.4)
add(cheer(1.6),12.5,.6); add(sparkle(2.0),12.4,.7,pan=.3); add(sparkle(1.5),12.7,.5,pan=-.4)
add(pad(261.6,2.4),12.3,.6,pan=-.2); add(pad(329.6,2.4),12.3,.5,pan=.2)
# 15-17 sad trombone then brass sting
for tr,f0,f1,d in ((15.0,233,220,.35),(15.38,220,207,.35),(15.76,207,196,.35),(16.14,196,130,.7)):
    add(trombone(f0,f1,d),tr,.95,pan=-.2)
for f in (261.6,329.6,392,523.3): add(brass(f,.7),16.9,.75)
add(boom(.8),16.9,.7); add(clap(),16.9,.6)
# 17-22 upbeat outro groove
beat=.5; ch=[(261.6,329.6,392),(220,261.6,329.6),(174.6,220,261.6),(196,247,392)]
for i in range(10):
    tb=17+i*beat
    add(kick(),tb,.7); add(hat(),tb+.25,.35); add(hat(),tb,.2)
    if i%2==1: add(clap(),tb,.45)
    cr=ch[(i//2)%4]; add(bass(cr[0]/4,.4),tb,.7)
    for k,f in enumerate(cr): add(pluck(f,.3),tb+.25*(k%2),.35,pan=(k-1)*.3)
mel=[(17,659.3),(17.25,784),(17.5,880),(17.75,784),(18,659.3),(18.5,587.3),(19,659.3),(19.25,784),(19.5,1046.5),(19.75,880),(20,784),(20.5,659.3),(20.75,784)]
for tm,f in mel: add(marimba(f,.4),tm,.7,pan=.2)
add(bell(1046.5,1.0),21.0,.8); add(bell(1318.5,1.0),21.0,.5); add(bell(1568,1.0),21.0,.5); add(sparkle(1.0),21.0,.5)
add(pad(261.6,1.9),20.0,.4)

x=np.stack([L,R],1)
x=np.tanh(x)
t=np.arange(N)/SR; x*=np.clip((DUR-t)/1.2,0,1)[:,None]
x*=10**(-3/20)/np.abs(x).max()
pcm=np.round(x*32767).astype('<i2')
out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'audio_music.wav')
with wave.open(out,'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
with wave.open(out) as w: print('dur',w.getnframes()/w.getframerate(),w.getframerate(),w.getnchannels(),w.getsampwidth()*8)
a=pcm.astype(float)/32768
print('peak dBFS',20*np.log10(np.abs(a).max()),'clipped',int((np.abs(pcm)>=32767).sum()))
for b in range(0,22,5):
    seg=a[b*SR:min(N,(b+5)*SR)]; print(f'RMS {b}-{min(b+5,22)}s: {20*np.log10(np.sqrt((seg**2).mean())):.1f} dBFS')
