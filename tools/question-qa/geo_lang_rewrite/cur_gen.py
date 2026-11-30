exec(open('geo.py').read())
base=lambda c:C[c]['cur'].split()[0]
cnt=collections.Counter(base(c) for c in C if C[c]['cur'])
NOA=set('ls sz na bt pa ec sv kh zw tl af'.split())
def curA(code,rng):
    v=C[code]
    if code in NOA: return None
    d=[]
    for o in pickt(code,rng,v['tier'],14,key='cur'):
        bb=base(o)
        if bb!=base(code) and bb not in d and not (code in('li',) and bb=='الفرنك'): d.append(bb)
        if len(d)==3: break
    return (f"ما العملة الرسمية في {v['name']}؟",[base(code)]+d)
def curB(code,rng):
    v=C[code]; b=base(code)
    if cnt[b]!=1 or b=='اليورو': return None
    others=[o for o in pickt(code,rng,v['tier'],8) if C[o]['cur']!=v['cur']][:3]
    return (f"«{b}» هي العملة الرسمية لأي دولة؟",[v['name']]+[C[o]['name'] for o in others])
def curE(code,rng):
    v=C[code]
    if v['cur']!='اليورو' or code=='me': return None
    d=[]
    for o in pickt(code,rng,v['tier'],14):
        if C[o]['cur'] and C[o]['cur']!='اليورو' and C[o]['name'] not in d: d.append(C[o]['name'])
        if len(d)==3: break
    return ("أي دولة من التالية تعتمد اليورو عملة رسمية لها؟",[v['name']]+d) if len(d)==3 else None
def curJ(code,rng):
    v=C[code]
    if not v['cap'] or not v['cur']: return None
    r=curA(code,rng)
    if not r: return None
    q,o=r
    return (f"ما العملة الرسمية في الدولة التي عاصمتها {v['cap']}؟",o)
def okq(q):
    p=problems(*q)
    return all('is in the question' in x for x in p) and len(set(q[1]))==4
def build_cur(seed=5):
    rng=random.Random(seed); out={}
    codes_all=[c for c,v in C.items() if v['cur']]
    pools={200:[c for c in codes_all if C[c]['tier']==1],400:[c for c in codes_all if C[c]['tier']==2],600:[c for c in codes_all if C[c]['tier']==3]}
    euro2=[c for c in pools[400] if C[c]['cur']=='اليورو']; rng.shuffle(euro2)
    mv=euro2[:8]; pools[200]+=mv; pools[400]=[c for c in pools[400] if c not in mv]
    for pts in (200,400,600):
        cs=pools[pts][:]; rng.shuffle(cs); seen=set(); sel={'A':[],'B':[],'E':[],'J':[]}
        for kind,fn in (('A',curA),('B',curB),('J',curJ)):
            for c in cs:
                q=fn(c,rng)
                if not q or not okq(q) or q[0] in seen: continue
                if kind=='E' and sel['E'] and len(sel['E'])>=(3 if pts==200 else 6): continue
                seen.add(q[0]); sel[kind].append(q)
        pick=sel['A']+sel['B'][:(8 if pts==200 else 16)]
        extra=sel['B'][(8 if pts==200 else 16):]+sel['J']
        rng.shuffle(extra); pick+=extra[:max(0,60-len(pick))]
        if pts!=200 and len(pick)>60:
            rng.shuffle(pick)
        rng.shuffle(pick); out[pts]=pick[:60]
        print(pts,{k:len(v) for k,v in sel.items()},len(pick))
    return out
