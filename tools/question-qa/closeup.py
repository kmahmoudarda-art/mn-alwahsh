"""Build close-up photo crops for «صورة عن قرب» from Open Images (all photos CC BY 2.0, Flickr).
Set OI to a folder holding val/test_img.csv, val/test_box.csv and classes.csv (storage.googleapis.com/openimages).
  closeup.py sheet "Pineapple" SHEET.jpg [offset]          contact sheet of 12 candidates (ids printed; box = object)
  closeup.py crop ID X Y SIZE OUT.jpg                      square crop; X,Y centre and SIZE as fractions of image width/height/width
  closeup.py inat "Taxon name" SHEET.jpg [page]            same, from iNaturalist (CC0 / CC BY photos only); ids look like inat:123
  closeup.py join OUT.jpg A.jpg B.jpg ...                  numbered review sheet of finished crops (max 20)
Each crop also writes OUT.json with its credit."""
import sys,os,csv,json,io,urllib.request,urllib.parse
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageOps
OI=os.environ['OI']; UA={'User-Agent':'quiz-image-tools/1.0'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=25).read()
def img(u): return ImageOps.exif_transpose(Image.open(io.BytesIO(get(u)))).convert('RGB')
def rows(kind,key,want=None):
    for s in ('validation','test'):
        for r in csv.DictReader(open(f"{OI}/{'val' if s=='validation' else 'test'}_{kind}.csv",encoding='utf-8')):
            if want is None or r[key] in want: r['split']=s; yield r
def tile(ims,out,cols):
    W=300; sh=Image.new('RGB',(cols*W,-(-len(ims)//cols)*W),'white'); d=ImageDraw.Draw(sh)
    for i,(t,im) in enumerate(ims):
        im.thumbnail((W-6,W-24)); x,y=i%cols*W,i//cols*W; sh.paste(im,(x,y+20)); d.text((x+4,y+3),t,fill='black')
    sh.save(out,quality=80)
def par(f,xs):
    def g(x):
        try: return f(x)
        except Exception as e: return None
    with ThreadPoolExecutor(8) as p: return [r for r in p.map(g,xs) if r]
c=sys.argv[1]
if c=='sheet':
    name,out=sys.argv[2:4]; off=int(sys.argv[4]) if len(sys.argv)>4 else 0
    ids=[k for k,v in csv.reader(open(OI+'/classes.csv',encoding='utf-8')) if v==name]
    if not ids: sys.exit('no such class')
    B={}
    for b in rows('box','LabelName',set(ids)):
        x0,x1,y0,y1=(float(b[k]) for k in ('XMin','XMax','YMin','YMax'))
        if b['IsDepiction']=='0' and b['IsGroupOf']=='0': B[b['ImageID']]=max(B.get(b['ImageID'],(0,)),((x1-x0)*(y1-y0),x0,y0,x1,y1,b['split']))
    top=sorted(B.items(),key=lambda t:-t[1][0])[off:off+12]
    def f(t):
        k,(a,x0,y0,x1,y1,s)=t; im=img(f'https://open-images-dataset.s3.amazonaws.com/{s}/{k}.jpg'); w,h=im.size
        ImageDraw.Draw(im).rectangle([x0*w,y0*h,x1*w,y1*h],outline='red',width=4); return (k,im)
    tile(par(f,top),out,4); print(len(B),'candidates;',*[k for k,_ in top])
elif c=='inat':
    name,out=sys.argv[2:4]; pg=sys.argv[4] if len(sys.argv)>4 else '1'
    q=urllib.parse.urlencode(dict(taxon_name=name,photo_license='cc0,cc-by',quality_grade='research',order_by='votes',per_page=12,page=pg))
    R=json.loads(get('https://api.inaturalist.org/v1/observations?'+q))['results']
    P=[(p['id'],p['url'],o['taxon']['name']) for o in R for p in o['photos'][:1] if p.get('license_code') in('cc0','cc-by')]
    json.dump({**(json.load(open(OI+'/inat.json')) if os.path.exists(OI+'/inat.json') else {}),**{str(p['id']):dict(url=p['url'],by=p['attribution'],lic=p['license_code'],obs=o['id'],taxon=o['taxon']['name']) for o in R for p in o['photos'][:1]}},open(OI+'/inat.json','w'))
    tile(par(lambda p:(f'inat:{p[0]} {p[2]}',img(p[1].replace('square','medium'))),P),out,4); print(*[f'inat:{p[0]}={p[2]}' for p in P])
elif c=='crop':
    k,x,y,s,out=sys.argv[2:7]; x,y,s=float(x),float(y),float(s)
    if k.startswith('inat:'):
        m=json.load(open(OI+'/inat.json'))[k[5:]]; im=img(m['url'].replace('square','original'))
        cr=dict(title=m['taxon'],file=m['url'],license='CC0' if m['lic']=='cc0' else 'CC BY 4.0',artist=m['by'],page=f"https://www.inaturalist.org/observations/{m['obs']}",needs_attribution=m['lic']!='cc0')
    else:
        r=next(rows('img','ImageID',{k})); assert '/by/2.0' in r['License']
        try: im=img(r['OriginalURL'].replace('_o.jpg','_k.jpg'))
        except Exception: im=img(f"https://open-images-dataset.s3.amazonaws.com/{r['split']}/{k}.jpg")
        cr=dict(title=r['Title'] or k,file=r['OriginalURL'],license='CC BY 2.0',artist=r['Author'],page=r['OriginalLandingURL'],needs_attribution=True)
    w,h=im.size; n=min(s*w,w,h); a=min(max(x*w-n/2,0),w-n); b=min(max(y*h-n/2,0),h-n)
    p=im.crop([round(v) for v in (a,b,a+n,b+n)]); print('source px',p.size[0],'(aim for 300+)')
    p.resize((640,640),Image.LANCZOS).save(out,quality=82,optimize=True); json.dump(cr,open(out[:-4]+'.json','w'),ensure_ascii=False)
elif c=='join': tile([(os.path.basename(f),Image.open(f)) for f in sys.argv[3:]],sys.argv[2],5)
