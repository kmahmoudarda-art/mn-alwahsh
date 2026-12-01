import numpy as np
from PIL import Image,ImageDraw
MASK={14:[(0.0,0.43,0.83,0.80,'#111'),(0.80,0.64,0.92,0.80,'#111')],23:[(0.27,0.25,0.75,0.70,'#222')],28:[(0.22,0.32,0.82,0.70,'#222')],30:[(0.22,0.30,0.84,0.66,'#222')],
35:[(0.16,0.35,0.84,0.66,'#222')],39:[(0.17,0.34,0.84,0.65,'#222')],50:[(0.55,0.38,0.9,0.62,'white')],56:[(0.22,0.28,0.78,0.70,'#222')],
93:[(0.25,0.17,0.75,0.34,'#222'),(0.05,0.37,0.96,0.62,'#222'),(0.30,0.65,0.78,0.86,'#222')],112:[(0.25,0.88,0.75,0.99,'white')],128:[(0.1,0.82,0.9,1.0,'white')],143:[(0.375,0.445,0.625,0.495,'#444')]}
def clean(i):
    t=Image.open(f'logos/{i}.png').convert('RGBA');bg=Image.new('RGBA',t.size,(255,255,255,255));bg.alpha_composite(t);im=bg.convert('RGB')
    a=np.array(im).astype(int)
    mx=a.max(axis=2);mn=a.min(axis=2)
    thr=205 if i in (47,120,145,160,92,26,128,154,88,57) else 232
    light=(mn>=thr)&((mx-mn)<=14)
    a[light]=255
    if i in (77,30):
        h,w=a.shape[:2]
        dark=(a.max(axis=2)<40)
        # flood from corners
        from collections import deque
        seen=np.zeros((h,w),bool);q=deque()
        for y,x in((0,0),(0,w-1),(h-1,0),(h-1,w-1)):
            if dark[y,x]: q.append((y,x));seen[y,x]=True
        while q:
            y,x=q.popleft()
            for dy,dx in((1,0),(-1,0),(0,1),(0,-1)):
                yy,xx=y+dy,x+dx
                if 0<=yy<h and 0<=xx<w and dark[yy,xx] and not seen[yy,xx]: seen[yy,xx]=True;q.append((yy,xx))
        a[seen]=255
    im=Image.fromarray(a.astype('uint8'))
    d=ImageDraw.Draw(im);w,h=im.size
    for x0,y0,x1,y1,c in MASK.get(i,[]): d.rectangle([x0*w,y0*h,x1*w,y1*h],fill=c)
    # crop to content
    b=np.array(im).astype(int);ink=(b.min(axis=2)<245)
    ys,xs=np.where(ink)
    if len(ys):
        x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max();pad=int(0.06*max(x1-x0,y1-y0))+4
        im=im.crop((max(0,x0-pad),max(0,y0-pad),min(w,x1+pad),min(h,y1+pad)))
    s=max(im.size);sq=Image.new('RGB',(s,s),'white');sq.paste(im,((s-im.size[0])//2,(s-im.size[1])//2))
    return sq.resize((512,512),Image.LANCZOS)
if __name__=='__main__':
    import json
    ids=[int(l.split('|')[0]) for l in open('logos_data.txt')]
    for i in ids: clean(i).save(f'out_logos/{i}.png')
    # preview of masked ones
    pv=[14,23,28,30,35,39,50,56,93,112,128,143,77,26,44,57]
    im=Image.new('RGB',(4*260,4*260),'white')
    for k,i in enumerate(pv): im.paste(Image.open(f'out_logos/{i}.png').resize((256,256)),((k%4)*260,(k//4)*260))
    im.save('sheets/masked_preview.png');print(len(ids))
