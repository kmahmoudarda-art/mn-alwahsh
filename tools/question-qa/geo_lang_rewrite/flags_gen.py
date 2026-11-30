exec(open('geo.py').read())
EASY="sa ae qa kw eg ma sy lb jo iq ps tr ir pk in cn jp kr th my id sg us ca mx br ar au ru fr de nl gb es it gr ua za bh om ye ly tn dz sd ke ng pt ch se pl at ie dk no fi be cz".split()
MED="et gh sn so cl pe co ve cu jm hu ro bg rs hr vn ph bd lk np kz af kp is mg cm ci tz ug zw sk si ee lv lt ge am az ec bo py uy mm kh la mn".split()
HARD="gt hn ni sv cr pa bz ht do bs bb tt gy sr gn gm sl lr gw cv ml ne bf tg bj td cf cg cd ga gq st ao na bw zm mw ls sz mz km mu sc fj ws to vu sb ki tv mh fm pw nr pg bt mv bn tl tm tj kg uz mk al ba me md by".split()
print(len(EASY),len(MED),len(HARD),len(set(EASY+MED+HARD)))
print([c for c in C if c not in EASY+MED+HARD])
EASY+=['nz','il']
MED+=['er','dj','rw','mr','ss','bi','lu','mt','cy','mc','li','sm','ad','va']
for x in 'pa cr do bs by md ni sv uz'.split(): HARD.remove(x)
print(len(EASY),len(MED),len(HARD))
def flag_q(code,rng,target):
    ex=()
    d=pickt(code,rng,target,3)
    # look-alike: replace one distractor if a lookalike from another region exists and (50%)
    lk=[x for x in LK.get(code,[]) if x not in d]
    if lk and rng.random()<0.6:
        d[-1]=rng.choice(lk)
    return ('ما هي هذه الدولة؟',[C[code]['name']]+[C[x]['name'] for x in d],code)
def build(seed=7):
    rng=random.Random(seed); out={}
    for pts,lst,t in ((200,EASY,1),(400,MED,2),(600,HARD,3)):
        out[pts]=[flag_q(c,rng,t) for c in lst]
    return out
if __name__=='__main__':
    B=build()
    for pts,L in B.items():
        for q,o,c in L:
            print(pts,c,o)
