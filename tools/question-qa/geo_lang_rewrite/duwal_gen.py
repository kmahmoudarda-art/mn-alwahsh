exec(open('geo.py').read())
ADJ={}
def A(s):
    for ln in s.strip().splitlines():
        k,v=ln.split(':'); ADJ[k.strip()]=v.split()
A("""sa: jo iq kw qa ae om ye
ae: sa om
om: ae sa ye
ye: sa om
jo: sy iq sa il
iq: tr ir kw sa jo sy
sy: tr iq jo lb il
lb: sy il
eg: ly sd il
ly: eg sd td ne dz tn
tn: dz ly
dz: tn ly ne ml mr ma
sd: eg ly td cf ss et er
tr: gr bg ge am az ir iq sy
ir: iq tr am az tm af pk
af: pk ir tm uz tj cn
pk: in af ir cn
in: pk cn np bt bd mm
th: mm la kh my
vn: cn la kh
kh: th la vn
la: cn vn kh th mm
mm: bd in cn la th
kz: ru cn kg uz tm
uz: kz kg tj af tm
kg: kz uz tj cn
tj: uz kg cn af
tm: kz uz af ir
ge: ru tr am az
am: ge az ir tr
az: ru ge am ir tr
ua: by ru pl sk hu ro md
pl: de cz sk ua by lt ru
de: dk pl cz at ch fr lu be nl
fr: be lu de ch it es ad mc
pt: es
it: fr ch at si sm va
ch: de fr it at li
at: de cz sk hu si it ch li
gr: al mk bg tr
hu: at sk ua ro rs hr si
ro: ua md bg rs hu
bg: ro rs mk gr tr
rs: hu ro bg mk me ba hr
hr: si hu rs ba me
se: no fi
no: se fi ru
fi: se no ru
br: ar py uy bo pe co ve gy sr
ar: cl bo py br uy
cl: pe bo ar
pe: ec co br bo cl
co: ve br pe ec pa
ve: co br gy
ec: co pe
bo: br py ar cl pe
py: bo br ar
uy: ar br
mx: us gt bz
us: ca mx
ke: so et ss ug tz
et: er dj so ke ss sd
tz: ke ug rw bi cd zm mw mz
ug: ss ke tz rw cd
za: na bw zw mz sz ls
ng: bj ne td cm
gh: ci bf tg
sn: mr ml gn gw gm
zm: cd tz mw mz zw na ao bw
zw: za bw zm mz
bw: na za zw zm
na: ao zm bw za
mw: tz zm mz
mz: tz mw zm zw sz za
ls: za
sz: za mz
ml: dz ne bf ci gn sn mr
ne: dz ly td ng bj bf ml
bf: ml ne bj tg gh ci
td: ly sd cf cm ng ne
cf: td sd ss cd cg cm
cm: ng td cf cg ga gq
cg: ga cm cf cd ao
cd: cg cf ss ug rw bi tz zm ao
ga: gq cm cg
gn: gw sn ml ci lr sl
sl: gn lr
lr: sl gn ci
tg: gh bf bj
bj: tg bf ne ng
ci: lr gn ml bf gh
rw: ug tz bi cd
bi: rw tz cd
ss: sd et ke ug cd cf
er: sd et dj
dj: er et so
so: dj et ke
np: in cn
bt: in cn
bd: in mm
mn: ru cn
kp: cn ru kr
kr: kp
sk: cz pl ua hu at
cz: de pl sk at
si: it at hu hr
ba: hr rs me
me: hr ba rs al
mk: al bg gr rs
al: me mk gr
lt: lv by pl ru
lv: ee lt ru by
ee: lv ru
by: ru ua pl lt lv
md: ro ua
gt: mx bz hn sv
bz: mx gt
hn: gt sv ni
ni: hn cr
cr: ni pa
pa: cr co
sv: gt hn
gy: ve br sr
sr: gy br
be: fr lu de nl
nl: be de
lu: be fr de
my: th id bn
id: my pg tl
bn: my
il: eg jo sy lb""")
LAND=set('ch at cz sk hu lu li ad sm va rs mk md by bo py af uz tj kg np bt la et ug rw bi ss mw zm zw bw ls sz ml bf ne td cf'.split())
ISL=set('jp is mt cy bh mv lk ph sg cu jm bs bb tt mg mu sc km cv st nz fj ws to vu sb ki tv mh fm pw nr'.split())
def gen_land(c,rng):
    v=C[c]
    d=[x for x in pickt(c,rng,v['tier'],14) if x not in LAND and x not in ISL and x not in ('kz','tm','az')][:3]
    return ("أي من الدول التالية دولة حبيسة لا تطل على أي بحر أو محيط؟",[v['name']]+[C[x]['name'] for x in d]) if len(d)==3 else None
def gen_isl(c,rng):
    v=C[c]
    d=[x for x in pickt(c,rng,v['tier'],14) if x not in ISL and x not in ('gb','ie','pg','id','tl','bn','do','ht')][:3]
    return ("أي من الدول التالية دولة جزرية تقع بالكامل على جزيرة أو أكثر؟",[v['name']]+[C[x]['name'] for x in d]) if len(d)==3 else None
def gen_adj(c,rng):
    v=C[c]; nb=ADJ.get(c)
    if not nb: return None
    cor=rng.choice(nb)
    ok=[x for x in pickt(c,rng,v['tier'],20) if x not in nb and x!=c and x not in ('bh','ps','sg') and not (x in ADJ and c in ADJ[x])][:3]
    if len(ok)<3: return None
    return (f"أي من الدول التالية تجاور {v['name']} برياً؟",[C[cor]['name']]+[C[x]['name'] for x in ok])
def build_gen(seed=11):
    rng=random.Random(seed); out={1:[],2:[],3:[]}
    seen=set()
    for fn,src in ((gen_land,LAND),(gen_isl,ISL),(gen_adj,list(ADJ))):
        for c in src:
            q=fn(c,rng)
            if not q or problems(*q) or len(set(q[1]))<4: continue
            k=q[0]+'|'+q[1][0]
            if k in seen: continue
            seen.add(k); out[C[c]['tier']].append(q)
    for t in out: rng.shuffle(out[t])
    return out
if __name__=='__main__':
    G=build_gen(); print({t:len(v) for t,v in G.items()})
