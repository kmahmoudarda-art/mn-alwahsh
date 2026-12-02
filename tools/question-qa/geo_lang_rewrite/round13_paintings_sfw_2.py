"""Round 13: replace nude paintings (indices in paint order) in لوحات مشهورة (table Fam) with non-nude ones.
Expects /tmp/w/paint.json (old rows), /tmp/w/n2/<idx>.jpg (downloaded from Wikimedia Commons, public domain works).
Run from this folder; apikey header is injected by the environment."""
import json,urllib.request,urllib.parse
exec(open('round13_paintings_spec_2.py').read())
BASE='https://cqqeyvhofbnvjemoihca.supabase.co/'
H={'apikey':'proxy-injected'}
old=json.load(open('/tmp/w/paint.json'))
json.dump([old[i] for i in SPEC],open('../backups/paintings_before_nsfw_fix2.json','w'),ensure_ascii=False,indent=1)
for i,(t,c,d) in SPEC.items():
    r=old[i];name=f'r13b_{i}.jpg'
    req=urllib.request.Request(BASE+f'storage/v1/object/quiz-pics/paintings/{name}',data=open(f'/tmp/w/n2/{i}.jpg','rb').read(),method='POST',headers={**H,'Content-Type':'image/jpeg','x-upsert':'true'})
    urllib.request.urlopen(req).read()
    new={'question':'من رسم هذه اللوحة؟' if t=='P' else 'ما اسم هذه اللوحة؟','option_a':c,'option_b':d[0],'option_c':d[1],'option_d':d[2],'correct_answer':'A',
         'image_url':BASE+f'storage/v1/object/public/quiz-pics/paintings/{name}'}
    f='category=eq.'+urllib.parse.quote(r['category'])+'&image_url=eq.'+urllib.parse.quote(r['image_url'],safe='')
    req=urllib.request.Request(BASE+'rest/v1/Fam?'+f,data=json.dumps(new).encode(),method='PATCH',headers={**H,'Content-Type':'application/json','Prefer':'return=representation'})
    res=json.load(urllib.request.urlopen(req));print(i,len(res))
