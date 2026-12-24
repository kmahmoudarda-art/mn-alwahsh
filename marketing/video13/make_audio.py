"""Sound bed (music + SFX, no voice) for video13: monster trivia challenge. 27.000 s, 44.1k/16-bit stereo, pure numpy."""
import numpy as np, wave, os
SR=44100; DUR=27.0; N=int(round(SR*DUR))
L=np.zeros(N); R=np.zeros(N); rng=np.random.default_rng(13)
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


A=[0,3,5,7,10]  # minor pentatonic steps
# ---- 0-0.4 attention whoosh + hit
add(whoosh(.4),0.0,.8); add(boom(.8),.3,.9); add(crash(.6),.3,.5)
# ---- 0.4-5.0 sneaky groove (A minor, 120 bpm)
bl=[55,55,65.4,55,82.4,73.4,65.4,55]
for i in range(int(4.6/.25)):
    tb=.4+i*.25
    if i%2==0: add(bass(bl[(i//2)%8],.22),tb,.6)
    if i%2==1: add(pizz(semi(220,[0,3,7,3][(i//2)%4]),.15),tb,.35,pan=.3*(-1)**i)
    if i%4==0: add(kick(),tb,.35)
    if i%8==6: add(hat(),tb,.4)
for tb in (1.9,3.4,4.9): add(boing(.5),tb,.55,pan=.2)
add(boing(.5),2.65,.4,pan=-.3)
for k,tm in enumerate((2.4,2.9,3.9,4.4)): add(marimba(semi(440,A[k%5]),.3),tm,.3,pan=.3)
# ---- 5.2-10.2 rising tension
t=tt(5.0); rum=lp(noise(5.0),120)*6*(0.2+0.8*(t/5)**2)
add(rum*np.minimum(1,t/.5),5.2,.7)
add(np.sin(2*np.pi*np.cumsum(38+12*(t/5)**2)/SR)*(.3+.7*t/5)*.5,5.2,.8)
add(riser(4.5,1.0),5.4,.55)
hb=5.4
while hb<9.8:
    add(thud(.3),hb,.25+.4*(hb-5.2)/5); hb+=0.8-0.35*(hb-5.2)/4.6
add(whoosh(.5,False),9.45,.6)
add(boom(1.6),9.9,1.0); add(crash(1.0),9.9,.7); add(glass(.4),9.95,.3)
# ---- 10.2-15.4 quiz-show tension
for i,tp in enumerate([10.4,11.4,12.4]): add(tick(),tp,.6)
tp=13.4
while tp<15.35: add(tick(),tp,.6); tp+=.25
for k in range(6):
    f=semi(220,[0,0,3,3,7,7][k]); add(pad(f,1.3),10.2+k*.9,.5,pan=(-1)**k*.3)
add(pad(110,5.4),10.2,.4)
for k in range(5): add(pizz(semi(110,[0,7,0,7,3][k]),.2),10.5+k*1.0,.4)
add(riser(2.0,.6),13.4,.5)
add(buzzer(.7),15.4,1.0); add(trombone(220,.5,.5),15.45,.4)
# ---- 15.5 hit, 16.2 ding
add(boom(.6),15.5,.8); add(crash(.5),15.5,.5)
for k in range(8): add(bp(noise(.05),200,4000)*env(.05,.001,40),15.55+k*.075,.35)
add(ding(1318.5,1.4),16.2,.9); add(ding(1975.5,1.2),16.2,.45)
add(sparkle(1.0),16.2,.6); add(cheer(1.2),16.25,.45)
# ---- 16.5-21.7 triumphant groove (C major-ish, 120 bpm)
pr=[(65.4,0),(98,0),(87.3,0),(98,0)]
for i in range(int(5.2/.25)):
    tb=16.5+i*.25
    if i%4==0: add(kick(),tb,.4)
    if i%4==2: add(clap(),tb,.25)
    add(hat(),tb,.35 if i%2 else .2)
    if i%2==0: add(bass([65.4,65.4,87.3,98][(i//8)%4]*(2 if i%8==6 else 1),.22),tb,.55)
mel=[0,4,7,12,9,7,4,7]
for i in range(20): add(marimba(semi(523.3,mel[i%8]),.25),16.5+i*.25+.125,.35,pan=.3*(-1)**i)
for tb,n in ((16.5,0),(17.5,0),(18.5,5),(19.5,7),(20.5,0),(21.0,4)):
    for iv in (0,4,7): add(brass(semi(261.6,n+iv),.4),tb,.5,pan=.15)
for tl in (17.0,18.9,20.0,21.2): laugh(tl,.35)
add(sparkle(.6),19.0,.3)
# ---- 21.8-27.0 upbeat outro (120 bpm)
bb=[65.4,65.4,87.3,98]
for i in range(int(5.2/.25)):
    tb=21.8+i*.25
    if i%2==0: add(kick(),tb,.4)
    add(hat(),tb,.4 if i%2 else .25)
    if i%8 in (2,6): add(clap(),tb,.3)
    if i%2==0: add(bass(bb[(i//8)%4]*(1 if i%4 else 1),.22),tb,.55)
    if i%2==1: add(pluck(semi(261.6,[0,4,7,4][(i//2)%4]),.2),tb,.3,pan=-.3*(-1)**i)
mel=[12,9,7,9,12,16,14,12,9,7,4,7,9,7,4,0]
for i in range(20): add(marimba(semi(523.3,mel[i%16]-12+12),.3),21.8+i*.25,.4,pan=.3)
add(riser(.5,.4),21.3,.4); add(crash(.8),21.8,.5)
add(bell(1046.5,1.2),26.0,.8); add(bell(1568,1.2),26.0,.5); add(sparkle(.8),26.0,.4)

# ---- duck, fade, normalize
tm=np.arange(N)/SR; duck=np.zeros(N)
for a,b in ((0.2,5.1),(5.2,10.3),(15.6,21.7),(22.0,25.4)): duck[int(a*SR):int(b*SR)]=1
k=int(.08*SR); duck=np.convolve(duck,np.ones(k)/k,mode='same')
g=1-.6*duck; g*=np.clip((DUR-tm)/1.0,0,1)
L*=g; R*=g
def sat(k):
    a=np.tanh(k*L/ max(abs(L).max(),abs(R).max())); b=np.tanh(k*R/max(abs(L).max(),abs(R).max())); m=max(abs(a).max(),abs(b).max()); sc=10**(-7/20)/m
    return a*sc,b*sc
for k in (1,2,3,4,6,8,12,16):
    a,b=sat(k)
    if 10*np.log10(((a**2).mean()+(b**2).mean())/2)>-25.5: break
L,R=a,b
pk=max(abs(L).max(),abs(R).max())
out=np.stack([L,R],1); pcm=np.round(np.clip(out,-1,1)*32767).astype('<i2')
p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'audio_bed.wav')
with wave.open(p,'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
x=pcm/32768.0
print('dur',len(pcm)/SR,'peak dBFS',20*np.log10(abs(x).max()),'clipped',int((abs(pcm)>=32767).sum()))
for b in range(0,27,5):
    s=x[b*SR:min(27,b+5)*SR]; print(b,'-',min(27,b+5),'rms dBFS %.1f'%(10*np.log10((s**2).mean())))
print('total rms %.1f'%(10*np.log10((x**2).mean())))
