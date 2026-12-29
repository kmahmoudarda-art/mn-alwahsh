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
for t,n,v in J['fx']:put(F,sfx(n),t,v*rng.uniform(.88,1.05),rng.uniform(-.25,.25))
# --- music: maqsum groove, D hijaz, 108 bpm
M=np.zeros((N,2));B=60/108;e=B/2;t=t_(.35)
dum=nz(sweep(150,72,.35,.4)*np.exp(-t*11)+.2*lp(n_(.35),900)*np.exp(-t*60));tk=t_(.12);tek=nz(bp(n_(.12),1800,6500)*np.exp(-tk*48)+.5*np.sin(2*np.pi*620*tk)*np.exp(-tk*50));sh=nz(hp(n_(.06),6000)*np.exp(-t_(.06)*70))
f=lambda s:146.83*2**(s/12);notes={}
def pl(s,d,b,dec):
    k=(s,d,b)
    if k not in notes:notes[k]=nz(ks(f(s),d,b,dec))
    return notes[k]
# degrees of D hijaz: D Eb F# G A Bb C
mel=[[(0,12),(2,13),(3,16),(4,17),(6,16)],[(0,13),(1,16),(2,13),(4,12),(6,10)],[(0,12),(2,16),(3,17),(4,19),(6,20)],[(0,19),(1,17),(2,16),(4,13),(6,12)]]
bas=[[(0,0),(3,0),(4,7),(6,4)],[(0,1),(3,1),(4,8),(6,1)],[(0,0),(3,4),(4,5),(6,7)],[(0,-2),(3,1),(4,0),(6,0)]]
S=J['scenes'];quiz=(TL['lines']['q1']['s']+2.2,TL['lines']['q2']['s']);bar=0;T0=TL['lines']['monster1']['e']+.35
T=T0
while T<J['dur']-1.9:
    q=quiz[0]-.5<T<quiz[1]-.3;hold=q
    for i,k in enumerate('D T.TD.T.'.replace(' ','')):
        x=T+i*e
        if hold and i%4:continue
        if k=='D':put(M,dum,x,.55)
        elif k=='T':put(M,tek,x,.26,.25)
        if not hold:put(M,sh,x+e/2,.06+.03*(i%2),-.4)
    if bar%4==3 and not hold:
        for j in range(4):put(M,tek,T+(6+j*.5)*e,.16+.05*j,.3)
    for i,s in bas[bar%4]:put(M,pl(s-12,.7,.15,.992),T+i*e,.42)
    if not hold and (bar//4)%3!=1:
        for i,s in mel[bar%4]:put(M,pl(s,.8,.8,.997),T+i*e,.17,-.2);
    bar+=1;T+=8*e
put(M,dum,T,.7);[put(M,pl(s,2.4,.6,.9985),T+i*.02,.2) for i,s in enumerate([0,7,12,16,19])]
# low drone + heartbeat under the opening
tt=t_(T0);dr=(np.sin(2*np.pi*55*tt)+.6*np.sin(2*np.pi*58.3*tt))*np.clip(tt/1,0,1)*np.clip((T0-tt)/.5,0,1);put(M,dr,0,.1)
V=np.zeros((N,2))
for k,l in TL['lines'].items():
    x,_=sf.read(f'vo/{k}.wav');r=np.sqrt(np.mean(x[np.abs(x)>.01]**2));put(V,x*(.135/r),l['s'],1.0)
env=np.abs(V[:,0]);w=int(.12*SR);env=np.convolve(np.pad(env,(w,w)),np.ones(w)/w,'same')[w:-w] if False else lp(env,4);duck=1-.62*np.clip(env/.05,0,1)
X=V+F*.42*(1-.3*np.clip(env/.05,0,1))[:,None]+M*.5*duck[:,None];X=np.tanh(X*1.15);sf.write('mix_raw.wav',X,SR)
