import random
exec(open('countries.py').read())
exec(open('lib.py').read())
# pools: ordered list of regions to draw distractors from
POOL={'gulf':['gulf','levant','namaghreb'],'levant':['levant','gulf','namaghreb'],'namaghreb':['namaghreb','gulf','levant'],
'eafrica':['eafrica','wafrica','cafrica','safrica'],'wafrica':['wafrica','cafrica','eafrica'],'cafrica':['cafrica','wafrica','eafrica'],'safrica':['safrica','eafrica','cafrica'],
'weurope':['weurope','seurope','neurope'],'seurope':['seurope','weurope','balkans'],'neurope':['neurope','weurope','eeurope'],'eeurope':['eeurope','balkans','neurope'],'balkans':['balkans','eeurope','seurope'],
'caucasus':['caucasus','wasia','casia'],'casia':['casia','caucasus','wasia','sasia'],'wasia':['wasia','caucasus','casia','levant'],
'sasia':['sasia','seasia','casia'],'seasia':['seasia','easia','sasia'],'easia':['easia','seasia'],
'namerica':['namerica','camerica','caribbean'],'camerica':['camerica','caribbean','namerica','samerica'],'caribbean':['caribbean','camerica','samerica'],'samerica':['samerica','camerica','caribbean'],
'oceania':['oceania','seasia']}
LIKE=[('td','ro'),('id','mc'),('id','pl'),('mc','pl'),('ie','ci'),('ie','it'),('nl','lu'),('ru','sk'),('ru','si'),('sk','si'),('au','nz'),('no','is'),('sn','ml'),('ml','gn'),('lr','us'),('my','us'),('cr','th'),('ve','co'),('ye','eg'),('sd','jo'),('ps','jo'),('kw','ps'),('hu','bg'),('bg','ru'),('ge','gb')]
LK={}
for a,b in LIKE: LK.setdefault(a,[]).append(b); LK.setdefault(b,[]).append(a)
def pool_for(code,key=None,tier_max=3,exclude=()):
    """candidates ordered by closeness"""
    reg=C[code]['reg']; out=[]
    for i,r in enumerate(POOL[reg]):
        out+=[c for c,v in C.items() if v['reg']==r and c!=code and c not in exclude and (key is None or v.get(key)) and v['tier']<=tier_max]
    return out
def pick(code,rng,n=3,key=None,tier_max=3,same_region_only=False):
    reg=C[code]['reg']
    prim=[c for c,v in C.items() if v['reg']==reg and c!=code and (key is None or v.get(key)) and v['tier']<=tier_max]
    sec=[c for c in pool_for(code,key,tier_max) if c not in prim]
    rng.shuffle(prim); rng.shuffle(sec)
    out=(prim+sec)[:n]
    return out
def pickt(code,rng,target,n=3,key=None,exclude=()):
    reg=C[code]['reg']; chosen=[]
    for r in POOL[reg]:
        cand=[c for c,v in C.items() if v['reg']==r and c!=code and c not in exclude and c not in chosen and (key is None or v.get(key))]
        rng.shuffle(cand); cand.sort(key=lambda c:abs(C[c]['tier']-target))
        chosen+=cand
        if len(chosen)>=n and r==reg: break
    return chosen[:n]
