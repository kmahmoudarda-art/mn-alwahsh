import json,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt
SR=48000;rng=np.random.default_rng(5);J=json.load(open('fx.json'));TL=json.load(open('tl.json'));N=int(J['dur']*SR)
t_=lambda d:np.arange(int(d*SR))/SR
n_=lambda d:rng.standard_normal(int(d*SR))
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
lp=lambda x,a:sosfilt(butter(2,a,'low',fs=SR,output='sos'),x);hp=lambda x,a:sosfilt(butter(2,a,'high',fs=SR,output='sos'),x)
nz=lambda x,p=1:x/np.abs(x).max()*p
def sweep(f0,f1,d,k=1):
    t=t_(d);f=f0*(f1/f0)**((t/d)**k);return np.sin(2*np.pi*np.cumsum(f)/SR)
def ks(f,d,b=.5,dec=.996):
    L=max(2,int(SR/f));buf=lp(rng.uniform(-1,1,L),2500+4500*b);o=np.empty(int(d*SR));
    n=len(o);o[:L]=buf[:min(L,n)] if n>=L else buf[:n]
    for i in range(L,n,L):   # vectorised by period
        p=o[i-L:i];q=dec*.5*(p+np.roll(p,1));m=min(L,n-i);o[i:i+m]=q[:m]
    return o
def crackle(d,r):
    x=np.zeros(int(d*SR));i=rng.integers(0,len(x),int(r*d));x[i]=rng.uniform(-1,1,len(i));return x
def sfx(n):
    if n=='slap':t=t_(.18);return nz(lp(n_(.18),1900)*np.exp(-t*38)+.7*np.sin(2*np.pi*120*t)*np.exp(-t*30)+.4*hp(n_(.18),3000)*np.exp(-t*90),.75)
    if n=='card':t=t_(.16);return nz(bp(n_(.16),900,6000)*(np.exp(-t*30)-np.exp(-t*160)),.6)
    if n=='pop':t=t_(.12);return nz(sweep(260,780,.12)*np.exp(-t*24)+.2*bp(n_(.12),1000,5000)*np.exp(-t*70),.5)
    if n=='tap':t=t_(.09);return nz(np.sin(2*np.pi*900*t)*np.exp(-t*70)+.5*n_(.09)*np.exp(-t*150),.6)
    if n=='rip':
        d=.55;t=t_(d);e=np.clip(t/.05,0,1)*np.exp(-np.maximum(t-.3,0)*13);return nz((bp(n_(d),1400,9000)*(.45+.55*np.abs(np.sin(2*np.pi*31*t+3*np.sin(9*t))))+4*hp(crackle(d,900),1500))*e*(.5+t),.6)
    if n=='snip':
        t=t_(.2);a=hp(n_(.2),3500)*np.exp(-t*75);b=np.roll(hp(n_(.2),2500)*np.exp(-t*110),int(.085*SR));b[:int(.085*SR)]=0;return nz(a*.6+b+.25*np.sin(2*np.pi*4200*t)*np.exp(-t*55),.6)
    if n=='whoosh':d=.32;t=t_(d);return nz(bp(n_(d),350,2600)*np.sin(np.pi*t/d)**2,.42)
    if n=='boom':t=t_(.8);return nz(sweep(130,38,.8,.4)*np.exp(-t*5.5)+.5*lp(n_(.8),700)*np.exp(-t*14)+.2*hp(n_(.8),2500)*np.exp(-t*50),.95)
    if n=='coin':t=t_(.45);return nz(np.where(t<.07,np.sin(2*np.pi*988*t),np.sin(2*np.pi*1319*t))*np.exp(-t*8)+.3*np.sin(2*np.pi*2638*t)*np.exp(-t*12),.42)
    if n=='ding':t=t_(1.1);return nz(sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*k) for f,a,k in[(1047,1,4),(1568,.7,5),(2093,.5,6),(3140,.2,9)]),.45)
    if n=='tick':t=t_(.06);return nz(np.sin(2*np.pi*1900*t)*np.exp(-t*110)+.4*hp(n_(.06),3000)*np.exp(-t*220),.5)
    if n=='buzz':t=t_(.5);return nz(lp(np.sign(np.sin(2*np.pi*112*t))+np.sign(np.sin(2*np.pi*149*t)),1600)*np.clip((.5-t)/.06,0,1),.38)
    if n=='tvon':t=t_(.5);return nz(sweep(90,2400,.5,.6)*np.exp(-t*7)*.5+bp(n_(.5),700,7000)*np.exp(-t*9),.5)
    if n=='grab':t=t_(.4);return nz(np.sin(2*np.pi*np.cumsum(320+900*t/.4)/SR)*np.exp(-t*5)*.6+bp(n_(.4),500,4000)*np.exp(-t*18),.6)
    if n=='confetti':d=.7;t=t_(d);return nz(lp(n_(d),1500)*np.exp(-t*45)*2.4+hp(crackle(d,260),2500)*6*np.exp(-t*4),.6)
    if n=='laugh':
        o=np.zeros(int(.8*SR))
        for i,f in enumerate([523,466,415,392]):
            t=t_(.17);x=np.sin(2*np.pi*f*t+3*np.sin(2*np.pi*f*t)*(1-t/.17))*np.sin(np.pi*t/.17)**.6;a=int(i*.17*SR);o[a:a+len(x)]+=x
        return nz(o,.35)
    if n=='cheer':   # hand-claps from a small room of people
        d=1.7;o=np.zeros(int(d*SR));
        for k in range(75):
            a=int(rng.beta(1.6,2)*1.55*SR);t=t_(.05);x=bp(n_(.05),700+rng.uniform(0,900),2600+rng.uniform(0,2500))*np.exp(-t*110);o[a:a+len(x)]+=x*rng.uniform(.3,1)
        return nz(o,.4)
    raise KeyError(n)
def put(b,x,t,g=1,p=0):
    i=int(t*SR)
    if i<0:x=x[-i:];i=0
    x=x[:max(0,N-i)];b[i:i+len(x),0]+=x*g*(1-max(0,p));b[i:i+len(x),1]+=x*g*(1+min(0,p))
F=np.zeros((N,2))
for t,n,v in J['fx']:
    n={'laugh':'cheer','grab':'whoosh','tvon':'boom'}.get(n,n);v=v*(.55 if n=='boom' else 1);put(F,sfx(n),t,v*rng.uniform(.88,1.05),rng.uniform(-.25,.25))
# --- music: upbeat 126 bpm groove. Drums, hand-claps, round bass, short piano stabs. No winds, whistles, pads or lead line.
M=np.zeros((N,2));B=60/126;BAR=4*B;S16=B/4;hz=lambda m:440*2**((m-69)/12)
def piano(m,d):   # struck, quickly damped
    t=t_(d);f=hz(m);x=sum(a*np.sin(2*np.pi*f*k*(1+.0004*k*k)*t)*np.exp(-t*(5+2.2*k)) for k,a in((1,1),(2,.5),(3,.26),(4,.13),(5,.06)))
    return x*np.clip(t/.004,0,1)*np.clip((d-t)/.05,0,1)
def bass(m,d):
    t=t_(d);f=hz(m);return np.tanh(1.5*(np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t)*np.exp(-t*9)))*np.clip(t/.006,0,1)*np.exp(-t*3)*np.clip((d-t)/.03,0,1)
t=t_(.28);kick=nz(sweep(140,47,.28,.35)*np.exp(-t*13)+.15*lp(n_(.28),2500)*np.exp(-t*120))
def clap():
    o=np.zeros(int(.2*SR))
    for a in(0,.011,.021,.03):
        x=bp(n_(.16),900,3600)*np.exp(-t_(.16)*(34 if a==.03 else 120));k=int(a*SR);o[k:k+len(x)]+=x
    return nz(o)
claps=[clap() for _ in range(4)];t=t_(.05);shk=nz(bp(n_(.05),4000,8500)*np.sin(np.pi*t/.05)**2)
t=t_(.16);tom=lambda f:nz(sweep(f*1.5,f,.16,.4)*np.exp(-t*18));toms=[tom(f) for f in(190,150,115,90)]
CH=[(45,[57,60,64,67]),(41,[57,60,65,69]),(48,[55,60,64,67]),(43,[55,59,62,67])]   # Am7 F C G
stab=[0,3,6,10,12];alt=[0,3,6,8,11,14];bl=[(0,0),(3,0),(4,12),(6,0),(8,0),(11,7),(12,12),(14,0)]
L_=TL['lines'];T0=L_['monster1']['e']+.3;qa,qb=L_['q1']['e']-.2,L_['q2']['s'];drop=L_['win1']['w'][5][0]
def bar_(T,n,lvl):
    r,ch=CH[n%4]
    for q in range(16):
        x=T+q*S16
        if x>J['dur']-1.7 or x<0:continue
        quiet=qa<x<qb or drop-.75<x<drop-.02
        if q%4==0 and (not quiet):put(M,kick,x,.2 if lvl else .14)
        if quiet:
            if q%4==0:put(M,kick,x,.1)
            continue
        if lvl and q in(4,12):put(M,claps[(n+q//8)%4],x,.32,.1)
        if lvl>1 and q in(7,15) and n%2:put(M,claps[2],x,.13,-.3)
        if lvl and q%2==0:put(M,shk,x,.1 if q%4 else .05,-.3)
        if n%4==3 and lvl and q>=12:put(M,toms[q-12],x,.2,(q-13.5)*.2)
        for a,s in bl:
            if a==q:put(M,bass(r-12+s,S16*2.4),x,.1 if lvl else .07)
        if lvl and q in(alt if n%4==3 else stab):
            for k,m in enumerate(ch):put(M,piano(m+(12 if lvl>1 and k==0 else 0),.34),x+k*.003,.17 if q else .21,(k-1.5)*.3)
# intro counts back from the monster line so the groove lands exactly after it
T=T0-4*BAR;n=0
while T<T0-.01:bar_(T,n,0);T+=BAR;n+=1
T=T0;n=0
while T<J['dur']-1.7:
    bar_(T,n,2 if (n//4)%2 or T>drop-.1 else 1);T+=BAR;n+=1
e=J['dur']-1.65;put(M,kick,e,.3);put(M,claps[0],e,.25);put(M,bass(33,1.2),e,.14);[put(M,piano(m,1.5),e+k*.004,.26,(k-2)*.2) for k,m in enumerate([57,60,64,69,72])]
M=np.stack([lp(hp(M[:,0],35),6500),lp(hp(M[:,1],35),6500)],1)
V=np.zeros((N,2))
for k,l in TL['lines'].items():
    x,_=sf.read(f'vo/{k}.wav');r=np.sqrt(np.mean(x[np.abs(x)>.01]**2));put(V,x*(.135/r),l['s'],1.0)
env=np.abs(V[:,0]);w=int(.12*SR);env=np.convolve(np.pad(env,(w,w)),np.ones(w)/w,'same')[w:-w] if False else lp(env,4);duck=1-.42*np.clip(env/.05,0,1)
X=V+F*.3*(1-.3*np.clip(env/.05,0,1))[:,None]+M*.7*duck[:,None];X=np.tanh(X*1.15);sf.write('mix_raw.wav',X,SR)
