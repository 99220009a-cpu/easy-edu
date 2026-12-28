# 일본어 문법 쇼츠 제작 도구

이 폴더는 공개되지 않는다(사이트는 `public/`만 배포). 새 대화에서 쇼츠를 이어 만들 때 쓴다.

## 준비
```
git clone https://github.com/99220009a-cpu/easy-edu /home/claude/easy-edu   # 이미 있으면 git pull
sh /home/claude/easy-edu/tools/jp-shorts/setup.sh
```
폰트는 시스템 Noto Sans CJK와 Poppins를 쓴다. 필요한 것: python3, PIL, numpy, ffmpeg. 페이지 점검에는 playwright를 쓴다.

## 현황 (2026-12-21 오전)
- 레벨1: 01~08회 24편 완성. 파일은 `public/jp/m/g01~g24`, 드라이브 폴더는 `1ExV_4M0GQlwD7pVMAWtECgGiG8qM3yTV`.
- 레벨2 1~8회(h01~h08)는 2026-12-23 교재 '이지회화 레벨2 핵심문법 (8회-1)' 기준으로 다시 만들었다(`gs/mkL2r.py`, `gs/narrL2r.py`, cfg51~58, 데이터 `/home/claude/gL2r`, ElevenLabs 플로 '일본어 레벨2 01-08회 쇼츠 (교재 개정판)'). 설명 4항목 = 교재 CHECK POINT 3개 + 교재 추가 포인트, 예문 10개는 교재 문장. 화면 번호는 'UNIT 01'. 강조 괄호 [] 안에는 후리가나를 넣을 수 없다. 제목은 12자 안팎으로 짧게(상단 라벨과 겹침).
- 레벨1 1~8회(g01~g08)는 2026-12-28 교재 '이지회화 레벨1 (1월분)' 기준으로 다시 만들었다(`gs/mkL1r.py`, `gs/narrL1r.py`, cfg61~68, 데이터 `/home/claude/gL1r`, ElevenLabs 플로 '일본어 레벨1 01-08회 쇼츠 (교재 기준)' Lh32qzUtZLia7g1NBpNv). 방식은 레벨2와 같다. 레벨1 문법 카드도 `jpx/build_course.py`에서 cfg61~68로 만든다(예문 10개, 길이는 out6N/final.mp4에서 읽음). 읽기가 헷갈리는 한자는 `{家|いえ!}`처럼 !로 가나 읽기를 강제했다. 드라이브 파일 이름은 'UNIT 0N 제목.mp4/.srt'. `jpx/site/index.html`에 구글 애널리틱스 코드가 들어 있다(학습실 시안 아티팩트에는 빼고 올린다).
- 레벨2: 01~04회 12편. 파일은 `public/jp/m/h01~h12`, 드라이브 폴더 '일본어 레벨2 중급문법'은 `1ITiu0aRZsRfqO_z27BZ9JNjafa9XITeN`.
  - 03~04회(h07~h12, cfg37~42)는 `gs/mkL2b.py`(예문·화면)와 `gs/narrL2b.py`(나레이션 본문)로 만들었다. ElevenLabs 플로 '일본어 레벨2 03-04회 쇼츠'. 나레이션을 풍부하게(편당 약 1,000자) 쓰면 묶음 하나에 약 5,000크레딧이 든다.
- 다음은 레벨2 05회(사이트 기준: ば·と·たら·なら ① · ② 등)와 06회. 파일은 h13~h18, cfg43~48, 데이터 폴더는 `/home/claude/gL2c`. 문법 목록은 `public/jp/index.html`의 레벨2 n:5, n:6을 따른다.

## 한 묶음(2회 = 6편) 만드는 순서
1. ElevenLabs에서 `creative_create_flow`로 플로를 만들고, 모든 생성에 같은 flow_id를 쓴다.
   - 나레이션 6개: 음성 Hynu `FIuuCS62YwS9XKoQzTbD`, eleven_v4, generations_count 1. 일본어는 한글로 소리 나는 대로 쓴다.
   - 예문 A 트랙(Tokiwa 남 `nz6YeX3ISAHOMxn7ht7O`)과 B 트랙(RIE 여 `SWIybEeLjrgjri3ZyY16`): 문장마다 빈 줄로 나누고 。로 끝낸다. 문법 하나당 5문장, 6문법이면 30문장. 来ない처럼 읽기가 헷갈리는 말은 트랙에 가나로 쓰고(こない), 화면 루비는 `{来|こ!}ない`처럼 `!`를 붙인다.
   - 이미지 6장: gpt-image-2.5-sunburst, aspect_ratio 3:2, 실사, "no text".
   - 비용은 묶음 하나에 약 3,700크레딧. 매번 `account_get_usage`로 남은 크레딧을 확인한다.
2. 약 1분 뒤 음성 노드 8개에 `creative_transcribe_audio`(eleven_scribe_v1, 무료)를 돌린다. 그다음 `creative_get_flow_run_status`(_save_result_to_file)로 결과를 받는다.
   - transcripts[].source.url에 생성 id가 들어 있다. 이 url에서 mp3를 받고, words는 type=='word'인 것만 [text,start,end]로 `words.json`에 저장한다.
   - A/B 트랙의 words는 두 가지를 보정한다. 。 바로 뒤 토큰이 0.3초보다 길면 시작을 끝-0.2초로 당긴다. 그리고 모든 시각에 +0.255를 더한다.
   - 느린 트랙을 만든다: `ffmpeg -i a.mp3 -af "atempo=0.85,adelay=300" -ar 44100 -ac 1 a_slow.wav` (b도 같게).
   - 이미지는 generation_links의 download_url로 받아서 imgNN.jpg로 저장한다.
3. `gs/mkL2.py`를 복사해 새 생성기를 만든다(D 경로, 번호, 내용 수정). 실행하면 cfgNN.py가 만들어진다. 레벨2는 LABEL='일본어 중급문법', LEVEL='이지회화 레벨2'.
4. 점검:
   - `python3 /tmp/diag2.py cfgNN`: loud cuts가 []여야 한다.
   - `python3 /tmp/anch.py cfgNN`: 앵커가 모두 자기 구간 안에 있어야 한다.
   - `python3 /tmp/row.py cfgNN`: 설명 화면 스틸을 눈으로 보고 넘치는 예문을 줄인다.
5. 렌더(gs 폴더에서):
   - `python3 r46.py cfgNN audio`와 `python3 r46.py cfgNN intro`를 먼저 돌린다.
   - `body`는 두 개씩 병렬로 돌린다.
   - 마지막으로 `mux`를 돌리고 `/tmp/chk.py cfgNN`으로 확인한다.
6. 드라이브에 mp4와 srt를 올린다. `create_file`에 base64Content `sha256:<hex>:<경로>`와 disableConversionToGoogleType을 쓴다.
7. 사이트를 고친다(`public/jp/index.html`).
   - 해당 문법 항목의 `tip:'...'` 뒤에 `v:{f:'h07',m:'설명 + 예문 10개 · 2분 50초'}`를 붙인다.
   - DRV 표에 `h07:['영상id','자막id']`를 추가한다.
   - 파일 복사: `m/hNN.mp4`, `m/hNN.srt.txt`, 그리고 thumb.png를 540x960으로 줄인 `p/hNN.jpg`.
   - `/tmp/shot.py`로 JS 오류를 확인한 뒤 `git pull --rebase`, 커밋(한국어), push 순서로 올린다.

## 나레이션 대본 규칙 (gshort.py가 이 구조를 읽는다)
- 순서: 도입 → "첫째," "둘째," "셋째," "넷째,"로 시작하는 문단 → "그럼 예문 열 개로 연습해 볼게요. 한국어를 듣고, 일본어로 먼저 말해 보세요." → 한국어 예문 10줄(줄마다 . 또는 ?로 끝냄, A0,B0,A1,B1… 순서) → "잘했어요! 예문을 여러 번 따라 말해 보세요."
- "그럼"은 위 문장에서만 쓴다.
- EXPL의 ex_t와 tip_t에는 그 문단 안에 실제로 나오는 한글 단어의 앞부분을 쓴다. 예문을 말하는 곳과 팁을 말하는 곳을 가리킨다.
- 대사 마지막에는 실제 사용 팁을 넣고 4개 항목으로 풍부하게 설명한다(선생님 의견 반영).

## 나레이션 대본 주의 (2026-12-24 검수)
- 나레이션 대본에 `~`(물결표)를 쓰지 않는다. 한국어 음성이 "뭐뭐", "물결표", "마나"처럼 읽는다. `"~하기 시작하다"` 대신 `"하기 시작하다"`처럼 쓴다. 화면 글자(카드·자막)에는 `~`를 써도 된다.
- 2026-12-24에 g01·g13·g21·g22·h01·h03·h04·h05·h06·h08·h09·h10·h11의 해당 부분을 무음 처리해 교체했다(영상 길이·자막 시간은 그대로).
