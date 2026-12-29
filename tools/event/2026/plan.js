/* 주간 시간표로 고르고 묻기: 시간표 안(plan)과 전체 개편안(home)이 함께 쓴다. 필요한 자리: #pk 과목, #pg 시간표, #pn 안내, #tk 창 */
const $=i=>document.getElementById(i),RM=matchMedia('(prefers-reduced-motion:reduce)').matches,{L,RV}=@@DATA@@,TP=@@TP@@;
const DN=[...'월화수목금토'],H0=10,H1=22,by=k=>L.find(x=>x.k===k),solo=k=>k==='ko'||k==='one',SN={jp:'일본어',cn:'중국어',ko:'한국어 외',one:'1:1 수업'};
const mm=t=>+t.slice(0,2)*60+ +t.slice(3,5),st=d=>d.t.slice(0,5),who=d=>d.w?(/원장$/.test(d.w)?d.w:d.w+' 강사'):'';
const days=d=>d.includes('~')?DN.slice(DN.indexOf(d[0]),DN.indexOf(d[2])+1).map(x=>DN.indexOf(x)):DN.map((x,i)=>d.includes(x)?i:-1).filter(i=>i>=0);
/* 받침에 맞춰 을/를을 붙인다 */
const jo=(w,x,y,m='')=>{const e=w[w.length-1],c=e.charCodeAt(0)-44032;return w+m+(c>=0&&c<11172?c%28?x:y:/[013678LMN]/.test(e)?x:y)};
const open9=()=>{const h=new Date(Date.now()+324e5).getUTCHours();return h>=9&&h<21};
function ev(w,x){window.gtag&&gtag('event','@@EV@@',{way:w,item:x||cur})}
let cur='toeic',pick=null,mine=false,G=[];

/* 겹치는 수업은 한 칸으로 묶고, 요일이 이어지면 옆으로 잇는다 */
function groups(s){const O=[];DN.forEach((_,i)=>{const T=s.dep.map((d,n)=>[d,n]).filter(([d])=>d.z&&days(d.d).includes(i)).sort((a,b)=>mm(a[0].t)-mm(b[0].t));let g=null;
 T.forEach(([d,n])=>{const a=mm(d.t),b=mm(d.t.split('~')[1]);if(g&&a<g.b){g.n.push(n);g.b=Math.max(g.b,b)}else{g={i,w:1,a,b,n:[n]};O.push(g)}})});
 const R=[];O.forEach(g=>{const p=R.find(q=>q.a===g.a&&q.b===g.b&&q.n.join()===g.n.join()&&q.i+q.w===g.i);p?p.w++:R.push(g)});return R}
const hm=m=>String(m/60|0).padStart(2,'0')+':'+String(m%60).padStart(2,'0');
function draw(anim){const s=by(cur),P=$('pb'),ph=P.clientHeight/(H1-H0),wide=P.clientWidth>640;G=groups(s);
 $('pk').querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.k===cur));document.documentElement.style.setProperty('--c',s.c);P.style.setProperty('--k',s.c);
 P.innerHTML=G.map((g,n)=>{const N=[...new Set(g.n.map(i=>s.dep[i].n))],h=(g.b-g.a)/60*ph,big=g.w>2,nm=big||wide;return`<button type="button" data-g="${n}" class="${h<(wide?58:46)?'s':''}" style="--i:${n};left:${g.i/6*100}%;width:${g.w/6*100}%;top:${(g.a/60-H0)/(H1-H0)*100}%;height:${(g.b-g.a)/60/(H1-H0)*100}%" aria-label="${s.n} ${DN[g.i]}${g.w>1?'~'+DN[g.i+g.w-1]:''}요일 ${hm(g.a)}부터, ${N.join(', ')}"><b>${big?hm(g.a)+'~'+hm(g.b):hm(g.a)}</b><span>${nm?N.join(', '):N.length+'개 반'}</span></button>`}).join('')+(solo(cur)?'<p class="em">원하는 칸을 누르면<br>1:1 수업을 물어봅니다</p>':'');
 P.classList.toggle('in',!!anim&&!RM);
 const x=s.dep.findIndex(d=>/^상담/.test(d.t));$('pn').innerHTML=x>=0?`<button type="button" data-d="${x}">HSK 준비는 시간을 상담으로 정합니다. <u>물어보기</u></button>`:'빈칸을 누르면 그 시간에 1:1 수업을 물어볼 수 있습니다.'}
$('pk').innerHTML=L.map(s=>`<button type="button" data-k="${s.k}" style="--k:${s.c}">${SN[s.k]||s.n}</button>`).join('')+'<button type="button" data-k="?" style="--k:#e6ecf4">아직 모름</button>';
$('pg').innerHTML=`<div class="dy">${DN.map(d=>`<span>${d}</span>`).join('')}</div><div class="hr">${[...Array(H1-H0)].map((_,i)=>`<span style="top:${i/(H1-H0)*100}%">${H0+i}</span>`).join('')}</div><div class="pb" id="pb"></div>`;
const choose=(k,a=true)=>{cur=k;draw(a)};
$('pk').onclick=e=>{const b=e.target.closest('button');if(!b)return;if(b.dataset.k==='?')return to({t:'?'});choose(b.dataset.k);ev('subject')};
$('pn').onclick=e=>{const b=e.target.closest('[data-d]');if(b)to({t:'d',n:+b.dataset.d,k:cur})};
$('pb').onclick=e=>{const b=e.target.closest('button');if(b){to({t:'g',n:+b.dataset.g,k:cur});return}const r=$('pb').getBoundingClientRect(),i=Math.min(5,(e.clientX-r.left)/r.width*6|0),h=Math.min(H1-1,H0+((e.clientY-r.top)/r.height*(H1-H0)|0));to({t:'e',i,h,k:cur})};

/* ---------- 고른 칸: 반을 고르고 바로 묻는다 ---------- */
const HI='안녕하세요. 수원역점에 문의드립니다. ',END=' 수강료와 남은 자리가 궁금합니다.';
const name=(s,d)=>(/^(토익|토스|오픽|영어|일본어|중국어|JLPT|HSK)/.test(d.n)?'':s.n+' ')+d.n;
function msg(){if(!pick)return HI+`${jo(by(cur).n,'을','를')} 알아보고 있습니다. 제게 맞는 반과 수강료를 안내받고 싶습니다.`;const{h,s,d}=pick;
 if(h.t==='?')return HI+'어떤 과목이 맞을지 추천받고 싶습니다. 레벨 테스트도 받아 보고 싶습니다.';
 if(h.t==='e')return HI+`${solo(s.k)&&s.k==='one'?'':s.n+' '}1:1 수업을 ${DN[h.i]}요일 ${h.h}시쯤 받고 싶습니다. 가능한지와 수강료가 궁금합니다.`;
 if(d)return HI+(d.n==='HSK 준비'?'HSK 준비 수업을':jo(name(s,d),'을','를',`(${d.d} ${st(d)})`))+' 알아보고 있습니다.'+END;
 return HI+`${s.n} ${pick.l} 수업을 알아보고 있습니다. 제 수준에 맞는 반을 추천받고 싶습니다.`+END}
const card=(d,tm)=>`<b>${d.n}${tm?' '+st(d):''}</b><span>${d.e||d.g}</span><span>${[/^상담/.test(d.t)?'시간은 상담으로 정합니다':d.d+' '+d.t,who(d)].filter(Boolean).join(', ')}${d.r?'. 다이렉트 수업':''}</span>`;
const pic=d=>TP[d.w]?`<img src="${TP[d.w]}" alt="" width="50" height="60">`:'';
function sheet(h){const s=h.k?by(h.k):null,t=$('tk');if(h.k&&h.k!==cur)choose(h.k,false);let ds=[],ti='과목 추천받기',bd='';pick={h,s,d:null};
 $('pb').querySelectorAll('.on,i').forEach(e=>e.tagName==='I'?e.remove():e.classList.remove('on'));
 if(h.t==='g'){const g=G[h.n];$('pb').children[h.n].classList.add('on');ds=g.n.map(i=>s.dep[i]);const D=[...new Set(ds.map(d=>d.d))],T=[...new Set(ds.map(st))];pick.l=`${D.length===1?(D[0]==='토'?'토요일':D[0]):DN[g.i]+(g.w>1?'~'+DN[g.i+g.w-1]:'')+'요일'} ${T.length===1?T[0]:hm(g.a)+' 이후'}`;ti=`${s.n}, ${pick.l}`}
 else if(h.t==='d'){ds=[s.dep[h.n]];ti=ds[0].n}
 else if(h.t==='e'){const i=document.createElement('i');i.style.cssText=`left:${h.i/6*100}%;width:${100/6}%;top:${(h.h-H0)/(H1-H0)*100}%;height:${100/(H1-H0)}%`;$('pb').append(i);ti=`${DN[h.i]}요일 ${h.h}시`;bd=`<p style="margin-bottom:12px">${solo(s.k)?'':'이 시간에는 정해진 반이 없습니다. '}1:1 수업은 요일과 시간을 직접 정하고, 50분 또는 80분씩 배웁니다.</p>`}
 else bd='<p style="margin-bottom:12px">상담과 레벨 테스트로 맞는 과목과 반을 추천해 드립니다.</p>';
 if(ds.length===1){pick.d=ds[0];bd=`<ul class="ch"><li><button type="button" class="one" tabindex="-1" style="cursor:default"><div>${card(ds[0])}</div>${pic(ds[0])}</button></li></ul>`}
 else if(ds.length)bd=`<ul class="ch" role="group" aria-label="반 고르기">${ds.map((d,i)=>`<li><button type="button" data-c="${i}" aria-pressed="false"><div>${card(d,ds.filter(x=>x.n===d.n).length>1)}</div>${pic(d)}</button></li>`).join('')}<li><button type="button" data-c="-1" aria-pressed="true"><div><b>아직 모르겠어요</b><span>수준에 맞는 반을 추천받습니다</span></div></button></li></ul>`;
 if(ds.some(d=>d.r))bd+='<p class="nt" style="margin:-4px 0 12px">다이렉트는 다른 지점 강사의 수업을 수원역점 강의실 화면으로 실시간으로 듣는 수업입니다.</p>';
 t.classList.remove('ok');t.style.setProperty('--k',s?s.c:'var(--line)');
 t.innerHTML=`<div class="th"><h2 id="tn">${ti}</h2><button type="button" id="tx" aria-label="닫기"><svg width="18" height="18" viewBox="0 0 18 18" stroke="currentColor" stroke-width="2.6" aria-hidden="true"><path d="m2 2 14 14M16 2 2 16"/></svg></button></div><div class="tc">${bd}<p class="ts" id="ts" aria-live="polite">이렇게 물어봅니다</p><p class="q" id="tq">${msg()}</p><div class="ac"><a class="k" data-kk href="https://pf.kakao.com/_exlxdKT/chat" target="_blank" rel="noopener"><span>카카오톡으로 묻기</span><small>복사된 질문을 붙여 넣으세요</small></a><a class="c" data-tel href="tel:0312570582">전화하기<small>${open9()?'지금 상담 중':'아침 9시부터'}</small></a></div></div>`;
 t.onclick=e=>{if(e.target===t)return history.back();const b=e.target.closest('[data-c]');if(!b)return;t.querySelectorAll('[data-c]').forEach(x=>x.setAttribute('aria-pressed',x===b));pick.d=ds[+b.dataset.c]||null;$('tq').textContent=msg();t.classList.remove('ok');$('ts').textContent='이렇게 물어봅니다'};
 $('tx').onclick=()=>history.back();if(!t.open)t.showModal();t.scrollTop=0}
$('tk').addEventListener('close',()=>{if(mine)mine=false;else if(history.state&&history.state.t)history.back()});
function apply(s){if(s&&s.t)return sheet(s);if($('tk').open){mine=true;$('tk').close()}pick=null;$('pb').querySelectorAll('.on,i').forEach(e=>e.tagName==='I'?e.remove():e.classList.remove('on'))}
const to=s=>{history.pushState(s,'');apply(s);ev('open',(s.k||'')+'.'+s.t)};if(history.state&&history.state.t)history.replaceState(null,'');addEventListener('popstate',e=>apply(e.state));

/* 카카오톡은 주소에 문장을 담아 보낼 수 없어, 문장을 복사한 뒤 채팅창을 연다 */
const copy=(t,box)=>{const o=document.createElement('textarea');o.value=t;o.readOnly=true;o.style.cssText='position:fixed;top:0;opacity:0;font-size:16px';box.append(o);o.select();o.setSelectionRange(0,9999);let ok=false;try{ok=document.execCommand('copy')}catch(e){}o.remove();if(!ok&&navigator.clipboard)navigator.clipboard.writeText(t).catch(()=>{})};
document.addEventListener('click',e=>{const a=e.target.closest('[data-kk],[data-tel],[data-map]');if(!a)return;if('kk'in a.dataset){const o=$('tk').open;copy(msg(),o?$('tk'):document.body);if(o){$('tk').classList.add('ok');$('ts').textContent='복사했습니다. 채팅창을 길게 눌러 붙여 넣으세요'}else $('bh').textContent='복사했습니다. 붙여 넣으세요';ev('kakao')}else ev('tel'in a.dataset?'tel':'map')});
$('th').textContent=open9()?'지금 상담 중':'아침 9시부터';
draw(true);let rw=innerWidth,rh=innerHeight;addEventListener('resize',()=>{if(innerWidth!==rw||innerHeight!==rh){rw=innerWidth;rh=innerHeight;draw()}});

/* 위쪽 소식: news.json 을 고치면 바뀐다 */
{const g=$('nw');let i=0,hold=false;
fetch('../news.json',{cache:'no-cache'}).then(r=>r.json()).then(A=>{const N=A.filter(n=>n['내용']).map((n,k)=>{const a=document.createElement('a'),b=document.createElement('b'),t=document.createElement('span');a.href=/^(#|https:|tel:|\/)/.test(n['이동']||'')?n['이동']:'#top';b.textContent=n['이름'];t.textContent=n['내용'];a.append(b,t);a.classList.toggle('on',!k);return a});i=0;g.replaceChildren(...N);if(!N.length){g.hidden=true;draw()}}).catch(()=>{});
g.onpointerenter=g.onfocusin=()=>hold=true;g.onpointerleave=g.onfocusout=()=>hold=false;
setInterval(()=>{const c=g.children;if(hold||c.length<2||document.hidden)return;c[i].classList.remove('on');i=(i+1)%c.length;c[i].classList.add('on')},3600)}
