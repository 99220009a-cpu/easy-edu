"""glance.py가 쓰는 과목별(tabs/) 첫 화면. 왼쪽에서 과목을 누르면 오른쪽 반, 시간, 강사가 그 자리에서 바뀐다."""

BODY = '''<div class="tb0"><div class="tl" id="tl" role="tablist" aria-orientation="vertical" aria-label="과목"></div><div class="tp" id="tp" role="tabpanel"></div></div>'''

CSS = '''<style>
.gh{--rh:56px}.tb0{display:grid;grid-template-columns:27% minmax(0,1fr);flex:none;background:#fff}
.tl{display:grid;grid-auto-rows:var(--rh)}.tl button{background:color-mix(in srgb,var(--c) 38%,#fff);font-size:15.5px;font-weight:600;letter-spacing:-.05em;line-height:1.2;text-align:left;padding:0 4px 0 14px}.tl button[aria-selected=true]{background:var(--c);font-weight:850}
.tp{background:var(--c);padding:12px 14px 10px;display:flex;flex-direction:column;transition:background .2s}
.tp h2{font-size:19px;letter-spacing:-.05em;line-height:1.25}.tw{display:flex;gap:12px;margin-top:8px}.tw span{display:flex;align-items:center;gap:7px;font-size:14.5px;font-weight:600;white-space:nowrap}.tw :is(img,i){width:44px;height:44px;object-fit:cover;object-position:50% 10%;background:#fff;border-radius:50%;flex:none}.tw i{display:grid;place-items:center;font-style:normal;font-weight:800}
.tw.m{gap:3px}.tw.m img{width:38px;height:38px}.tw.m span:last-child{padding-left:5px;font-size:14px;letter-spacing:-.04em}
.tz{display:flex;margin-top:10px;background:#ffffff80}.tz button{flex:1;min-height:38px;font-size:15px;font-weight:600}.tz button[aria-pressed=true]{background:var(--ink);color:#fff;font-weight:800}
.tr0{flex:1;background:#fff;overflow:hidden}.tr0 button{display:grid;grid-template-columns:52px minmax(0,1fr);gap:0 6px;align-items:center;width:100%;min-height:47px;padding:3px 10px;text-align:left;border-bottom:1px solid var(--line);line-height:1.25}.tr0 button:active{background:var(--ink);color:#fff}.tr0 time{font-size:15.5px;font-weight:800;font-variant-numeric:tabular-nums;letter-spacing:-.03em}.tr0 b{display:block;font-size:15px;letter-spacing:-.04em;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.tr0 small{font-size:13px;letter-spacing:-.03em;display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.tr0 button.w1{grid-template-columns:1fr;min-height:39px}
.ta{min-height:40px;margin-top:8px;background:var(--ink);color:#fff;font-size:15px;font-weight:700}.tg1{height:10px}
.gm{grid-auto-rows:minmax(44px,1fr);max-height:220px}.gm small{display:none}
@media(max-width:380px){.tl button{font-size:14px;padding-left:10px}.tp{padding-inline:10px}.tw{gap:8px}}
@media(max-width:860px) and (max-height:770px){.gh{--rh:51px}.tw{display:none}.gm{grid-auto-rows:minmax(42px,1fr);padding-block:7px}}
@media(max-width:860px) and (max-height:700px){.gh{--rh:45px}.tp{padding-block:7px}.tp h2{font-size:17px}.tz{margin-top:5px}.tz button{min-height:34px}.tr0 button{min-height:40px;padding-block:1px}.tr0 button.w1{min-height:33px}.ta{min-height:36px;margin-top:6px}.gm{grid-auto-rows:minmax(38px,1fr);gap:5px}}
@media(min-width:861px){.gh{--rh:70px}.tb0{margin:24px 0 0 var(--g)}.tl button{font-size:20px;padding-left:20px}.tp{padding:20px 22px}.tp h2{font-size:30px}.tr0 b,.tr0 time{font-size:18px}.tr0 small{font-size:15px}.tr0 button{grid-template-columns:70px 1fr;min-height:60px}.tr0 button.w1{min-height:42px}.gm{max-height:none}.gm small{display:block}}
@media(min-width:861px) and (hover:hover){.tl button:hover{background:var(--c)}.tr0 button:hover{background:color-mix(in srgb,var(--c) 38%,#fff)}}
@media(prefers-reduced-motion:reduce){.tp{transition:none}}
</style>
'''

JS = r'''
/* ---------- 과목별 첫 화면 ---------- */
{const tl=$('tl'),tp=$('tp'),ZZ={...ZN,s:'토','':'상담'};let a=0,z='';
/* 같은 반이 하루에 두 번 있으면 한 줄로 묶는다 */
const list=R=>{const A=[];R.forEach(r=>r.tm.split('\n').forEach(t=>{const e=A.find(x=>x.n===r.n&&x.dy===r.dy&&x.w===r.w);e?e.m.push(t):A.push({...r,m:[t]})}));return A.sort((x,y)=>x.m[0]<y.m[0]?-1:1)};
const who=W=>W.length?`<p class="tw${W.length>2?' m':''}">${W.slice(0,3).map(n=>`<span>${IMG[n]?`<img src="${IMG[n]}" alt="">`:`<i aria-hidden="true">${n[0]}</i>`}${W.length>2?'':n}</span>`).join('')}${W.length>2?`<span>${W.join(', ')}</span>`:''}</p>`:'';
const row=r=>P1(SUBJ[a].k)?`<button type="button" class="w1" data-n="${r.n}"><b>${r.n}</b></button>`:`<button type="button" data-n="${r.n}"><time>${z?r.m[0].slice(0,5):'상담'}</time><span><b>${r.n}</b><small>${[r.dy.replace(' 또는 ','·'),r.w,r.m[1]&&r.m[1].slice(0,5)+'도 있음',r.nt].filter(Boolean).join(', ')||r.d}</small></span></button>`;
tl.innerHTML=SUBJ.map((s,i)=>`<button type="button" role="tab" aria-controls="tp" data-i="${i}" style="--c:${s.c}">${s.n.replace('·','·<br>')}</button>`).join('');
const show=()=>{const s=SUBJ[a],R=rowsOf(s),zs=['o','a','e','s',''].filter(k=>R.some(r=>r.z===k));if(!zs.includes(z))z=zs[0];
 tp.style.setProperty('--c',s.c);$$('button',tl).forEach((b,i)=>{b.setAttribute('aria-selected',i===a);b.tabIndex=i===a?0:-1});
 tp.innerHTML=`<h2>${s.d}</h2>${who([...new Set(R.map(r=>r.w).filter(Boolean))])}${zs.length>1?`<div class="tz" role="group" aria-label="시간대">${zs.map(k=>`<button type="button" data-z="${k}" aria-pressed="${k===z}">${ZZ[k]}</button>`).join('')}</div>`:'<div class="tg1"></div>'}<div class="tr0">${list(R.filter(r=>r.z===z)).map(row).join('')}</div><button type="button" class="ta">${s.n} 전체 보기</button>`;
 $$('.tz button',tp).forEach(b=>b.onclick=()=>{z=b.dataset.z;show();tp.querySelector('.tz [aria-pressed=true]').focus({preventScroll:true})});
 $$('.tr0 button',tp).forEach(b=>b.onclick=()=>{const n=b.dataset.n;openS(a).finished.then(()=>go(n))});tp.querySelector('.ta').onclick=()=>openS(a)};
$$('button',tl).forEach((b,i)=>{b.onclick=()=>{a=i;show()};b.onkeydown=e=>{const d={ArrowDown:1,ArrowUp:-1}[e.key];if(!d)return;e.preventDefault();a=(a+d+SUBJ.length)%SUBJ.length;show();tl.children[a].focus()}});show();
'''
