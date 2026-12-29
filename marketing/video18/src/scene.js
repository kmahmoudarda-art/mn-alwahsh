// The whole film as one deterministic GSAP timeline: seek(t) draws any moment. Used by both the MP4 render and the interactive page.
const stage=document.getElementById('stage'),FX=[],LN=TL.lines,DUR=TL.dur;
const at=(l,i=0)=>LN[l].w[i][0],end=l=>LN[l].e;const fx=(t,n,v=1)=>FX.push([+t.toFixed(3),n,v]);
const tl=gsap.timeline({paused:true}),cam=gsap.timeline({paused:true});tl.to({},{duration:DUR},0);cam.to({},{duration:DUR},0);
let sid=0;const boils=[];
function mk(par,x,y,z){const w=document.createElement('div');w.className='w';if(z!=null)w.style.zIndex=z;par.appendChild(w);gsap.set(w,{x,y});return w}
function sp(par,n,x,y,s=1,r=0,o={}){const w=mk(par,x,y,o.z);const i=new Image();i.src=A(n);i.dataset.n=n;const m=M[n]||o.m;i.width=m[0];i.height=m[1];const ox=o.ox??.5,oy=o.oy??.5;i.style.cssText=`position:absolute;left:${-m[0]*ox}px;top:${-m[1]*oy}px;transform-origin:${ox*100}% ${oy*100}%;`+(o.flip?'scale:-1 1;':'');w.appendChild(i);gsap.set(w,{scale:s,rotation:r});w._s=s;w._r=r;if(o.b!==0)boils.push([i,sid++,o.b??1]);w._i=i;return w}
const box=(par,x,y,s=1,z)=>{const w=mk(par,x,y,z);gsap.set(w,{scale:s});w._s=s;w._r=0;return w};
// moves
const slap=(e,t,o={})=>{const s=e._s,r=e._r;tl.set(e,{autoAlpha:0},0);tl.fromTo(e,{autoAlpha:1,scale:s*(o.k||1.75),rotation:r+(o.r??14)},{scale:s,rotation:r,duration:.22,ease:'power3.in',immediateRender:false},t-.1);tl.to(e,{scale:s*1.07,duration:.07,yoyo:true,repeat:1},t+.12);if(o.fx!==0)fx(t+.1,o.fx||'slap',o.v||.8);if(o.sh)shake(e._cam,t+.1,o.sh)};
const pop=(e,t,o={})=>{const s=e._s;tl.set(e,{autoAlpha:0},0);tl.fromTo(e,{autoAlpha:1,scale:0,rotation:e._r-25},{scale:s,rotation:e._r,duration:.42,ease:'back.out(2.2)',immediateRender:false},t);if(o.fx!==0)fx(t,o.fx||'pop',o.v||.8)};
const fly=(e,t,dx,dy,o={})=>{tl.set(e,{autoAlpha:0},0);tl.fromTo(e,{autoAlpha:1,x:`+=${dx}`,y:`+=${dy}`,rotation:e._r+(o.r??-18)},{x:gsap.getProperty(e,'x'),y:gsap.getProperty(e,'y'),rotation:e._r,duration:o.d||.5,ease:o.ease||'back.out(1.3)',immediateRender:false},t);if(o.fx!==0)fx(t,o.fx||'whoosh',o.v||.6)};
const off=(e,t,dx,dy,o={})=>{tl.to(e,{x:`+=${dx}`,y:`+=${dy}`,rotation:`+=${o.r??25}`,duration:o.d||.45,ease:'power2.in'},t);tl.set(e,{autoAlpha:0},t+(o.d||.45));if(o.fx!==0)fx(t,'whoosh',.45)};
const hop=(e,t,n=2,h=40,d=.2)=>tl.to(e,{y:`-=${h}`,duration:d,ease:'power2.out',yoyo:true,repeat:n*2-1},t);
const wob=(e,t,n=3,a=6,d=.12)=>tl.to(e,{rotation:`+=${a}`,duration:d,yoyo:true,repeat:n*2-1,ease:'sine.inOut'},t);
const shake=(c,t,a=12)=>{if(!c)return;for(let i=0;i<5;i++)cam.to(c,{x:(i%2?1:-1)*a*(1-i/5),y:(i%3?-1:1)*a*.6*(1-i/5),duration:.045},t+i*.045);cam.to(c,{x:0,y:0,duration:.05},t+.23)};
let zi=1;const scenes=[];
function scene(bg,t0,t1,dir,push=1.05){const root=document.createElement('div');root.className='sc';root.style.zIndex=zi++;stage.appendChild(root);const c=document.createElement('div');c.className='cam';root.appendChild(c);
 if(bg)sp(c,bg,540,960,1,0,{b:0});const go=box(c,0,0);tl.set(root,{autoAlpha:0},0);
 if(t0>0){const v={u:[0,2060],d:[0,-2060],l:[-1240,120],r:[1240,120]}[dir];tl.fromTo(root,{autoAlpha:1,x:v[0],y:v[1],rotation:dir=='l'?-9:dir=='r'?9:4},{x:0,y:0,rotation:0,duration:.55,ease:'power3.out',immediateRender:false},t0-.3);fx(t0-.32,'rip',.8)}else tl.set(root,{autoAlpha:1},0);
 tl.set(root,{autoAlpha:0},t1+.32);cam.fromTo(c,{scale:1},{scale:push,duration:t1-t0+.6,ease:'none'},Math.max(0,t0-.3));scenes.push([t0,t1]);
 return Object.assign((n,x,y,s,r,o)=>{const e=sp(c,n,x,y,s,r,o);e._cam=c;return e},{c,root,box:(x,y,s,z)=>{const e=box(c,x,y,s,z);e._cam=c;return e}})}
const mouthOn=(o,sh,line)=>LN[line].w.forEach(([a,d])=>{const n=Math.max(1,Math.round(d/.17));for(let i=0;i<n;i++){const t=a+i*d/n;tl.set(o,{autoAlpha:1},t).set(sh,{autoAlpha:0},t).set(o,{autoAlpha:0},t+d/n*.62).set(sh,{autoAlpha:1},t+d/n*.62)}});
function monster(S,x,y,s,z){const g=S.box(x,y,s,z);const al=sp(g,'m_arm',-205,60,1,24,{oy:.08}),ar=sp(g,'m_arm',205,60,1,-24,{oy:.08,flip:1});const b=sp(g,'m_body',0,0,1);const p1=sp(g,'m_pupil',-78,-66,1.05),p2=sp(g,'m_pupil',92,-62,.85);const sh=sp(g,'m_shut',0,62,.9),op=sp(g,'m_open',0,74,.9);tl.set(op,{autoAlpha:0},0);
 return Object.assign(g,{al,ar,op,sh,look:(t,dx,dy)=>tl.to([p1,p2],{x:i=>[-78,92][i]+dx,y:i=>[-66,-62][i]+dy,duration:.12},t),talk:l=>mouthOn(op,sh,l),
 roar:(t,d)=>{tl.set(op,{autoAlpha:1},t).set(sh,{autoAlpha:0},t);tl.set(op,{autoAlpha:0},t+d).set(sh,{autoAlpha:1},t+d)},
 wave:(t,n=4)=>{tl.to(al,{rotation:150,duration:.25,ease:'back.out(1.6)'},t);tl.to(al,{rotation:118,duration:.16,yoyo:true,repeat:n*2-1},t+.25)},arms:(t,a=150)=>{tl.to(al,{rotation:a,duration:.25,ease:'back.out(1.6)'},t);tl.to(ar,{rotation:-a,duration:.25,ease:'back.out(1.6)'},t)}})}
function man(S,k,x,y,s,z){const g=S.box(x,y,s,z),t=+k[0];const a1=sp(g,'arm'+t,-92,60,1,-150,{oy:.9}),a2=sp(g,'arm'+t,92,60,1,150,{oy:.9});sp(g,'p'+k,0,0,1);
 return Object.assign(g,{cheer:(t0,n=3)=>{tl.to(a1,{rotation:-22,duration:.2,ease:'back.out(2)'},t0);tl.to(a2,{rotation:22,duration:.2,ease:'back.out(2)'},t0);tl.to([a1,a2],{rotation:i=>i?38:-38,duration:.14,yoyo:true,repeat:n*2-1},t0+.2);hop(g,t0,n,46*s,.17)},drop:t0=>tl.to([a1,a2],{rotation:i=>i?150:-150,duration:.25},t0),shock:t0=>{tl.to([a1,a2],{rotation:i=>i?8:-8,duration:.15},t0);wob(g,t0,4,5,.06)}})}
function confetti(S,t,n,x,y,z=60){let r=n*7+3;const R=()=>{r=(r*16807)%2147483647;return r/2147483647};for(let i=0;i<n;i++){const e=S('cf'+i%4,x,y,.7+R()*.7,R()*360,{z,b:0});tl.set(e,{autoAlpha:0},0).set(e,{autoAlpha:1},t);const dx=(R()-.5)*1100,up=300+R()*620,d=1.5+R()*.9;tl.to(e,{x:x+dx,duration:d,ease:'power1.out'},t);tl.to(e,{y:y-up,duration:d*.34,ease:'power2.out'},t);tl.to(e,{y:2050,duration:d*.85,ease:'power1.in'},t+d*.34);tl.to(e,{rotation:`+=${(R()-.5)*1400}`,duration:d*1.2,ease:'none'},t)}fx(t,'confetti',.7)}
const tap=(S,x,y,t,out=true,z=80)=>{const h=S('hand',x+30,y+20,.85,-14,{ox:.45,oy:.05,z});fly(h,t-.5,420,620,{r:20,d:.42,ease:'power2.out'});tl.to(h,{scale:.72,duration:.08,yoyo:true,repeat:1},t);const r=S('ring',x,y,.9,0,{z:z-1});tl.set(r,{autoAlpha:0},0).fromTo(r,{autoAlpha:1,scale:.3},{scale:1.35,autoAlpha:0,duration:.5,immediateRender:false},t);fx(t,'tap');if(out)off(h,t+.35,300,700,{fx:0});return h};
const screen=(S,img,x,y,w,h,z)=>{const e=S.box(x,y,1,z);const d=document.createElement('div');d.style.cssText=`position:absolute;left:${-w/2}px;top:${-h/2}px;width:${w}px;height:${h}px;background:#0c0808 ${img?`url(${A(img)}) center/cover`:''}`;e.appendChild(d);return e};
const HOT=[];// interactive stops: [time,id]

// 1 ── front page, scissors, monster
{const T=at('monster1'),t1=at('tv1')-.35,S=scene('bg_ink',0,t1,'u',1.05);
 const m=monster(S,540,1010,1.32);m._s=1.32;const cut=at('hook',3)-.12;
 m.look(cut+.3,-14,0);m.look(cut+.7,16,4);m.look(T,0,8);m.talk('monster1');m.arms(at('monster1',1),140);hop(m,at('monster1',1),1,60,.14);m.look(at('monster1',2),-14,6);m.look(at('monster1',4),14,6);shake(S.c,at('monster1',1)+.28,16);fx(at('monster1',1)+.26,'boom',.9);
 const nm=S('t_name',540,350,.8,-4,{z:20});slap(nm,at('hook',4)+.05,{sh:14,fx:'boom'});
 for(const h of [0,1]){const g=S.box(0,0,1,30);const c=document.createElement('div');c.style.cssText=`position:absolute;left:-60px;top:-60px;width:1200px;height:2060px;clip-path:polygon(${h?'0 1046px,300px 1020px,640px 1052px,900px 1024px,1200px 1050px,1200px 2060px,0 2060px':'0 0,1200px 0,1200px 1050px,900px 1024px,640px 1052px,300px 1020px,0 1046px'})`;g.appendChild(c);const K=box(c,60,60);
  sp(K,'bg_news',540,960,1.02,0,{b:0});const mh=document.createElement('div');mh.className='mast';mh.innerHTML='<b>جريدة الوحش</b><span>عدد خاص • سهرة الليلة • فريق ضد فريق</span>';K.appendChild(mh);
  const a=sp(K,'t_ajel',540,745,1.45,-5);tl.fromTo(a,{scale:1.62},{scale:1.45,duration:.18,ease:'power3.in'},.12);const b=sp(K,'t_sahra',540,1290,1.35,3);slap(b,at('hook',1),{fx:h?0:'slap'});const kk=sp(K,'skull',800,1590,.85,12);pop(kk,at('hook',2),{fx:h?0:'pop'});const k2=sp(K,'star',250,1590,.8,-12);pop(k2,at('hook',2)+.12,{fx:0});
  tl.to(g,{y:h?1900:-1700,x:h?120:-160,rotation:h?16:-13,duration:.62,ease:'power2.in'},cut);tl.set(g,{autoAlpha:0},cut+.64)}
 fx(cut-.02,'rip',1);
 const sx=S.box(1330,985,1,40),up=sp(sx,'sc1',0,0,.95,-52,{ox:.6,oy:.63,b:0}),dn=sp(sx,'sc1',0,0,.95,-38,{ox:.4,oy:.63,flip:1,b:0});
 // two mirrored blades, opening and closing while they travel along the cut
 const st=cut-1.05;tl.set(sx,{autoAlpha:0},0).set(sx,{autoAlpha:1},st);tl.to(sx,{x:-420,duration:1.12,ease:'none'},st);gsap.set(up,{rotation:-68});gsap.set(dn,{rotation:-22});
 for(let i=0;i<4;i++){const q=st+i*.28;tl.to(up,{rotation:-48,duration:.12},q).to(up,{rotation:-68,duration:.12},q+.14);tl.to(dn,{rotation:-42,duration:.12},q).to(dn,{rotation:-22,duration:.12},q+.14);fx(q+.08,'snip',.9)}
}
// 2 ── phone to TV
{const t0=LN.tv1.s-.1,t1=at('team1')-.4,S=scene('bg_teal',t0,t1,'r');
 const n=S('t_1',930,262,.66,6),a=S('t_shab',470,240,.86,-3),b=S('t_ontv',500,420,.84,2,{z:9});slap(n,at('tv1'));slap(a,at('tv1',2));slap(b,at('tv1',4),{sh:12});
 const tv=S.box(540,860,1,5);const off0=screen(S,null,540,860,900,560,4);off0.remove();
 const scr=document.createElement('div');scr.className='tvs';scr.innerHTML=`<i></i><img src="${A('tv_0_home')}">`;tv.appendChild(scr);sp(tv,'tv',0,0,1,0,{b:.4});fly(tv,at('tv1')+.15,0,-1200,{r:8,d:.6});
 const im=scr.querySelector('img');const on=at('tv2',10)+.45;tl.set(im,{autoAlpha:0},0);tl.fromTo(im,{autoAlpha:1,scaleY:.01,scaleX:.6},{scaleY:1,scaleX:1,duration:.28,ease:'power2.out',immediateRender:false},on);fx(on,'tvon',.9);wob(tv,on,2,2,.07);
 const ph=S.box(230,1330,.68,8);const ps=document.createElement('div');ps.className='phs';ps.innerHTML=`<img src="${A('ph_home')}">`;ph.appendChild(ps);sp(ph,'phone',0,0,1,0,{b:.4});ph._r=-5;gsap.set(ph,{rotation:-5});fly(ph,at('tv1',3),-700,200,{r:-40});
 const wf=S('wifi',650,1330,.95,0,{z:7});pop(wf,at('tv2',3));for(let i=0;i<5;i++)tl.to(wf,{scale:1.06,duration:.16,yoyo:true,repeat:1},at('tv2',4)+.3+i*.36);
 const tw=S('t_wifi',720,1185,.95,-3,{z:9});slap(tw,at('tv2',3)+.1);
 const hx=230+186*.68+16,hy=1330-398*.68-10;tap(S,hx,hy,at('tv2',7),false);const big=S('t_btn',610,1420,.98,3,{z:85});slap(big,at('tv2',8),{sh:8});tl.to(big,{scale:1.08,duration:.15,yoyo:true,repeat:3},at('tv2',10));tl.to(wf,{y:'-=20',autoAlpha:0,duration:.2},at('tv2',8)-.1);
 for(let i=0;i<14;i++){const c=S('cf'+i%4,hx,hy,.8,i*50,{z:20,b:0}),q=on-.62+i*.035;tl.set(c,{autoAlpha:0},0).set(c,{autoAlpha:1},q);tl.to(c,{x:540+(i%5-2)*90,duration:.5,ease:'power1.in'},q).to(c,{y:900+(i%3)*30,duration:.5,ease:'back.in(1.6)'},q).to(c,{rotation:'+=400',duration:.5},q).set(c,{autoAlpha:0},q+.5)}
 const T=LN.tv3.s-.12,hand=S.c.lastChild;[ph,big,tw].forEach((e,i)=>off(e,T+i*.04,i==0?-700:700,200));tl.to([...S.c.children].filter(e=>e.querySelector('img')?.src==A('hand')||(e._i&&e._i.src.includes&&e._i.src==A('hand'))),{y:'+=1100',duration:.35},T);
 const co=S('couch',540,1530,1.02,0,{z:30});fly(co,T+.12,0,700,{r:0});['01','00','10','12'].forEach((k,i)=>{const p=man(S,k,190+i*233,1400+(i%2)*14,.72,25);fly(p,T+.2+i*.09,0,800,{r:0,fx:i?0:'whoosh'});p.cheer(at('tv3',3)+i*.05,2)});fx(at('tv3',4),'cheer',.7)}
// 3 ── teams
{const t0=LN.team1.s-.1,t1=at('board1')-.5,S=scene('bg_ink',t0,t1,'d',1.03);
 const R=S.box(810,960,1,2),B=S.box(270,960,1,2);sp(R,'half0',0,0,1,0,{b:0});sp(B,'half1',0,0,1,0,{b:0});const q=at('team1',3);
 fly(R,at('team1',1),1000,0,{r:6,d:.45,ease:'power3.out',fx:'rip'});fly(B,at('team1',1)+.12,-1000,0,{r:-6,d:.45,ease:'power3.out',fx:0});
 const P=[['01',930,-60],['02',690,-60],['00',810,40],['11',150,-60],['12',390,-60],['10',270,40]].map(([k,x,dy],i)=>{const p=man(S,k,x,880+dy,.86,dy>0?6:5);fly(p,q-.25+(i%3)*.1,0,1500,{r:0,fx:i<3?'pop':0});return p});
 P.slice(0,3).forEach((p,i)=>p.cheer(at('team1',4)+i*.06,1));P.slice(3).forEach((p,i)=>p.cheer(at('team1',6)+i*.06,2));
 const vs=S('vs',540,660,.98,-8,{z:20});slap(vs,at('team1',5),{k:3,sh:22,fx:'boom'});
 const h=S('t_2',930,262,.6,6,{z:9}),hh=S('t_3cat',470,262,.86,-3,{z:9});slap(h,LN.team1.s+.1);
 const n0=S('t_team0',806,1215,.78,3,{z:12}),n1=S('t_team1',274,1215,.78,-3,{z:12});slap(n0,at('team2',1));slap(n1,at('team2',2),{r:-14});
 slap(hh,at('team2',3));[0,1,2,3,4,5].forEach(i=>{const x=i<3?970-i*164:434-(i-3)*164;const c=S('k'+i,x,1400,.52,[-5,3,6][i%3],{z:14});fly(c,at('team2',6)-.2+(i%3)*.17+(i>2?.08:0),i<3?500:-500,500,{fx:i<3?'card':0,r:60})});
 P.forEach((p,i)=>p.cheer(end('team2')+.1+i*.03,2));HOT.push([end('team2')+.75,'team'])}
// 4 ── board
{const t0=LN.board1.s-.1,t1=at('q1')-.45,S=scene('bg_gold',t0,t1,'l');
 const n=S('t_3',930,262,.62,6,{z:9}),a=S('t_36',470,262,.9,-3,{z:9});slap(n,LN.board1.s+.05);slap(a,at('board1',3),{sh:12});
 const tv=S.box(540,790,1.04,5);tv._s=1.04;const scr=document.createElement('div');scr.className='tvs';scr.innerHTML=`<img src="${A('tv_4_board')}">`;tv.appendChild(scr);sp(tv,'tv',0,0,1,0,{b:.3});fly(tv,LN.board1.s-.1,0,1500,{r:-10,d:.6});
 const im=scr.querySelector('img');tl.to(im,{scale:1.28,y:-46,duration:.8,ease:'power2.inOut'},at('board1',2));
 const pk=S('t_pick',540,1190,.86,2,{z:9});slap(pk,at('board2',0));const cs=[['c200',870,2],['c400',540,4],['c600',210,6]].map(([k,x,w],i)=>{const c=S(k,x,1385,.98,[6,-4,5][i],{z:10});slap(c,at('board2',w),{k:2.4,fx:'coin'});return c});
 const T=end('board2')+.2;tap(S,540,1385,T,false);tl.to(cs[1],{scale:1.3,duration:.2,ease:'back.out(2)'},T+.05);tl.to([cs[0],cs[2]],{scale:.75,duration:.2},T+.05);HOT.push([end('board2')-.02,'pick'])}
// 5 ── question
{const t0=LN.q1.s-.1,t1=at('steal1')-.4,S=scene('bg_cream',t0,t1,'u');
 const ck=S.box(200,330,.62,6);sp(ck,'clock',0,0,1);const h=sp(ck,'chand',0,0,1,0,{oy:.87});ck._s=.62;pop(ck,LN.q1.s);tl.to(h,{rotation:360*.8,duration:at('q2')-LN.q1.s,ease:'none'},LN.q1.s+.2);
 const s=S('t_30',680,320,1.02,-3);slap(s,at('q1',1));const a=S('t_q1',560,585,1,2),b=S('t_q2',500,770,1.02,-3,{z:7});slap(a,at('q1',4));slap(b,at('q1',7),{sh:10});
 const an=[['jup','a0',800,1025,.86],['mars','a1',280,1025,.98],['saturn','a2',800,1310,.92],['venus','a3',280,1310,.98]].map(([p,l,x,y,k],i)=>{const g=S.box(x,y,1,10);sp(g,p,0,-22,k);sp(g,l,0,92,.92,[2,-3,3,-2][i]);pop(g,at('q1',6)+i*.11,{fx:'pop'});return g});
 for(let i=0;i<4;i++)fx(end('q1')+.1+i*.46,'tick',.9);wob(ck,end('q1')+.9,5,8,.07);
 const T=at('q2')+.05;tap(S,280,1000,T-.05);tl.to(an[1],{scale:1.28,y:1060,x:320,duration:.3,ease:'back.out(2)'},T+.05);[0,2,3].forEach((i,k)=>off(an[i],T+.2+k*.07,i==3?-300:500,900,{fx:k?0:1}));
 const tk=S('tick',480,900,1.0,8,{z:20});slap(tk,at('q2',1),{fx:'ding'});confetti(S,at('q2',2),26,540,1200);const p4=window.P4=S('t_p4',730,1130,.92,-8,{z:22});slap(p4,at('q2',3),{k:2.6,sh:14,fx:'coin'});
 ['00','01','02'].forEach((k,i)=>{const p=man(S,k,300+i*240,1470,.66,15);fly(p,at('q2',2)+.1+i*.08,0,700,{r:0,fx:0});p.cheer(at('q2',3)+i*.06,3)});fx(at('q2',3),'cheer',.7);HOT.push([end('q1')+1.25,'quiz'])}
// 6 ── steal
{const t0=LN.steal1.s-.1,t1=at('help1')-.4,S=scene('bg_teal',t0,t1,'r');
 const w=S('t_wrong',650,300,1.02,4),x=S('cross',230,310,.95,-8);slap(w,at('steal1',1),{fx:'buzz',sh:14});slap(x,at('steal1',1)+.12);
 const tm=S('t_time',560,520,1.02,-3),ck=S.box(160,540,.4,6);sp(ck,'clock',0,0,1);const h=sp(ck,'chand',0,0,1,0,{oy:.87});ck._s=.4;slap(tm,at('steal1',3));pop(ck,at('steal1',2));tl.to(h,{rotation:360,duration:.7,ease:'power1.in'},at('steal1',2));fx(at('steal1',4)+.2,'buzz',.7);
 const red=man(S,'01',820,1230,1.05,6);const sad=sp(red,'sad',-1,-66,1,0,{b:0});tl.set(sad,{autoAlpha:0},0).set(sad,{autoAlpha:1},at('steal2',5)+.18);fly(red,at('steal1',0)-.2,500,0,{r:0,fx:0});const coin=window.COIN=S('c400',560,1290,1.1,-6,{z:14});pop(coin,at('steal1',0));
 [w,x,tm,ck].forEach((e,i)=>off(e,LN.steal2.s-.1+i*.03,i%2?-800:800,-300,{fx:i?0:1}));
 const tt=S('t_10',540,330,1.05,-3,{z:9});slap(tt,at('steal2',3),{sh:10});const bl=man(S,'11',235,1240,1.0,7);fly(bl,at('steal2',0),-500,0,{r:0});for(let i=0;i<4;i++)fx(at('steal2',3)+.25+i*.3,'tick',.9);
 const st=S('t_steal',540,620,1.12,3,{z:20}),T=at('steal2',5);slap(st,T+.45,{sh:16,k:2.2});
 const g=S('grab',250,1330,1.05,0,{z:15,flip:1});fly(g,T-.4,-900,60,{r:0,d:.42,ease:'power2.out'});tl.to(coin,{scale:.95,duration:.08},T);fx(T,'grab',1);tl.to(g,{x:'-=560',y:'-=40',duration:.5,ease:'back.in(1.4)'},T+.16);tl.to(coin,{x:'-=325',y:845,scale:.95,rotation:-30,duration:.5,ease:'back.in(1.4)'},T+.16);tl.set(coin,{zIndex:30},T+.4);
 red.shock(T+.2);bl.cheer(T+.75,3);fx(T+.75,'laugh',.8);tl.to(coin,{y:'-=60',duration:.17,yoyo:true,repeat:5},T+.75)}
// 7 ── lifelines
{const t0=LN.help1.s-.1,t1=at('trap1')-.4,S=scene('bg_blue',t0,t1,'u');
 const h=S('t_help',540,290,1.1,-3,{z:9});slap(h,at('help1',1),{sh:10});const c=[['h1',800,690,5,2],['h2',290,760,-6,4],['h3',620,1190,3,7]].map(([k,x,y,r,w])=>{const e=S(k,x,y,1.06,r,{z:10});fly(e,at('help1',w)-.12,x>500?900:-900,300,{r:70,fx:'card',v:1});return e});
 const T=LN.help2.s+.05;[[190,650],[890,650],[190,1330]].forEach(([x,y],i)=>tl.to(c[i],{x:[880,200,880][i],y:[640,640,1330][i],scale:.68,duration:.35,ease:'back.out(1.4)'},T+i*.05));fx(T,'whoosh');
 const d=S('h4',540,985,1.6,-3,{z:20});slap(d,at('help2',4),{k:2.6,sh:20,fx:'boom'});const o=S('t_once',540,1440,1.02,2,{z:24});slap(o,end('help2')+.05);const m=monster(S,190,1300,.42,18);fly(m,at('help2',0),-400,0,{r:0,fx:0});m.look(at('help2',4),14,-10);m.arms(at('help2',5),145);hop(m,at('help2',5),2,30,.13)}
// 8 ── special cells
{const t0=LN.trap1.s-.1,t1=at('win1')-.4,S=scene('bg_ink',t0,t1,'d');
 const h=S('t_warn',540,300,1.2,-4,{z:9});slap(h,at('trap1',1),{sh:18,fx:'boom'});const k=S('skull',540,860,1.75,0,{z:8});fly(k,at('trap1',2)-.2,0,-1300,{r:30});wob(k,at('trap1',3),5,7,.09);const tr=S('t_trap',540,1240,1.1,3,{z:12});slap(tr,at('trap1',3),{sh:8});
 const m4=S('t_m4',770,1050,1.15,-10,{z:14});slap(m4,at('trap1',6),{k:2.6,sh:18,fx:'buzz'});
 const T=LN.trap2.s-.15;off(m4,T,700,300,{fx:0});tl.to(k,{x:270,y:640,scale:.92,duration:.35,ease:'back.out(1.4)'},T);tl.to(tr,{x:270,y:845,scale:.6,duration:.35,ease:'back.out(1.4)'},T);
 const gb=S.box(800,700,.88,10);gb._s=.88;const stt=sp(gb,'c200',0,-20,.7,0),bx=sp(gb,'gift',0,70,1),ld=sp(gb,'lid',0,-110,1);pop(gb,at('trap2',1)-.15);const O=at('trap2',2)-.1;HOT.push([O-.05,'gift']);wob(gb,at('trap2',1)+.05,2,7,.06);tl.to(ld,{y:-420,x:120,rotation:50,duration:.45,ease:'power2.out'},O);tl.to(ld,{y:900,x:420,autoAlpha:0,duration:.5,ease:'power1.in'},O+.45);tl.to(stt,{y:-230,scale:1.1,duration:.4,ease:'back.out(2)'},O+.02);confetti(S,O,18,800,650);const tg=S('t_gift',800,905,.86,-3,{z:15});slap(tg,at('trap2',1)+.05,{fx:0});
 const xx=S('x15',270,1140,.98,-5,{z:10}),tx=S('t_mult',270,1330,.86,3,{z:12});slap(xx,at('trap2',2));slap(tx,at('trap2',3));const sr=S('star',800,1130,1.02,6,{z:10}),ts=S('t_gold',800,1345,.86,-3,{z:12});slap(sr,at('trap2',5),{k:2.4,fx:'ding'});slap(ts,at('trap2',6),{fx:0});tl.to(sr,{rotation:'+=360',duration:.9,ease:'power2.out'},at('trap2',6))}
// 9 ── winner
{const t0=LN.win1.s-.1,t1=at('end1')-.4,S=scene('bg_gold',t0,t1,'l',1.08);
 const h=S('t_most',540,300,1.08,-3,{z:26});slap(h,at('win1',3));
 const n0=S('t_team0',800,1450,.76,2,{z:20}),n1=S('t_team1',280,1450,.76,-2,{z:20});pop(n0,LN.win1.s);pop(n1,LN.win1.s+.1);const ks=['c200','c400','c600','c400','c600','c600','c600'],stack=[];
 for(let i=0;i<7;i++)for(const s of [0,1]){if(s&&i>3)continue;const e=S(ks[(i+s)%7],s?280:800,1330-i*88,.74,(i%2?6:-7),{z:10-0+i});fly(e,at('win1',1)+i*.17+s*.07,0,-1400,{r:80,d:.32,ease:'power2.in',fx:'coin',v:.55});stack.push(e)}
 const T=at('win1',5);const bg=S('bg_ink',540,960,1,0,{z:30,b:0});tl.set(bg,{autoAlpha:0},0);tl.fromTo(bg,{autoAlpha:1,y:3000},{y:960,duration:.3,ease:'power3.out',immediateRender:false},T-.15);
 const m=monster(S,540,990,1.12,40);m._s=1.12;fly(m,T-.12,0,1500,{r:0,d:.42,fx:0});const cr=sp(m,'crown',0,-318,1.15,-6);cr._s=1.15;slap(cr,at('win1',6)+.2,{fx:'ding'});m.arms(at('win1',6),150);m.roar(at('win1',6)+.1,1.5);
 const w=S('t_wins',540,370,1.12,-4,{z:50});slap(w,at('win1',6),{k:2.6,sh:26,fx:'boom'});['01','00','02'].forEach((k,i)=>{const p=man(S,k,[160,920,540][i],[1390,1390,1520][i],.72,45);fly(p,at('win1',6)+i*.08,0,800,{r:0,fx:0});p.cheer(at('win1',6)+.5,5)});confetti(S,at('win1',6)+.15,40,540,1100,55);confetti(S,at('win1',6)+.85,30,540,1000,55);fx(at('win1',6)+.2,'cheer',1);
 const tp=S('trophy',870,870,.62,12,{z:48});pop(tp,at('win1',6)+.55,{fx:'ding'});hop(m,at('win1',6)+.5,3,40,.17)}
// 10 ── end card
{const t0=LN.end1.s-.1,S=scene('bg_news',t0,DUR+1,'u',1.02);
 const l=S('t_name',540,350,.8,-3,{z:9});slap(l,LN.end1.s+.02,{sh:14,fx:'boom'});const f=S('t_free',540,590,.98,2,{z:9});slap(f,at('end1',1));
 const a=S('t_ios',790,760,.94,-3,{z:9}),b=S('t_and',290,760,.94,3,{z:9});slap(a,at('end1',1)+.3);slap(b,at('end1',1)+.45);const w=S('t_web',540,920,1.02,-1,{z:9});slap(w,at('end1',4));const g=S('t_igl',540,1050,.86,1,{z:9}),i=S('t_ig',540,1165,1.02,-2,{z:10});slap(g,at('end1',5));slap(i,at('end1',6));
 const m=monster(S,540,1500,.74,14);fly(m,at('end1',6)-.2,0,900,{r:0});m.talk('monster2');m.wave(at('monster2'),5);m.arms(at('monster2',1)+.6,150);['01','10'].forEach((k,j)=>{const p=man(S,k,j?170:910,1500,.72,12);fly(p,at('end1',6)-.1+j*.1,0,900,{r:0,fx:0});p.cheer(at('monster2',1),7)});confetti(S,at('monster2',1),30,540,1400);fx(at('monster2',1),'cheer',.8)}
// ── captions
const cap=document.getElementById('cap');const chunks=[];for(const [id,l] of Object.entries(LN)){let c=[];l.w.forEach((w,i)=>{c.push(w);const last=i==l.w.length-1;if(last||c.length>=5&&l.w.length-i>2||/[!؟.،]$/.test(w[2])&&c.length>2&&l.w.length-i>2){chunks.push({s:c[0][0]-.06,e:last?l.e+.15:l.w[i+1][0]-.06,w:c,m:id.startsWith('monster')});c=[]}})}
let cc=-2;function caption(t){const i=chunks.findIndex(c=>t>=c.s&&t<c.e);if(i!=cc){cc=i;cap.style.display=i<0?'none':'';if(i>=0){const c0=chunks[i],k=scenes.findIndex(z=>c0.s+.1>=z[0]&&c0.s<z[1]);cap.className=c0.m?'mon':(k==0&&c0.s>3||k==7||k==8&&c0.w[0][2]=='هو')?'lite':'';cap.innerHTML=chunks[i].w.map(w=>`<span>${w[2]}</span>`).join(' ');cap.style.scale=Math.min(1,1010/cap.offsetWidth)}}if(i>=0){const el=cap.children;chunks[i].w.forEach((w,k)=>{el[k].className=t>=w[0]-.03&&(k==el.length-1||t<chunks[i].w[k+1][0]-.03)?'on':''})}}
const hash=(a,b)=>{const x=Math.sin(a*127.1+b*311.7)*43758.5453;return x-Math.floor(x)-.5};let lb=-1;
function seek(t){t=Math.max(0,Math.min(DUR,t));tl.time(Math.floor(t*15+1e-6)/15);cam.time(t);const b=Math.floor(t*7.5);if(b!=lb){lb=b;for(const [e,i,k] of boils)e.style.transform=`translate(${hash(i,b)*3.2*k}px,${hash(i+50,b)*3.2*k}px) rotate(${hash(i+99,b)*1.5*k}deg)`}caption(t)}
