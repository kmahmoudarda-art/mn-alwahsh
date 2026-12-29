const {chromium}=require('playwright'),fs=require('fs'),{spawn}=require('child_process');
// node render.js stills 1,2,3 | node render.js video from to out fps
const [,,mode,...a]=process.argv;
(async()=>{fs.writeFileSync('data.js','const TL='+fs.readFileSync('tl.json')+';const M='+fs.readFileSync('sp/m.json'));
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));p.on('requestfailed',r=>console.log('MISS',r.url()));
await p.goto('file://'+__dirname+'/render.html');await p.evaluate(async()=>{await Promise.all([...document.images].map(i=>i.decode().catch(()=>0)));for(const f of['400 20px Rakkas','700 20px Amiri','900 20px Cairo'])await document.fonts.load(f,'من')});
if(mode=='meta'){fs.writeFileSync('fx.json',JSON.stringify(await p.evaluate(()=>({fx:FX,hot:HOT,scenes,dur:DUR}))))}
if(mode=='stills'){for(const t of a[0].split(',')){await p.evaluate(t=>seek(t),+t);await p.screenshot({path:`st/${(+t).toFixed(1).padStart(5,'0')}.jpg`,type:'jpeg',quality:80})}}
if(mode=='video'){const [f,t,out,fps]=[+a[0],+a[1],a[2],+a[3]];const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-framerate',fps,'-i','-','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p',out],{stdio:['pipe','inherit','inherit']});
 for(let i=f;i<t;i++){await p.evaluate(t=>seek(t),i/fps);const buf=await p.screenshot({type:'jpeg',quality:92});if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r))}ff.stdin.end();await new Promise(r=>ff.on('close',r))}
await b.close()})()
