# build.py가 exec으로 읽는다. 기존 홈페이지에만 있던 안내(인사말, 연혁, 레벨별 교재, 시험 비교, 자체 환급, 사진)를 한 페이지에 모은다.
def tb(head, rows, cap=''):
    h = ''.join(f'<th scope="col">{x}</th>' for x in head)
    r = ''.join('<tr>' + ''.join(f'<th scope="row">{x}</th>' if i == 0 else f'<td data-h="{head[i]}">{x}</td>' for i, x in enumerate(y)) + '</tr>' for y in rows)
    return (f'<h3>{cap}</h3>' if cap else '') + f'<table><thead><tr>{h}</tr></thead><tbody>{r}</tbody></table>'


ul = lambda a: '<ul>' + ''.join(f'<li>{x}</li>' for x in a) + '</ul>'
LV = ['단계', '누구에게', '교재', '기간']
PH = [('building', '금정프라자 외벽의 금정이지어학원 간판'), ('desk', '상담 데스크'), ('desk2', '정면에서 본 상담 데스크'), ('wall', '벽에 붙은 금정이지어학원 로고와 이름'), ('67', '세계지도와 나무 그림이 있는 강의실'), ('70', '창가에 책상이 줄지어 있는 강의실'), ('69', '책상 달린 의자를 둘러 놓은 회화 강의실'), ('189', '1:1 수업을 하는 작은 강의실'),
      ('283', '원어민 강사와 둘러앉아 하는 수업'), ('284', '화이트보드 앞에서 설명하는 원어민 강사'), ('285', '원어민 회화 수업'), ('188', '기업체와 학교로 나가는 출강 수업'), ('station', '금정역 앞 조형물'), ('72', '금정이지어학원 로고 표지'), ('gift', '성탄절에 준비한 선물')]
SEC = [
    ('hello', '인사말', '''<p class="lead">이지에서 이룬 꿈, 난 다시 누군가의 꿈이 된다</p>
<p>이지는 여러분의 경쟁력입니다. 누군가의 꿈이 될 것입니다. 미래를 바라보는 혜안과 실천하는 정신으로 20년이 넘는 세월을 이끌어 왔고, 그 길을 함께해 주신 모든 분께 감사드립니다. 이지에서 성장한 인재들이 이지의 자랑이고, 지금 공부하는 여러분이 이지의 믿음입니다.</p>
<p>이지어학원은 1993년에 시작해 여러 시행착오를 헤치며 2017년 주식회사로 발전했습니다. 서울과 경기도에 지점을 둔 (주)이지교육은 이지어학원, 이지출강, 이지 해외컨설팅을 바탕으로 참된 외국어 교육과 인재 양성에 힘쓰고 있습니다.</p>
<p>우리나라가 지금까지 발전할 수 있었던 힘은 교육으로 인재를 길러 낸 데 있다고 생각합니다. 21세기에 외국어는 개인과 국가의 경쟁력이 되었습니다. 여기에 발맞춰 학생, 강사, 관리교사가 서로 소통하는 트라이앵글 시스템을 만들었습니다. 온라인 강의라는 새로운 모습으로도 다가가며, 열정과 변화로 고객이 만족하는 학원이 되겠습니다.</p>
<h3>기업이념</h3><p>이지(easy)라는 이름처럼 누구나 쉽게 배워 작은 꿈을 이루고, 또 누군가의 꿈이 될 수 있도록 최선을 다합니다.</p>
<h3>경영원칙 3S</h3>''' + ul(['<b>Smile</b> 고객에게 웃음을 줍니다', '<b>Service</b> 고객에게 질 좋은 교육을 합니다', '<b>Satisfaction</b> 고객에게 감동을 줍니다']) + '<h3>수상</h3>' + ul(['경기지역 수강만족도 우수학원', '대한민국 우수교육기관 외국어부문 선정'])),
    ('history', '연혁', tb(['연도', '내용'], [['1993년', '이지어학원 시작'], ['2017년', '이지어학원 설립, (주)이지교육 설립. 영어, 일본어, 중국어, 토익, JLPT, JPT, HSK 운영. 수원역지점, 수원아주대지점'], ['2018년', '안산중앙역지점, 송파석촌역지점'], ['2019년', '서울대입구점 인수(구 글로벌어학원), 안양역점 인수(구 민병철어학원), 산본역점 개원'], ['2020년', '(주)이지교육 출강사업부'], ['2021년', '<b>금정역점 개원</b>']])),
    ('start', '등록 절차', '<ol>' + ''.join(f'<li><b>{a}</b><p>{b}</p></li>' for a, b in [('전화상담, 방문상담', '031-393-2100으로 전화하시거나 학원에 들러 주세요. 누구나 상담받고 수강료를 안내받을 수 있습니다.'), ('교육플래너와 1:1 상담', '외국어 기초가 없어도 됩니다. 원장과 실장이 설명과 테스트로 과목과 강사를 추천합니다.'), ('레벨 테스트와 컨설팅', '설문지와 레벨 테스트를 바탕으로 단계와 공부 방법을 정합니다.'), ('등록과 수강증 발급', '수강 신청을 하면 강의실과 편의시설, 수업 중에 알아 둘 것을 안내합니다.'), ('Start Lesson', '개강일에 강의실로 오시면 됩니다.')]) + '</ol>'),
    ('level', '레벨과 교재',
     tb(LV, [['STEP Basic', '영어회화가 처음인 분, 내국인 강사', 'Four Corners, Basic Grammar in Use', '2~4개월'], ['STEP 1', '기본 문형으로 말하고 싶은 분, 내국인 강사', 'Four Corners, Basic Grammar in Use', '2~4개월'], ['STEP 2', '원어민 수업을 시작하는 분', 'Four Corners, Interchange', '2~4개월'], ['STEP 3', '원어민과 길게 말하고 싶은 분', 'Four Corners, Interchange', '4~6개월'], ['STEP 4', '주제 토론을 하고 싶은 분', '강사가 나눠 주는 자료', '4~6개월']], '영어회화')
     + tb(LV, [['1단계 입문', '히라가나부터 시작하는 분', '다이스키 일본어 1', '2개월'], ['2단계 초급', '입문을 마친 분', '다이스키 일본어 2', '2개월'], ['3단계 초중급', '초급을 마친 분', '다이스키 일본어 3', '2~3개월'], ['4단계 중급', '원어민 회화를 시작하는 분', '스쿠스쿠 일본어 2, 3', '4~8개월'], ['5단계 중고급', '프리토킹을 하고 싶은 분', '아리가또 일본어 프리토킹 1, 2', '4~8개월'], ['고급', '의견을 자유롭게 말하고 싶은 분', '강사가 나눠 주는 자료', '4~6개월']], '일본어회화')
     + tb(['급수', '교재', '기간'], [['JLPT N4', 'JLPT 한권으로 끝내기 N4', '4개월'], ['JLPT N3', 'JLPT 한권으로 끝내기 N3', '3~4개월'], ['JLPT N2', 'JLPT 한권으로 끝내기 N2', '3~4개월'], ['JLPT N1', 'JLPT 한권으로 끝내기 N1', '6개월']], 'JLPT')
     + tb(['단계', '내용', '기간'], [['입문', '발음과 성조, 짧은 생활 회화', '3개월'], ['초급', '자주 쓰는 문장 패턴', '4개월'], ['초중급', '상황별로 길게 말하기', '4개월'], ['중고급', '문화와 사회 주제로 대화', '4~6개월']], '중국어회화')
     + tb(['단계', '기간'], [['입문', '1개월'], ['HSK 3급', '1개월'], ['HSK 4급', '2~3개월'], ['HSK 5급', '3개월'], ['HSK 6급', '3~4개월'], ['BCT, 중국어 오픽', '2~3개월']], 'HSK 학습 계획, 현지인 강사')
     + tb(['단계', '목표', '교재'], [['초급', '650점 이상', 'ETS 토익 단기공략 650+, ETS 기출입문서'], ['중급', '750점 이상', 'ETS 토익 단기공략 750+, ETS 기출종합서'], ['실전', '850점 이상', 'ETS 토익 정기시험 기출문제집 1000']], '토익')
     + tb(['언어', '과정', '기간'], [['한국어', '기초부터 중고급', '단계마다 2~4개월'], ['베트남어', '초급, 중급', '단계마다 2~4개월'], ['러시아어', '초급, 중급', '단계마다 2~4개월'], ['스페인어', '초급', '2~4개월']], '한국어와 제2외국어 1:1')),
    ('compare', '토스와 오픽 비교', '<p class="lead">정해진 틀로 정확하게 말한다면 토스, 내 이야기를 유창하게 한다면 오픽</p>' + tb(['항목', '토익스피킹', '오픽'], [['응시료', '77,000원', '78,100원'], ['시험일', '매주 토요일, 일요일', '매일'], ['성적 발표', '5일 뒤', '일주일 뒤'], ['다시 보기', '제한 없음', '25일에 한 번 (면제 규정 별도)'], ['등급', '점수와 레벨', '9개 등급'], ['문항과 시간', '5개 유형 11문항, 약 20분', '12~15문항, 40분'], ['유효기간', '2년', '2년'], ['내용', '비즈니스와 일상 상황', '일상회화'], ['문제', '한 번 들려주고 화면에 글이 나옵니다', '다시 들을 수 있고 화면에 글이 없습니다'], ['평가', '정확성', '유창성']])
     + '<p class="nt">응시료와 일정은 바뀔 수 있으니 시험 홈페이지에서 확인해 주세요.</p>' + tb(['목표 등급', '최소 학습 시간'], [['IL', '40시간'], ['IM1', '50시간'], ['IM2, IM3', '70시간'], ['IH', '100시간'], ['AL', '120시간']], '등급별로 필요한 공부 시간')),
    ('support', '환급과 할인', '<p class="lead">정규반을 2개월 듣고 80% 이상 출석하면 60,000원을 돌려드립니다</p>' + ul(['<b>대상</b> 국민내일배움카드를 발급받은 재직자와 구직자. 카드를 신청하고 발급을 기다리는 중이어도 됩니다.', '<b>과목</b> 정규반 전체 강좌. 학원에 와서 듣는 수업만 해당합니다.', '<b>방법</b> 어떤 카드로 결제해도 되고, 스마트폰 출결 앱으로 출석을 확인합니다.', '<b>지급</b> 출석률 80%를 넘기면 통장으로 보내 드립니다.', '<b>신청</b> 횟수 제한 없이 매달 신청할 수 있고, 개강한 뒤에 등록해도 됩니다.', '<b>순서</b> 카드 신청, 학원 등록, 신청 서류 한 장 작성', '<b>카드 발급 문의</b> 고용노동부 고객상담센터 1350'])
     + tb(['등록 기간', '무료로 더 듣는 기간', '최대 환급'], [['3개월', '1개월', '120,000원'], ['4개월', '2개월', '180,000원'], ['6개월', '4개월', '240,000원']], '회화를 길게 등록하면') + '<p class="nt">최대 환급은 무료 기간을 더한 전체 수강 기간에 출석률을 채웠을 때의 금액입니다. 신청 전에 전화로 확인해 주세요.</p>'
     + '<h3>그 밖의 혜택</h3>' + ul(['등록하고 1주일 안이면 교재쿠폰 15,000원', '재등록 5% 할인', '군포애머니로 결제할 수 있습니다', '퍼스널 1:1을 4개월 등록하면 정규반 1개월, 6개월 등록하면 정규반 2개월 무료']) + '<p class="nt">혜택마다 조건이 다르고 함께 적용되지 않을 수 있습니다. 031-393-2100으로 확인해 주세요.</p>'),
    ('near', '가까운 지점 수업', '<p>금정점에 원하는 시간이 없으면 가까운 산본점과 안산점 수업도 안내해 드립니다. 12월 시간표 기준이라 등록 전에 전화로 확인해 주세요.</p>'
     + tb(['반', '요일', '시간'], [['STEP Basic', '화목', '10:00~11:30'], ['STEP 1', '월수', '10:00~11:20'], ['STEP 2', '화목', '11:40~13:10'], ['STEP 3', '화목', '10:00~11:30'], ['STEP 4', '월수', '10:00~11:30']], '산본점 오전 영어회화')
     + tb(['반', '시간', '강사'], [['일본어회화 1단계', '10:00~13:00', '박혜진'], ['일본어회화 2단계', '10:00~13:00', '권은정'], ['일본어회화 3단계', '10:00~13:00', '김규린'], ['일본어회화 4단계', '10:00~13:00', '아유카'], ['일본어회화 5단계', '10:00~13:00', '히토시'], ['JLPT N3', '10:00~13:00', '심혜인'], ['JLPT N2', '13:30~16:30', '심혜인']], '안산점 토요집중 일본어')),
    ('company', '기업체 출강', '<p class="lead">회사와 학교로 찾아가 가르칩니다</p><p>영어, 일본어, 중국어 회화와 비즈니스 외국어, 토익, 토익스피킹, 오픽 등 필요한 과정을 회사 일정에 맞춰 진행합니다. 제휴를 원하는 기업과 단체도 문의해 주세요.</p><p><a class="big" href="tel:07077210550">070-7721-0550</a></p>'),
    ('photo', '학원 사진', '<div class="ph">' + ''.join(f'<figure><img src="i/{n}.webp" loading="lazy" alt="{a}"><figcaption>{a}</figcaption></figure>' for n, a in PH) + '</div>'),
    ('way', '오시는 길', '<p class="lead">금정역 5번 출구로 나오면 바로 왼쪽 건물, 5층입니다</p>' + tb(['항목', '안내'], [['주소', '경기도 군포시 군포로 745, 금정프라자 5층 (1층 파리바게뜨)'], ['상담 시간', '평일 오전 6시 20분~밤 9시 30분. 일요일과 공휴일은 쉽니다.'], ['주차', '건물 안에는 주차할 수 없습니다. 건너편 금정제1공영주차장을 이용해 주세요.'], ['전화', '<a href="tel:0313932100">031-393-2100</a>']]) + '<p class="ac"><a class="b" href="https://map.naver.com/p/search/%EA%B8%88%EC%A0%95%EC%9D%B4%EC%A7%80%EC%96%B4%ED%95%99%EC%9B%90">네이버 지도에서 보기</a><a class="b k" href="https://pf.kakao.com/_TAxnhxj">카카오톡 채널</a></p>'),
]
GTM = re.search(r'(?s)(<meta charset="utf-8">)(\n<!-- 구글.*?</script>\n.*?</script>)', LIVE)[2]
(OUT / 'about').mkdir(exist_ok=True)
(OUT / 'about/index.html').write_text('''<!doctype html>
<html lang="ko"><head><meta charset="utf-8">''' + GTM + '''<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><meta name="robots" content="noindex,nofollow"><title>학원 안내 | 금정이지어학원</title>
<!-- 직접 고치지 말고 tools/event/geumjeong/about.py를 고쳐 build.py로 다시 만든다 -->
<style>@font-face{font-family:Pretendard;font-weight:100 900;font-display:swap;src:url(data:font/woff2;base64,AAAA) format("woff2")}
:root{color-scheme:light;--ink:#14264f;--soft:#4a5878;--line:#d5e4f2;--blue:#b3dcff;--bt:#0b4fc2;--g:clamp(18px,4vw,64px)}
*{box-sizing:border-box;min-width:0}html{-webkit-text-size-adjust:100%;scroll-padding-top:132px}
body{margin:0;color:var(--ink);background:#fff;font:400 17px/1.65 Pretendard,"Apple SD Gothic Neo","Malgun Gothic",sans-serif;word-break:keep-all;overflow-wrap:anywhere}
h1,h2,h3,p,ul,ol,figure{margin:0}ul,ol{list-style:none;padding:0}a{color:inherit;text-underline-offset:4px}img{display:block}:focus-visible{outline:3px solid currentColor;outline-offset:3px}
.dh{position:sticky;top:0;z-index:3;display:flex;justify-content:space-between;align-items:center;gap:16px;padding:12px var(--g);background:var(--blue);font-weight:700}.dh a{display:inline-flex;align-items:center;min-height:46px;text-decoration:none}.dh a:first-child{padding:0 16px;background:var(--ink);color:var(--blue)}
.hd{background:var(--blue);display:grid;grid-template-columns:1fr 1.1fr;align-items:center}.hd>div{padding:28px var(--g) 40px}.hd h1{font-size:clamp(38px,5.6vw,84px);font-weight:850;letter-spacing:-.06em;line-height:1.06}.hd p{font-size:clamp(17px,1.5vw,21px);margin-top:16px;max-width:27em}.hd img{width:100%;height:100%;max-height:420px;object-fit:cover}
.tabs{position:sticky;top:70px;z-index:2;display:flex;overflow-x:auto;scrollbar-width:none;background:var(--blue);padding:0 calc(var(--g) - 16px);border-block:1px solid #14264f55}.tabs a{flex:none;display:flex;align-items:center;min-height:52px;padding:0 16px;font-weight:700;text-decoration:none;white-space:nowrap}.tabs a[aria-current=true]{background:var(--ink);color:var(--blue)}
main{padding:0 var(--g)}section{max-width:1240px;display:grid;grid-template-columns:200px minmax(0,1fr);gap:16px 48px;padding:48px 0;border-top:1px solid var(--line)}section:first-child{border:0}h2{font-size:clamp(28px,2.7vw,40px);font-weight:850;letter-spacing:-.05em;line-height:1.15}section p+p{margin-top:12px}h3{font-size:22px;letter-spacing:-.02em;line-height:1.35;margin:34px 0 10px}section>div>h3:first-child{margin-top:0}
.lead{font-size:clamp(22px,2.1vw,30px);font-weight:800;letter-spacing:-.03em;line-height:1.35;margin-bottom:16px}.nt{font-size:15px;color:var(--soft);margin-top:8px}.big{font-size:clamp(34px,4.4vw,60px);font-weight:850;letter-spacing:-.04em;text-decoration:none}
table{width:100%;border-collapse:collapse;border-top:2px solid var(--ink)}th,td{text-align:left;vertical-align:top;padding:12px 16px 12px 0;border-bottom:1px solid var(--line);line-height:1.5}thead th{font-size:15px;color:var(--soft);font-weight:600;padding-block:8px}tbody th{white-space:nowrap;font-weight:700}
main ul li,main ol li{padding:11px 0;border-top:1px solid var(--line)}main ul li b{margin-right:8px}ol{counter-reset:a}ol li{counter-increment:a;display:grid;grid-template-columns:44px 1fr}ol li:before{content:counter(a);grid-row:1/3;font-size:28px;font-weight:850;line-height:1.2;color:var(--bt)}ol b{font-size:19px}
.ph{columns:3;column-gap:14px}.ph figure{break-inside:avoid;margin-bottom:18px}.ph img{width:100%;height:auto}.ph figcaption{font-size:15px;color:var(--soft);margin-top:6px}
.ac{display:flex;flex-wrap:wrap;gap:10px;margin-top:20px}.b{display:inline-flex;align-items:center;justify-content:center;min-height:54px;padding:0 24px;font-weight:700;text-decoration:none;background:var(--ink);color:#fff}.b.k{background:#fee500;color:#191600}
footer{background:#d8f8e8;padding:36px var(--g) 40px;line-height:1.7}footer p{white-space:pre-line;font-size:14px}footer .b{margin-bottom:22px}
@media(max-width:860px){.hd{grid-template-columns:1fr}.hd>div{padding:14px var(--g) 22px}.hd img{height:210px}section{grid-template-columns:minmax(0,1fr);padding:32px 0}.ph{columns:2}}
@media(max-width:560px){table.w thead{display:none}table.w,table.w tbody,table.w tr,table.w th,table.w td{display:block}table.w tr{padding:12px 0;border-bottom:1px solid var(--line)}table.w th,table.w td{border:0;padding:1px 0}table.w tbody th{font-size:18px}table.w td:before{content:attr(data-h) " ";color:var(--soft);font-size:15px;margin-right:6px}}
@media(prefers-reduced-motion:no-preference){html{scroll-behavior:smooth}}
</style></head><body>
<div class="dh"><a href="../">← 본페이지로</a><a href="tel:0313932100">031-393-2100</a></div>
<header class="hd"><div><h1>학원 안내</h1><p>금정이지어학원이 걸어온 길, 등록 절차, 레벨별 교재와 기간, 환급 제도를 한곳에 모았습니다.</p></div><img src="i/desk2.webp" width="1100" height="825" alt="금정이지어학원 상담 데스크"></header>
<nav class="tabs" id="tb" aria-label="학원 안내 차례">''' + ''.join(f'<a href="#{i}">{t}</a>' for i, t, _ in SEC) + '</nav>\n<main>\n'
    + '\n'.join(f'<section id="{i}"><h2>{t}</h2><div>{re.sub("<table>(<thead><tr>(?:<th[^>]*>[^<]*</th>){3,})", r"<table class=w>" + chr(92) + "1", h)}</div></section>' for i, t, h in SEC)
    + '\n</main>\n<footer><a class="b" href="../">← 본페이지로 돌아가기</a><p>' + BIZ + '''</p></footer>
<script>{const T=document.getElementById('tb'),A=[...T.children],f=()=>{const y=T.getBoundingClientRect().bottom+60;let c=0;A.forEach((a,i)=>{if(document.querySelector(a.hash).getBoundingClientRect().top<=y)c=i});if(scrollY+innerHeight>=document.documentElement.scrollHeight-4)c=A.length-1;A.forEach((a,i)=>{if((a.getAttribute('aria-current')==='true')!==(i===c)){a.setAttribute('aria-current',i===c);if(i===c)T.scrollTo({left:a.offsetLeft-20})}})};addEventListener('scroll',f,{passive:true});f()}</script></body></html>
''')
subprocess.run([sys.executable, ROOT / 'tools/event/fontsub.py', OUT / 'about/index.html'], check=True)
