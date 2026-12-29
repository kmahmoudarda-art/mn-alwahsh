// Every paper cut-out is drawn here as SVG, then baked to a transparent PNG with a cut edge, grain and shadow.
let seed=7;const R=()=>{seed=(seed*16807)%2147483647;return seed/2147483647},J=a=>(R()-.5)*2*a;
const C={ink:'#17130f',paper:'#f6efdf',red:'#c4121f',dred:'#7d0a14',blue:'#1c4fa3',dblue:'#0f2f69',gold:'#eda91c',skin:['#e8b48c','#c98a5e','#f1c9a5','#a86c45'],teal:'#1f7a74'};
const pts=a=>'M'+a.map(p=>p.map(v=>v.toFixed(1)).join(' ')).join('L')+'Z';
const ell=(cx,cy,rx,ry,n=16,j=2,r0=0)=>pts([...Array(n)].map((_,i)=>{const t=i/n*Math.PI*2+r0;return[cx+Math.cos(t)*rx+J(j),cy+Math.sin(t)*ry+J(j)]}));
const fur=(cx,cy,rx,ry,n,amp,pw=2.4)=>pts([...Array(n*2)].map((_,i)=>{const t=i/(n*2)*Math.PI*2;const c=Math.cos(t),s=Math.sin(t);const k=Math.pow(Math.abs(c)**pw+Math.abs(s)**pw,-1/pw);const o=i%2?1:1+(amp+J(amp*.35))/Math.min(rx,ry);return[cx+c*k*rx*o,cy+s*k*ry*o]}));
const burst=(cx,cy,r1,r2,n)=>pts([...Array(n*2)].map((_,i)=>{const t=i/(n*2)*Math.PI*2-Math.PI/2,r=(i%2?r2:r1)+J(r1*.04);return[cx+Math.cos(t)*r,cy+Math.sin(t)*r]}));
const scrapD=(x,y,w,h,j=5)=>{const a=[],n=Math.max(3,Math.round(w/90)),m=Math.max(2,Math.round(h/90));for(let i=0;i<n;i++)a.push([x+w*i/n,y+J(j)]);for(let i=0;i<m;i++)a.push([x+w+J(j),y+h*i/m]);for(let i=0;i<n;i++)a.push([x+w-w*i/n,y+h+J(j)]);for(let i=0;i<m;i++)a.push([x+J(j),y+h-h*i/m]);return pts(a)};
// one sheet of paper: colour, optional newsprint / halftone printed on it
const L=(d,fill,o={})=>`<g filter="url(#${o.f||'c1'})"${o.t?` transform="${o.t}"`:''}><path d="${d}" fill="${fill}"/>${o.news?`<path d="${d}" fill="url(#news${o.news===true?'':o.news})" style="mix-blend-mode:multiply" opacity="${o.no||.8}"/>`:''}${o.dots?`<path d="${d}" fill="url(#dots)" opacity="${o.dots}"/>`:''}${o.in||''}</g>`;
const line=(d,w,c=C.ink)=>`<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"/>`;
const S={};
// ---- monster ----
S.m_body=[640,700,()=>L(pts([[120,190],[60,20],[215,130]]),C.paper,{news:1,no:1})+L(pts([[520,190],[600,14],[425,130]]),C.paper,{news:1,no:1})+
 L(fur(320,385,215,235,34,38),C.red,{news:1,no:.35,dots:.22})+L(fur(320,490,140,118,20,18),C.paper,{news:2,no:.95})+
 L(ell(235,270,72,78,15),'#fffaf0')+L(ell(405,282,54,58,13),'#fff3c9')+
 L(pts([[138,172],[306,226],[294,264],[130,212]]),C.ink)+L(pts([[352,236],[492,180],[504,214],[362,270]]),C.ink)+
 L(pts([[200,630],[290,622],[300,680],[180,684]]),C.dred)+L(pts([[350,622],[440,630],[462,684],[342,680]]),C.dred)];
S.m_pupil=[60,60,()=>`<path d="${ell(30,30,20,22,12,1)}" fill="${C.ink}"/><circle cx="37" cy="22" r="6" fill="#fff"/>`];
S.m_open=[300,190,()=>L(ell(150,92,122,72,18,3),C.ink)+L(ell(150,130,62,26,12,2),'#e2465a',{f:'c0'})+
 [-88,-52,-16,20,56].map(x=>`<path d="M${150+x} ${38+Math.abs(x+0)*.16}l32 -2l-15 ${40+J(8)}z" fill="#fffaf0"/>`).join('')+[-60,-20,24].map(x=>`<path d="M${150+x} ${157-Math.abs(x)*.12}l30 0l-16 -30z" fill="#fffaf0"/>`).join('')];
S.m_shut=[300,190,()=>L(pts([[34,66],[100,92],[200,92],[268,60],[250,104],[196,128],[104,128],[52,108]]),C.ink)+[-88,-46,-4,38,72].map((x,i)=>`<path d="M${150+x} ${94-Math.abs(x)*.12}l28 0l-13 26z" fill="#fffaf0"/>`).join('')];
S.m_arm=[190,400,()=>L(pts([[60,30],[120,24],[138,120],[128,250],[152,300],[176,372],[136,344],[122,392],[98,346],[70,388],[66,340],[24,352],[54,290],[50,150]]),C.red,{news:1,no:.35,dots:.25})+L(pts([[176,372],[136,344],[152,322]]),C.paper,{f:'c0'})+L(pts([[122,392],[98,346],[126,342]]),C.paper,{f:'c0'})+L(pts([[70,388],[66,340],[94,342]]),C.paper,{f:'c0'})];
S.crown=[320,220,()=>L(pts([[30,190],[14,60],[88,122],[158,20],[226,120],[306,56],[288,190]]),C.gold,{dots:.25})+L(scrapD(32,160,256,36,3),C.red)+L(ell(158,100,17,17,8,1),C.red,{f:'c0'})];
// ---- people ----
function person(team,i){const col=team?C.blue:C.red,dk=team?C.dblue:C.dred,sk=C.skin[(i+team)%4],k=team*3+i;
 let hair='',extra='',back='';
 if(k==0){back=L(pts([[62,150],[78,44],[160,14],[242,46],[258,160],[250,262],[70,262]]),dk,{news:1,no:.35})}            // hijab
 if(k==1){hair=L(pts([[72,120],[78,60],[150,30],[226,52],[240,112],[290,124],[286,142],[74,136]]),C.ink)}                  // cap
 if(k==2){hair=L(pts([[78,130],[74,78],[118,40],[196,38],[240,76],[238,128],[214,88],[104,88]]),'#d8d4cb',{news:1});extra=L(pts([[112,196],[158,182],[206,196],[192,214],[158,204],[126,214]]),'#d8d4cb',{f:'c0'})} // grandpa
 if(k==3){back=L(pts([[58,250],[62,90],[110,34],[206,32],[256,88],[262,250],[210,262],[106,262]]),'#3b2014',{dots:.2});hair=L(pts([[84,118],[100,56],[200,50],[236,118],[176,82]]),'#3b2014')} // long hair
 if(k==4){hair=L(fur(158,82,82,44,13,14),C.ink);extra=line('M104 158a24 24 0 1 0 48 0a24 24 0 1 0 -48 0M166 158a24 24 0 1 0 48 0a24 24 0 1 0 -48 0M152 156h14',6)} // curly + glasses
 if(k==5){hair=L(pts([[80,126],[80,70],[130,38],[208,44],[238,88],[234,126],[206,92],[120,96]]),'#5a3320');extra=L(pts([[92,176],[106,222],[158,246],[212,222],[226,176],[196,200],[158,192],[120,200]]),'#5a3320',{f:'c0'})} // beard
 const mouth=k==5?`<path d="M136 206q22 20 46 0z" fill="#fff"/>`:k==2?`<path d="M140 216q18 14 38 0z" fill="${C.ink}"/>`:`<path d="M122 196q36 44 74 0z" fill="${C.ink}"/><path d="M130 199h58l-6 9h-46z" fill="#fff"/>`;
 const front=k==0?L(pts([[70,250],[110,226],[158,246],[210,226],[250,250],[236,300],[84,300]]),dk,{news:1,no:.35}):'';
 return back+L(pts([[132,220],[186,220],[194,292],[124,292]]),sk,{f:'c0'})+L(pts([[56,300],[120,268],[158,290],[198,268],[262,300],[282,540],[36,540]]),col,{news:1,no:.55,dots:.12})+L(pts([[52,404],[270,400],[274,440],[48,446]]),C.paper,{news:1,no:1,f:'c0'})+front+
 L(ell(158,148,76,88,15,2),sk,{dots:.08})+hair+`<circle cx="128" cy="156" r="10" fill="${C.ink}"/><circle cx="190" cy="156" r="10" fill="${C.ink}"/>`+line('M110 132q18 -15 36 -5M172 127q18 -10 36 5',7)+mouth+extra}
for(let t=0;t<2;t++)for(let i=0;i<3;i++)S[`p${t}${i}`]=[320,550,()=>person(t,i)];
for(let t=0;t<2;t++)S['arm'+t]=[130,330,()=>L(pts([[42,60],[62,14],[84,18],[104,56],[88,96],[54,96]]),C.skin[t?1:0],{f:'c1'})+L(pts([[48,92],[92,90],[104,312],[34,312]]),t?C.blue:C.red,{news:1,no:.55})];
S.sad=[130,70,()=>`<path d="M12 14L64 4L118 12L112 56L66 68L18 54Z" fill="#c1845a"/><ellipse cx="64" cy="36" rx="20" ry="22" fill="${C.ink}"/><path d="M52 50q12 -12 24 0l-6 7h-12z" fill="#e2465a"/>`];
S.sad1=[130,70,()=>`<path d="M12 14L64 4L118 12L112 56L66 68L18 54Z" fill="#eec5a0"/><ellipse cx="64" cy="36" rx="20" ry="22" fill="${C.ink}"/><path d="M52 50q12 -12 24 0l-6 7h-12z" fill="#e2465a"/>`];
// ---- TV, phone, couch ----
S.tv=[1000,720,()=>line('M430 90L330 14M570 90L690 8',9)+L(ell(330,16,15,15,8,1),C.gold)+L(ell(690,12,15,15,8,1),C.gold)+
 L(`M20 80L980 72L988 660L14 666Z M66 124L62 612L938 610L934 122Z`,C.ink,{f:'c2'})+L(scrapD(390,624,220,26,2),C.gold,{f:'c0'})+L(pts([[250,664],[310,664],[280,712],[226,712]]),'#6b4327')+L(pts([[690,664],[750,664],[776,712],[722,712]]),'#6b4327')];
S.phone=[480,960,()=>L(`M30 34L52 14L430 12L452 36L454 922L432 946L48 948L28 924Z M52 72L52 890L430 890L430 72Z`,C.ink,{f:'c2'})+`<rect x="190" y="36" width="100" height="14" rx="7" fill="#5b5148"/><circle cx="241" cy="917" r="14" fill="#5b5148"/>`];
S.couch=[1040,380,()=>L(pts([[80,60],[960,54],[976,250],[64,254]]),C.dred,{news:1,no:.4})+L(scrapD(110,190,400,110,4),C.red,{news:1,no:.35})+L(scrapD(530,190,400,110,4),C.red,{news:1,no:.35})+L(pts([[20,140],[110,126],[124,330],[24,334]]),C.dred,{dots:.2})+L(pts([[930,126],[1020,140],[1014,334],[916,330]]),C.dred,{dots:.2})];
S.wifi=[360,280,()=>{const a=(r,w)=>`M${180-r*.72} ${240-r*.7}A${r} ${r} 0 0 1 ${180+r*.72} ${240-r*.7}`;return [[210,0],[142,0],[74,0]].map(([r])=>`<g filter="url(#c1)"><path d="${a(r)}" fill="none" stroke="${C.blue}" stroke-width="34"/></g>`).join('')+L(ell(180,232,26,26,9,1),C.red)}];
S.hand=[260,360,()=>L(pts([[96,20],[126,14],[142,34],[146,150],[212,162],[232,196],[222,276],[190,330],[96,330],[36,222],[52,198],[92,226]]),C.skin[0],{f:'c2',in:line('M146 152l2 46M180 158l2 40',5,'#a9774f')})+L(scrapD(86,318,120,34,3),C.ink)];
S.grab=[520,260,()=>L(pts([[230,70],[508,50],[512,206],[236,196]]),C.blue,{news:1,no:.55})+L(pts([[240,60],[242,206],[150,214],[60,190],[52,160],[104,158],[28,134],[24,106],[104,116],[40,76],[62,50],[140,84],[150,44],[186,42]]),C.skin[1],{f:'c2'})];
S.grab0=[520,260,()=>L(pts([[230,70],[508,50],[512,206],[236,196]]),C.red,{news:1,no:.55})+L(pts([[240,60],[242,206],[150,214],[60,190],[52,160],[104,158],[28,134],[24,106],[104,116],[40,76],[62,50],[140,84],[150,44],[186,42]]),C.skin[2],{f:'c2'})];
S.sc1=[420,420,()=>L(pts([[36,24],[60,18],[250,236],[222,262]]),'#cfd3d6',{dots:.2,f:'c2'})+L(`M236 236L300 250L372 300L386 356L340 392L282 372L244 306Z M276 296L294 344L334 358L348 336L320 296Z`,C.red,{f:'c2'})];
// ---- clock / tokens ----
S.clock=[520,520,()=>L(ell(260,260,236,236,26,3),C.red,{f:'c2'})+L(ell(260,260,196,196,24,3),C.paper,{news:2,no:.35})+[...Array(12)].map((_,i)=>`<path d="M255 84h10v${i%3?18:34}h-10z" fill="${C.ink}" transform="rotate(${i*30} 260 260)"/>`).join('')];
S.chand=[60,220,()=>L(pts([[22,206],[26,40],[30,12],[36,40],[40,206]]),C.ink)+L(ell(31,196,17,17,9,1),C.gold,{f:'c0'})];
for(const [n,c] of [[200,'#2f8f5b'],[400,C.blue],[600,'#6b35a3']])S['c'+n]=[300,300,()=>L(burst(150,150,138,118,16),C.gold,{dots:.2,f:'c2'})+L(ell(150,150,96,96,18,2),c)+T(150,182,n,86,'#fff','Lalezar')];
const T=(x,y,t,s,c,f='Lalezar',a='')=>`<text x="${x}" y="${y}" font-family="${f}" font-size="${s}" fill="${c}" text-anchor="middle" ${a}>${t}</text>`;
S.skull=[360,380,()=>L(pts([[180,20],[270,38],[336,110],[334,200],[290,248],[284,330],[80,330],[72,248],[26,200],[24,110],[92,38]]),C.paper,{news:2,no:.5,f:'c2'})+L(ell(112,158,44,50,11,2),C.ink,{f:'c0'})+L(ell(248,158,44,50,11,2),C.ink,{f:'c0'})+`<path d="M180 206l22 42h-44z" fill="${C.ink}"/><circle cx="116" cy="162" r="13" fill="${C.red}"/><circle cx="244" cy="162" r="13" fill="${C.red}"/>`+line('M108 284h146M130 262v44M164 262v44M198 262v44M232 262v44',8)];
S.gift=[360,300,()=>L(scrapD(30,20,300,262,4),C.gold,{dots:.25,f:'c2'})+L(scrapD(150,16,62,268,3),C.red)];
S.lid=[420,220,()=>L(ell(150,64,62,36,11,2),C.red)+L(ell(272,64,62,36,11,2),C.red)+L(ell(210,76,24,24,8,1),C.dred,{f:'c0'})+L(scrapD(20,92,380,96,4),C.gold,{news:1,no:.3,f:'c2'})+L(scrapD(178,90,66,100,2),C.red)];
S.star=[380,380,()=>L(burst(190,196,178,80,5),C.gold,{dots:.3,f:'c2'})+T(190,236,'800',104,C.ink)];
S.x15=[320,260,()=>L(scrapD(24,24,272,208,8),'#6b35a3',{f:'c2',dots:.2})+T(160,168,'1.5×',118,'#fff')];
S.vs=[460,460,()=>L(burst(230,230,218,150,15),C.gold,{dots:.2,f:'c2'})+L(burst(230,230,160,118,13),C.ink)+T(230,276,'ضد',150,'#fff','Rakkas')];
// ---- answers ----
S.mars=[260,260,()=>L(ell(130,130,108,108,20,2),'#c8452a',{dots:.25})+L(ell(96,100,26,20,9,2),'#96301b',{f:'c0'})+L(ell(168,158,34,22,10,2),'#96301b',{f:'c0'})];
S.saturn=[320,260,()=>L(ell(160,130,78,78,17,2),C.gold,{dots:.25})+`<g filter="url(#c1)" transform="rotate(-16 160 130)"><path d="M84 116C-20 140 20 176 160 172S340 140 236 116" fill="none" stroke="#8a5a2b" stroke-width="20"/></g>`];
S.jup=[260,260,()=>L(ell(130,130,112,112,20,2),'#d9a878',{in:`<path d="M24 96h212v20h-212zM20 142h220v26h-220z" fill="#9c6238"/>`})];
S.venus=[260,260,()=>L(ell(130,130,92,92,18,2),'#e9cf9a',{news:1,no:.4})];
S.tick=[260,240,()=>L(pts([[24,128],[62,92],[106,136],[206,22],[240,56],[110,212]]),'#2f8f5b',{f:'c2'})];
S.cross=[240,240,()=>L(pts([[30,62],[62,28],[118,86],[176,26],[212,60],[154,120],[212,180],[178,214],[118,154],[60,212],[28,178],[86,120]]),C.red,{f:'c2'})];
// ---- help cards ----
const card=(ic,t,c)=>[440,520,()=>L(scrapD(24,24,392,472,6),C.paper,{news:2,no:.28,f:'c2'})+L(scrapD(48,48,344,282,5),c,{dots:.18})+ic()+T(220,424,t[0],62,C.ink,'Lalezar')+(t[1]?T(220,476,t[1],42,C.red,'Lalezar'):'')];
S.h1=card(()=>L(pts([[150,140],[290,140],[276,300],[164,300]]),C.paper,{news:1})+L(scrapD(134,108,172,32,2),C.ink)+line('M192 166v108M220 166v108M248 166v108',9),['احذف إجابة'],C.red);
S.h2=card(()=>L(pts([[128,96],[176,80],[206,138],[180,168],[224,226],[258,206],[306,248],[278,292],[224,296],[142,206]]),C.ink)+line('M250 100a80 80 0 0 1 64 66M246 134a46 46 0 0 1 34 36',12,'#fff'),['اتصل بصديق'],C.teal);
S.h3=card(()=>L(pts([[158,300],[150,220],[128,96],[162,86],[196,186],[226,84],[262,92],[250,200],[284,226],[278,300]]),C.skin[0]),['جاوب جوابين'],C.blue);
S.h4=card(()=>L(ell(220,190,116,116,20,2),C.paper)+L(ell(220,190,82,82,17,2),C.red,{f:'c0'})+L(ell(220,190,46,46,13,1),C.paper,{f:'c0'})+T(220,216,'×2',62,C.ink),['دبل يا كبير'],C.gold);
// ---- category cards ----
const cat=(ic,t,tm)=>[320,400,()=>L(scrapD(20,20,280,360,5),tm?C.blue:C.red,{news:1,no:.35,f:'c2'})+L(scrapD(42,44,236,214,4),C.paper,{news:2,no:.25})+ic()+t.map((w,i)=>T(160,(t.length>1?304:324)+i*46,w,46,'#fff')).join('')];
S.k0=cat(()=>L(pts([[108,70],[212,70],[202,150],[178,178],[182,214],[210,234],[110,234],[138,214],[142,178],[118,150]]),C.gold,{dots:.25})+line('M106 90c-40 0-30 56 14 58M214 90c40 0 30 56-14 58',11,C.gold),['كأس العالم'],0);
S.k1=cat(()=>L(pts([[72,90],[130,72],[190,92],[248,72],[248,214],[190,234],[130,214],[72,232]]),'#8fbf9a')+line('M130 76v136M190 94v136',5)+L(pts([[150,176],[124,128],[142,98],[172,98],[190,128]]),C.red),['الألغاز','الجغرافية'],0);
S.k2=cat(()=>L(pts([[108,150],[112,92],[160,66],[208,92],[212,150],[250,196],[222,200],[230,238],[196,204],[180,242],[160,206],[140,242],[124,204],[90,238],[98,200],[70,196]]),'#b0478a',{dots:.2})+`<circle cx="142" cy="126" r="13" fill="#fff"/><circle cx="180" cy="126" r="13" fill="#fff"/><circle cx="144" cy="128" r="6"/><circle cx="178" cy="128" r="6"/>`,['كائنات البحر'],0);
S.k3=cat(()=>L(pts([[160,64],[208,82],[224,128],[196,168],[188,196],[132,196],[124,168],[96,128],[112,82]]),C.gold,{dots:.2})+L(scrapD(134,198,52,36,2),C.ink)+line('M146 188l-8 -52l22 16l22 -16l-8 52',5),['اختراعات','ومخترعون'],1);
S.k4=cat(()=>L(pts([[108,74],[214,70],[206,196],[116,198]]),C.ink)+L(scrapD(110,160,100,24,2),C.red,{f:'c0'})+L(ell(160,206,98,18,14,2),C.ink),['فوازير'],1);
S.k5=cat(()=>L(ell(160,176,102,56,18,2),'#dfe6ea')+L(ell(160,160,72,38,14,3),'#e2b04a',{dots:.25})+L(ell(136,148,20,15,8,2),'#8a4b24',{f:'c0'})+L(ell(178,152,22,16,8,2),'#8a4b24',{f:'c0'})+L(ell(160,134,12,10,7,1),'#3f8f4b',{f:'c0'}),['أكل عربي'],1);
S.trophy=[460,560,()=>line('M110 120c-110 0-80 160 30 160M350 120c110 0 80 160-30 160',34,C.gold)+L(pts([[90,50],[370,46],[348,250],[290,330],[172,330],[114,250]]),C.gold,{dots:.25,f:'c2'})+L(pts([[196,326],[266,326],[276,420],[186,420]]),'#c98712')+L(scrapD(120,410,222,92,5),C.ink,{f:'c2'})+L(burst(230,180,74,34,5),C.red)];
// ---- confetti / tape ----
['paper','red','blue','gold'].forEach((c,i)=>S['cf'+i]=[70,70,()=>L(i%2?pts([[12,14],[56,22],[30,56]]):scrapD(14,16,40,34,4),C[c],{news:1,no:.5,f:'c0'})]);
S.tape=[240,80,()=>`<path d="${scrapD(8,14,224,50,5)}" fill="#e9d79a" opacity=".82"/>`];
S.ring=[260,260,()=>`<g filter="url(#c1)"><path d="${ell(130,130,96,90,18,4)}" fill="none" stroke="${C.red}" stroke-width="17"/></g>`];
S.arrow=[300,220,()=>L(pts([[284,70],[120,64],[124,22],[18,104],[126,190],[122,146],[284,150]]),C.red,{f:'c2'})];
// ---- sheets (scene backgrounds) ----
const sheet=(fill,o)=>[1240,2080,()=>L(scrapD(30,30,1180,2020,13),fill,{f:'c3',...o})];
S.bg_news=sheet('#efe5cd',{news:3,no:.55});S.bg_gold=sheet('#e7a51d',{news:3,no:.16,dots:.1});S.bg_ink=sheet('#1d1714',{});S.bg_teal=sheet('#1f7a74',{news:3,no:.22});S.bg_red=sheet('#b3121d',{news:3,no:.24});S.bg_blue=sheet('#1c4fa3',{news:3,no:.24});S.bg_cream=sheet('#f2e8d2',{news:3,no:.2});
S.half0=[640,2080,()=>L(scrapD(30,30,580,2020,13),'#b3121d',{f:'c3',news:3,no:.24})];S.half1=[640,2080,()=>L(scrapD(30,30,580,2020,13),'#1c4fa3',{f:'c3',news:3,no:.24})];
// ---- text scraps ----  [text, font, size, colour, paper, newsprint?]
const W={t_ajel:['عاجل!','Rakkas',190,'#fff',C.red],t_sahra:['سهرتكم الليلة','Lalezar',120,C.ink,C.paper],
t_1:['١','Rakkas',190,'#fff',C.red],t_shab:['شبّكوا الموبايل','Lalezar',132,C.ink,C.paper],t_ontv:['على التلفزيون','Rakkas',160,'#fff',C.red],t_wifi:['نفس الواي فاي','Lalezar',88,'#fff',C.blue],t_btn:['عرض على التلفاز','Lalezar',88,C.ink,C.gold],
t_team0:['فريق الصقور','Lalezar',104,'#fff',C.dred],t_team1:['فريق النسور','Lalezar',104,'#fff',C.dblue],t_2:['٢','Rakkas',190,'#fff',C.ink],t_3cat:['٣ فئات لكل فريق','Lalezar',120,C.ink,C.paper],
t_3:['٣','Rakkas',190,'#fff',C.red],t_36:['٣٦ سؤال','Rakkas',150,'#fff',C.ink],t_pick:['اختاروا سؤال','Lalezar',124,C.ink,C.paper],
t_30:['٣٠ ثانية','Rakkas',140,'#fff',C.red],t_q1:['ما هو الكوكب','Lalezar',118,C.ink,C.paper],t_q2:['الأحمر؟','Rakkas',170,'#fff',C.red],a0:['المشتري','Lalezar',76,C.ink,C.paper],a1:['المريخ','Lalezar',76,C.ink,C.paper],a2:['زحل','Lalezar',76,C.ink,C.paper],a3:['الزهرة','Lalezar',76,C.ink,C.paper],
t_p4:['+400','Lalezar',190,'#fff','#2f8f5b'],t_p2:['+200','Lalezar',190,'#fff','#2f8f5b'],t_p6:['+600','Lalezar',190,'#fff','#2f8f5b'],t_wrong:['غلط؟','Rakkas',170,'#fff',C.ink],t_time:['خلص الوقت؟','Lalezar',120,C.ink,C.gold],t_10:['١٠ ثواني','Rakkas',150,'#fff',C.red],t_steal:['اسرقوا النقاط!','Lalezar',140,C.ink,C.paper],
t_help:['وسائل المساعدة','Rakkas',140,'#fff',C.red],t_once:['كل وسيلة مرة وحدة!','Lalezar',78,C.ink,C.paper],t_warn:['انتبهوا!','Rakkas',190,'#fff',C.red],t_trap:['سؤال فخ','Lalezar',110,'#fff',C.ink],t_m4:['-400','Lalezar',150,'#fff',C.red],t_gift:['هدية','Lalezar',84,C.ink,C.paper],t_mult:['نقاط أكثر','Lalezar',84,C.ink,C.paper],t_gold:['سؤال ذهبي','Lalezar',84,C.ink,C.paper],
t_most:['أكثر نقاط','Lalezar',130,C.ink,C.paper],t_wins:['هو الوحش!','Rakkas',210,'#fff',C.red],t_name:['من الوحش','BouyaMessy',250,C.red,C.paper],
t_ios:['App Store','Lalezar',72,'#fff',C.ink],t_and:['Google Play','Lalezar',72,'#fff',C.ink],t_web:['mnalwahsh.com','Lalezar',96,C.ink,C.gold],t_ig:['@mnalwahsh','Lalezar',92,'#fff',C.red],t_igl:['تابعونا على إنستغرام','Lalezar',62,C.ink,C.paper],t_free:['حمّلوها والعبوا الليلة','Lalezar',92,C.ink,C.paper],
s0:['0','Lalezar',120,'#fff',C.dred],s1:['0','Lalezar',120,'#fff',C.dblue]};
function text([t,f,s,c,bg]){const x=document.createElement('canvas').getContext('2d');x.font=`${s}px ${f}`;const m=x.measureText(t);const w=m.width+s*.62,asc=Math.max(m.actualBoundingBoxAscent,s*.5),des=Math.max(m.actualBoundingBoxDescent,s*.1),h=asc+des+s*.42;const p=26;
 return [w+p*2,h+p*2,()=>L(scrapD(p,p,w,h,Math.min(9,s*.06)),bg,{f:'c2',news:bg==C.paper?2:0,no:.22,dots:bg==C.paper?0:.1})+T(p+w/2,p+s*.21+asc,t,s,c,f,!/[\u0600-\u06ff]/.test(t)?'direction="ltr"':'direction="rtl"')]}
