# 이지어학원 사이트 (easy-edu.kr) 작업 규칙

- 정적 사이트. `main`에 push하면 Cloudflare Workers(정적 자산)가 1~2분 안에 https://easy-edu.kr 에 자동 배포한다.
- 사이트 파일은 전부 `public/` 안에 둔다. 저장소 루트의 README, CLAUDE.md, wrangler.jsonc는 공개되지 않는다. `wrangler.jsonc`는 건드리지 않는다.
- 경로
  - `public/index.html`: 대표 주소. 지금은 `/jp/`로 이동만 한다. 학원 홍보·소개 페이지로 바꿀 수 있다.
  - `public/jp/`: 기초 일본어회화 학생 페이지. `index.html`, 영상·자막·PDF는 `m/`, 이미지는 `p/`.
  - 새 과정이나 홍보물은 새 폴더로 만든다. 예: `public/en/`(영어회화), `public/event/`(방학특강).
- 파일 하나는 25MB 이하(Cloudflare 한도). 쇼츠는 4~5MB 정도라 괜찮다. 긴 강의 영상은 유튜브 '일부 공개'로 올리고 페이지에 넣는다.
- 저장소가 1GB를 넘지 않게, 영상은 완성본만 올린다.
- 페이지는 외부 의존 없이 한 파일 HTML로 만든다. claude.ai 전용 기능(window.claude 등)은 쓰지 않는다.
- 일본어 쇼츠의 내려받기·자막 버튼은 구글 드라이브 `easy_student/일본어 레벨1 핵심문법` 폴더 링크를 쓴다 (`jp/index.html`의 DRV 표).
- 커밋 메시지는 한국어로 짧게 쓴다. push한 뒤 바뀐 주소를 선생님께 알린다.
- 일본어 문법 쇼츠 제작 도구와 순서는 `tools/jp-shorts/README.md`에 있다(공개 안 됨). 새 대화에서는 `sh tools/jp-shorts/setup.sh`부터 실행한다.
- 겨울방학 홍보 페이지(`public/event/`) 작업 현황과 방법은 `tools/event/README.md`에 있다(공개 안 됨). 새 대화에서는 그 문서를 먼저 읽고 `sh tools/event/setup.sh`를 실행한다.
