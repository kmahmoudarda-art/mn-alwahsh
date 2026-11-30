exec(open('animals_run1.py').read().split("T={}\nfor k,d")[0])
T={}
for k,d in ((200,1),(400,2),(600,3)):
    pools=[baby(b) for b in BABY if b[2]==d]+[sound(s) for s in SOUND if s[2]==d]+[hab(h) for h in HAB if h[2]==d]+[rec(r) for r in RECORD if r[2]==d]
    pools+=[clsq(c) for c in CLSANIM if c[2]==d]+[dietq(c) for c in DIET if c[2]==d]+[envq(c) for c in ENV if c[2]==d]+[homeq(c) for c in HOME if c[2]==d]+[prodq(c) for c in PROD if c[2]==d]+[legsq(c) for c in LEGS if c[2]==d]
    T[k]=build('h',k,pools,HAND)
    print(k,len(T[k]))
json.dump({str(k):v for k,v in T.items()},open('animals1_pool.json','w'),ensure_ascii=False)
