"""안산이지어학원 홈페이지를 26년형 시안에서 만든다.

사용: python3 tools/event/ansan/build.py   (저장소 맨 위에서)
틀은 tools/event/2026/index.src.html, 사진과 외국어 글꼴은 public/preview/2026/index.html에서 가져온다.
시간표는 기존 홈페이지의 2027년 겨울방학특강 공지(1997), 신규생 공지(2002), 과목별 시간표 페이지를 따른다. 회화반, 강사, 후기는 site.py, 학원 안내 페이지는 about.py에 있다.
결과: public/preview/ansan/  폴더 하나로 완결되므로(영상 m/, 음성 v/, 다이렉트 direct/, 게시판 board/, 학원 안내 about/) 다른 주소의 맨 위에 올려도 된다.
"""
import json, re, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'public/preview/ansan'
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
sub('<title>이지어학원 · 26년형 홈페이지 시안</title>', '<title>안산이지어학원 | 이교희 토익, 토스·오픽, 영어·일본어·중국어회화</title><meta name="description" content="4호선 중앙역 1번 출구에서 걸어서 5분, 안산 메가박스 건물 6층 성인 외국어학원. 이교희 토익 스파르타, 토플, 토익스피킹, 오픽, 영어회화, 일본어회화와 JLPT, EJU, 중국어회화와 HSK, 1:1 퍼스널. 031-439-0550">')
sub('지점 정보, 시간표, 문구는 아래 script의 B(지점), SUBJ(과목), HERO(첫 화면 말) 표에서 고친다. 글자를 바꾸면 tools/event/fontsub.py 실행', '직접 고치지 말고 tools/event/ansan/build.py를 고쳐 다시 만든다')
s = re.sub(r'<details class="tg">.*?</details>', '', s, flags=re.S)
cut('<div class="tr">', '<p class="word"', '')
sub('</style></head><body>', '#road>h2{padding-right:0}.sh2{margin-top:0}\n</style></head><body>')
sub('<span>이지어학원<small data-b="n"></small></span>', '<span>안산이지어학원<small>중앙역 1번 출구, 메가박스 건물</small></span>')

# ---------- 메뉴와 학원 안내 페이지 링크 ----------
sub('<a href="#branch">지점</a></nav><a class="tel tn"', '<a href="about/">학원 안내</a><a href="#branch">지점</a></nav><a class="tel tn"')

# ---------- 지점: 안산점만 자료를 두고, 다른 지점은 연락처만 ----------
i = s.index("ansan:{n:'안산점'"); j = s.index("};", i)
s = s[:i] + """suwon:{n:'수원역점',st:'수원역점',tel:'031-257-0582',kk:'https://pf.kakao.com/_exlxdKT',map:'https://map.naver.com/p/search/수원역 이지어학원',adr:[['주소','수원시 팔달구 매산로 11, MG서수원빌딩 2층']]},songpa:{n:'송파점',st:'송파점',tel:'02-412-2335',map:'https://map.naver.com/p/search/송파이지어학원',adr:[['주소','서울시 송파구 백제고분로 365, 태문빌딩 4층 (신한은행 건물)']]},snu:{n:'서울대점',st:'서울대점',tel:'02-877-0000',map:'https://map.naver.com/p/search/서울대입구역 이지어학원',adr:[['주소','서울시 관악구 관악로 165 홍빌딩 5층 (1층 롯데리아, 구 피자헛)']]},anyang:{n:'안양점',st:'안양점',tel:'031-465-6969',kk:'https://pf.kakao.com/_ZmxlXT',map:'https://map.naver.com/p/search/안양역 이지어학원',adr:[['주소','안양시 만안구 만안로 210, 5층 (GS25 건물)']]},geumjeong:{n:'금정점',st:'금정점',tel:'031-393-2100',kk:'https://pf.kakao.com/_TAxnhxj',map:'https://map.naver.com/p/search/금정이지어학원',adr:[['주소','군포시 군포로 745, 금정프라자 5층 (1층 파리바게뜨)']]}""" + s[j:]
sub("[['서울',['songpa','snu']],['경기',['suwon','anyang','ansan','geumjeong']]]", "[['안산',['ansan']],['다른 지점',['geumjeong','anyang','suwon','snu','songpa']]]")
js = lambda x: json.dumps(x, ensure_ascii=False)
BIZ = (Path(__file__).parent / 'biz.txt').read_text().strip()
S0, S1, S2, SP = '왕기초·초급 스파르타', '초급·중급 스파르타', '중급·실전 스파르타', '스파르타 Plus'
R1, R2, R3, R4 = '초급 정규반', '중급 정규반', '초급 단과반', '초급 주말반'
C9, PK, TF, TT = '900 플러스 Clinic', '왕기초 1:1 패키지', '토플 8주 완성', '중고등학생 토플'
D1, D2 = '토익 저녁 다이렉트', '토익 토요 다이렉트'
L2 = '이교희'
ME = dict(n='안산점', st='안산점', h='중앙역 1번 출구에서 걸어서 5분, 성인 외국어학원', tel='031-439-0550', kk='https://pf.kakao.com/_yTRFC',
          map='https://map.naver.com/p/search/안산이지어학원', ph='ansan', alt='안산이지어학원 간판이 보이는 상담 데스크',
          adr=[['오시는 길', '4호선·수인분당선 중앙역 1번 출구에서 걸어서 5분, 안산 메가박스 건물'], ['주소', '경기도 안산시 단원구 고잔2길 41, 신양프라자 6층'],
               ['주차', '건물 지하 1~4층. 학원에서 결제하면 30분에 600원입니다. 야외 공영주차장은 할인되지 않습니다.'], ['결제', '안산화폐 다온으로도 결제할 수 있습니다.']],
          biz=BIZ, v=0, ev='ansan', t=[L2, '이민아', '공미영', '진희라'], toeic=[
    ['o', '08:50~10:50', S2, '850점 이상 목표, 4주+4주', '월~금', L2],
    ['o', '11:00~13:00', S1, '750점 이상 목표, 4주+4주', '월~금', L2],
    ['a', '13:20~15:20', S0, '600점 이상 목표, 4주+4주', '월~금', L2],
    ['', '시간은 전화로 확인', SP, '스파르타에 문법정리나 실전풀이 더하기', '', L2],
    ['a', '15:30~17:10', R3, '7주 21회와 모의고사 1회', '월수금', L2],
    ['e', '18:40~20:10', R2, '8주 20회, 700점 목표', '월수금', L2],
    ['e', '20:10~21:40', R1, '8주 20회, 550점 목표', '월수금', L2],
    ['s', '10:00~14:00', R4, '7주 7회', '토', L2],
    ['a', '15:30~16:45', C9, '매달 선착순 3명', '월수 또는 화목', L2], ['a', '17:00~18:15', C9, '매달 선착순 3명', '월수', L2],
    ['', '상담 후 결정', PK, '1:1 20시간과 초급반', '', L2],
    ['e', '18:50~20:50\n19:40~21:30', D1, '600~700점 목표', '월수 또는 화목', '최경미', 1],
    ['s', '10:00~13:00', D2, '700~800점 목표', '토', '최경미', 1],
    ['o', '11:00~13:00', TF, '한 반 최대 8명', '월수금', '진희라'],
    ['e', '18:00~20:00', TT, '토플 베이직, 6개월 과정', '화목', '']])
cut('const B={\nsuwon:{', '/* 반을 누르면 열리는 설명', 'const B={\nansan:' + js(ME) + '};\n')
W2 = '1차 1월 4일~27일, 2차 1월 28일~2월 24일, 각 18회'
D = {
    S0: ['토익이 처음이거나 영어 기초가 없는 분', W2, ['1차에 왕기초, 2차에 초급을 듣고 600점 이상을 목표로 합니다', '매일 2시간 수업하고 모의토익을 봅니다', '교재는 토익문법정리 RC·LC와 「토익 마법 2주의 기적」 세 권입니다']],
    S1: ['기초는 있지만 점수가 낮거나 오래 쉰 분', W2, ['1차에 초급, 2차에 중급을 듣고 750점 이상을 목표로 합니다', '매일 2시간 수업하고 모의토익을 봅니다', '교재는 「토익 마법 2주의 기적」 세 권과 「990」 두 권입니다']],
    S2: ['방학 동안 고득점까지 끌어올리고 싶은 분', W2, ['1차에 중급, 2차에 실전을 듣고 850점 이상을 목표로 합니다', '매일 2시간 수업하고 모의토익을 봅니다', '교재는 「토익 마법 2주의 기적 990」 두 권과 실전 교재 네 권입니다']],
    SP: ['스파르타반만으로 부족한 부분을 더 채우고 싶은 분', '4주 과정', ['초급 Plus는 초급 스파르타에 토익문법정리를 더합니다', '중급 Plus는 중급 스파르타에 실전 문제풀이를 더합니다', '달마다 시간이 달라 전화로 확인해 주세요. 031-439-0550']],
    R3: ['낮 시간에 주 3회로 기초를 잡고 싶은 분', '7주 21회, 1월 6일~2월 24일', ['문법의 기본기를 다지고 바로 문제풀이에 적용합니다', '모의고사를 한 번 봅니다', '교재는 「토익 마법 2주의 기적」 세 권입니다']],
    R1: ['퇴근 후 기초부터 시작하는 분', '8주 20회, 1월 4일~2월 24일', ['문법의 기본기를 다지고 바로 문제풀이에 적용합니다', '교재는 「토익 마법 2주의 기적」 세 권입니다']],
    R2: ['퇴근 후 점수를 더 올리고 싶은 분', '8주 20회, 1월 4일~2월 24일', ['실전에 바로 쓰는 유형별 문제풀이를 합니다', '교재는 「토익 마법 2주의 기적 990」 두 권입니다']],
    R4: ['평일이 바빠 토요일에 몰아서 듣고 싶은 분', '7주 7회, 1월 9일~2월 27일', ['토요일 네 시간 동안 LC와 RC를 함께 배웁니다', '교재는 「토익 마법 2주의 기적」 세 권입니다']],
    C9: ['최근 6개월 안에 750점 이상을 받았거나, 3개월 안에 중급 스파르타를 들은 분', '20분 상담 1회와 75분 수업 8회, 매달 선착순 3명', ['약한 파트를 진단해 집중해서 고칩니다', '실전반 강의 5회분을 함께 드립니다', '이교희 강사가 직접 맡습니다']],
    PK: ['영어 공부 자체가 처음인 분', '1:1 맞춤 20시간과 초급반', ['먼저 1:1로 20시간 동안 기초 문법을 쌓습니다', '이어서 듣는 토익 초급반은 무료입니다']],
    D1: ['퇴근 후 문제풀이까지 이어 가고 싶은 분', '2~4개월, 600~700점 목표', ['송파점 최경미 강사의 수업을 라이브로 들을 수 있습니다', '모르는 것은 마이크로 바로 묻습니다']],
    D2: ['토요일에 이론과 문제풀이를 함께 하고 싶은 분', '토요일 3시간, 700~800점 목표', ['송파점 최경미 강사의 수업을 라이브로 들을 수 있습니다', '시간을 재고 실전처럼 풉니다']],
    TF: ['유학이나 편입으로 토플 점수가 필요한 분', '1차 1월 4일~27일, 2차 2월 1일~24일, 각 10회', ['Reading, Listening, Speaking, Writing을 모두 다룹니다', '한 반에 최대 8명까지만 받습니다', '교재는 해커스 토플 베이직 네 권입니다']],
    TT: ['해외 학교 진학이나 유학을 준비하는 중고등학생', '6개월 과정', ['토플 베이직으로 네 영역의 기초를 쌓습니다', '학교가 끝난 뒤 화목 저녁에 수업합니다']]}
cut("const D={suwon:{", "\nall:{'토익스피킹 정규반'", 'const D={ansan:' + js(D) + ',')
cut('const TR={', '};', 'const TR={ansan:' + js([[PK, S0], [S1, R1, R3, R4], [S2, R2, D1], [S2, SP, C9, D2]]))
cut('toeic:{suwon:{p:[[', '\ntoss:{p:', "toeic:{ansan:" + js({'g': [
    ['이교희 토익이 다른 점', [['토익만 9년째', '2018년 개원부터 안산점 토익을 맡았습니다. 누적 수강생 5,000명, 누적 강의 15,000시간을 넘겼습니다.'], ['저자가 직접 하는 강의', '「토익 마법 2주의 기적」 RC·LC, 990 RC·LC, 실전편을 쓴 강사가 그 교재로 가르칩니다.'], ['실제 시험에 나오는 것부터', '기출 자료를 바탕으로 자주 나오는 정답과 오답의 유형을 반복합니다.'], ['시간 안에 푸는 연습', '시간을 재고 풀며 빠르고 정확한 풀이를 익힙니다.'], ['빠진 수업은 영상으로', '결석하면 보강 영상을 드립니다.']]],
    ['단계별 목표와 교재', [['초급', '문법의 기본기를 다지며 바로 문제에 적용합니다. 토익 마법 2주의 기적 RC·LC와 워크북'], ['중급', '실전에 바로 쓰는 유형별 문제풀이를 합니다. 토익 마법 2주의 기적 990 RC·LC'], ['실전', '유형별 공략법을 반복해 훈련합니다. 토익 마법 2주의 기적 실전편과 예상문제집']]],
    ['목표를 일찍 이루면', ['토익 목표 점수를 일찍 받으면 남은 실전반을 토익스피킹이나 오픽으로 바꿀 수 있습니다']]]}) + '},')
cut('const BE={', '\n', "const BE={toeic:{all:EB},toss:{all:SB},eng:{all:CB},jp:{all:CB},cn:{all:CB}};")
Z = [['친구와 함께 등록', '교재 1권'], ['재등록', '5% 할인'], ['이지 자체 환급', '정규반 2개월, 출석 80% 이상이면 60,000원 환급 (국민내일배움카드 발급자)']]
EARLY = "...(Date.now()<Date.parse('2027-01-03T00:00+09:00')?" + js([['겨울특강 조기등록', '1월 2일(토)까지 최대 20만 원 할인']]) + ":[]),"
TB_ = [['토익 스파르타', '1개월 3만 원, 2개월 20만 원 할인'], ['토익 정규반', '2개월 3만 원, 4개월 20만 원, 6개월 30만 원 할인']]
CB_ = [['연간수강권', '6개월 수강료로 1년 수강'], ['3개월 등록', '1개월 무료 추가'], ['4개월 등록', '2개월 무료 추가'], ['6개월 등록', '4개월 무료 추가']]
sub("const TK=[", "const EB=[" + EARLY + js(TB_ + Z)[1:] + ",SB=[" + EARLY + js(Z)[1:] + ",CB=[" + js(CB_ + Z)[1:] + ";const TK=[")
sub("let cur=new URLSearchParams(location.search).get('b');if(!B[cur])cur='suwon';", "let cur='ansan';")
sub("B[h].st+' 다이렉트'", "BO[h].st+' 다이렉트'")
sub("', '+B[t[1]].st+' 다이렉트'", "', '+BO[t[1]].st+' 다이렉트'")
# 토익 목표에 토플과 패키지를 더한다
sub("RD.toeic.map((r,i)=>[r[0]+' '+r[3],r[1],TR[cur][i]])", "RD.toeic.map((r,i)=>[r[0]+' '+r[3],r[1],TR[cur][i]]).concat(" + js([['토플', '유학, 편입, 해외 진학으로 토플이 필요한 분', [TF, TT]], ['1:1과 소수로 집중하기', '기초부터, 또는 900점 이상', [PK, C9]]]) + ")")
sub("[['매일반','1/4~1/26','1/4~2/19'],...(cur==='songpa'?[['월수금반','1/4~1/25','1/4~2/17'],['화목금반','1/5~1/26','1/5~2/19']]:[])]", "[['매일반','1/4~1/27','1/4~2/24'],['월수금반','1/4~1/27','1/4~2/24'],['토요반','','1/9~2/27']]")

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
for k in ('나수연', '조영주', '이민우', 'suwon', 'songpa', 'snu', 'anyang', 'nclass', 'wroom', 'troom'):
    img.pop(k)
img |= json.loads((Path(__file__).parent / 'teachers.json').read_text())
img['ansan'] = 'about/i/desk.webp'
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
sub('다이렉트 수업 | 이지어학원', '다이렉트 수업 | 안산이지어학원')
sub('글꼴은 ../board/b.woff2를 같이 쓴다(글자를 바꾸면 tools/event/2026/board/build.py를 다시 실행)', 'tools/event/ansan/build.py가 만든다')
for v in MP4:
    sub('/event/' + v, '../m/' + v.split('/')[-1])
sub('../?b=suwon#direct', '../#direct', 2)
sub('<span id="nm">수원역점</span>', '<span id="nm">안산점</span>')
sub('tel:0312570582', 'tel:0314390550')
sub(":'suwon',h=N[k]?'suwon':k", ":'ansan'")
sub("if(!N[k])h=k;const u='../?b='+h+(s?'&s='+s:'#direct')", "const u='../'+(s?'?s='+s:'#direct')")
sub("${N[k]?`<a", "${k!=='ansan'?`<a")
sub('<a href="../?b=${k}&s=${c[3]}">', '<a href="../?s=${c[3]}">')
sub('src:url(../board/b.woff2) format("woff2")', 'src:url(data:font/woff2;base64,AAAA) format("woff2")')
sub('<meta charset="utf-8">', '<meta charset="utf-8">' + re.search(r'(?s)(<meta charset="utf-8">)(\n<!-- 구글.*?</script>\n.*?</script>)', (ROOT / 'public/preview/2026/index.html').read_text())[2])
sub("['토','13:00~15:00','스피킹 1']]]", "['토','13:00~15:00','스피킹 1'],['화목','18:40~20:00','JLPT N3 기초반'],['토','10:30~12:50','JLPT N1 기초반 (N2 준비)']]]")
sub('<p>전화상담 매일 오전 9시~밤 9시</p>', '<p>전화상담 매일 오전 9시~밤 9시</p><p style="white-space:pre-line;font-size:14px;line-height:1.7;margin-top:14px">' + BIZ + '</p>')
(OUT / 'direct/index.html').write_text(s)
subprocess.run([sys.executable, ROOT / 'tools/event/fontsub.py', OUT / 'direct/index.html'], check=True)
