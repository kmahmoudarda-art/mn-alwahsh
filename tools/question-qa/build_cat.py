"""Create a NEW category with exactly 60 easy (200) / 60 medium (400) / 60 hard (600) questions, optionally with
generated diagrams. Same rules as newcat_tiered.py (validate.py), plus image upload to Supabase storage.
usage (from tools/question-qa):
  python3 build_cat.py newcats/algebra.py "الجبر" Fam algebra [--dry]
MODULE defines EASY, MEDIUM, HARD: lists of (question, [correct, wrong, wrong, wrong]) or
(question, options, local_png_path). Image questions need a table with an image_url column (Fam).
Refuses unless every tier has at least 60 valid, distinct questions and the category does not exist yet."""
import sys, json, random, urllib.parse, urllib.request
exec(open('validate.py').read()); exec(open('replace.py').read())
file, cat, table, folder = sys.argv[1:5]; dry = '--dry' in sys.argv
ns = {}; exec(open(file, encoding='utf-8').read(), ns)
SB = 'https://cqqeyvhofbnvjemoihca.supabase.co'
rng = random.Random(11)
rows = []; ok = True; used_imgs = set()
for name, pts in [('EASY', 200), ('MEDIUM', 400), ('HARD', 600)]:
    items = list(ns.get(name, [])); rng.shuffle(items)
    good = []; seen = set(); nimg = 0
    for it in items:
        q, o = it[0], it[1]; img = it[2] if len(it) > 2 else None
        k = (_n(q).strip(), img); p = problems(q, o)
        if k in seen: print(f'  duplicate dropped: {q[:50]}'); continue
        if p: print(f'  INVALID [{name}] {q[:55]} -> {p[0][:60]}'); continue
        seen.add(k); good.append((q, o, img))
    print(f'{name}: {len(good)} valid of {len(items)}')
    if len(good) < 60: ok = False
    for j, (q, o, img) in enumerate(good[:60]):
        r = {'category': cat, 'points': pts, 'slot': 'A' if j % 2 == 0 else 'B', 'question': q, 'option_a': o[0], 'option_b': o[1],
             'option_c': o[2], 'option_d': o[3], 'correct_answer': 'A', 'used': False, 'report_count': 0}
        if table == 'Fam':
            r['image_url'] = None
            if img:
                r['image_url'] = f"{SB}/storage/v1/object/public/quiz-pics/{folder}/{img.split('/')[-1]}"; used_imgs.add(img); nimg += 1
        rows.append(r)
    print(f'   {name}: {min(60, len(good))} rows, {nimg} with images')
if not ok: sys.exit('REFUSED: need at least 60 valid distinct questions in each tier')
ex = req('GET', f"{urllib.parse.quote(table)}?select=question&category=eq.{urllib.parse.quote(cat)}&limit=1")
if ex: sys.exit(f'REFUSED: category {cat} already exists in {table}')
if dry: sys.exit(f'DRY RUN OK: would insert {len(rows)} rows into {cat} ({table}) and upload {len(used_imgs)} images')
for img in sorted(used_imgs):
    rq = urllib.request.Request(f"{SB}/storage/v1/object/quiz-pics/{folder}/{img.split('/')[-1]}", data=open(img, 'rb').read(), method='POST',
                                headers={'apikey': 'proxy-injected', 'Content-Type': 'image/png', 'x-upsert': 'true'})
    urllib.request.urlopen(rq).read()
print(f'uploaded {len(used_imgs)} images')
req('POST', urllib.parse.quote(table), rows)
print(f'INSERTED {len(rows)} rows into {cat} ({table}, 60/60/60)')
