"""Insert «خمن الصوت» (animals 200, instruments 400, voices 600) into Fam; image_url holds the clip path.
usage (from tools/question-qa): python3 insert_sounds.py [--dry]"""
import sys,json,urllib.parse,collections
exec(open('validate.py').read()); exec(open('replace.py').read())
def load(s):
    d=json.load(open(f'newcats/{s}.json',encoding='utf-8')); return d if isinstance(d,list) else d['rows']
cat='خمن الصوت'; rows=[]
for slug,p in (('snd_animal',200),('snd_instrument',400),('snd_voice',600)):
    for i,r in enumerate(load(slug)):
        o=r['o']; assert not problems(r['q'],o),(r['file'],problems(r['q'],o))
        rows.append({'category':cat,'points':p,'slot':'AB'[i%2],'question':r['q'],'option_a':o[0],'option_b':o[1],'option_c':o[2],'option_d':o[3],'correct_answer':'A','used':False,'report_count':0,'image_url':'/sounds/'+r['file']})
for t in ('Sin-Jim1','Fam','Fanan','logo1','logoo','falsafa','Flags','kids'):
    if req('GET',f"{urllib.parse.quote(t)}?select=category&category=eq.{urllib.parse.quote(cat)}&limit=1"): sys.exit(f'REFUSED: exists in {t}')
print(collections.Counter(r['points'] for r in rows))
if '--dry' not in sys.argv: req('POST','Fam',rows); print('INSERTED',len(rows))
