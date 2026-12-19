"""Music + SFX track (no voice) for video6 'من الوحش' promo. 30.0 s, 44.1k/16-bit stereo. Pure numpy."""
import numpy as np, wave, sys, os
SR=44100; DUR=30.0; N=int(SR*DUR)
L=np.zeros(N); R=np.zeros(N); rng=np.random.default_rng(6)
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
def pluck(freq,d=.25):  # pizzicato-ish: short triangle-ish pluck
    t=tt(d); x=np.sin(2*np.pi*freq*t)+.5*np.sin(4*np.pi*freq*t)*np.exp(-t*25)+.25*np.sin(6*np.pi*freq*t)*np.exp(-t*40)
    return x*env(d,.001,16)*.5
def bass(freq,d=.25):
    t=tt(d); x=np.sin(2*np.pi*freq*t)+.3*np.sin(4*np.pi*freq*t); return x*env(d,.004,8)*.6
def bell(freq,d=1.2):
    t=tt(d); x=np.sin(2*np.pi*freq*t)+.5*np.sin(2*np.pi*2.76*freq*t)*np.exp(-t*6); return x*env(d,.002,3.2)*.5
def boom(d=1.2):
    t=tt(d); f=38+140*np.exp(-t*9); x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*2.8)
    return x+bandpass(rng.standard_normal(len(t)),60,2500)*np.exp(-t*7)*.6
def wahwah(d=1.0):  # descending comedic trombone/buzzer wah-wah (saw-ish, no formant/vowel)
    t=tt(d); f=300*np.exp(-t*1.3)*(1-.0*t)
    ph=np.cumsum(f)/SR
    x=sum(np.sin(2*np.pi*ph*k)/k for k in (1,2,3,4))
    wah=.55+.45*np.sin(2*np.pi*4.5*t)
    return x*wah*env(d,.02,1.6)*.45
def buzz(d=.5):
    t=tt(d); f=170*np.exp(-t*1.2)
    return np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*env(d,.005,3.5)*.28
def whoosh(d=.5,rise=True):
    n=rng.standard_normal(int(SR*d)); y=np.zeros_like(n); a=0
    for i in range(len(n)):
        k=i/len(n); a+=(.02+.5*k*k)*(n[i]-a); y[i]=a
    sh=np.sin(np.pi*np.linspace(0,1,len(n)))**1.5
    return y*sh*5
def riser(d=1.0):
    t=tt(d); n=bandpass(rng.standard_normal(len(t)),800,7000)*(t/d)**2*.9
    f=300*2**(t/d*3); s=np.sin(2*np.pi*np.cumsum(f)/SR)*(t/d)**2*.25
    return (n+s)*np.minimum(1,(d-t)/.02+0)  # hard-ish cut at end
def cheer(d=2.0):
    # noise-based crowd: band-limited noise with amplitude flutter + many random hand claps. No pitched/vowel content.
    n=bandpass(rng.standard_normal(int(SR*d)),500,5500); t=tt(d)
    e=np.minimum(1,t/.15)*np.exp(-np.maximum(0,t-.6)*1.9)
    out=n*(.7+.3*np.sin(2*np.pi*7*t+1)+.0)*e*1.6
    for k in range(int(d*22)):
        s=rng.random()*(d-.2); c=bandpass(rng.standard_normal(int(SR*.06)),900,5000)*env(.06,.001,60)*rng.uniform(.4,1.0)
        i=int(s*SR); out[i:i+len(c)]+=c*e[min(len(e)-1,i)]*1.2
    return out
def tick(f=1800,g=.3):
    t=tt(.04); return np.sin(2*np.pi*f*t)*np.exp(-t*90)*g
def woodblock(f=900):
    t=tt(.08); return np.sin(2*np.pi*f*t)*np.exp(-t*60)*.5

BPM=124; beat=60/BPM
# C major / A minor-ish bounce; tension section uses Am/F/C/G
bl=[130.8,130.8,196,130.8, 174.6,174.6,196,196]
mel=[523.3,659.3,784,659.3, 698.5,880,784,659.3, 587.3,784,880,784, 659.3,523.3,587.3,523.3]
bl_t=[110,110,110,164.8, 87.3,87.3,98,98]                      # A A A E | F F G G (tense minor-ish)
mel_t=[440,523.3,659.3,523.3, 440,523.3,698.5,523.3, 392,493.9,587.3,493.9, 392,440,493.9,440]
def sect(tg):
    if tg<5: return 'tense'
    if tg<10: return 'groove'
    if tg<15: return 'sneak'
    if tg<20: return 'big'
    return 'end'
# ---- groove (beat-grid starting at 0)
tg=0.0; i=0
while tg<29.9:
    s=sect(tg)
    if s=='tense':
        a=.6+.4*(tg/5)
        if i%2==0: add(kick(),tg,.45*a)
        add(hat(False),tg,.3*a); 
        if i%4==2: add(woodblock(800),tg,.5*a)
        add(bass(bl_t[i%8],beat*.5),tg,.7*a)
        if i%2==1: add(pluck(mel_t[i%16]),tg+beat/4,.5*a,pan=.3)
    elif s=='groove':
        if i%2==0: add(kick(),tg,.7)
        if i%4==2: add(clap(),tg,.4)
        add(hat(False),tg,.4); add(hat(True),tg+beat/2,.28)
        add(bass(bl[i%8],beat*.45),tg,.8); add(bass(bl[(i+1)%8]*(1 if i%2 else 2),beat*.3),tg+beat/2,.45)
        add(marimba(mel[i%16]),tg+beat/4,.7,pan=(-.4 if i%2 else .4))
        add(marimba(mel[(i+3)%16]*.5,.2),tg+beat*.75,.35,pan=.3)
    elif s=='sneak':   # sparse pizzicato, soft kick, finger-snap feel
        if i%4==0: add(kick(),tg,.4)
        if i%4==2: add(woodblock(1200),tg,.5)
        add(bass(bl[i%8],beat*.35),tg,.6)
        for k,off in enumerate((0,.5)):
            add(pluck(mel[(2*i+k)%16]*(1 if (i%3) else 1.5),.18),tg+off*beat,.7,pan=(-.5 if (i+k)%2 else .5))
        add(pluck(mel[(i*5)%16]*2,.12),tg+beat*.75,.3,pan=.0)
    elif s=='big':
        if tg>=19.5: pass
        add(kick(),tg,.8) if i%1==0 else None
        add(clap(),tg+beat*0,.0)
        if i%2==1: add(clap(),tg,.5)
        add(hat(False),tg,.45); add(hat(True),tg+beat/2,.35); add(hat(False),tg+beat*.75,.25)
        add(bass(bl[i%8],beat*.45),tg,.85); add(bass(bl[(i+1)%8]*2,beat*.3),tg+beat/2,.5)
        add(marimba(mel[i%16]),tg+beat/4,.8,pan=(-.4 if i%2 else .4))
        add(marimba(mel[(i+3)%16],.2),tg+beat*.75,.5,pan=.3)
        # bright bell arpeggio
        add(bell([1046.5,1318.5,1568,2093][i%4],.6),tg,.28,pan=(.5 if i%2 else -.5))
        add(bell([1568,1318.5,1046.5,1318.5][i%4],.5),tg+beat/2,.2,pan=(-.5 if i%2 else .5))
    else:  # end card: calmer, upbeat major
        if i%2==0: add(kick(),tg,.6)
        if i%4==2: add(woodblock(1000),tg,.45); 
        add(hat(False),tg,.22)
        add(bass(bl[i%8],beat*.45),tg,.75)
        add(marimba(mel[i%16],.3),tg+beat/4,.7,pan=(-.3 if i%2 else .3))
        if i%2==0: add(bell(mel[i%16]*2,.8),tg,.14,pan=.4)
    tg+=beat; i+=1
# ---- tension: ticking clock under 0-5 (quiet) -> accelerates near 5
t0=0.0
while t0<5.0:
    add(tick(2200 if int(t0)%2 else 1900,.12+.1*t0/5),t0,1.0,pan=.5); t0+=1.0 if t0<3 else .5
# ---- 7.6 trap sting
add(boom(1.3),7.6,1.0); add(buzz(.6),7.62,.8); add(wahwah(1.0),7.75,.9)
# ---- 12.2 steal whoosh + ding
add(whoosh(.55),11.75,.55); 
for f,d in ((1046.5,0),(1568,.07),(2093,.14)): add(bell(f,1.4),12.2+d,.7)
# ---- 15.4 cheer + second at 17.0
add(boom(.9),15.4,.6)
add(cheer(2.1),15.4,.75)
add(cheer(1.4),17.0,.55)
for k,f in enumerate((1046.5,1318.5,1568,2093,1568,2093,2637)): add(bell(f,.9),15.4+k*.09,.35,pan=(k%2)-.5)
# ---- riser into end card
add(riser(.8),19.0,.8)
# ---- 20.0+ end card
add(boom(.5),20.0,.4)
for f,d in ((1318.5,0),(1568,.07)): add(bell(f,1.4),20.6+d,.55)
add(bell(1046.5,1.2),24.0,.2)
# final chime at 29.0
for f,d in ((1046.5,0),(1318.5,.0),(1568,.0),(2093,.0)):
    t=tt(1.0); add((np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*2.76*f*t)*np.exp(-t*8))*env(1.0,.002,3.5)*.45,29.0+d)
# ---- fade, master
fade=np.ones(N); fi=int(.03*SR); fo=int(.5*SR); fade[:fi]=np.linspace(0,1,fi); fade[-fo:]=np.linspace(1,0,fo)
L*=fade; R*=fade
# gain so overall RMS ~ -17 dB, then soft-limit and scale peak to -3 dB
x=np.stack([L,R],1)
x*=10**(-17/20)/np.sqrt(np.mean(x**2))
x=np.tanh(x*1.0)  # soft clip peaks
x*=10**(-17/20)/np.sqrt(np.mean(x**2))
x=np.tanh(x*1.0)
x*=(10**(-3/20))/np.abs(x).max()
x[-int(.5*SR):]*=1.0
out=np.clip(np.round(x*32767),-32767,32767).astype(np.int16)
path=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'audio_music.wav')
with wave.open(path,'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes())
print('wrote',path,len(out)/SR)
