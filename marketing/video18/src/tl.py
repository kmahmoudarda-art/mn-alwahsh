import json,re,subprocess
w=json.load(open('vo/w.json'))
# id, gap before the line starts (s)
G=[('hook',0.3),('monster1',0.27),('tv1',0.58),('tv2',0.2),('tv3',0.27),('team1',0.55),('team2',0.23),('board1',0.94),('board2',0.2),('q1',0.78),('q2',1.6),('steal1',1.01),('steal2',0.2),('help1',0.86),('help2',0.2),('trap1',0.94),('trap2',0.27),('win1',1.01),('end1',1.6),('monster2',0.27)]
t=0;o={}
strip=lambda s:re.sub('[\u064b-\u0652]','',s)
for i,g in G:
    W=w[i]['w'];t+=g;toks=[x for x in w[i]['t'].split() if re.search('\\w',x)]
    if len(toks)!=len(W):print('MISMATCH',i,len(toks),len(W))
    # tighten long silences between words, and keep the word timings in step
    cut=[];W2=[];sh=W[0][0]-.05 if W[0][0]>.05 else 0;cut.append((0,sh));
    for k,x in enumerate(W):
        if k:
            pe=W[k-1][0]+W[k-1][1];gap=x[0]-pe
            if gap>.42:cut.append((pe+.22,x[0]-.1));sh+=gap-.32
        W2.append([x[0]-sh,x[1],x[2]])
    end0=W[-1][0]+W[-1][1]+.42
    keep=[];p=0
    for a,b in cut:
        if a>p:keep.append((p,a))
        p=b
    keep.append((p,end0));n=len(keep)
    fx=''.join(f'[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,areverse,afade=t=in:d=0.02,areverse[k{j}];' for j,(a,b) in enumerate(keep))+''.join(f'[k{j}]' for j in range(n))+f'concat=n={n}:v=0:a=1'
    if i.startswith('monster'):fx+=',asetrate=24000*.80,aresample=48000,atempo=1.12,chorus=0.7:0.8:22:0.35:0.3:2,bass=g=5'
    if i.startswith('monster'):
        k=1/(.80*1.12);W2=[[a*k,d*k,x] for a,d,x in W2]
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'vo/{i}.mp3','-filter_complex',fx,'-ar','48000','-ac','1',f'vo/{i}.wav'],check=True);W=W2
    ws=[[round(t+a,3),round(d,3),strip(toks[k] if len(toks)==len(W) else x)] for k,(a,d,x) in enumerate(W)]
    end=ws[-1][0]+ws[-1][1]+.08
    o[i]={'s':round(t,3),'e':round(end,3),'w':ws};t=end
json.dump({'lines':o,'dur':round(t+2.6,2)},open('tl.json','w'),ensure_ascii=False)
for k,v in o.items():print(k,v['s'],v['e'],' '.join(f"{x[2]}@{x[0]:.1f}" for x in v['w']))
print(t+3)
