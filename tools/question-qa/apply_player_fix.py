"""Apply newcats/player_fix.json to Sin-Jim1 'خمن اللاعب' (backs the rows up first; one row per fix)."""
import json,urllib.parse,time,collections
exec(open('replace.py').read())
fix=json.load(open('newcats/player_fix.json',encoding='utf-8'))
Q=urllib.parse.quote; base='Sin-Jim1?category=eq.'+Q('خمن اللاعب')
old=req('GET',base+'&select=*&limit=1000')
json.dump(old,open(f'backups/Sin-Jim1_player_{int(time.time())}.json','w'),ensure_ascii=False)
key=lambda q,p,a,b,c,d:(q,str(p),a,b,c,d)
have=collections.Counter(key(r['question'],r['points'],r['option_a'],r['option_b'],r['option_c'],r['option_d']) for r in old)
done=skipped=0
for f in fix:
    o=f['old_options']; k=key(f['old_question'],f['points'],*o)
    if have[k]!=1: skipped+=1; print('SKIP (matches',have[k],'):',f['old_question'][:60]); continue
    url=base+''.join(f'&{c}=eq.{Q(str(v))}' for c,v in [('question',f['old_question']),('points',f['points']),('option_a',o[0]),('option_b',o[1]),('option_c',o[2]),('option_d',o[3])])
    n=f['options']
    got=req('PATCH',url,{'question':f['question'],'option_a':n[0],'option_b':n[1],'option_c':n[2],'option_d':n[3],'correct_answer':'A'})
    assert len(got)==1,(len(got),f['old_question']); done+=1
print('updated',done,'skipped',skipped,'of',len(old))
