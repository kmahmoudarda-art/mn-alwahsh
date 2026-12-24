"""Sound bed (music + SFX, NO voice) for video16: '142 followers' note skit. 12.000 s, 44.1k/16-bit stereo, numpy only.
Helpers are reused from ../video15/make_audio.py (everything before its timeline section)."""
import numpy as np, wave, os
_here=os.path.dirname(os.path.abspath(__file__))
_src=open(os.path.join(_here,'..','video15','make_audio.py')).read().split('# ---- 0-0.4')[0]
_src=_src.replace('DUR=22.0','DUR=12.0').replace('default_rng(15)','default_rng(16)')
exec(compile(_src,'video15_helpers','exec'))   # defines SR,N,L,R,add,tt,env,bp,noise,semi,pizz,pluck,marimba,bell,pad,...

def snip():
    d=.16; t=tt(d)
    m=(np.sin(2*np.pi*3400*t)+.6*np.sin(2*np.pi*5200*t)+.4*np.sin(2*np.pi*7100*t))*env(d,.0005,45)*.5   # metallic shhk
    m2=bp(noise(d),2500,9500)*env(d,.0008,38)*.8
    x=m+m2
    tear=bp(noise(.1),800,6000)*env(.1,.01,25)*(.6+.4*np.sin(2*np.pi*90*tt(.1)))*.35   # paper texture
    x[int(.03*SR):int(.03*SR)+len(tear)]+=tear
    return x
def flutter(d=.5):
    t=tt(d); n=bp(noise(d),500,6000)*(.5+.5*np.sin(2*np.pi*22*t))*np.sin(np.pi*t/d)**1.2
    return n*1.6
def scratch(d=.4):
    t=tt(d); f=900+1400*np.sin(2*np.pi*3.2*t)*np.exp(-t*3)
    x=np.sign(np.sin(2*np.pi*np.cumsum(f)/SR)); x=lp(x,5000)+bp(noise(d),1500,9000)*.8
    return x*np.minimum(1,t/.01)*np.minimum(1,(d-t)/.03)*.7
def womp(d=.8):
    t=tt(d); f=260*np.exp(-t*3.2)+45; x=np.sin(2*np.pi*np.cumsum(f)/SR)+.3*np.sin(4*np.pi*np.cumsum(f)/SR)
    return x*np.minimum(1,t/.02)*np.exp(-t*2.8)*.8
def sad_note(f0,f1,d,vib=0.0,wob_start=.6):
    t=tt(d); f=f0+(f1-f0)*np.clip(t/d,0,1)**1.5
    v=np.where(t>wob_start,vib,0)*np.sin(2*np.pi*5.5*t)
    f=f*(1+v); ph=2*np.pi*np.cumsum(f)/SR
    x=sum(np.sin(k*ph)/k**.85 for k in range(1,10)); x=lp(x,1800)
    return x*np.minimum(1,t/.05)*np.minimum(1,(d-t)/.08)*.35

# ---- 0-5.6 music: ukulele/pizzicato groove (120 bpm, C major) ----
CUT=5.6
prog=[(130.8,[0,4,7]),(174.6,[0,5,9]),(196.0,[2,7,11]),(130.8,[0,4,7])]
for i in range(int(round(CUT/.25))):
    tb=i*.25; root,ch=prog[(i//8)%4]
    if i%2==0: add(pizz(root,.22),tb,.5)
    if i%4==2:
        for k,n in enumerate(ch): add(pluck(semi(root*2,n),.18),tb+k*.012,.35,pan=-.2+.2*k)
    if i%2==1: add(hat(),tb,.35)
    if i%8 in (2,6): add(clap(),tb,.2)
    if i%8==0: add(kick(),tb,.35)
    if i%2==1 or i%8==0: add(marimba(semi(523.3,[0,4,7,4,2,5,4,0][i%8]),.25),tb,.3,pan=.3)
for tb in (.5,1.0,1.5): add(clap(),tb,.25,pan=-.2)
tm=np.arange(N)/SR
mk=np.clip((CUT-tm)/.01,0,1); L*=mk; R*=mk            # abrupt stop of the music
# ---- SFX
for ts in (1.7,2.1,2.5,2.9,3.3,3.7,4.1,4.5,4.9,5.25): add(snip(),ts,.9,pan=.15*(-1)**int(round(ts*10)))
add(flutter(.5),5.3,.8); add(whoosh(.3),5.3,.4)
add(scratch(.4),5.6,.9)
# ---- 5.6-6.8 awkward near silence
rt=lp(noise(12),300)*.012*np.minimum(1,np.maximum(0,tm-5.6)/.1)*np.minimum(1,np.maximum(0,6.9-tm)/.1)*((tm>5.6)&(tm<6.9))
L+=rt; R+=rt*.9
add(tick(),6.2,.25)
# ---- 6.8-9.7 sad trombone
notes=[(6.8,233.1,220.0,.45,0),(7.35,220.0,207.7,.45,0),(7.9,207.7,196.0,.45,0),(8.45,196.0,146.8,1.3,.025)]
for t0,f0,f1,d,v in notes: add(sad_note(f0,f1,d,v),t0,.9,pan=-.1)
add(womp(.8),8.45,.5)
# ---- outro
add(bell(1318.5,1.0),9.8,.35); add(bell(1976,.8),9.8,.15)
for f in (261.6,329.6,392.0): add(pad(f,2.2),9.9,.9,pan=.2*(f>300)-.1)
for i,n in enumerate([0,4,7,4,0,4,7,12]): add(marimba(semi(523.3,n),.4),10.0+i*.25,.3,pan=.3)
add(bell(1046.5,1.0),11.0,.5); add(bell(1568,1.0),11.0,.25)
# ---- fade, normalise
g=np.clip((DUR-tm)/.8,0,1); L*=g; R*=g
def sat(k):
    m0=max(abs(L).max(),abs(R).max())
    a=np.tanh(k*L/m0); b=np.tanh(k*R/m0); m=max(abs(a).max(),abs(b).max()); sc=10**(-3/20)/m
    return a*sc,b*sc
for k in (1,1.5,2,3,4,6,8,12,16):
    a,b=sat(k)
    if 10*np.log10(((a**2).mean()+(b**2).mean())/2)>-19.5: break
L,R=a,b
pcm=np.round(np.clip(np.stack([L,R],1),-1,1)*32767).astype('<i2')
p=os.path.join(_here,'audio.wav')
with wave.open(p,'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
x=pcm/32768.0
print('k',k,'dur',len(pcm)/SR,'peak dBFS %.2f'%(20*np.log10(abs(x).max())),'clipped',int((abs(pcm)>=32767).sum()))
for b in range(0,12,3):
    s=x[b*SR:(b+3)*SR]; print(b,'-',b+3,'rms dBFS %.1f'%(10*np.log10((s**2).mean())))
print('total rms %.1f'%(10*np.log10((x**2).mean())))
s=x[int(5.7*SR):int(6.8*SR)]; print('5.7-6.8 rms %.1f'%(10*np.log10((s**2).mean())))
