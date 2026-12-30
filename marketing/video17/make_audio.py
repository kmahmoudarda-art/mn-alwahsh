"""Sound bed (music + SFX, NO voice) for video17: weekly solo leaderboard challenge promo. 20.000 s, 44.1k/16-bit stereo, numpy only.
Helpers reused from ../video15/make_audio.py (everything before its timeline section). No ducking (mixer ducks the VO)."""
import numpy as np, wave, os
_here=os.path.dirname(os.path.abspath(__file__))
_src=open(os.path.join(_here,'..','video15','make_audio.py')).read().split('# ---- 0-0.4')[0]
_src=_src.replace('DUR=22.0','DUR=20.0').replace('default_rng(15)','default_rng(17)')
exec(compile(_src,'video15_helpers','exec'))

E=60/124/2          # 8th note at 124 bpm
def pop(f=900,d=.12):
    t=tt(d); fr=f*(1+1.2*np.exp(-t*40)); return np.sin(2*np.pi*np.cumsum(fr)/SR)*env(d,.001,30)*.7
def stab(root,notes,d=.2):
    return sum(brass(semi(root,n),d) for n in notes)*.7
def swell(d=1.2):
    t=tt(d); return bp(noise(d),3000,12000)*(t/d)**1.5*np.exp(-np.maximum(0,t-d*.7)*4)*.8
def coin(d=.6):
    t=tt(d); a=bell(1976,d)*np.where(t<.07,1,0); b=bell(2637,d)*np.where(t>=.07,1,0)
    return (a+b)*1.0
def shimmer(d=1.2):
    out=np.zeros(int(SR*d))
    for k in range(int(d*40)):
        s=rng.random()*(d-.25); f=rng.choice([2093,2637,3136,3951,4186]); b=bell(f,.25)*np.exp(-s*1.2)*.5
        i=int(s*SR); out[i:i+len(b)]+=b
    return out

# ---- 0-0.4 whoosh + hit
add(whoosh(.4),0.0,.8); add(boom(.8),.3,.9); add(crash(.6),.3,.5)

# ---- 0.4-12.0 groove (A minor, 124 bpm); build after 4.0
bb=[110,110,87.3,98.0]; ch=[[0,3,7],[0,3,7],[0,4,7],[2,5,9]]
t0=.4; n8=int((12.0-t0)/E)
arp=[0,3,7,12,7,3,12,15]
for i in range(n8):
    tb=t0+i*E
    if tb>=11.98: break
    bar=(i//8)%4; build=tb>=4.0
    if i%4==0: add(kick(),tb,.6)
    if i%8 in (2,6): add(clap(),tb,.4)
    if i%2==0: add(bass(bb[bar],.22),tb,.6)
    if i%2==1: add(bass(bb[bar]*2,.15),tb,.3)
    if i%8==0 or i%8==3 or i%8==5:
        add(stab(220*(bb[bar]/110),ch[bar],.18),tb,.5,pan=.15)
    if build:
        add(hat(),tb,.5 if i%2 else .3)
        add(pluck(semi(440*(bb[bar]/110),arp[i%8]),.18),tb,.34,pan=.35*(-1)**i)
# 4.0-12 extra kick on offbeats for drive
for i in range(int((12-4.0)/E)):
    tb=4.0+i*E
    if i%2==1 and tb<11.9: add(kick(),tb,.18)
# leaderboard row SFX
for k,ts in enumerate((4.6,5.0,5.4,5.8,6.2)):
    add(whoosh(.28),ts-.1,.5,pan=-.3+.15*k); add(pop(700+90*k),ts+.12,.7,pan=.15*k-.3)
# rising ding at 9.0
for k,f in enumerate((880,1046.5,1318.5,1760)): add(ding(f,1.0),9.0+k*.1,.4+.1*k)
add(bell(2637,1.2),9.3,.35)
# riser 10.5->12
add(riser(1.5,1.0),10.5,.9)
for i in range(6): add(bp(noise(.08),1500,7000)*env(.08,.001,30),10.7+i*.2,.2+.07*i)
add(swell(1.5),10.5,.6)

# ---- 12.0 big hit + cymbal swell
add(boom(1.2),12.0,1.0); add(crash(.8),12.0,.6); add(bp(noise(2.0),4000,13000)*env(2.0,.01,2.0)*.7,12.0,.5)
# ---- 12.0-16.2 fanfare (C major)
bb2=[130.8,130.8,174.6,196.0]
for i in range(int(4.2/E)):
    tb=12.0+i*E
    if tb>=16.2: break
    if i%4==0: add(kick(),tb,.6)
    add(hat(),tb,.45 if i%2 else .25)
    if i%8 in (2,6): add(clap(),tb,.35)
    if i%2==0: add(bass(bb2[(i//8)%4],.22),tb,.55)
fan=[(12.0,[0,4,7],.45),(12.5,[0,4,7],.3),(13.0,[5,9,12],.45),(13.5,[2,7,11],.3),(14.0,[0,4,7,12],.7),(15.0,[5,9,12],.4),(15.5,[7,11,14],.35),(15.95,[0,4,7,12],.45)]
for tb,nn,d in fan:
    for n in nn: add(brass(semi(261.6,n),d),tb,.55,pan=.2*((n%2)*2-1))
mel=[12,16,19,16,14,17,21,17,16,19,24,19,17,21,19,16]
for i in range(int(4.2/E)):
    tb=12.0+i*E
    if tb<16.2: add(marimba(semi(523.3,mel[i%16]),.3),tb+E/2,.4,pan=.3)
for ts in (13.0,14.5):
    add(shimmer(1.2),ts,.7); add(coin(.6),ts,.8); add(ding(2093,1.2),ts+.15,.5); add(whoosh(.3),ts-.2,.35)
add(bell(1046.5,1.2),12.0,.5)

# ---- 16.3-20.0 upbeat outro (C major, 124 bpm)
bb3=[130.8,164.8,174.6,196.0]
for i in range(int(3.7/E)+1):
    tb=16.3+i*E
    if tb>=20: break
    if i%4==0: add(kick(),tb,.58)
    add(hat(),tb,.4 if i%2 else .25)
    if i%8 in (4,): add(clap(),tb,.38)
    if i%2==0: add(bass(bb3[(i//8)%4],.22),tb,.55)
    if i%2==1: add(pluck(semi(523.3,[0,4,7,4][(i//2)%4]),.2),tb,.28,pan=-.3*(-1)**i)
mel3=[0,4,7,12,9,7,4,7,5,9,12,9,7,4,2,0]
for i in range(int(3.7/E)+1):
    add(marimba(semi(784,mel3[i%16]-12),.3),16.3+i*E,.4,pan=.3)
add(bell(1046.5,1.5),19.0,.7); add(bell(1568,1.5),19.0,.45); add(bell(2093,1.2),19.0,.3); add(shimmer(.9),19.0,.35)

# ---- fade out last 0.8 s, normalise
tm=np.arange(N)/SR
g=np.clip((DUR-tm)/.8,0,1); L*=g; R*=g
def sat(k):
    m0=max(abs(L).max(),abs(R).max())
    a=np.tanh(k*L/m0); b=np.tanh(k*R/m0); m=max(abs(a).max(),abs(b).max()); sc=10**(-3/20)/m
    return a*sc,b*sc
for k in (1,1.5,2,3,4,6,8,12,16):
    a,b=sat(k)
    if 10*np.log10(((a**2).mean()+(b**2).mean())/2)>-19.0: break
L,R=a,b
pcm=np.round(np.clip(np.stack([L,R],1),-1,1)*32767).astype('<i2')
p=os.path.join(_here,'audio_bed.wav')
with wave.open(p,'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
x=pcm/32768.0
print('k',k,'dur',len(pcm)/SR,'peak dBFS %.2f'%(20*np.log10(abs(x).max())),'clipped',int((abs(pcm)>=32767).sum()))
for b in range(0,20,5):
    s=x[b*SR:(b+5)*SR]; print(b,'-',b+5,'rms dBFS %.1f'%(10*np.log10((s**2).mean())))
print('total rms %.1f'%(10*np.log10((x**2).mean())))
