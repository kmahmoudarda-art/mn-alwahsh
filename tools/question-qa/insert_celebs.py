"""Append newcats/fanan_new.json to the Fanan celebrity category (skips answers already there)."""
import json,collections,urllib.parse
exec(open('validate.py').read()); exec(open('replace.py').read())
CAT='فنانون عرب'
new=json.load(open('newcats/fanan_new.json',encoding='utf-8')); new=new.get('rows',new) if isinstance(new,dict) else new
old=req('GET','Fanan?select=option_a,image_url&category=eq.'+urllib.parse.quote(CAT))
names={r['option_a'] for r in old}
n=collections.Counter(); rows=[]; C=[]
for r in new:
    o=r['o']; p=int(r['points'])
    if o[0] in names: continue
    assert not problems(r['q'],o),(o,problems(r['q'],o))
    rows.append({'category':CAT,'points':p,'slot':'A' if n[p]%2==0 else 'B','question':r['q'],'option_a':o[0],'option_b':o[1],'option_c':o[2],'option_d':o[3],'correct_answer':'A','used':False,'report_count':0,'image_url':r['image']})
    n[p]+=1; C.append(dict(r['credit'],title=o[0]))
req('POST','Fanan',rows)
json.dump(C,open('pics/credits_celebrities.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('inserted',len(rows),dict(n))
