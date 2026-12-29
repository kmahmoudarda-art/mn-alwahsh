const {chromium}=require('playwright'),fs=require('fs');const only=process.argv.slice(2);
(async()=>{const b=await chromium.launch();const mk=async()=>{const p=await b.newPage({viewport:{width:1300,height:2100}});p.on('pageerror',e=>console.log(e.message));await p.goto('file://'+__dirname+'/sprites.html');
 await p.evaluate(async()=>{for(const f of['Lalezar','Rakkas','Amiri','BouyaMessy','900 10px Cairo'])await document.fonts.load(f.includes(' ')?f:'20px '+f,'من')});return p};
 const p=await mk();if(!only.length){await p.evaluate(()=>{root.innerHTML='<div id=news>'+newsHTML()+'</div>'});await p.locator('#news').screenshot({path:'news.png'})}
 const uri='data:image/png;base64,'+fs.readFileSync('news.png').toString('base64');
 const names=(await p.evaluate(()=>[...Object.keys(S),...Object.keys(W)])).filter(n=>!only.length||only.includes(n));const M=fs.existsSync('sp/m.json')?JSON.parse(fs.readFileSync('sp/m.json')):{};
 let i=0;const ps=[p,await mk(),await mk(),await mk()];await Promise.all(ps.map(async p=>{while(i<names.length){const n=names[i++];M[n]=await p.evaluate(([n,u])=>show(n,u),[n,uri]);await p.locator('#s').screenshot({path:`sp/${n}.png`,omitBackground:true})}}));
 fs.writeFileSync('sp/m.json',JSON.stringify(M));await b.close();console.log(names.length)})()
