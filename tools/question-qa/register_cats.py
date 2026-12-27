"""Register new categories in the app: icon, picker group, solo snapshot.
usage (repo root): python3 tools/question-qa/register_cats.py "name|icon|first-entry-of-group|table" ..."""
import sys,json
root='mn-alwahsh-updated/'
def rd(p): return open(root+p,encoding='utf-8').read()
def wr(p,s): open(root+p,'w',encoding='utf-8').write(s)
ic=rd('src/utils/categoryIcons.js'); pk=rd('src/components/game/CategoryPicker.jsx')
raw=rd('public/solo-categories.json'); d=json.loads(raw)
for spec in sys.argv[1:]:
    name,icon,group,table=spec.split('|')
    if f"'{name}'" not in ic: ic=ic.replace("const CATEGORY_ICONS = {\n",f"const CATEGORY_ICONS = {{\n  '{name}': '{icon}',\n",1)
    if f"'{name}'" not in pk:
        mark=f"'{group}': ["; assert pk.count(mark)==1,mark; pk=pk.replace(mark,mark+f"'{name}', ",1)
    if name not in d['cats']: d['cats'].append(name); d['map'].append([name.lower(),table])
wr('src/utils/categoryIcons.js',ic); wr('src/components/game/CategoryPicker.jsx',pk)
wr('public/solo-categories.json',json.dumps(d,ensure_ascii=False,separators=(',',':'))+('\n' if raw.endswith('\n') else ''))
