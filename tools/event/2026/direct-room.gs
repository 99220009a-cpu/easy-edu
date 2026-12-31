/**
 * 다이렉트 수업 입장: 등록한 수강생에게만 Webex 주소를 돌려준다.
 * 화면: /preview/2026/live2/room/  (그 파일의 ROOM에 배포 주소를 넣는다)
 *
 * 설치: 비공개 구글 시트 > 확장 프로그램 > Apps Script에 붙여넣기 > setup 실행 >
 *       배포 > 새 배포 > 웹 앱 (실행: 나, 액세스: 모든 사용자) > /exec 주소를 ROOM에 넣기
 * 시트는 공유하지 않는다. Webex 주소와 수강생 정보는 저장소에 올리지 않는다.
 * 강좌 표: 강좌ID | 강좌 | 강사 | 시간 | Webex 주소 | 알림(예: 오늘 휴강)
 * 수강생 표: 이름 | 전화번호 | 강좌ID(여러 개는 쉼표) | 마지막 수강일(비우면 계속)
 */
const ROWS = [
  ["toeic1", "스파르타 500~600점", "최경미", "월~금 10:10~12:00, 12:10~14:00"],
  ["toeic2", "스파르타 700~800점", "최경미", "월~금 10:10~12:00, 12:10~14:00"],
  ["toeic3", "단과 500~600점", "최경미", "월수금 또는 화목금 10:10~12:00, 12:10~14:00"],
  ["toeic4", "단과 700~800점", "최경미", "월수금 또는 화목금 10:10~12:00, 12:10~14:00"],
  ["toeic5", "만점대비 특별반", "최경미", "월수금 14:10~15:00"],
  ["toeic6", "단기완성 정규반 700~800점", "최경미", "월~목 또는 화목토 18:50~20:50, 19:40~21:30 / 10:00~13:00"],
  ["toeic7", "정규반 600~700점", "최경미", "월수 또는 화목 18:50~20:50, 19:40~21:30"],
  ["toeic8", "정규 토요집중 600~700점", "최경미", "토 10:00~13:00"],
  ["toeic9", "정규 토요집중 700~800점", "최경미", "월~목 또는 화목토 18:50~20:50, 19:40~21:30 / 10:00~13:00"],
  ["toss1", "토익스피킹 정규반", "최경미", "화목 17:10~18:25"],
  ["toss2", "토익스피킹 토요반", "최경미", "토 13:30~15:30"],
  ["opic1", "오픽 IM3 목표반", "신지은", "월수 18:30~20:00"],
  ["opic2", "오픽 IH 목표반", "신지은", "월수 20:10~21:40"],
  ["opic3", "오픽 IM3 토요반", "신지은", "토 10:10~13:00"],
  ["opic4", "오픽 AL 목표반", "신지은", "토 13:20~15:50"],
  ["eng1", "영어 스피킹 1", "Ryan 원장", "월수 14:00~15:00"],
  ["eng2", "영어 스피킹 2", "Ryan 원장", "월수 15:10~16:10"],
  ["jp1", "일본어 말하기 1", "최우연", "월수 18:30~20:00"],
  ["jp2", "일본어 말하기 1&2", "최우연", "월수 20:10~21:40"],
  ["jp3", "JLPT N3 시작반", "최우연", "화목 18:30~20:00"],
  ["jp4", "JLPT N2 시작반", "최우연", "화목 20:10~21:40"],
  ["jp5", "JLPT N1&N2", "최우연", "토 09:30~11:50"],
  ["jp6", "일본어 말하기 1 토요반", "최우연", "토 12:00~13:50"],
  ["jp7", "일본어 말하기 2 토요반", "최우연", "토 14:00~15:50"],
  ["cn1", "중국어 스피킹 1", "윤은정", "화목 10:10~11:30"],
  ["cn2", "중국어 스피킹 2", "윤은정", "화목 11:40~13:00"]
];

function setup() {
  const f = SpreadsheetApp.getActiveSpreadsheet();
  if (!f.getSheetByName('강좌')) {
    const s = f.insertSheet('강좌');
    s.getRange(1, 1, 1, 6).setValues([['강좌ID', '강좌', '강사', '시간', 'Webex 주소', '알림']]);
    s.getRange(2, 1, ROWS.length, 4).setValues(ROWS);
    s.setFrozenRows(1);
  }
  if (!f.getSheetByName('수강생')) {
    const s = f.insertSheet('수강생');
    s.getRange(1, 1, 1, 4).setValues([['이름', '전화번호', '강좌ID', '마지막 수강일']]);
    s.getRange('B:B').setNumberFormat('@'); // 앞자리 0이 지워지지 않게
    s.setFrozenRows(1);
  }
}

const digits = x => { const d = String(x || '').replace(/\D/g, '').replace(/^82/, '0'); return d.length === 10 && d.slice(0, 2) === '10' ? '0' + d : d; };
const plain = x => String(x || '').replace(/\s/g, '');
const out = o => ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);

function doPost(e) {
  let q;
  try { q = JSON.parse(e.postData.contents); } catch (x) { return out({ ok: false, message: '요청을 읽지 못했습니다.' }); }
  if (q.action !== 'rooms') return out({ ok: false, message: '요청을 읽지 못했습니다.' });
  const name = plain(q.name), phone = digits(q.phone);
  if (!name || phone.length < 9 || phone.length > 11) return out({ ok: false, message: '이름과 전화번호를 다시 확인해 주세요.' });

  // 같은 번호로 10분에 8번, 전체 10분에 300번 틀리면 잠시 막는다
  const cache = CacheService.getScriptCache(), k = 'f' + phone;
  const n = Number(cache.get(k) || 0), all = Number(cache.get('all') || 0);
  if (n >= 8 || all >= 300) return out({ ok: false, message: '여러 번 틀려 잠시 멈췄습니다. 10분 뒤 다시 해 주세요.' });

  const f = SpreadsheetApp.getActiveSpreadsheet();
  const today = Utilities.formatDate(new Date(), 'Asia/Seoul', 'yyyy-MM-dd');
  const day = v => v instanceof Date ? Utilities.formatDate(v, 'Asia/Seoul', 'yyyy-MM-dd') : String(v || '').trim();
  const mine = f.getSheetByName('수강생').getDataRange().getValues().slice(1)
    .filter(r => plain(r[0]) === name && digits(r[1]) === phone && (!day(r[3]) || day(r[3]) >= today));
  if (!mine.length) {
    cache.put(k, String(n + 1), 600); cache.put('all', String(all + 1), 600);
    return out({ ok: false, message: '등록된 수강생을 찾지 못했습니다. 이름과 전화번호를 다시 확인해 주세요.' });
  }
  const ids = new Set(mine.flatMap(r => String(r[2]).split(',').map(x => x.trim()).filter(Boolean)));
  const rooms = f.getSheetByName('강좌').getDataRange().getValues().slice(1)
    .filter(r => ids.has(String(r[0]).trim()))
    .map(r => ({ id: String(r[0]).trim(), url: String(r[4] || '').trim(), note: String(r[5] || '').trim() }));
  return out({ ok: true, rooms });
}
