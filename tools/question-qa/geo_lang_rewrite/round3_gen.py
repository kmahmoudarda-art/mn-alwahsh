exec(open('lib.py').read())
import random
def pick_ds(ans,group,pool_by_group,rng,n=3,near=None):
    cands=[x for x in pool_by_group[group] if x!=ans]
    rng.shuffle(cands); return cands[:n]
def finalize(qs,rng=None,target=60):
    """qs: list of (q,opts,tier) -> {200:[],400:[],600:[]} validated, deduped"""
    rng=rng or random.Random(1)
    seen=set(); out={200:[],400:[],600:[]}
    for q,o,t in qs:
        if problems(q,o) or len(set(o))<4: continue
        k=_n(q).strip()
        if k in seen: continue
        seen.add(k); out[t].append((q,o))
    return out
def pick_close(correct,pool,rng,q='',tries=200):
    pool=[x for x in dict.fromkeys(pool) if x!=correct]
    for _ in range(tries):
        rng.shuffle(pool); ds=pool[:3]
        if len(ds)<3: return None
        o=[correct]+ds
        if not problems(q,o): return o
    return None
