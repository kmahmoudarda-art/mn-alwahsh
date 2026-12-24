"""Dark cinematic score for video2 (horror trailer). Output audio.wav (44.1kHz stereo, 25s).
Cues match scene.html: hits at 2.55, 5.75, 8.0/9.55/11.1/12.65 (cuts), 14.2, 17.0, 19.9."""
import numpy as np, wave, sys
SR=44100; DUR=25.0; N=int(SR*DUR)
L=np.zeros(N); R=np.zeros(N); rng=np.random.default_rng(5)
def add(sig,t0,gain=1.0,pan=0.0):
    i=int(t0*SR)
    if i>=N: return
    j=min(N,i+len(sig)); s=sig[:j-i]*gain
    L[i:j]+=s*(1-max(0,pan)); R[i:j]+=s*(1+min(0,pan))
def tt(d): return np.arange(int(d*SR))/SR
def lp(x,a):
    y=np.zeros_like(x); s=0.0
    for i in range(len(x)): s+=a*(x[i]-s); y[i]=s
    return y
def thump(g=1):
    t=tt(.3); f=55+40*np.exp(-t*30)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*13)*g
def braam(d=3.0,f0=41):
    t=tt(d); x=0
    for k,(m,a) in enumerate(((1,1),(1.005,.8),(1.5,.5),(2,.4),(3.01,.25))):
        x=x+a*np.sign(np.sin(2*np.pi*f0*m*t))*.5+a*np.sin(2*np.pi*f0*m*t)
    x=lp(x,.05)+lp(x,.2)*.3
    e=np.minimum(1,t/.02)*np.exp(-t*1.1)
    return x*e*.55
def boom(d=2.0):
    t=tt(d); f=32+120*np.exp(-t*10)
    x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*2)
    n=lp(rng.standard_normal(len(t)),.05)*np.exp(-t*5)*3
    return (x+n)*1.0
def riser(d,hi=.35):
    t=tt(d); n=rng.standard_normal(len(t)); y=np.zeros_like(n); a=0
    for i in range(len(n)):
        c=.01+hi*(i/len(n))**2; a+=c*(n[i]-a); y[i]=a
    f=60*(1+7*(t/d)**2.5)
    tone=np.sin(2*np.pi*np.cumsum(f)/SR)*.3+np.sin(2*np.pi*np.cumsum(f*1.06)/SR)*.25
    return (y*4+tone)*(t/d)**1.8
def whoosh(d=.5):
    n=rng.standard_normal(int(SR*d)); y=lp(n,.15)*4
    return y*np.sin(np.pi*np.linspace(0,1,len(n)))**1.5
def hit(d=.5):
    t=tt(d); n=rng.standard_normal(len(t))
    return (lp(n,.3)*3*np.exp(-t*14)+np.sin(2*np.pi*70*t)*np.exp(-t*9))*.9
def screech(d=1.0):
    t=tt(d); f=1800+900*np.sin(2*np.pi*3.3*t)+600*t
    x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*t/d)**2
    return x*.18
def bell(freq,d=3.0):
    t=tt(d); x=np.sin(2*np.pi*freq*t)+.5*np.sin(2*np.pi*2.76*freq*t)*np.exp(-t*3)+.3*np.sin(2*np.pi*5.4*freq*t)*np.exp(-t*6)
    return x*np.exp(-t*1.1)*.3
def glitchburst(d=.12):
    n=rng.standard_normal(int(SR*d)); return np.sign(n)*.3*np.exp(-tt(d)*20)

# --- drone bed whole length, evolving ---
t=tt(DUR)
fl=np.minimum(1,t/2.0)*(1-np.clip((t-24.0)/1.0,0,1))
dr=(np.sin(2*np.pi*36.7*t)+.8*np.sin(2*np.pi*37.3*t)+.5*np.sin(2*np.pi*55*t+.8*np.sin(2*np.pi*.13*t))+.3*np.sin(2*np.pi*58.3*t))*.10
dr*=fl*(.6+.4*np.sin(2*np.pi*.11*t))
# eerie high choir-ish detuned pad rising
pad=sum(np.sin(2*np.pi*f*t+k) for k,f in enumerate((146.8,155.6,220.0,233.1)))*.018*(np.clip((t-4)/6,0,1))*fl*(0.6+.4*np.sin(2*np.pi*.2*t))
add(dr+pad,0)

# --- heartbeat 0-5.7, accelerating ---
bt=.1; gap=1.0
while bt<5.7:
    add(thump(1.0),bt); add(thump(.65),bt+.26)
    bt+=gap; gap=max(.5,gap-.07)
# --- 2.55 first hit ---
add(riser(1.5),1.05,.5); add(braam(2.2),2.55,.6); add(boom(1.5),2.55,.7); add(hit(),2.55,.8)
# creepy whispers: filtered noise swells
for tw in (.6,3.9):
    n=lp(rng.standard_normal(int(SR*1.6)),.12)*np.sin(np.pi*np.linspace(0,1,int(SR*1.6)))*1.2
    add(n,tw,.22,pan=.5 if tw<2 else -.5)
# 4.1 - 5.75 riser and a screech
add(riser(1.65,.5),4.1,.8); add(screech(1.2),4.4,.5)
# 5.75 logo slam: biggest
add(boom(2.8),5.75,1.0); add(braam(3.5,36.7),5.75,.9); add(hit(.6),5.75,1.0)
for k,f in enumerate((349.2,369.99)): add(bell(f,3.0),5.8+k*.05,.7)
# 8-12.65 cut hits + glitch
for k,c in enumerate((8.0,9.55,11.1,12.65)):
    add(whoosh(.35),c-.15,.5); add(hit(),c,.8); add(thump(1.2),c,.9); add(glitchburst(),c+.02,.8); add(glitchburst(),c+.09,.5)
    add(bell(311.1+10*k,2.0),c,.25)
# low pulsing pad during cuts
tp=tt(6.2); add(np.sin(2*np.pi*55*tp)*(.5+.5*np.sin(2*np.pi*2.2*tp))*.12,8.0)
# 14.2 150k hit
add(riser(.9),13.3,.5); add(boom(2.0),14.2,.9); add(braam(2.4,41.2),14.2,.6); add(screech(.6),14.25,.35)
# 17 teams / traps / points: three drums
add(riser(1.0),16.0,.5); add(boom(1.6),17.0,.8)
for k,a in enumerate((17.0,17.6,18.2)): add(hit(.4),a,.8); add(thump(1.2),a,.9)
add(braam(2.2,38.9),17.0,.5)
# 19.9 end card hit + dark resolve
add(whoosh(.7),19.4,.8); add(boom(2.6),19.9,1.0); add(braam(4.0,36.7),19.9,.8); add(hit(.6),19.9,1.0)
for k,f in enumerate((293.7,349.2)): add(bell(f,3.5),19.95+.07*k,.55)
for a in (21.6,21.95,22.3): add(thump(.9),a,.8); add(glitchburst(),a,.6)
# fade-out heartbeat at the end
for bt in (23.0,23.9): add(thump(.9),bt); add(thump(.6),bt+.26)

fade=np.ones(N); fi=int(.05*SR); fo=int(1.0*SR)
fade[:fi]=np.linspace(0,1,fi); fade[-fo:]=np.linspace(1,0,fo)
# simple stereo reverb-ish: delayed lowpassed copy
def verb(x):
    y=x.copy()
    for d,g in ((.083,.35),(.147,.28),(.231,.22),(.37,.16)):
        k=int(d*SR); y[k:]+=lp(x,.25)[:-k]*g
    return y
Lr=verb(L); Rr=verb(np.roll(R,int(.011*SR)))
Lr*=fade; Rr*=fade
g=.88/max(np.abs(Lr).max(),np.abs(Rr).max())
out=np.stack([np.tanh(Lr*g*1.25),np.tanh(Rr*g*1.25)],1)
out=(out/np.abs(out).max()*.89*32767).astype(np.int16)
with wave.open(sys.argv[1] if len(sys.argv)>1 else 'audio.wav','wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes())
print('audio ok',N/SR,'s')
