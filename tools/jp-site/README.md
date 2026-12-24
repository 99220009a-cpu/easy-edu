# 일본어 학습실 페이지 (easy-edu.kr/jp/)

2026-12-24부터 easy-edu.kr/jp/ 는 학습실 형식(왼쪽 회차 목록 + 탭 4개)이다.

- `site/index.html` + `site/data/course.json`: 원본(claude.ai 학습실 시안과 같은 것)
- `build_course.py`: course.json 만들기(레벨1 교재 `pdf/month1.py`, 레벨2 교재 `pdf/l2m1.py`, 예전 페이지 자료 `src/old.json`, 쇼츠 설정 cfg51~58). 원래 작업 폴더는 /home/claude/jpx 기준 경로라 새 대화에서는 경로를 맞춘다.
- `make_site.py public/jp`: 원본을 한 파일 페이지로 만들어 `public/jp/index.html`에 쓴다. course.json을 페이지 안에 넣고, 앱 아이콘·영상 통째 재생·예전 주소(#l1, #lv2-l3, #teacher 등) 연결을 붙인다.
- 수업 녹화: course.json의 단원(`levels[n].units[i]`)에 `"recordings": [{"date":"1월 5일","label":"1시간 30분","url":"https://..."}]`를 넣고 make_site.py를 다시 돌린다. https 링크만 「수업 녹화 보기」로 나타난다.
- 레벨 이름: 레벨1 · 기초, 레벨2 · 초급 (선생님 요청).
- 파일: `public/jp/d/`(단원 PDF, level1-month1.pdf, level2-book.pdf, l2/unit01~08.pdf), `p/cp`, `p/cp2`(교재 첫 페이지), `p/teacher.jpg`, `m/`(쇼츠). 
