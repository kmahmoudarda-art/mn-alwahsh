import json,urllib.request,urllib.parse,collections
exec(open('val.py').read())
BASE='https://cqqeyvhofbnvjemoihca.supabase.co/rest/v1/'
H={'apikey':'proxy-injected','Content-Type':'application/json','Prefer':'return=minimal'}
def req(method,path,body=None):
    rq=urllib.request.Request(BASE+path,data=json.dumps(body).encode() if body is not None else None,method=method,headers=H)
    with urllib.request.urlopen(rq) as r:
        t=r.read(); return json.loads(t) if t else None
def parse(txt):
    """lines: q|correct|w1|w2|w3 ; sections '## 200' '## 400' '## 600'"""
    out={200:[],400:[],600:[]};cur=None
    for ln in txt.strip().splitlines():
        ln=ln.strip()
        if not ln: continue
        if ln.startswith('##'): cur=int(ln.split()[1]); continue
        p=[x.strip() for x in ln.split('|')]
        assert len(p)==5,ln
        out[cur].append((p[0],p[1:]))
    return out
def check(tiers,dup=True,skip=(),maxshow=25):
    seen=set();bad=0
    for pts,L in tiers.items():
        for q,o in L:
            pr=problems(q,o)
            k=_n(q).strip()
            if dup and k in seen: pr.append('dup question')
            pr=[x for x in pr if not any(sk in x for sk in skip)]
            seen.add(k)
            if pr:
                bad+=1
                if bad<=maxshow: print('BAD',pts,q[:60],o,pr)
        print(pts,len(L))
    print('bad total',bad)
    return bad
def apply(table,cat,tiers,extra=None,qcol='question'):
    rows=[]
    for pts,L in tiers.items():
        for j,(q,o) in enumerate(L):
            r={'category':cat,'points':(str(pts) if table=='Sin-Jim1' else pts),'slot':'A' if j%2==0 else 'B',qcol:q,'option_a':o[0],'option_b':o[1],'option_c':o[2],'option_d':o[3],'correct_answer':'A','used':('false' if table not in ('Flags','falsafa') else False),'report_count':0}
            if extra: r.update(extra(q,o))
            rows.append(r)
    c=urllib.parse.quote(cat)
    req('DELETE',f"{urllib.parse.quote(table)}?category=eq.{c}")
    for i in range(0,len(rows),90): req('POST',urllib.parse.quote(table),rows[i:i+90])
    print(cat,'inserted',len(rows))
