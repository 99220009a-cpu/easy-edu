"""안양이지어학원 홈페이지를 26년형 시안에서 만든다.

사용: python3 tools/event/anyang/build.py   (저장소 맨 위에서)
틀은 tools/event/2026/index.src.html, 사진과 외국어 글꼴은 public/preview/2026/index.html에서 가져온다.
시간표, 강사, 할인은 시안의 안양점 자료(공개 홍보페이지와 같음)를 그대로 쓰고, 안양점에만 있는 것은 이 파일에서 고친다.
결과: public/preview/anyang/  폴더 하나로 완결되므로(영상 m/, 음성 v/, 다이렉트 direct/, 후기 board/) 다른 주소의 맨 위에 올려도 된다.
"""
import json, re, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'public/preview/anyang'
SRC = (ROOT / 'tools/event/2026/index.src.html').read_text()
LIVE = (ROOT / 'public/preview/2026/index.html').read_text()
MP4 = ('songpa/toeic-high.mp4', 'songpa-speaking/toss.mp4', 'snu-talk/jp.mp4', 'snu-speaking/opic.mp4')
s = SRC


def sub(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:90])
    s = s.replace(old, new)


def cut(start, end, new='', keep_end=True):
    """start부터 end 앞까지(keep_end=False면 end까지)를 new로 바꾼다."""
    global s
    assert s.count(start) == 1, (s.count(start), start[:90])
    i = s.index(start)
    j = s.index(end, i + len(start)) + (0 if keep_end else len(end))
    s = s[:i] + new + s[j:]


# ---------- 머리 ----------
sub('<title>이지어학원 · 26년형 홈페이지 시안</title>', '<title>안양이지어학원 | 토익, 토스·오픽, 영어·일본어·중국어회화</title><meta name="description" content="안양역 안양일번가 앞 성인 외국어학원. 스파르타 토익, 토익스피킹, 오픽, 영어회화, 일본어회화와 JLPT, 중국어회화와 HSK, 1:1 퍼스널. 031-465-6969">')
sub('지점 정보, 시간표, 문구는 아래 script의 B(지점), SUBJ(과목), HERO(첫 화면 말) 표에서 고친다. 글자를 바꾸면 tools/event/fontsub.py 실행', '직접 고치지 말고 tools/event/anyang/build.py를 고쳐 다시 만든다')
s = re.sub(r'<details class="tg">.*?</details>', '', s, flags=re.S)
cut('<div class="tr">', '<p class="word"', '')
sub('</style></head><body>', '#road>h2{padding-right:0}.sh2{margin-top:0}\n</style></head><body>')
sub('<span>이지어학원<small data-b="n"></small></span>', '<span>안양이지어학원<small>안양역 앞</small></span>')

# ---------- 지점: 안양점만 자료를 두고, 다른 지점은 연락처만 ----------
i = s.index("anyang:{n:'안양점'"); j = s.index('\n', s.index("['s','10:00~13:00','정규반'", i))
ay = s[i:j].replace('}};', '}')
assert ay.endswith(']}'), ay[-60:]
new = "['e','19:00~21:00','단기완성반','650+, 750+ 목표, 4주 완성','월~목',''],['s','평일 19:00~21:00\\n토 10:00~13:00','단기완성반','650+, 750+ 목표, 4주 완성','화목토',''],"
ay = ay.replace("['s','10:00~13:00','정규반'", new + "['s','10:00~13:00','정규반'")
cut("geumjeong:{n:'금정점'", "};", """geumjeong:{n:'금정점',st:'금정점',tel:'031-393-2100',map:'https://map.naver.com/p/search/금정이지어학원',adr:[['주소','군포시 군포로 745, 금정프라자 5층']]},suwon:{n:'수원역점',st:'수원역점',tel:'031-257-0582',kk:'https://pf.kakao.com/_exlxdKT',map:'https://map.naver.com/p/search/수원역 이지어학원',adr:[['주소','수원시 팔달구 매산로 11, MG서수원빌딩 2층']]},songpa:{n:'송파점',st:'송파점',tel:'02-412-2335',map:'https://map.naver.com/p/search/송파이지어학원',adr:[['주소','서울시 송파구 백제고분로 365, 태문빌딩 4층 (신한은행 건물)']]},snu:{n:'서울대점',st:'서울대점',tel:'02-877-0000',map:'https://map.naver.com/p/search/서울대입구역 이지어학원',adr:[['주소','서울시 관악구 관악로 165 홍빌딩 5층 (1층 롯데리아)']]}""")
sub("[['서울',['songpa','snu']],['경기',['suwon','anyang','ansan','geumjeong']]]", "[['안양',['anyang']],['다른 지점',['geumjeong','ansan','suwon','songpa','snu']]]")
cut('const B={\nsuwon:{', '/* 반을 누르면 열리는 설명', 'const B={\n' + ay + '};\n')
i, j = s.index("anyang:{'정규반'"), s.index("\nall:{'토익스피킹 정규반'")
dd = s[i:j].replace("anyang:{'정규반'", "anyang:{'단기완성반':['한 달 안에 집중해서 끝내고 싶은 분','4주, 650점 또는 750점 이상',['월~목 저녁반과 화목토반이 있습니다','8주 과정의 정규반을 4주로 줄여 듣습니다']],'정규반'")
cut("const D={suwon:{", "\nall:{'토익스피킹 정규반'", 'const D={' + dd)
i = s.index('anyang:[[', s.index('const TR={')); tr = s[i:s.index('};', i)].replace("'정규반'", "'정규반','단기완성반'")
cut('const TR={', '};', 'const TR={' + tr)
i = s.index("anyang:{g:[['수업에서 하는 일'"); hw = s[i:s.index('\n', i)]
hw = hw.replace("['2시간 200문제 모의토익'", "['수업 녹화 영상','결석했거나 복습이 필요할 때 다시 볼 수 있습니다.'],['종강 후 해답지와 음원','혼자서도 이어서 공부할 수 있도록 드립니다.'],['2시간 200문제 모의토익'")
cut('toeic:{suwon:{p:[[', '\ntoss:{p:', 'toeic:{' + hw)
# 할인과 출석 환급: 공개 홍보페이지(/event/anyang/)와 같은 내용
cut('const BE={', '\n', "const BE={toeic:{anyang:[...T25,['8주, 100% 출석','현금 11만 원 환급'],['8주, 80% 이상 수료','현금 6만 원 환급'],['4주, 100% 출석','현금 3만 원 환급']]},toss:{anyang:B8},eng:{all:TK},jp:{all:TK},cn:{all:TK}};")
sub("let cur=new URLSearchParams(location.search).get('b');if(!B[cur])cur='suwon';", "let cur='anyang';")
sub("const h=TE[n][1]", "const h=TE[n][1]", 0)
sub("B[h].st+' 다이렉트'", "BO[h].st+' 다이렉트'")
sub("', '+B[t[1]].st+' 다이렉트'", "', '+BO[t[1]].st+' 다이렉트'")
sub('B[cur].st,', 'B[cur].st,', s.count('B[cur].st,'))

# ---------- 동작 ----------
sub("'?b='+cur+'&s='+SUBJ[i].k", "'?s='+SUBJ[i].k")
sub("href=\"direct/?b=${cur}&s=${k}\"", "href=\"direct/?s=${k}\"")
sub("direct/?b=${cur}&s=toeic#class", "direct/?s=toeic#class")
sub("$$('[data-dir]').forEach(e=>e.href='direct/?b='+cur);", '')
for v in MP4:
    s = s.replace('/event/' + v, 'm/' + v.split('/')[-1])
sub("...(b===B.suwon&&Date.now()<Date.parse('2026-12-30T00:00+09:00')?[['1월 등록','12월 29일(화)까지. 반마다 정원이 있어 일찍 마감될 수 있습니다.']]:[]),", '')
sub("...(B[cur]===b?[]:[['시간표','준비하고 있습니다. 전화로 물어보시면 바로 안내해 드립니다.']])", '')
cut('document.title=`', 'teach()', '')
cut("$('dl2').textContent=", '}\nfunction mark()', "$('dl1').textContent='1월반 개강일';")
sub("if(!ob)history.replaceState(null,'','?b='+k)", '')
cut("$('tgb').onclick=", 'function onScroll()')
sub("history.replaceState(null,'','?b='+cur);setTimeout", "history.replaceState(null,'',location.pathname);setTimeout")

exec((Path(__file__).parent / 'site.py').read_text())   # 기존 홈페이지에서 옮긴 공지·후기

# ---------- 사진과 글꼴 ----------
fonts = re.findall(r'data:font/woff2;base64,([A-Za-z0-9+/=]+)', LIVE)
s = s.replace('@@PRE@@', fonts[0]).replace('@@JP@@', fonts[1]).replace('@@SC@@', fonts[2])
s = s.replace('@@LOGO@@', re.search(r'<img src="(data:image/png[^"]+)"', LIVE)[1]).replace('@@ROOM@@', re.search(r'id="room" src="([^"]+)"', LIVE)[1])
i = LIVE.index('const IMG='); img = json.loads(LIVE[i + 10:LIVE.index('\n', i)].rstrip().rstrip(';'))
for k in ('나수연', '이교희', '이민우', 'suwon', 'songpa', 'snu', 'nclass', 'wroom', 'troom'):
    img.pop(k)
img |= json.loads((Path(__file__).parent / 'teachers.json').read_text())
s = s.replace('@@IMGS@@', json.dumps(img, ensure_ascii=False))
assert '@@' not in s, re.findall(r'@@\w+', s)
(OUT / 'm').mkdir(parents=True, exist_ok=True)
for v in MP4:
    shutil.copy(ROOT / 'public/event' / v, OUT / 'm')
shutil.copytree(ROOT / 'public/preview/2026/v', OUT / 'v', dirs_exist_ok=True)
(OUT / 'index.html').write_text(s)
subprocess.run([sys.executable, ROOT / 'tools/event/fontsub.py', OUT / 'index.html'], check=True)

# ---------- 다이렉트 페이지 ----------
shutil.copytree(ROOT / 'public/preview/2026/direct', OUT / 'direct', dirs_exist_ok=True)
s = (OUT / 'direct/index.html').read_text()
sub('다이렉트 수업 | 이지어학원', '다이렉트 수업 | 안양이지어학원')
sub('글꼴은 ../board/b.woff2를 같이 쓴다(글자를 바꾸면 tools/event/2026/board/build.py를 다시 실행)', 'tools/event/anyang/build.py가 만든다')
for v in MP4:
    sub('/event/' + v, '../m/' + v.split('/')[-1])
sub('../?b=suwon#direct', '../#direct', 2)
sub('<span id="nm">수원역점</span>', '<span id="nm">안양점</span>')
sub('tel:0312570582', 'tel:0314656969')
sub(":'suwon',h=N[k]?'suwon':k", ":'anyang'")
sub("if(!N[k])h=k;const u='../?b='+h+(s?'&s='+s:'#direct')", "const u='../'+(s?'?s='+s:'#direct')")
sub("${N[k]?`<a", "${k!=='anyang'?`<a")
sub('<a href="../?b=${k}&s=${c[3]}">', '<a href="../?s=${c[3]}">')
sub('src:url(../board/b.woff2) format("woff2")', 'src:url(data:font/woff2;base64,AAAA) format("woff2")')
sub('<meta charset="utf-8">', '<meta charset="utf-8">' + re.search(r'(?s)(<meta charset="utf-8">)(\n<!-- 구글.*?</script>\n.*?</script>)', (ROOT / 'public/preview/2026/index.html').read_text())[2])
(OUT / 'direct/index.html').write_text(s)
subprocess.run([sys.executable, ROOT / 'tools/event/fontsub.py', OUT / 'direct/index.html'], check=True)
