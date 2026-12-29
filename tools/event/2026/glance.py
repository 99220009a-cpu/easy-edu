"""한눈에 보기 샘플: 26년형 메인(public/preview/2026/index.html)의 첫 화면만 과목별 시간표와 메뉴 모음으로 바꿔 glance/(한눈에 보기)와 mix/(큰 글자를 작게 줄여 위에 둔 섞은 안), tabs/(과목별, 모양은 glance_tabs.py)를 만든다.
메인은 고치지 않는다. 메인이 바뀌면 다시 실행한다: python3 tools/event/2026/glance.py (글꼴까지 저절로 갱신)"""
import html, json, re, subprocess, sys
from pathlib import Path
import glance_tabs as T

R = Path(__file__).resolve().parents[3]
SRC = (R / 'public/preview/2026/index.html').read_text(encoding='utf-8')
s = ''


def one(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)


CSS = '''<style>
/* 한눈에 보기 첫 화면 */
.gh{background:var(--h1);color:var(--ink);min-height:100svh;display:flex;flex-direction:column;padding-bottom:calc(58px + env(safe-area-inset-bottom))}
.gh .top{padding-block:8px}.gh .lg{font-size:17px}.gh .lg img{width:36px;height:36px}
/* 낮은 화면의 기준은 안마다 다르다: 섞은 안 830, 나머지 740 */
/* 위쪽 소식: 문구는 public/preview/2026/news.json 에서 고친다. 낮은 화면에서는 한 줄씩 번갈아 나온다 */
@font-face{font-family:GB;font-weight:45 920;font-display:swap;src:url(../board/b.woff2) format("woff2")}
.gs{font-family:Pretendard,GB,sans-serif;background:var(--ink);color:#fff;padding:5px var(--g);display:grid}.gs a{display:flex;align-items:center;gap:9px;min-height:27px;font-size:14.5px;line-height:1.3;letter-spacing:-.03em;text-decoration:none}.gs b{flex:none;font-size:13px;line-height:20px;padding:0 6px;background:var(--yel);color:var(--ink)}.gs a:nth-child(3n+2) b{background:var(--pnk)}.gs a:nth-child(3n) b{background:var(--red)}
@media(max-width:860px) and (max-height:740px) and (prefers-reduced-motion:no-preference){.gs{padding-block:2px}.gs a{grid-area:1/1;opacity:0;visibility:hidden;transition:opacity .25s,visibility .25s}.gs a.on{opacity:1;visibility:visible}}
.gt{background:#fff}.gt table{width:100%;border-collapse:collapse;table-layout:fixed}.gt :is(th,td){padding:0;height:42px;border-bottom:1px solid var(--line);text-align:center}
.gt thead th{height:28px;font-size:13.5px;font-weight:600;color:var(--soft)}.gt thead th:first-child,.gt tbody th{width:30%}
.gt button{width:100%;height:100%;min-height:42px;font-size:15px;letter-spacing:-.02em;font-variant-numeric:tabular-nums;font-weight:600}.gt td button{border-left:1px solid var(--line)}
.gt tbody th button,.g1b button{background:var(--c);font-size:16px;font-weight:800;letter-spacing:-.04em;text-align:left;padding-left:var(--g)}
.gt td span{color:#8a97b3}.gt button:active,.gm a:active{background:var(--ink);color:#fff}
.g1b{display:grid;grid-template-columns:1fr 1fr}.g1b button{white-space:nowrap}
.gm{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));grid-auto-rows:minmax(56px,1fr);gap:6px;padding:10px 10px;flex:1 1 auto;max-height:290px}
.gm a{background:#fff;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;text-decoration:none;line-height:1.3;font-size:15.5px;font-weight:800;letter-spacing:-.04em;white-space:nowrap}.gm small{font-size:13px;font-weight:500;color:var(--soft);letter-spacing:-.04em}.gm a:active small{color:#fff}
.gn{padding:0 var(--g) 8px}.gn a{display:flex;gap:12px;align-items:center;min-height:40px;border-top:1px solid #14264f40;font-size:15px;text-decoration:none}.gn span{flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.gn time{flex:none;font-size:14px}
#dl1,.fee,.pl{scroll-margin-top:72px}
@media(max-width:380px){.gm a{font-size:14.5px}.gm small{font-size:12.5px}.gt button{font-size:14.5px}.gt tbody th button,.g1b button{font-size:15px}}
@media(max-width:860px) and (max-height:700px){.gh .top{padding-block:4px}.gt :is(th,td),.gt button{height:38px;min-height:38px}.gt thead th{height:24px}.gm{grid-auto-rows:minmax(48px,1fr);padding-block:8px}}
@media(min-width:861px){.gh{min-height:0;display:grid;grid-template-columns:1fr 1fr;grid-template-rows:auto auto 1fr auto;gap:0 24px;padding-bottom:24px}.gh .top,.gs{grid-column:1/-1}.gs{display:flex;flex-wrap:wrap;gap:0 36px;min-height:48px;align-items:center}.gs a{font-size:17px}.gs b{font-size:15px;line-height:24px}.gt{margin:24px 0 0 var(--g);align-self:start}.gt :is(th,td),.gt button{height:64px;font-size:19px}.gt thead th{height:40px;font-size:16px}.gt tbody th button,.g1b button{font-size:21px;padding-left:20px}.gm{margin:24px var(--g) 0 0;padding:0;max-height:488px;gap:8px}.gm a{font-size:20px}.gm small{font-size:15px}.gn{grid-column:1/-1;padding-top:20px}.gs{font-size:17px;min-height:44px}
@media(hover:hover){.gt td button:hover{background:var(--c)}.gm a:hover{background:var(--yel)}}}
</style>
'''
# 섞은 안에만 더하는 모양
MIX = '''<style>
.gh{position:relative;isolation:isolate;overflow:hidden;background:var(--hb,var(--h1))}.gm a,.gs,.gt{position:relative}
.gh .word{flex:none;height:78px;color:var(--hf,var(--bf))}.gh h1{padding:0 var(--g) 8px;font-size:15px;font-weight:600;line-height:1.4;letter-spacing:-.02em;text-align:center}
@media(max-width:860px) and (max-height:830px) and (prefers-reduced-motion:no-preference){.gs{padding-block:2px}.gs a{grid-area:1/1;opacity:0;visibility:hidden;transition:opacity .25s,visibility .25s}.gs a.on{opacity:1;visibility:visible}}
@media(max-width:860px) and (max-height:770px){.gh .word{height:66px}.gh h1{padding-bottom:5px}.gt tbody :is(th,td),.gt button{height:39px;min-height:39px}.gm{grid-auto-rows:minmax(51px,1fr);padding-block:7px}}
@media(max-width:860px) and (max-height:700px){.gh .word{height:58px}.gh h1{display:none}.gt :is(th,td),.gt button{height:36px!important;min-height:36px!important}.gt thead th{height:24px!important}.gm{grid-auto-rows:minmax(46px,1fr)!important;gap:5px;padding-block:6px!important}}
@media(min-width:861px){.gh .word{grid-column:1/-1;height:190px}.gh h1{grid-column:1/-1;font-size:20px;padding-bottom:18px}.gh{grid-template-rows:none!important}}
</style>
'''
MENU = [('#road', '내 레벨 찾기', '목표까지 과정'), ('#teacher', '강사 소개', '과목별 강사'), ('board/?t=review', '수강후기', '1,988개'), ('board/?t=notice', '공지사항', '새 소식'),
        ('direct/?b=suwon', '다이렉트', '실시간 수업'), ('board/?t=notice&id=8107', '직장인 환급', '1월 공지 보기'), ('#dl1', '개강일', '1월 일정'), ('.fee', '수강료', '과목별 안내'),
        ('#enroll', '등록 방법', '상담부터 5단계'), ('#faq', '자주 묻는 말', '처음이라면'), ('.pl', '오시는 길', '8번 출구 80m'), ('#branch', '다른 지점', '여섯 곳')]
menu = ''.join(f'<a href="{"#" + h[1:] if h[0] == "." else h}">{a}<small>{b}</small></a>' for h, a, b in MENU)

# 표: 시간표 자료에서 저절로 만든다. 칸을 누르면 그 과목의 그 시간대 반이 바로 펼쳐진다
JS = '''
/* ---------- 한눈에 보기 첫 화면 ---------- */
{const Z=['o','a','e','s'],P=[0,1,2,3,4];
const first=(s,z)=>{const T=rowsOf(s).filter(r=>r.z===z).flatMap(r=>r.tm.split('\\n').map(t=>t.slice(0,5))).sort();return T.length?T[0]+(new Set(T).size>1?'~':''):''};
$('gtb').innerHTML=P.map(i=>{const s=SUBJ[i];return`<tr style="--c:${s.c}"><th scope="row"><button type="button" data-i="${i}">${s.n}</button></th>${Z.map(z=>{const t=first(s,z);return`<td>${t?`<button type="button" data-i="${i}" data-z="${z}" aria-label="${s.n} ${ZN[z]} ${t.replace('~','부터')}">${t}</button>`:'<span aria-label="없음">–</span>'}</td>`}).join('')}</tr>`}).join('');
$('g1b').innerHTML=[5,6].map(i=>`<button type="button" style="--c:${SUBJ[i].c}" data-i="${i}">${SUBJ[i].n}</button>`).join('');
$$('.gt [data-i]').forEach(b=>b.onclick=()=>{const z=b.dataset.z;openS(+b.dataset.i);if(!z)return;const f=()=>{tf=z;times();og=goals().findIndex(g=>rowsOf(S).some(r=>r.z===z&&g[2].includes(r.n)));draw()};document.startViewTransition&&!RM?setTimeout(f,60):f()});
fetch('../board/notice.json').then(r=>r.json()).then(A=>$('gn').innerHTML=A.slice(0,2).map(a=>`<a href="../board/?t=notice&id=${a.id}"><span>${a.title}</span><time>${a.date.replace(/^\\d+\\.0?(\\d+)\\.0?(\\d+)$/,'$1월 $2일')}</time></a>`).join('')).catch(()=>{})}
'''

news = ''.join('<a href="{}"{}><b>{}</b><span>{}</span></a>'.format(html.escape(n['이동']), '' if i else ' class="on"', html.escape(n['이름']), html.escape(n['내용']))
               for i, n in enumerate(json.loads((R / 'public/preview/2026/news.json').read_text(encoding='utf-8'))))

# 소식은 열 때마다 news.json 에서 다시 읽는다. 파일이 잘못되면 만들 때 넣은 문구가 남는다
NEWS_JS = '''
/* ---------- 위쪽 소식 ---------- */
{const g=$('gs');let i=0,hold=false;
fetch('../news.json',{cache:'no-cache'}).then(r=>r.json()).then(A=>{const L=A.filter(n=>n['내용']).map((n,k)=>{const a=document.createElement('a'),b=document.createElement('b'),t=document.createElement('span');a.href=/^(#|https:|tel:|\\/)/.test(n['이동']||'')?n['이동']:'#ask';b.textContent=n['이름'];t.textContent=n['내용'];a.append(b,t);a.classList.toggle('on',!k);return a});i=0;g.replaceChildren(...L);g.hidden=!L.length}).catch(()=>{});
g.onpointerenter=g.onfocusin=()=>hold=true;g.onpointerleave=g.onfocusout=()=>hold=false;
setInterval(()=>{const n=g.children.length;if(hold||n<2)return;g.children[i].classList.remove('on');i=(i+1)%n;g.children[i].classList.add('on')},3200)}
'''

TABLE = '''<div class="gt"><table aria-label="과목과 시간대로 고르기"><thead><tr><th scope="col">시작 시간</th><th scope="col">오전</th><th scope="col">오후</th><th scope="col">저녁</th><th scope="col">토요일</th></tr></thead><tbody id="gtb"></tbody></table><div class="g1b" id="g1b"></div></div>'''


def make(kind):
    global s
    s = SRC
    mix, tabs = kind == 'mix', kind == 'tabs'
    body = T.BODY if tabs else TABLE
    # 첫 화면 바꾸기. 큰 글자용 요소는 메인의 스크립트가 찾으므로 숨겨서 남긴다
    a, b = s.index('<header class="hero" id="top">'), s.index('</header>') + len('</header>')
    old = s[a:b]
    top = re.search(r'<div class="top">.*?</div>\n', old, re.S)[0]
    big = '<i class="wipe" id="wipe"></i><p class="word" id="word" role="img" aria-label="점수를 올려요"></p><h1 data-b="h"></h1>' if mix else ''
    rest = '' if mix else '<i id="wipe"></i><p id="word"></p>'
    new = f'''<header class="gh" id="top">{top}{big}<div class="gs" id="gs" role="region" aria-label="개강, 할인, 마감 소식">{news}</div>
{body}
<nav class="gm" aria-label="전체 메뉴">{menu}</nav><div class="gn" id="gn"></div>
<div hidden>{rest}<span id="hm"></span><div id="lgs"></div><button id="tgb"></button></div></header>'''
    s = s[:a] + new + s[b:]
    one('</head><body>', CSS + (MIX if mix else T.CSS if tabs else '') + '</head><body class="not">')
    one('<div class="nl fee">', '<div class="nl fee" id="fee0">')
    s = s.replace('href="#fee"', 'href="#fee0"')
    one('<div class="pl">', '<div class="pl" id="pl">')
    if not mix:
        one('function build(){', 'function build(){return;')
        one('function heroTick(t){', 'function heroTick(t){return;')

    i = s.index('branch();{const k=new URLSearchParams')
    s = s[:i] + NEWS_JS.lstrip() + (T.JS + JS[JS.index("fetch('../board"):] if tabs else JS).lstrip() + s[i:]

    # 한 단계 아래 폴더라서 주소 앞에 ../ 를 붙인다
    s = re.sub(r'''(["'(])((?:v|board|direct)/(?=[a-z?"'$]))''', r'\1../\2', s)
    s = s.replace('au.src=`v/', 'au.src=`../v/')
    out = R / 'public/preview/2026' / kind / 'index.html'
    out.parent.mkdir(exist_ok=True)
    out.write_text(s, encoding='utf-8')
    subprocess.run([sys.executable, R / 'tools/event/fontsub.py', out], check=True)


for k in ('glance', 'mix', 'tabs'):
    make(k)
