"""금정이지어학원 홈페이지를 26년형 시안에서 만든다.

사용: python3 tools/event/geumjeong/build.py   (저장소 맨 위에서)
틀은 tools/event/2026/index.src.html, 사진과 외국어 글꼴은 public/preview/2026/index.html에서 가져온다.
시간표는 기존 홈페이지의 2027년 1월 공지(532, 531)와 12월 정규시간표(528)를 따른다. 회화반, 강사, 후기는 site.py, 학원 안내 페이지는 about.py에 있다.
결과: public/preview/geumjeong/  폴더 하나로 완결되므로(영상 m/, 음성 v/, 다이렉트 direct/, 게시판 board/, 학원 안내 about/) 다른 주소의 맨 위에 올려도 된다.
"""
import json, re, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'public/preview/geumjeong'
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
sub('<title>이지어학원 · 26년형 홈페이지 시안</title>', '<title>금정이지어학원 | 토익, 토스·오픽, 영어·일본어·중국어회화</title><meta name="description" content="금정역 5번 출구 바로 왼쪽 건물, 성인 외국어학원. 스파르타 토익, 저녁 토익반, 토플, 토익스피킹, 오픽, 영어회화, 일본어회화와 JLPT, 중국어회화와 HSK, 1:1 퍼스널. 031-393-2100">')
sub('지점 정보, 시간표, 문구는 아래 script의 B(지점), SUBJ(과목), HERO(첫 화면 말) 표에서 고친다. 글자를 바꾸면 tools/event/fontsub.py 실행', '직접 고치지 말고 tools/event/geumjeong/build.py를 고쳐 다시 만든다')
s = re.sub(r'<details class="tg">.*?</details>', '', s, flags=re.S)
cut('<div class="tr">', '<p class="word"', '')
sub('</style></head><body>', '#road>h2{padding-right:0}.sh2{margin-top:0}\n</style></head><body>')
sub('<span>이지어학원<small data-b="n"></small></span>', '<span>금정이지어학원<small>금정역 5번 출구 앞</small></span>')

# ---------- 메뉴와 학원 안내 페이지 링크 ----------
sub('<a href="#branch">지점</a></nav><a class="tel tn"', '<a href="about/">학원 안내</a><a href="#branch">지점</a></nav><a class="tel tn"')

# ---------- 지점: 금정점만 자료를 두고, 다른 지점은 연락처만 ----------
i = s.index("geumjeong:{n:'금정점'"); j = s.index("};", i)
s = s[:i] + """suwon:{n:'수원역점',st:'수원역점',tel:'031-257-0582',kk:'https://pf.kakao.com/_exlxdKT',map:'https://map.naver.com/p/search/수원역 이지어학원',adr:[['주소','수원시 팔달구 매산로 11, MG서수원빌딩 2층']]},songpa:{n:'송파점',st:'송파점',tel:'02-412-2335',map:'https://map.naver.com/p/search/송파이지어학원',adr:[['주소','서울시 송파구 백제고분로 365, 태문빌딩 4층 (신한은행 건물)']]},snu:{n:'서울대점',st:'서울대점',tel:'02-877-0000',map:'https://map.naver.com/p/search/서울대입구역 이지어학원',adr:[['주소','서울시 관악구 관악로 165 홍빌딩 5층 (1층 롯데리아, 구 피자헛)']]},anyang:{n:'안양점',st:'안양점',tel:'031-465-6969',kk:'https://pf.kakao.com/_ZmxlXT',map:'https://map.naver.com/p/search/안양역 이지어학원',adr:[['주소','안양시 만안구 만안로 210, 5층 (GS25 건물)']]}""" + s[j:]
sub("[['서울',['songpa','snu']],['경기',['suwon','anyang','ansan','geumjeong']]]", "[['금정',['geumjeong']],['다른 지점',['anyang','ansan','suwon','snu','songpa']]]")
js = lambda x: json.dumps(x, ensure_ascii=False)
BIZ = (Path(__file__).parent / 'biz.txt').read_text().strip()
S1, S2, S3, R1, R2, R3, C9, PK, TF = '초급·중급 스파르타', '중급·실전 스파르타', '토플 8주 완성', '초급 정규반', '중급 정규반', '실전 정규반', '900 플러스 Clinic', '왕기초토익 패키지', '토플 8주 완성'
ME = dict(n='금정점', st='금정점', h='금정역 5번 출구 바로 왼쪽, 성인 외국어학원', tel='031-393-2100', kk='https://pf.kakao.com/_TAxnhxj',
          map='https://map.naver.com/p/search/금정이지어학원', ph='geumjeong', alt='금정이지어학원 간판이 보이는 상담 데스크',
          adr=[['평일', '오전 6시 20분~밤 9시 30분 (일요일·공휴일 휴무)'], ['오시는 길', '금정역 5번 출구로 나와 바로 왼쪽 건물 (1층 파리바게뜨)'], ['주소', '경기도 군포시 군포로 745, 금정프라자 5층'],
               ['주차', '건물 안에는 주차할 수 없습니다. 건너편 금정제1공영주차장을 이용해 주세요.'], ['결제', '군포애머니로도 결제할 수 있습니다.']],
          biz=BIZ, v=0, ev='geumjeong', t=['송윤정', '이선주', '김형진', '진희라'], toeic=[
    ['o', '10:30~12:30', S1, '8주 완성, 기초부터', '월~금', '이선주'],
    ['o', '10:00~12:00', S2, '8주 완성, 문제풀이 중심', '월~금', '최경미', 1],
    ['o', '11:00~13:00', TF, '한 반 최대 8명', '월수금', '진희라'],
    ['e', '19:40~21:40', R1, '650점 이상 목표, 8주', '월수', '송윤정'],
    ['e', '19:40~21:40', R2, '750점 이상 목표, 8주', '화목', '송윤정'],
    ['e', '19:40~21:40', R3, '850점 이상 목표, 4주 또는 8주', '월수', '최경미', 1],
    ['a', '17:00~18:15', C9, '매달 선착순 3명', '월수 또는 화목', '송윤정'], ['e', '18:20~19:35', C9, '매달 선착순 3명', '월수', '송윤정'],
    ['', '상담 후 결정', PK, '1:1 2개월과 정규반 2개월', '', '이선주, 송윤정']])
cut('const B={\nsuwon:{', '/* 반을 누르면 열리는 설명', 'const B={\ngeumjeong:' + js(ME) + '};\n')
D = {
    S1: ['토익이 처음이거나 기초부터 다시 잡고 싶은 분', '4주 또는 8주, 1차 1월 4일~27일, 2차 1월 28일~2월 24일', ['월요일부터 금요일까지 매일 2시간, 한 차수에 18회 수업합니다', '수업에 모의토익이 포함됩니다', '교재는 ETS 기출입문서와 기출종합서 LC·RC입니다']],
    S2: ['점수를 짧은 기간에 끌어올리고 싶은 분', '4주 또는 8주, 1차 1월 4일~27일, 2차 1월 28일~2월 24일', ['송파점 최경미 강사와 실시간으로 연결하는 다이렉트 수업입니다', '이론을 정리하고 바로 실전 문제를 풉니다', '강사가 엮은 제본교재를 씁니다']],
    TF: ['유학이나 편입으로 토플 점수가 필요한 분', '1차 1월 4일~27일, 2차 2월 1일~24일, 각 10회', ['Reading, Listening, Speaking, Writing을 모두 다룹니다', '한 반에 최대 8명까지만 받습니다', '교재는 해커스 토플 베이직 네 권입니다']],
    R1: ['퇴근 후 기초부터 시작하는 분', '8주 16회, 1월 4일~2월 24일, 650점 이상 목표', ['문법의 기본기를 다지고 파트별 유형을 익힙니다', '배운 내용은 그날 소화하도록 누적 복습합니다']],
    R2: ['600점대에서 더 올리고 싶은 분', '8주 16회, 1월 5일~2월 26일, 750점 이상 목표', ['실전에 바로 쓰는 유형별 문제풀이를 합니다', '정확성과 속도를 함께 올립니다']],
    R3: ['800점대 이상이 필요한 분', '4주 또는 8주, 850점 이상 목표', ['송파점 최경미 강사의 다이렉트 수업입니다', '시간을 재고 실전처럼 풉니다']],
    C9: ['900점을 넘기고 싶은 분', '75분 수업, 매달 선착순 3명', ['약한 파트를 진단해 집중해서 고칩니다', '저녁 정규반 앞 시간에 이어서 들을 수 있습니다']],
    PK: ['영어 공부 자체가 처음인 분', '4개월 (1:1 2개월, 정규반 2개월)', ['먼저 1:1로 90분씩 주 2회, 두 달 동안 기초를 쌓습니다', '이어서 초급 정규반을 두 달 듣습니다', '이선주, 송윤정 강사가 함께 맡습니다']]}
cut("const D={suwon:{", "\nall:{'토익스피킹 정규반'", 'const D={geumjeong:' + js(D) + ',')
cut('const TR={', '};', 'const TR={geumjeong:' + js([[PK, S1], [S1, R1], [S1, S2, R2], [S2, R3, C9]]))
cut('toeic:{suwon:{p:[[', '\ntoss:{p:', "toeic:{geumjeong:" + js({'g': [
    ['수업에서 하는 일', [['군더더기 없이', '간단명료하게 핵심만 설명하고 문제에 바로 적용합니다.'], ['그날 배운 것은 그날', '당일 배운 내용을 소화하고 누적해서 복습합니다.'], ['단어 시험과 질문 답변', '매시간 단어를 확인하고, 막힌 문제를 하나씩 풀어 줍니다.'], ['시험장처럼', '시간을 재고 풀며 정확성과 속도를 함께 올립니다.']]],
    ['단계별 목표와 교재', [['초급', '650점 이상. ETS 토익 단기공략 650+, ETS 기출입문서'], ['중급', '750점 이상. ETS 토익 단기공략 750+, ETS 기출종합서'], ['실전', '850점 이상. ETS 토익 정기시험 기출문제집 1000']]]]}) + '},')
cut('const BE={', '\n', "const BE={toeic:{all:EB},toss:{all:EB},eng:{all:CB},jp:{all:CB},cn:{all:CB}};")
Z = [['1주일 안에 등록', '교재쿠폰 15,000원'], ['재등록', '5% 할인'], ['이지 자체 환급', '정규반 2개월, 출석 80% 이상이면 60,000원 환급 (국민내일배움카드 발급자)']]
EARLY = "...(Date.now()<Date.parse('2027-01-03T00:00+09:00')?" + js([['겨울특강 조기등록', '1월 2일(토)까지 최대 20만 원 할인']]) + ":[]),"
sub("const TK=[", "const EB=[" + EARLY + js(Z)[1:] + ",CB=[" + EARLY + js([['3개월 등록', '1개월 무료 추가'], ['4개월 등록', '2개월 무료 추가'], ['6개월 등록', '4개월 무료 추가']] + Z)[1:] + ";const TK=[")
sub("let cur=new URLSearchParams(location.search).get('b');if(!B[cur])cur='suwon';", "let cur='geumjeong';")
sub("B[h].st+' 다이렉트'", "BO[h].st+' 다이렉트'")
sub("', '+B[t[1]].st+' 다이렉트'", "', '+BO[t[1]].st+' 다이렉트'")
# 토익 목표에 토플과 패키지를 더한다
sub("RD.toeic.map((r,i)=>[r[0]+' '+r[3],r[1],TR[cur][i]])", "RD.toeic.map((r,i)=>[r[0]+' '+r[3],r[1],TR[cur][i]]).concat(" + js([['토플', '유학, 편입으로 토플이 필요한 분', [TF]], ['1:1과 묶어서 배우기', '기초부터, 또는 900점 이상', [PK, C9]]]) + ")")
sub("[['매일반','1/4~1/26','1/4~2/19'],...(cur==='songpa'?[['월수금반','1/4~1/25','1/4~2/17'],['화목금반','1/5~1/26','1/5~2/19']]:[])]", "[['매일반','1/4~1/27','1/4~2/24'],['월수금반','1/4~1/27','1/4~2/24']]")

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

if (OUT / 'board/notice.json').exists():
    exec((Path(__file__).parent / 'site.py').read_text())   # 기존 홈페이지에서 옮긴 공지·후기

# ---------- 사진과 글꼴 ----------
fonts = re.findall(r'data:font/woff2;base64,([A-Za-z0-9+/=]+)', LIVE)
s = s.replace('@@PRE@@', fonts[0]).replace('@@JP@@', fonts[1]).replace('@@SC@@', fonts[2])
s = s.replace('@@LOGO@@', re.search(r'<img src="(data:image/png[^"]+)"', LIVE)[1]).replace('@@ROOM@@', re.search(r'id="room" src="([^"]+)"', LIVE)[1])
i = LIVE.index('const IMG='); img = json.loads(LIVE[i + 10:LIVE.index('\n', i)].rstrip().rstrip(';'))
for k in ('나수연', '이교희', '조영주', '이민우', 'suwon', 'songpa', 'snu', 'anyang', 'nclass', 'wroom', 'troom'):
    img.pop(k)
img |= json.loads((Path(__file__).parent / 'teachers.json').read_text())
img['geumjeong'] = 'about/i/desk.webp'
s = s.replace('@@IMGS@@', json.dumps(img, ensure_ascii=False))
assert '@@' not in s, re.findall(r'@@\w+', s)
(OUT / 'm').mkdir(parents=True, exist_ok=True)
for v in MP4:
    shutil.copy(ROOT / 'public/event' / v, OUT / 'm')
shutil.copytree(ROOT / 'public/preview/2026/v', OUT / 'v', dirs_exist_ok=True)
(OUT / 'index.html').write_text(s)
subprocess.run([sys.executable, ROOT / 'tools/event/fontsub.py', OUT / 'index.html'], check=True)

exec((Path(__file__).parent / 'about.py').read_text())   # 학원 안내 페이지

# ---------- 다이렉트 페이지 ----------
shutil.copytree(ROOT / 'public/preview/2026/direct', OUT / 'direct', dirs_exist_ok=True)
s = (OUT / 'direct/index.html').read_text()
sub('다이렉트 수업 | 이지어학원', '다이렉트 수업 | 금정이지어학원')
sub('글꼴은 ../board/b.woff2를 같이 쓴다(글자를 바꾸면 tools/event/2026/board/build.py를 다시 실행)', 'tools/event/geumjeong/build.py가 만든다')
for v in MP4:
    sub('/event/' + v, '../m/' + v.split('/')[-1])
sub('../?b=suwon#direct', '../#direct', 2)
sub('<span id="nm">수원역점</span>', '<span id="nm">금정점</span>')
sub('tel:0312570582', 'tel:0313932100')
sub(":'suwon',h=N[k]?'suwon':k", ":'geumjeong'")
sub("if(!N[k])h=k;const u='../?b='+h+(s?'&s='+s:'#direct')", "const u='../'+(s?'?s='+s:'#direct')")
sub("${N[k]?`<a", "${k!=='geumjeong'?`<a")
sub('<a href="../?b=${k}&s=${c[3]}">', '<a href="../?s=${c[3]}">')
sub('src:url(../board/b.woff2) format("woff2")', 'src:url(data:font/woff2;base64,AAAA) format("woff2")')
sub('<meta charset="utf-8">', '<meta charset="utf-8">' + re.search(r'(?s)(<meta charset="utf-8">)(\n<!-- 구글.*?</script>\n.*?</script>)', (ROOT / 'public/preview/2026/index.html').read_text())[2])
sub("['토','13:00~15:00','스피킹 1']]]", "['토','13:00~15:00','스피킹 1'],['화목','18:40~20:00','JLPT N3 기초반'],['토','10:30~12:50','JLPT N1 기초반 (N2 준비)']]]")
sub('<p>전화상담 매일 오전 9시~밤 9시</p>', '<p>전화상담 매일 오전 9시~밤 9시</p><p style="white-space:pre-line;font-size:14px;line-height:1.7;margin-top:14px">' + BIZ + '</p>')
(OUT / 'direct/index.html').write_text(s)
subprocess.run([sys.executable, ROOT / 'tools/event/fontsub.py', OUT / 'direct/index.html'], check=True)
