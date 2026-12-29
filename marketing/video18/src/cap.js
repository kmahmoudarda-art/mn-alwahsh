const {chromium}=require('playwright');
(async()=>{
 const b=await chromium.launch();
 for(const [n,vp,dsf] of [['tv',{width:1280,height:720},2],['ph',{width:390,height:844},3]].filter(x=>x[0]==process.argv[2])){
  const c=await b.newContext({viewport:vp,deviceScaleFactor:dsf,hasTouch:n=='ph',isMobile:n=='ph',locale:'ar'});
  // read-only: never write to the live DB
  await c.route('**/*',r=>{const q=r.request();const m=q.method();
    if(!q.url().includes('127.0.0.1')&&m!='GET'&&m!='OPTIONS')return r.fulfill({status:201,contentType:'application/json',body:'[]'});r.continue()});
  await c.addInitScript(()=>localStorage.setItem('mn_tips_pref_v1','no'));
  const p=await c.newPage();let k=0;const s=async l=>{await p.waitForTimeout(1300);await p.screenshot({path:`s_${n}_${k++}_${l}.png`})};
  p.on('console',m=>m.text().startsWith('pick')&&console.log(n,m.text()));p.setDefaultTimeout(8000);p.on('requestfailed',r=>console.log('FAIL',r.url().slice(0,90)));
  try{
  await p.goto('http://127.0.0.1:5199/',{waitUntil:'domcontentloaded'});await p.waitForTimeout(4000);await s('home');
  await p.getByText('متابعة كضيف').click();await s('mode');
  await p.getByText('لعب جماعي').click();await p.waitForTimeout(500);
  await p.locator('input').first().fill('سهرة الجمعة');await p.getByText('إنشاء لعبة').click();await p.waitForTimeout(2500);await s('setup');
  await p.getByText('لا، شكراً').click().catch(()=>{});await p.waitForTimeout(700);
  const T=[['الصقور','رياضة وكرة القدم','جغرافيا وسفر','حيوانات'],['النسور','علوم واختراعات','ألغاز وتحديات','أكل']];
  const inp=p.locator('input');
  for(let t=0;t<2;t++){await inp.nth(t).fill(T[t][0]);
   for(const [g,c] of [[['رياضة وكرة القدم','كأس العالم'],['جغرافيا وسفر',''],['حيوانات','']],[['علوم واختراعات',''],['ألغاز وتحديات',''],['أكل','']]][t]){
     const r=await p.evaluate(async([g,c,t])=>{const w=m=>new Promise(r=>setTimeout(r,m));const B=()=>[...document.querySelectorAll('button')];
       const hs=()=>B().filter(b=>b.innerText.includes(g)&&/[▼▲]/.test(b.innerText));const h=hs()[t]||hs()[0];h.click();await w(400);
       const bs=B(),i=bs.indexOf(h),l=[];for(const x of bs.slice(i+1)){if(/[▼▲]/.test(x.innerText))break;l.push(x)}
       const k=l.find(x=>c&&x.innerText.includes(c)&&!x.innerText.includes('🔒'))||l.find(x=>!x.innerText.includes('🔒')&&!x.querySelector('svg.lucide-lock'));k&&k.click();await w(300);h.click();await w(200);return [g,k&&k.innerText,l.map(x=>x.innerText.split('\n').slice(0,2).join(' ')).join('|')]},[g,c,t]);
     if(n=='tv')console.log(JSON.stringify(r).slice(0,500));}}
  await p.evaluate(()=>scrollTo(0,0));await s('picked');
  await p.getByText('ابدأ اللعبة').first().click();await p.waitForTimeout(4000);await s('board');
  await p.locator('.gb-tile',{hasText:'400'}).nth(1).click();await p.waitForTimeout(1500);await s('pre');
  await p.getByText('أظهر السؤال').click();await p.waitForTimeout(3000);await s('question');
  }catch(e){console.log(n,e.message.slice(0,400));await s('err')}
  await c.close();
 }
 await b.close()})()
