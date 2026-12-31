const {chromium}=require('/home/claude/sdk/node_modules/playwright-core'),http=require('http'),fs=require('fs'),path=require('path'),{spawn}=require('child_process');
const T={'.html':'text/html','.jpg':'image/jpeg','.png':'image/png','.woff2':'font/woff2'};
const s=http.createServer((q,r)=>{let p=path.join(__dirname,decodeURI(q.url.split('?')[0]));fs.readFile(p,(e,d)=>{r.writeHead(e?404:200,{'content-type':T[path.extname(p)]||'text/plain'});r.end(d)})});
(async()=>{await new Promise(r=>s.listen(0,r));const port=s.address().port,b=await chromium.launch({executablePath:'/usr/bin/google-chrome'}),p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));p.on('requestfailed',e=>console.log('F',e.url()));p.on('response',r=>r.status()>399&&console.log(r.status(),r.url()));
await p.goto(`http://localhost:${port}/index.html`);await p.evaluate(()=>ready);
const [mode,...a]=process.argv.slice(2);
if(mode==='still'){for(const t of a){await p.evaluate(t=>render(t),+t);await p.screenshot({path:`st/${t}.jpg`,type:'jpeg',quality:88})}}
else{const [f0,f1,o]=[+a[0],+a[1],a[2]],tmp=o.replace('.mp4','.tmp.mp4');const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-vf','scale=out_range=tv:out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','18','-preset','veryfast',tmp],{stdio:['pipe','inherit','inherit']});
for(let f=f0;f<f1;f++){await p.evaluate(t=>render(t),f/30);const j=await p.screenshot({type:'jpeg',quality:92});if(!ff.stdin.write(j))await new Promise(r=>ff.stdin.once('drain',r))}ff.stdin.end();const c=await new Promise(r=>ff.on('close',r));if(c)throw Error('ff');fs.renameSync(tmp,o)}
await b.close();s.close()})();
