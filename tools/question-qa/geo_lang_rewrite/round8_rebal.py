import json,random,collections
exec(open('lib.py').read())
def load_rows(cat):
    D=json.load(open('/home/user/mn-alwahsh/tools/question-qa/backups/animals_food_ramadan_before_rewrite.json'))
    T={200:[],400:[],600:[]}
    for x in D[cat]:
        T[int(x['points'])].append((x['question'],[x['option_a'],x['option_b'],x['option_c'],x['option_d']]))
    return T
def rebalance(cat,extra,drops=(),cap=4,table='Sin-Jim1',apply_now=True):
    base=load_rows(cat)
    T={};GS=set();cnt=collections.Counter()
    for k in (200,400,600):
        L=[]
        for q,o in base[k]+extra.get(k,[]):
            if problems(q,o) or any(d in q for d in drops) or _n(q) in GS: continue
            if cnt[(o[0])]>=cap: continue
            L.append((q,o));GS.add(_n(q));cnt[o[0]]+=1
        T[k]=L
    print(cat,{k:len(v) for k,v in T.items()})
    return T
def finish(cat,T,table='Sin-Jim1'):
    T={k:v[:60] for k,v in T.items()}
    if all(len(v)==60 for v in T.values()) and check(T)==0:
        apply(table,cat,T);return True
    print('NOT applied',{k:len(v) for k,v in T.items()});return False
