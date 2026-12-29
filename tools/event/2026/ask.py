"""빠른 문의(public/preview/2026/ask/): 길에서 처음 들어온 사람이 글자를 쓰지 않고 눌러서 문의하는 첫 화면.
과목, 시간표, 후기는 메인(index.html)의 표에서 가져온다. 메인이 바뀌면 다시 실행한다: python3 tools/event/2026/ask.py"""
import json, re, subprocess, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
src = (R / 'public/preview/2026/index.html').read_text(encoding='utf-8')


def cut(a, b):
    i = src.index(a)
    return src[i:src.index(b, i)].rstrip()


SUBJ = cut('const SUBJ=[', 'const HERO=')
RV = cut('const RV=[', '/* 수강료')
TOEIC = re.search(r"\nsuwon:\{.*?toeic:(\[\n.*?\]\])\}", src, re.S)[1]
IMG = json.loads(re.search(r'const IMG=(\{.*?\});', src, re.S)[1])
LOGO = re.search(r'<img src="(data:image/png;base64,[^"]+)" width="42"', src)[1]

PAGE = r'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8">
<!-- 구글 애널리틱스 조회수 집계 -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-WYCLNMKR4Q"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());gtag('config','G-WYCLNMKR4Q');</script>
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><meta name="robots" content="noindex"><title>이지어학원 수원역점 빠른 문의</title>
<!-- 이 파일은 tools/event/2026/ask.py 가 만든다 -->
<style>@font-face{font-family:Pretendard;font-weight:45 920;font-display:swap;src:url(data:font/woff2;base64,AAAA) format("woff2")}
:root{color-scheme:light;--ink:#14264f;--soft:#4a5878;--line:#d5e4f2;--blue:#b3dcff;--yel:#fff5a0;--red:#ffc0a6;--grn:#a6f0cb;--sky:#a5eff0;--pnk:#ffbfde;--vio:#d5c8ff;--h1:var(--sky);--bf:var(--ink);--bar:92px}
*{box-sizing:border-box;min-width:0}[hidden]{display:none!important}body{margin:0;background:#fff;color:var(--ink);font:400 16px/1.5 Pretendard,"Apple SD Gothic Neo","Malgun Gothic",sans-serif;word-break:keep-all;-webkit-text-size-adjust:100%}
h1,h2,p,ul,fieldset,dl,dd{margin:0;padding:0;border:0}ul{list-style:none}button{font:inherit;color:inherit;border:0;background:none;padding:0;cursor:pointer;touch-action:manipulation}a{color:inherit}img{display:block}:focus-visible{outline:3px solid var(--ink);outline-offset:2px}
.w{max-width:560px;margin:0 auto;padding-inline:18px}
.f{background:var(--c,var(--h1));min-height:100svh;padding-bottom:calc(var(--bar) + 14px + env(safe-area-inset-bottom));transition:background .25s}
.lg{display:flex;align-items:center;gap:9px;padding-block:10px;font-size:15px;line-height:1.3}.lg img{width:36px;height:36px;border-radius:50%;background:#fff}.lg b{display:block;font-size:16px}
h1{font-size:27px;font-weight:850;letter-spacing:-.05em;line-height:1.2;margin:6px 0 10px}
.q{font-size:16px;font-weight:800;letter-spacing:-.03em;margin:14px 0 7px;display:block;padding:0}
.o{display:grid;gap:6px}.o4{grid-template-columns:repeat(4,1fr)}.o5{grid-template-columns:repeat(5,1fr)}
.o button{background:#fff;min-height:50px;font-size:15px;font-weight:700;letter-spacing:-.05em;line-height:1.2;padding:0 2px}.o5 button,.oq button{min-height:46px}.o button[aria-pressed=true]{background:var(--ink);color:#fff}.o button:active{transform:scale(.97)}
.an{background:#fff;margin-top:12px;padding:12px 14px}.an h2{font-size:18px;letter-spacing:-.04em;line-height:1.3}.an li{display:grid;grid-template-columns:1fr auto;gap:0 10px;align-items:baseline;padding:7px 0;border-top:1px solid var(--line);font-size:15px;letter-spacing:-.02em;line-height:1.35}.an li:first-child{margin-top:8px}.an li span{font-weight:700}.an li time{font-variant-numeric:tabular-nums}.an p{font-size:15px;margin-top:3px;line-height:1.45}
/* 엄지가 닿는 화면 아래에 문의 단추를 늘 둔다 */
.bar{position:fixed;inset:auto 0 0;z-index:5;background:var(--ink);color:#fff;padding-bottom:env(safe-area-inset-bottom)}.bar p{font-size:14px;letter-spacing:-.03em;line-height:1.3;padding:8px 0 7px;text-align:center}.bd{display:grid;grid-template-columns:1.7fr 1.15fr .85fr;max-width:560px;margin:0 auto}.bd a{display:grid;place-content:center;text-align:center;height:58px;font-size:16px;font-weight:800;letter-spacing:-.04em;line-height:1.25;text-decoration:none;color:var(--ink);background:#fff}.bd a.k{background:#ffe63d;font-size:18px}.bd a.m{background:var(--grn)}.bd small{display:block;font-size:13px;font-weight:500}.bd a:active{filter:brightness(.92)}
.s{padding-block:36px}.s h2{font-size:25px;letter-spacing:-.05em;line-height:1.25;margin-bottom:12px}.s img{width:100%;height:230px;object-fit:cover;object-position:50% 0}.s dl{margin-top:12px}.s dl div{display:grid;grid-template-columns:5em 1fr;padding:9px 0;border-top:1px solid var(--line)}.s dd{font-weight:600}
.rv li{padding:13px 0;border-top:1px solid var(--ink)}.rv b{font-size:20px;letter-spacing:-.03em}.rv span{color:var(--soft);font-size:15px}
details{border-top:1px solid var(--ink)}details:last-of-type{border-bottom:1px solid var(--ink)}summary{font-weight:700;padding:13px 0;cursor:pointer;font-size:17px}details p{padding-bottom:14px}
.go{display:flex;align-items:center;justify-content:center;min-height:54px;margin-top:22px;box-shadow:inset 0 0 0 2px var(--ink);font-weight:700;text-decoration:none}.end{padding-bottom:calc(var(--bar) + 40px);font-size:14px;color:var(--soft)}
@media(max-height:700px){.lg{padding-block:6px}.lg img{width:32px;height:32px}h1{font-size:23px;margin:2px 0 7px}.q{margin:9px 0 5px}.o button{min-height:44px}.o5 button,.oq button{min-height:42px}.an{margin-top:9px;padding:9px 12px}.an li{padding:5px 0}}
@media(prefers-reduced-motion:reduce){.f{transition:none}}
</style></head><body>
<main class="f" id="f"><div class="w">
<div class="lg"><img src="@@LOGO@@" alt="" width="36" height="36"><span><b>이지어학원 수원역점</b>수원역 8번 출구 80m, 스타벅스 옆 2층</span></div>
<h1 id="h">무엇을 배우고 싶으세요?</h1>
<div class="o o4" id="a" role="group" aria-labelledby="h"></div>
<b class="q" id="t">언제 다닐 수 있으세요?</b><div class="o o5" id="z" role="group" aria-labelledby="t"></div>
<div class="an" id="an" aria-live="polite"></div>
<b class="q" id="g">무엇이 궁금하세요? (여러 개 가능)</b><div class="o o4 oq" id="n" role="group" aria-labelledby="g"></div>
</div></main>
<section class="s"><div class="w"><h2>지금 근처라면 들러 보세요</h2><img src="@@PH@@" alt="스타벅스 옆 수원역 이지어학원 입구의 밝은 간판" width="984" height="736"><dl><div><dt>찾는 법</dt><dd>수원역 8번 출구로 나와 80m, 1층 스타벅스 왼쪽 입구로 2층</dd></div><div><dt>주소</dt><dd>수원시 팔달구 매산로 11, MG서수원빌딩 2층</dd></div><div><dt>주차</dt><dd>지하주차장 있음</dd></div></dl></div></section>
<section class="s" style="background:#efe9ff"><div class="w"><h2 id="rh"></h2><ul class="rv" id="rv"></ul><p style="font-size:14px;margin-top:8px">수강후기를 줄였습니다. 점수는 개인마다 다릅니다.</p><a class="go" href="../board/?t=review">수강후기 모두 보기</a></div></section>
<section class="s end"><div class="w" style="color:var(--ink);font-size:16px"><h2>처음이면 많이 묻습니다</h2>
<details><summary>내 수준을 몰라도 되나요?</summary><p>네. 상담과 레벨 테스트로 지금 실력과 목표에 맞는 반을 추천해 드립니다.</p></details>
<details><summary>맞는 시간에 반이 없으면요?</summary><p>1:1 퍼스널 수업이 있습니다. 모든 과목을 원하는 시간에 50분 또는 80분씩 배웁니다.</p></details>
<details><summary>할인이 있나요?</summary><p>과목과 기간에 따라 다릅니다. 대학생 할인, 동시 등록, 장기 등록, 재등록 혜택을 상담 때 확인해 드립니다.</p></details>
<a class="go" href="../?b=suwon">홈페이지 전체 보기</a></div><p class="w" style="margin-top:22px">수원역 이지어학원, 학원등록 제7963호, 사업자번호 753-92-00792, 개인정보 담당 대표 한신</p></section>
<div class="bar"><p id="tip" aria-live="polite"></p><div class="bd"><a class="k" id="kk" href="https://pf.kakao.com/_exlxdKT/chat" target="_blank" rel="noopener">카카오톡으로 묻기</a><a id="tel" href="tel:0312570582"></a><a class="m" id="map" href="https://map.naver.com/p/search/%EC%88%98%EC%9B%90%EC%97%AD%20%EC%9D%B4%EC%A7%80%EC%96%B4%ED%95%99%EC%9B%90" target="_blank" rel="noopener">길찾기</a></div></div>
<script>
{const $=i=>document.getElementById(i);
@@SUBJ@@
@@RV@@
const TOEIC=@@TOEIC@@;
const Z=[['o','오전'],['a','오후'],['e','저녁'],['s','토요일'],['','상관없음']],Q=['수강료','남은 자리','할인','내 레벨'],SN={toss:'토스·오픽',jp:'일본어',cn:'중국어',ko:'한국어 외',one:'1:1 수업'},RT={toeic:['t'],toss:['s','o'],eng:['e'],jp:['j'],cn:['x']};
const A=[...SUBJ.map(s=>({k:s.k,n:SN[s.k]||s.n,c:s.c})),{k:'?',n:'아직 모름',c:'var(--sky)'}];
let a=null,z=null;const q=new Set(['수강료','남은 자리']);
const rows=k=>k==='toeic'?TOEIC:SUBJ.find(s=>s.k===k).r.filter(r=>!r[7]||r[7]==='suwon');
/* 전화상담은 매일 오전 9시부터 밤 9시까지(한국 시간) */
const open=()=>{const h=new Date(Date.now()+324e5).getUTCHours();return h>=9&&h<21};
const zn=()=>(Z.find(x=>x[0]===z)||[])[1];
/* 누른 것으로 문의 문장을 만든다 */
const jo=(w,x,y)=>{const c=w.charCodeAt(w.length-1)-44032;return w+(c>=0&&c<11172&&c%28?x:y)};
const msg=()=>{const w=[...q].map(x=>x==='내 레벨'?'제 레벨에 맞는 반':x),one=a&&['ko','one'].includes(a.k),when=z?`${zn()}에 다닐 수 있습니다. `:'';let m='안녕하세요. 수원역점에 문의드립니다. ';
 if(!a)m+=z?`${zn()}에 다닐 수 있는 수업을 알아보고 있습니다. `:'';
 else if(a.k==='?')m+='어떤 과목이 맞을지 추천받고 싶습니다. '+when;
 else if(one)m+=jo(a.k==='ko'?'한국어·제2외국어 1:1 수업':a.n,'을','를')+' 알아보고 있습니다. '+when;
 else m+=jo(a.n+(z?' '+(z==='s'?'토요':zn())+'반':''),'을','를')+' 알아보고 있습니다. ';
 return m+(w.length?jo(w.join(', '),'이','가')+' 궁금합니다.':'상담 부탁드립니다.')};
function answer(){const e=$('an');if(!a){e.innerHTML='<h2>두 번만 누르면 맞는 반이 나옵니다</h2><p>글자를 쓰거나 번호를 남기지 않아도 됩니다.</p>';return}
 if(a.k==='?'){e.innerHTML='<h2>몰라도 괜찮습니다</h2><p>상담과 레벨 테스트로 맞는 과목과 반을 추천해 드립니다. 아래에서 바로 물어보세요.</p>';return}
 if(a.k==='ko'||a.k==='one'){e.innerHTML=`<h2>요일과 시간을 직접 정합니다</h2><p>${a.k==='ko'?'한국어와 그 밖의 언어를':'모든 과목을'} 1:1로 50분 또는 80분씩 배웁니다.</p>`;return}
 const R=rows(a.k),H=[...new Set(R.map(r=>r[0]).filter(Boolean))],S=[];
 R.filter(r=>r[0]&&(!z||r[0]===z)).forEach(r=>{const x=S.find(v=>v[2]===r[2]&&v[4]===r[4]);x?x.m.push(...r[1].split('\n')):S.push(Object.assign([...r],{m:r[1].split('\n')}))});
 if(z===null){e.innerHTML=`<h2>${a.n}, ${H.map(h=>Z.find(x=>x[0]===h)[1]).join(', ')}에 있습니다</h2><p>다닐 수 있는 때를 누르면 반과 시간이 나옵니다.</p>`;return}
 if(!S.length){e.innerHTML=`<h2>${a.n} ${z==='s'?'토요':zn()}반은 지금 없습니다</h2><p>${H.map(h=>Z.find(x=>x[0]===h)[1]).join(', ')}에는 있습니다. 1:1 수업은 시간을 직접 정할 수 있습니다.</p>`;return}
 const L=S.slice(0,3);e.innerHTML=`<h2>${a.n} ${z?zn()+' ':''}수업이 ${S.length}개 있습니다</h2><ul>${L.map(r=>`<li><span>${r[2]}</span><time>${r[4].replace(' 또는 ','·')} ${r.m[0].slice(0,5)}${r.m.length>1?', '+r.m[1].slice(0,5):''}</time></li>`).join('')}</ul>${S.length>3?`<p><a href="../?b=suwon&s=${a.k}">나머지 ${S.length-3}개도 보기</a></p>`:''}`}
function revs(){const T=a&&RT[a.k],L=(T?RV.filter(r=>T.includes(r[1])):RV).slice(0,3);$('rh').textContent=T?`${a.n}, 먼저 배운 분들`:'먼저 배운 분들';$('rv').innerHTML=L.map(r=>`<li><b>${r[1]==='t'?(r[2]?r[2]+'점에서 ':'첫 토익 ')+r[3]+'점':r[3]}</b><p>${r[5]}</p><span>${r[4]}</span></li>`).join('')}
const tip=t=>$('tip').textContent=t||(open()?'누르면 질문이 복사됩니다. 채팅창에 붙여 넣기만 하세요':'지금은 전화상담 시간이 아닙니다. 카카오톡에 남겨 주세요');
function show(){document.querySelectorAll('#a button').forEach((b,i)=>b.setAttribute('aria-pressed',A[i]===a));document.querySelectorAll('#z button').forEach((b,i)=>b.setAttribute('aria-pressed',Z[i][0]===z));document.querySelectorAll('#n button').forEach((b,i)=>b.setAttribute('aria-pressed',q.has(Q[i])));
 $('f').style.setProperty('--c',a?a.c:'var(--h1)');answer();revs();tip();$('tel').innerHTML=open()?'전화하기<small>지금 상담 중</small>':'전화하기<small>아침 9시부터</small>'}
const mk=(id,L,f)=>$(id).replaceChildren(...L.map(x=>{const b=document.createElement('button');b.type='button';b.textContent=x.n||x[1]||x;b.onclick=()=>{f(x);show()};return b}));
mk('a',A,x=>a=x);mk('z',Z,x=>z=x[0]);mk('n',Q.map(t=>({n:t})),x=>q.has(x.n)?q.delete(x.n):q.add(x.n));show();
/* 카카오톡은 주소에 문장을 담아 보낼 수 없어, 문장을 복사한 뒤 채팅창을 연다. 링크를 그대로 써서 앱이 막히지 않게 한다 */
const copy=t=>{const o=document.createElement('textarea');o.value=t;o.readOnly=true;o.style.cssText='position:fixed;top:0;opacity:0;font-size:16px';document.body.append(o);o.select();o.setSelectionRange(0,9999);let ok=false;try{ok=document.execCommand('copy')}catch(e){}o.remove();if(!ok&&navigator.clipboard)navigator.clipboard.writeText(t).catch(()=>{});return ok};
const ev=w=>window.gtag&&gtag('event','quick_ask',{way:w,subject:a?a.k:'none',time:z||'none'});
$('kk').onclick=()=>{copy(msg());ev('kakao');tip('질문을 복사했습니다. 채팅창을 길게 눌러 붙여 넣으세요')};$('tel').onclick=()=>ev('tel');$('map').onclick=()=>ev('map')}
</script></body></html>
'''
for k, v in {'LOGO': LOGO, 'PH': IMG['suwon'], 'SUBJ': SUBJ, 'RV': RV, 'TOEIC': TOEIC}.items():
    PAGE = PAGE.replace(f'@@{k}@@', v)
out = R / 'public/preview/2026/ask/index.html'
out.parent.mkdir(exist_ok=True)
out.write_text(PAGE, encoding='utf-8')
subprocess.run([sys.executable, R / 'tools/event/fontsub.py', out], check=True)
