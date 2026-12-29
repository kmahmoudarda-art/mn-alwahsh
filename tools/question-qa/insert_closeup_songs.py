"""Publish «صورة عن قرب» (Fam) and «أغاني أجنبية» (Fanan, iTunes previews). «إعراب» goes through insert_json.py.
usage (from tools/question-qa): python3 insert_closeup_songs.py closeup|songs [--dry]
closeup also needs every /closeup/*.jpg to be live, so run it after the site deploy."""
import sys,json,collections,os
exec(open('validate.py').read()); exec(open('replace.py').read())
def load(s): return json.load(open(f'newcats/{s}.json',encoding='utf-8'))['rows']
if sys.argv[1]=='closeup': cat,table,R='صورة عن قرب','Fam',load('closeup_a')+load('closeup_b'); key='image'
else: cat,table,R='أغاني أجنبية','Fanan',load('foreign_songs'); key='itunes_id'
n=collections.Counter(); rows=[]
for r in R:
    p=int(r['points']); o=r['o']; n[p]+=1; assert not problems(r['q'],o),(r['q'],o)
    row={'category':cat,'points':p,'slot':f'S{n[p]}' if table=='Fanan' else 'AB'[n[p]%2],'question':r['q'],'option_a':o[0],'option_b':o[1],'option_c':o[2],'option_d':o[3],'correct_answer':'A','used':False,'report_count':0}
    if key=='image': row['image_url']=r['image']; assert os.path.exists('../../mn-alwahsh-updated/public'+r['image'])
    else: row.update(itunes_id=int(r['itunes_id']),audio_start=0,audio_duration=12)
    rows.append(row)
assert n=={200:60,400:60,600:60},n
assert len({r[key] for r in R})==180,'duplicate media'
for t in ('Sin-Jim1','Fam','Fanan','logo1','logoo','falsafa','Flags','kids'):
    if req('GET',f"{t}?select=category&category=eq.{urllib.parse.quote(cat)}&limit=1"): sys.exit(f'REFUSED: exists in {t}')
if '--dry' in sys.argv: sys.exit(f'DRY RUN OK: {cat} -> {table}')
print('INSERTED',len(req('POST',table,rows)),cat,table)
