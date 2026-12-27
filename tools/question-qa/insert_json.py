"""Insert a NEW category from newcats/<slug>.json (60/60/60). Picture categories go to Fam, text ones to Sin-Jim1.
usage (from tools/question-qa): python3 insert_json.py newcats/x.json [--dry]"""
import sys,json,random,urllib.parse,collections
exec(open('validate.py').read()); exec(open('replace.py').read())
d=json.load(open(sys.argv[1],encoding='utf-8')); cat=d['category']; R=d['rows']
table='Fam' if any(r.get('image') for r in R) else 'Sin-Jim1'
assert collections.Counter(int(r['points']) for r in R)=={200:60,400:60,600:60},collections.Counter(r['points'] for r in R)
bad=[(r['q'],p) for r in R for p in [problems(r['q'],r['o'])] if p]
assert not bad,bad[:5]
assert len({(_n(r['q']).strip(),r.get('image')) for r in R})==180,'duplicates'
for t in ('Sin-Jim1','Fam','Fanan','logo1','logoo','falsafa','Flags','kids'):
    if req('GET',f"{urllib.parse.quote(t)}?select=category&category=eq.{urllib.parse.quote(cat)}&limit=1"): sys.exit(f'REFUSED: {cat} exists in {t}')
n=collections.Counter(); rows=[]
for r in R:
    p=int(r['points']); o=r['o']
    row={'category':cat,'points':p,'slot':'A' if n[p]%2==0 else 'B','question':r['q'],'option_a':o[0],'option_b':o[1],'option_c':o[2],'option_d':o[3],'correct_answer':'A','used':False,'report_count':0}
    if table=='Fam': row['image_url']=r.get('image')
    n[p]+=1; rows.append(row)
if '--dry' in sys.argv: sys.exit(f'DRY RUN OK: {cat} -> {table}')
for i in range(0,180,90): req('POST',table,rows[i:i+90])
print('INSERTED',len(rows),cat,table)
