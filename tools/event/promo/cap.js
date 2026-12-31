const {chromium}=require('/home/claude/sdk/node_modules/playwright-core'),http=require('http'),fs=require('fs'),path=require('path');
const root='/home/claude/easy-edu/public',T={'.html':'text/html','.js':'text/javascript','.webp':'image/webp','.jpg':'image/jpeg','.png':'image/png','.mp4':'video/mp4','.json':'application/json'};
const s=http.createServer((q,r)=>{let p=path.join(root,decodeURI(q.url.split('?')[0]));if(p.endsWith('/'))p+='index.html';fs.readFile(p,(e,d)=>{r.writeHead(e?404:200,{'content-type':T[path.extname(p)]||'text/plain'});r.end(d)})}).listen(8140);
(async()=>{const b=await chromium.launch({executablePath:'/usr/bin/google-chrome'});
const p=await b.newPage({viewport:{width:390,height:844},deviceScaleFactor:2});await p.goto('http://localhost:8140/preview/2026/live2/',{waitUntil:'load',timeout:60000}).catch(()=>{});await p.waitForTimeout(1500);
for(let y=0;y<6000;y+=500){await p.evaluate(y=>scrollTo(0,y),y);await p.waitForTimeout(120)}
await p.evaluate(()=>scrollTo(0,0));await p.waitForTimeout(500);await p.screenshot({path:'home_full.png',fullPage:true});
const q=await b.newPage({viewport:{width:1280,height:800}});await q.goto('http://localhost:8140/preview/2026/live2/').catch(()=>{});await q.waitForTimeout(1500);await q.screenshot({path:'home_pc.png'});
await b.close();s.close()})();
