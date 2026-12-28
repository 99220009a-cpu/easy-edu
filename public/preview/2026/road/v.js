/* "지금 레벨에서 목표까지" 비교 샘플: road=0 지금, 1 잇기, 2 넘기기, 3 펼치기. 내용은 모두 메인의 표(RD, CT, VO, EX, TR)를 그대로 쓴다 */
(()=>{const{$,$$,RM,SUBJ,RD,CT,VO,EX,TR,P1,B,go,openS,hush,au}=RW,box=$('r0'),sec=$('road'),NM=['지금','잇기','넘기기','펼치기'];
const cl=(x,a,b)=>Math.min(b,Math.max(a,x)),LG={e:'en',j:'ja',c:'zh'};let k='toeic',s,L,m,stop=()=>{};
/* 한 레벨의 내용 */
const per=i=>CT[k]?(CT[k][i]?`보통 ${CT[k][i]} 수업`:''):L[i][3];
const goal=i=>CT[k]?L[i][3]:'';
const exam=i=>{const x=(EX[k]||[]).filter(e=>e[1][i]).map(e=>`${e[0]} ${e[1][i]} (${e[2][i]})`);return x.length?`<p class="rve">마친 뒤 준비할 시험: ${x.join(', ')}</p>`:''};
const cls=i=>{if(P1(k))return'';const R=k==='toeic'?B[RW.cur].toeic.map(r=>r[2]):s.r.filter(r=>!r[7]||r[7]===RW.cur).map(r=>r[2]),C=(k==='toeic'?TR[RW.cur][i]:L[i][4]||[]).filter(n=>R.includes(n));
 return`<div class="rvc">${C.length?C.map(n=>`<button type="button" data-c="${i}">${n}</button>`).join(''):'<p>1:1로 배우거나, 상담에서 맞는 반을 안내해 드립니다.</p>'}</div>`};
const btn=(i,t)=>VO[k]?`<button type="button" class="rvp" data-v="${i}"><i></i><span>${t}</span><u></u></button>`:'';
const say=i=>`<q lang="${LG[VO[k][0][0][0]]}">${VO[k][i][1]}</q><p>${VO[k][i][2]}</p>`;
const note=()=>VO[k]?'<p class="rvn">모두 "주말에 뭐 했어요?"라는 같은 질문에 대한 답입니다. AI로 만든 예시 음성이며, 실제 수강생의 녹음이 아닙니다.</p>':'';
/* 듣기: 단추 아래 선이 재생한 만큼 찬다 */
function play(b){if(au._el===b)return hush();hush();au.src=`v/${VO[k][+b.dataset.v][0]}.mp3`;au._el=b;const u=b.querySelector('u');
 b._w=()=>{const on=au._el===b;b.classList.toggle('on',on);b.setAttribute('aria-pressed',on);u.style.transform=`scaleX(${on?au.currentTime/(au.duration||99):0})`};
 const tick=()=>{b._w();if(au._el===b)requestAnimationFrame(tick)};b._w();au.play().then(tick).catch(()=>{if(au._el===b)hush()})}
box.addEventListener('click',e=>{if(!V)return;const p=e.target.closest('.rvp'),c=e.target.closest('[data-c]'),q=e.target.closest('.r2t .rvq');
 if(p){play(p);const x=p.nextElementSibling;if(x?.matches('.r2t .rvq'))x.classList.add('op')}else if(q)q.classList.toggle('op');
 else if(c){const i=+c.dataset.c,n=c.textContent;openS(SUBJ.indexOf(s)).finished.then(()=>go(n,k==='toeic'?i:undefined))}});

/* 1안 잇기: '지금'과 '목표'를 손가락으로 끈다. 놓으면 가까운 레벨에 붙고, 붙는 중에도 다시 잡을 수 있다 */
const mem={};
function v1(){if(P1(k)){box.innerHTML=`<div class="r1"><div class="r1o" role="group" aria-label="${s.n} 배우는 방법">${L.map(r=>`<button type="button">${r[0]}</button>`).join('')}</div><div aria-live="polite"></div></div>`;const bs=$$('.r1o button',box),d=box.querySelector('[aria-live]'),show=i=>{bs.forEach((b,x)=>b.setAttribute('aria-pressed',x===i));d.innerHTML=`<h3>${L[i][1]}</h3><p style="margin-top:8px;max-width:32em">${L[i][2]}</p><p style="margin-top:12px"><b>${L[i][3]}</b></p>`};bs.forEach((b,i)=>b.onclick=()=>show(i));show(0);return}
 const M=mem[k]=mem[k]||(k==='toeic'?[1,2]:[0,1]);
 box.innerHTML=`<div class="r1"><p class="r1h" aria-live="polite"></p><p class="r1s"></p><div class="r1g"><div class="r1c"><svg aria-hidden="true"><path fill="none" stroke="var(--ink)" stroke-opacity=".45" stroke-width="1.5"/><path fill="none" stroke="var(--ink)" stroke-width="7" stroke-linecap="round"/>${L.map(()=>'<circle r="5.5"/>').join('')}</svg><button type="button" class="r1p a" role="slider" aria-label="지금 레벨">지금</button><button type="button" class="r1p z" role="slider" aria-label="목표 레벨">목표</button></div><div class="r1k" style="--m:${m}" aria-hidden="true">${L.map((r,i)=>`<span>${r[0]}${goal(i)?`<small>${goal(i).replace(', ','<br>')}</small>`:''}</span>`).join('')}</div></div>${VO[k]?`<div class="r1v"><div>${btn(M[0],'')}${btn(M[1],'')}</div><div class="rvq"></div></div>`:''}</div><ol class="r1l" tabindex="0" aria-label="듣는 과정"></ol>${note()}`;
 const g=box.querySelector('.r1g'),c=box.querySelector('.r1c'),[p0,p1]=c.querySelectorAll('path'),cs=[...c.querySelectorAll('circle')],ks=[...box.querySelector('.r1k').children],ol=box.querySelector('ol'),hd=box.querySelector('.r1h'),sb=box.querySelector('.r1s'),vb=$$('.rvp',box),q=box.querySelector('.rvq');
 const A={e:c.querySelector('.a'),u:M[0],v:0,t:M[0],y:25},Z={e:c.querySelector('.z'),u:M[1],v:0,t:M[1],y:-25};let W=0,H=0,raf=0,last=0,damp=30,sel=1,ra=-1,rz=-1,intro=false,alive=true;
 const X=u=>W*(u+.5)/m,Y=u=>44+(1-Math.pow(cl((u+.5)/m,0,1),1.9))*(H-88),P=(a,z)=>{let d='';for(let j=0;j<=40;j++){const u=a+(z-a)*j/40;d+=(j?'L':'M')+X(u).toFixed(1)+' '+Y(u).toFixed(1)}return d};
 const draw=()=>{p1.setAttribute('d',P(A.u,Math.max(A.u,Z.u)));for(const h of[A,Z])h.e.style.transform=`translate(${cl(X(h.u),29,W-29).toFixed(1)}px,${(Y(h.u)+h.y).toFixed(1)}px)`;head()};
 const fit=()=>{W=c.clientWidth;H=c.clientHeight;if(!W)return;p0.setAttribute('d',P(-.5,m-.5));cs.forEach((o,i)=>{o.setAttribute('cx',X(i));o.setAttribute('cy',Y(i))});draw()};
 /* 끄는 동안에는 제목만 바뀌고, 놓으면 아래 과정 목록이 바뀐다 */
 const head=()=>{const a=intro?A.t:cl(Math.round(A.u),0,m-1),z=intro?Z.t:Math.max(a,cl(Math.round(Z.u),0,m-1));if(a===ra&&z===rz)return;ra=a;rz=z;hd.innerHTML=a===z?`<b>${L[z][0]}</b> 과정 하나`:`<b>${L[a][0]}</b>에서 <b>${L[z][0]}</b>까지`;
  const o=L.map((_,i)=>per(i)).slice(a,z+1);sb.textContent=(a===z?'':`과정 ${z-a+1}개를 차례로. `)+(o[0]&&o.every(x=>x===o[0])?(a===z?'':'과정마다 ')+o[0]:'');
  [...cs].forEach((e,i)=>e.classList.toggle('on',i>=a&&i<=z));ks.forEach((e,i)=>e.classList.toggle('on',i===a||i===z))};
 const commit=()=>{const a=A.t,z=Z.t;M[0]=a;M[1]=z;[[A,0,z],[Z,a,m-1]].forEach(([h,lo,hi])=>{h.e.setAttribute('aria-valuemin',lo+1);h.e.setAttribute('aria-valuemax',hi+1);h.e.setAttribute('aria-valuenow',h.t+1);h.e.setAttribute('aria-valuetext',L[h.t][0])});
  const old=new Map([...ol.children].map(e=>[+e.dataset.i,e]));let d=0;for(const[i,e]of old)if(i<a||i>z)e.remove();
  ol.scrollLeft=0;for(let i=a;i<=z;i++)if(!old.has(i)){const e=document.createElement('li');e.dataset.i=i;e.style.setProperty('--d',d++);e.innerHTML=`<div><h3>${L[i][0]} 과정</h3><span>${per(i)}</span></div><p>${L[i][2]}</p>${exam(i)}${cls(i)}`;ol.insertBefore(e,[...ol.children].find(x=>+x.dataset.i>i)||null)}
  if(vb.length){if(vb.some(b=>b===au._el&&+b.dataset.v!==[a,z][vb.indexOf(b)]))hush();vb.forEach((b,x)=>{b.dataset.v=[a,z][x];b.querySelector('span').textContent=`${['지금','목표'][x]} ${L[[a,z][x]][0]}`;b.hidden=!x&&a===z});q.innerHTML=say([a,z][sel])}};
 const step=t=>{if(!alive)return;const dt=Math.min(.032,(t-last)/1000||.016);last=t;let mv=false;for(const h of[A,Z]){if(h.d){mv=true;continue}for(let n=0;n<4;n++){h.v+=(260*(h.t-h.u)-damp*h.v)*dt/4;h.u+=h.v*dt/4}if(Math.abs(h.t-h.u)<.002&&Math.abs(h.v)<.01){h.u=h.t;h.v=0}else mv=true}draw();raf=mv?requestAnimationFrame(step):0;if(!mv)intro=false};
 const run=()=>{if(RM){for(const h of[A,Z])if(!h.d){h.u=h.t;h.v=0}draw()}else if(!raf){last=performance.now();raf=requestAnimationFrame(step)}};
 const at=e=>(e.clientX-c.getBoundingClientRect().left)/W*m-.5;let D=null;
 g.onpointerdown=e=>{if(e.button||D)return;intro=false;const u=at(e),hit=e.target.closest('.r1p'),h=hit?(hit===A.e?A:Z):u<=A.u?A:u>=Z.u?Z:Math.abs(u-A.u)<Math.abs(u-Z.u)?A:Z;D={h,hit,id:e.pointerId,x:e.clientX,o:h.u-u,mv:false,lu:h.u,lt:e.timeStamp,v:0}};
 g.onpointermove=e=>{if(!D||e.pointerId!==D.id)return;const h=D.h;if(!D.mv){if(Math.abs(e.clientX-D.x)<6)return;D.mv=true;D.o=h.u-at(e);D.lu=h.u;D.lt=e.timeStamp;h.d=true;h.e.classList.add('dr');g.setPointerCapture(e.pointerId)}
  const lo=h===A?0:A.t,hi=h===A?Z.t:m-1,r=at(e)+D.o;h.u=r<lo?lo+(r-lo)*.2:r>hi?hi+(r-hi)*.2:r;const dt=(e.timeStamp-D.lt)/1000;if(dt>.004){D.v=.6*D.v+.4*(h.u-D.lu)/dt;D.lu=h.u;D.lt=e.timeStamp}draw()};
 const end=e=>{if(!D||e.pointerId!==D.id)return;const{h,mv,hit}=D,v=e.timeStamp-D.lt>80?0:D.v,lo=h===A?0:A.t,hi=h===A?Z.t:m-1;D=null;h.d=false;h.e.classList.remove('dr');
  if(mv){damp=24;h.v=cl(v,-12,12);h.t=cl(Math.round(h.u+(e.type==='pointerup'?v*.1:0)),lo,hi)}else if(e.type==='pointerup'&&!hit){damp=32;h.t=cl(Math.round(at(e)),lo,hi)}else return;
  sel=h===A&&A.t!==Z.t?0:1;commit();run()};
 g.onpointerup=end;g.onpointercancel=end;
 for(const h of[A,Z])h.e.onkeydown=e=>{const d={ArrowRight:1,ArrowUp:1,ArrowLeft:-1,ArrowDown:-1}[e.key],lo=h===A?0:A.t,hi=h===A?Z.t:m-1,n=e.key==='Home'?lo:e.key==='End'?hi:d?cl(h.t+d,lo,hi):null;if(n===null)return;e.preventDefault();h.t=h.u=n;h.v=0;sel=h===A&&A.t!==Z.t?0:1;commit();draw()};
 vb.forEach((b,x)=>b.addEventListener('click',()=>{sel=x;q.innerHTML=say([A.t,Z.t][x])}));
 const ro=new ResizeObserver(fit);ro.observe(c);fit();commit();
 /* 처음 보일 때 한 번, 지금에서 목표까지 길이 이어진다 */
 let io;if(!RM&&!v1.seen){intro=true;Z.u=A.u;draw();io=new IntersectionObserver(x=>{if(x[0].isIntersecting){io.disconnect();v1.seen=1;damp=32;run()}},{threshold:.5});io.observe(c)}
 stop=()=>{alive=false;ro.disconnect();io?.disconnect()}}

/* 2안 넘기기: 레벨 하나가 카드 한 장. 위의 막대는 넘긴 만큼 움직인다 */
function v2(){box.innerHTML=`<div class="r2" style="--m:${m}"><div class="r2k" role="group" aria-label="${s.n} 레벨"><i></i>${L.map(r=>`<button type="button">${r[0]}</button>`).join('')}</div><div class="r2t" tabindex="0" role="region" aria-label="${s.n} 레벨 카드">${L.map((r,i)=>`<article style="--p:${P1(k)?60:Math.round(38+62*i/(m-1))}%"><div class="h"><h3>${r[0]}</h3><p class="t">${goal(i).replace(', ','<br>')||per(i)}</p></div><p class="w">${r[1]}</p><p class="l">${r[2]}</p>${goal(i)&&per(i)?`<p class="rve"><b>${per(i)}</b></p>`:''}${exam(i)}${btn(i,'이 레벨의 말하기 듣기')}${VO[k]?`<div class="rvq">${say(i)}</div>`:''}${cls(i)}</article>`).join('')}</div></div>${note()}`;
 const r=box.querySelector('.r2'),t=r.querySelector('.r2t'),i=r.querySelector('.r2k i'),bs=$$('.r2k button',r);let raf=0;
 const max=()=>t.scrollWidth-t.clientWidth,mark=()=>{raf=0;const x=max();r.classList.toggle('fit',x<4);const u=x<4?0:cl(t.scrollLeft/x,0,1)*(m-1);i.style.transform=`translateX(${u*100}%)`;bs.forEach((b,n)=>b.setAttribute('aria-current',n===Math.round(u)))};
 t.onscroll=()=>raf=raf||requestAnimationFrame(mark);bs.forEach((b,n)=>b.onclick=()=>t.scrollTo({left:max()*n/(m-1),behavior:RM?'auto':'smooth'}));const ro=new ResizeObserver(mark);ro.observe(t);mark();stop=()=>ro.disconnect()}

/* 3안 펼치기: 모든 레벨이 한눈에. 색 막대의 길이가 레벨이고, 누른 레벨이 가득 찬다 */
const op={toeic:1};
function v3(){box.innerHTML=`<div class="r3">${L.map((r,i)=>`<div class="r3r"><i></i><button type="button" class="r3h" id="r3h${i}" aria-controls="r3d${i}"><b>${r[0]}</b><span>${goal(i).replace(', ','<br>')||(P1(k)?'':per(i))}</span><u></u></button><div class="r3d" id="r3d${i}" role="region" aria-labelledby="r3h${i}"><div><section><p class="w">${r[1]}</p><p class="l">${r[2]}</p>${CT[k]&&per(i)||P1(k)?`<p class="rve"><b>${per(i)}</b></p>`:''}${exam(i)}${btn(i,'이 레벨의 말하기 듣기')}${VO[k]?`<div class="rvq">${say(i)}</div>`:''}${cls(i)}</section></div></div></div>`).join('')}</div>${note()}`;
 const rs=$$('.r3r',box),show=n=>{op[k]=n;rs.forEach((r,i)=>{const o=i===n;r.classList.toggle('on',o);r.children[1].setAttribute('aria-expanded',o);r.firstChild.style.transform=`scaleX(${o?1:P1(k)?.24:.24+.36*i/(m-1)})`;if(!o&&r.contains(au._el))hush()})};
 rs.forEach((r,i)=>r.children[1].onclick=()=>show(op[k]===i?-1:i));show(op[k]??0)}

let V=cl(+new URLSearchParams(location.search).get('road')||0,0,3);
window.ROADV=(kk,first)=>{stop();stop=()=>{};hush();k=kk;s=SUBJ.find(x=>x.k===k);L=RD[k];m=L.length;sec.classList.toggle('rv',V>0);sec.querySelector('h2').innerHTML=V?'지금 레벨에서 목표까지':'지금 레벨에서<br>목표까지';const rk=$('rk'),on=rk.querySelector('[aria-pressed=true]');if(V&&on)rk.scrollTo({left:on.offsetLeft-(rk.clientWidth-on.offsetWidth)/2,behavior:RM||first?'auto':'smooth'});if(!V)return false;box.style.setProperty('--c',s.c);box.style.setProperty('--t',s.t);[0,v1,v2,v3][V]();return true};
$('rk').style.position='relative';
const pk=document.createElement('div');pk.className='pick off';pk.setAttribute('role','group');pk.setAttribute('aria-label','로드맵 방식 비교');pk.innerHTML=NM.map(n=>`<button type="button">${n}</button>`).join('');document.body.append(pk);const pb=[...pk.children],mark=()=>pb.forEach((b,i)=>b.setAttribute('aria-pressed',i===V));
pb.forEach((b,i)=>b.onclick=()=>{V=i;mark();RW.redraw();const u=new URLSearchParams(location.search);u.set('road',i);history.replaceState(history.state,'','?'+u);if(sec.getBoundingClientRect().top<-innerHeight*.35)sec.scrollIntoView({behavior:'instant'})});mark();
new IntersectionObserver(x=>pk.classList.toggle('off',!x[0].isIntersecting),{rootMargin:'-30% 0px -30% 0px'}).observe(sec);
RW.redraw();requestAnimationFrame(()=>sec.scrollIntoView({behavior:'instant'}))})();
