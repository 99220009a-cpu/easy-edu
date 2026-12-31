# 다이렉트EASY 홍보영상 (2026-12-31 시안, 세로 1080×1920, 38.4초)
- `index.html`: 화면. 장면 시작 시각은 `B`, 글은 `T`, 과목은 `SU`(8번째부터 준비 중), 강사는 `TE`.
- `music.py`: 배경음악과 효과음(직접 합성, 크레딧 없음). `B`를 바꾸면 여기도 같이 바꾼다. claude-motion 스킬의 `toolkit/sfx`를 옆에 복사해 쓴다.
- `film.js`: `node film.js film 0 576 v1.mp4`처럼 나눠 찍고 ffmpeg로 잇는다. `sheet.sh`는 확인용 정지 화면.
- 재료는 `f/`에 만든다: 수업 영상 조각(`/event/`의 toss, opic, jp, toeic-high), 강사 사진과 학습실 화면(`/preview/2026/live2/`), 강의실 사진(`2026/direct/room.webp`), AI 인물(`/en/live/v`, `/jp/live/v`), 일본어 쇼츠 g01. 홈페이지 화면은 `cap.js`로 찍는다.
