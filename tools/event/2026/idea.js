const $=i=>document.getElementById(i),RM=matchMedia('(prefers-reduced-motion:reduce)').matches,{L,RV}=@@DATA@@,by=k=>L.find(x=>x.k===k);
const pop=(w,x,y)=>{const e=w[w.length-1],c=e.charCodeAt(0)-44032;return(c>=0&&c<11172?c%28:/[013678LMN]/.test(e))?x:y},st=d=>d.t.slice(0,5),who=d=>d.w?(/원장$/.test(d.w)?d.w:d.w+' 강사'):'';
const HI='안녕하세요. 수원역점에 문의드립니다. ',ask=t=>window.gtag&&gtag('event','@@EV@@',{way:t});
const full=(s,d)=>(/^(토익|토스|오픽|영어|일본어|중국어|JLPT|HSK)/.test(d.n)?'':s.n+' ')+d.n;
const about=(s,d)=>{const n=full(s,d);return(d.z?`${n}(${d.d} ${st(d)})${pop(n,'을','를')}`:'HSK 준비 수업을')+' 알아보고 있습니다. 수강료와 남은 자리가 궁금합니다.'};
/* 전화상담은 매일 오전 9시부터 밤 9시까지(한국 시간) */
const KST=new Date(Date.now()+324e5);{const h=KST.getUTCHours();$('th').textContent=h>=9&&h<21?'지금 상담 중':'아침 9시부터'}
/* ---------- 문의: 문장을 복사한 뒤 채팅창을 연다 ---------- */
const copy=t=>{const o=document.createElement('textarea');o.value=t;o.readOnly=true;o.style.cssText='position:fixed;top:0;opacity:0;font-size:16px';document.body.append(o);o.select();o.setSelectionRange(0,9999);let ok=false;try{ok=document.execCommand('copy')}catch(e){}o.remove();if(!ok&&navigator.clipboard)navigator.clipboard.writeText(t).catch(()=>{})};
document.addEventListener('click',e=>{const a=e.target.closest('[data-kk],[data-tel],[data-map]');if(!a)return;if('kk'in a.dataset){copy(HI+msg());$('bh').textContent='복사했습니다. 붙여 넣으세요';ask('kakao')}else ask('tel'in a.dataset?'tel':'map')});

$('rv').innerHTML=[7664,7880,7829,6130,6567,8072].map(i=>RV.find(r=>r[0]===i)).filter(Boolean).map(r=>`<li><b>${r[1]==='t'?`토익 ${r[2]}점에서 ${r[3]}점`:(r[1]==='s'?'토익스피킹 ':'')+r[3]}</b><p>${r[5]}</p><span>${r[4]}</span></li>`).join('');

/* 위쪽 소식: news.json 을 고치면 바뀐다 */
{const g=$('nw');let i=0,hold=false;
fetch('../news.json',{cache:'no-cache'}).then(r=>r.json()).then(N0=>{const N=N0.filter(n=>n['내용']).map((n,k)=>{const a=document.createElement('a'),b=document.createElement('b'),t=document.createElement('span');a.href=/^(#|https:|tel:|\/)/.test(n['이동']||'')?n['이동']:'#top';b.textContent=n['이름'];t.textContent=n['내용'];a.append(b,t);a.classList.toggle('on',!k);return a});i=0;g.replaceChildren(...N);g.hidden=!N.length}).catch(()=>{});
g.onpointerenter=g.onfocusin=()=>hold=true;g.onpointerleave=g.onfocusout=()=>hold=false;
setInterval(()=>{const c=g.children;if(hold||c.length<2||document.hidden)return;c[i].classList.remove('on');i=(i+1)%c.length;c[i].classList.add('on')},3600)}
