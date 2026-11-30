exec(open('lib.py').read())
import json,collections,sys
D=json.load(open('/home/user/mn-alwahsh/tools/question-qa/backups/arab_countries_before_rewrite.json'))
def fixq(q,o,cw):
    if not problems(q,o): return (q,o)
    for w in cw:
        q2=q.replace(w,'هذه الإمارة' if w=='دبي' else 'هذه الدولة')
        if q2!=q and not problems(q2,o): return (q2,o)
    return (q,o)
CFG={'الإمارات':('arab_uae.txt',['الإمارات']),'دبي':('arab_dubai.txt',['دبي']),'الأردن':('arab_jordan.txt',['الأردن','الأردنية']),'السعودية':('arab_ksa.txt',['السعودية','السعودي']),'الكويت':('arab_kuwait.txt',['الكويت','الكويتي'])}
BADPAT=['ما هو اسم "سنة"','وفي أي عام أطلق','تقع فيها','المنطقة الغربية']
def build(c,cap=3,old_first=False):
    f,cw=CFG[c]
    N=parse(open(f).read())
    new={k:[fixq(q,o,cw) for q,o in v] for k,v in N.items()}
    old={200:[],400:[],600:[]}
    for x in D[c]: old[int(x['points'])].append((x['question'],[x['option_a'],x['option_b'],x['option_c'],x['option_d']]))
    T={};GS=set();cnt=collections.Counter()
    for k in (200,400,600):
        L=[]
        for q,o in new[k]+old[k]:
            if problems(q,o) or _n(q) in GS or cnt[o[0]]>=cap: continue
            if (q,o) not in new[k] and any(b in q for b in BADPAT): continue
            L.append((q,o));GS.add(_n(q));cnt[o[0]]+=1
        T[k]=L
    return T
if __name__=='__main__':
    for c in CFG:
        T=build(c);print(c,{k:len(v) for k,v in T.items()})
