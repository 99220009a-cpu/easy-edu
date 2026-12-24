# 학습실 시안(site/index.html + site/data/course.json)을 easy-edu.kr/jp/ 한 파일 페이지로 만든다.
# 사용: python3 make_site.py <저장소의 public/jp 폴더>
# - course.json을 페이지 안에 넣는다(외부 파일 불러오기 없음)
# - 앱 아이콘(manifest·버튼·안내 창), 영상 통째 재생(Range 미지원 서버), 예전 주소(#l1, #lv2-l3 등) 연결을 넣는다
import json, sys, pathlib
SRC = pathlib.Path(__file__).parent / 'site'
OUT = pathlib.Path(sys.argv[1])
s = (SRC / 'index.html').read_text(encoding='utf-8')
C = json.loads((SRC / 'data/course.json').read_text(encoding='utf-8'))

def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:60], s.count(a))
    s = s.replace(a, b)

# 구글 애널리틱스 조회수 집계 (모든 페이지에 같은 코드)
rep('<meta charset="utf-8">', '''<meta charset="utf-8">
<!-- 구글 애널리틱스 조회수 집계 -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-WYCLNMKR4Q"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag(\'js\',new Date());gtag(\'config\',\'G-WYCLNMKR4Q\');</script>''')
rep('<title>이지회화 일본어 학습실</title>', '''<title>이지어학원 일본어회화 학습실</title>
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="icon-192.png"><link rel="apple-touch-icon" href="apple-touch-icon.png">
<meta name="apple-mobile-web-app-title" content="일본어회화"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes">
<meta property="og:title" content="이지어학원 일본어회화 학습실"><meta property="og:description" content="레벨1·레벨2 핵심문법, 문법 쇼츠, 바로 연습, 단원별 교재"><meta property="og:url" content="https://easy-edu.kr/jp/">''')

# 앱 아이콘 버튼 (PC 사이드바, 휴대폰 상단)
btn = '<button class="inst" type="button" data-inst><img src="icon-192.png" alt="" width="42" height="42"><span><b>일본어회화 앱</b><small>바탕화면에 아이콘 추가</small></span></button>'
rep('<span id="sAcad"></span></div></div>\n', '<span id="sAcad"></span></div></div>\n  ' + btn + '\n')
rep('<a class="chip" href="#info" id="mInfo">수업 안내</a></div>\n', '<a class="chip" href="#info" id="mInfo">수업 안내</a></div>\n  ' + btn + '\n')
rep('.verr.on{display:block}', '''.verr.on{display:block}
.inst{display:flex;align-items:center;gap:10px;width:100%;text-align:left;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:8px 10px;font:inherit;color:var(--ink);cursor:pointer}
.inst:hover{background:var(--hero)}.inst[hidden]{display:none!important}.inst img{border-radius:11px;border:1px solid var(--line);flex:none}
.inst b{display:block;font-size:14px;line-height:1.3;white-space:nowrap}.inst small{display:block;font-size:12px;color:var(--muted);white-space:nowrap}
.mtop .inst{margin-top:10px}
dialog.how2{border:0;border-radius:20px;padding:24px;width:min(400px,calc(100vw - 32px));color:var(--ink);background:var(--card)}
dialog.how2::backdrop{background:#17223a99}
.how2 img{display:block;margin:0 auto 12px;border-radius:18px;border:1px solid var(--line)}
.how2 h2{font-size:21px;text-align:center}.how2 ol{padding-left:22px;margin:14px 0}.how2 li{margin:8px 0}.how2 p{margin:12px 0}
.how2 .btn{width:100%;margin-top:8px;justify-content:center}
.vwrap{position:relative}.vgo{position:absolute;inset:0;display:grid;place-items:center;background:none;border:0;cursor:pointer;padding:0;border-radius:16px}
.vgo span{width:72px;height:72px;border-radius:50%;background:#000000a0;color:#fff;font-size:30px;display:grid;place-items:center;padding-left:5px}''')

# 쇼츠: 누른 영상만 통째로 받아 재생 (서버가 Range를 지원하지 않아 아이폰 재생·중간 이동이 안 되기 때문)
rep('''    $('shV').innerHTML = `<video class="vshort" id="vSh" controls playsinline preload="none" poster="${esc(s.poster)}" src="${esc(s.file)}"></video><p class="verr" id="eSh"></p>`;
    $('vSh').addEventListener('error', () => { $('eSh').textContent = '영상을 불러오지 못했어요. 잠시 후 다시 시도하거나 아래 ‘영상 받기’로 열어 주세요.'; $('eSh').classList.add('on'); });''',
'''    $('shV').innerHTML = `<div class="vwrap"><video class="vshort" id="vSh" controls playsinline preload="none" poster="${esc(s.poster)}"></video><button class="vgo" id="vGo" type="button" aria-label="쇼츠 영상 재생"><span>▶</span></button></div><p class="verr" id="eSh"></p>`;
    $('vGo').addEventListener('click', () => loadV(s.file));
    $('vSh').addEventListener('error', () => { if (!blobU) return; $('eSh').textContent = '이 브라우저에서 영상을 재생하지 못했어요. 아래 ‘영상 받기’로 열어 주세요.'; $('eSh').classList.add('on'); });''')
rep('function showTab() {', '''let blobU = '', vJob = null;
async function loadV(src) {
  const v = $('vSh'), go = $('vGo'), box = $('eSh'), job = vJob = {};
  const say = t => { box.textContent = t; box.classList.add('on'); };
  go.hidden = true;
  try {
    say('영상을 불러오고 있어요… 0%');
    const r = await fetch(src); if (!r.ok) throw new Error(r.status);
    const total = +r.headers.get('content-length') || 0, parts = []; let got = 0;
    for (const rd = r.body.getReader();;) {
      const {done: end, value} = await rd.read(); if (end) break;
      if (vJob !== job) return;
      parts.push(value); got += value.length;
      say('영상을 불러오고 있어요… ' + (total ? Math.min(100, Math.round(got / total * 100)) + '%' : (got / 1e6).toFixed(1) + 'MB'));
    }
    if (vJob !== job || !v.isConnected) return;
    if (blobU) URL.revokeObjectURL(blobU);
    blobU = URL.createObjectURL(new Blob(parts, {type: 'video/mp4'}));
    box.classList.remove('on'); v.src = blobU; v.play().catch(() => {});
  } catch (e) {
    if (vJob !== job) return;
    say('영상을 불러오지 못했어요. 인터넷 연결을 확인하고 다시 눌러 주세요.'); go.hidden = false;
  }
}
function showTab() {''')
rep("  const s = u.short;\n", "  const s = u.short; vJob = null; if (blobU) { URL.revokeObjectURL(blobU); blobU = ''; }\n")

# 예전 주소: #l1~#l8, #lv2-l3 (예전엔 한 회에 문법 3개) → 그 회의 첫 단원. #teacher·#time·#faq → 수업 안내
rep("  if (location.hash === '#info') return info(false);",
"""  if (/^#(info|teacher|time|faq)$/.test(location.hash)) return info(false);
  const o = location.hash.match(/^#(?:lv([12])-)?l([1-8])$/);
  if (o) return go(o[1] === '2' ? 2 : 1, (+o[2] - 1) * 3 + 1, 'grammar');""")

# 자료를 페이지 안에 넣기
data = json.dumps(C, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
rep("fetch('data/course.json').then(r => { if (!r.ok) throw new Error(r.status); return r.json(); }).then(data => {",
    "Promise.resolve().then(() => JSON.parse(document.getElementById('course').textContent)).then(data => {")
rep('<script>\n{', '<script type="application/json" id="course">' + data + '</script>\n<script>\n{')

# 앱 아이콘 안내 창과 동작 (영어 페이지와 같은 방식)
how = '''<dialog class="how2" id="how2" aria-labelledby="h2T"><img src="icon-192.png" alt="일본어회화 앱 아이콘" width="96" height="96"><h2 id="h2T">바탕화면에 추가하기</h2><div id="h2B"></div><button class="btn l" id="h2X" type="button">닫기</button></dialog>
<script>
{ // 바탕화면 아이콘(앱) 추가
const $ = id => document.getElementById(id), ua = navigator.userAgent, url = 'https://easy-edu.kr/jp/';
const btns = document.querySelectorAll('[data-inst]');
const hide = () => btns.forEach(b => b.hidden = true);
const ios = /iPhone|iPad|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
const kakao = /KAKAOTALK/i.test(ua), inapp = kakao || /NAVER\\(inapp|Instagram|FBAN|FBAV|Line\\//i.test(ua);
let ask = null;
if ('serviceWorker' in navigator) navigator.serviceWorker.register('sw.js').catch(() => {});
if (matchMedia('(display-mode: standalone)').matches || navigator.standalone) hide();
addEventListener('beforeinstallprompt', e => { e.preventDefault(); ask = e; });
addEventListener('appinstalled', hide);
const guide = () => inapp
  ? `<p>지금 화면(${kakao ? '카카오톡' : '앱 안의 브라우저'})에서는 아이콘을 만들 수 없어요. ${ios ? 'Safari' : 'Chrome'}에서 열어 주세요.</p>` + (kakao ? `<a class="btn" href="kakaotalk://web/openExternal?url=${encodeURIComponent(url)}">다른 브라우저로 열기</a>` : '<p>화면의 메뉴(⋯)에서 ‘다른 브라우저로 열기’를 누르세요.</p>')
  : ios ? '<ol><li>화면 아래의 <b>공유 버튼(네모와 위쪽 화살표)</b>을 누르세요. 안 보이면 <b>⋯</b>를 먼저 누르세요.</li><li><b>홈 화면에 추가</b>를 누르세요.</li><li>오른쪽 위 <b>추가</b>를 누르면 끝나요.</li></ol>'
  : /Android/.test(ua) ? '<ol><li>브라우저 메뉴(<b>⋮</b> 또는 <b>≡</b>)를 누르세요.</li><li><b>홈 화면에 추가</b> 또는 <b>앱 설치</b>를 누르세요.</li><li><b>추가</b>(설치)를 누르면 끝나요.</li></ol>'
  : '<p>휴대폰에서 <b>easy-edu.kr/jp</b>를 연 뒤 이 아이콘을 누르면 바탕화면에 추가할 수 있어요.</p>';
btns.forEach(b => b.addEventListener('click', async () => {
  if (ask) { const p = ask; ask = null; p.prompt(); await p.userChoice; return; }
  $('h2B').innerHTML = guide(); $('how2').showModal();
}));
$('h2X').addEventListener('click', () => $('how2').close());
}
</script>
</body>'''
rep('</body>', how)
assert 'window.claude' not in s and 'fetch(\'data/' not in s
(OUT / 'index.html').write_text(s, encoding='utf-8')
print('ok', len(s))
