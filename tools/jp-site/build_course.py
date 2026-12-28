import json, re, sys
sys.path.insert(0, '/home/claude/jpx/pdf')
from month1 import M1

o = json.load(open('/home/claude/jpx/src/old.json'))
L, L2, DRV, DAYS = o['L'], o['L2'], o['DRV'], o['DAYS']

def flat(lessons):
    out = []
    for l in lessons:
        for g, q in zip(l['g'], l['q']):
            out.append((l, g, q))
    return out

def card(g):
    return {'h': g['h'], 'd': g['d'], 'f': g['f'], 'ex': g['ex'], 'tip': g['tip']}

def quiz(q):
    return {'ko': q[0], 'jp': q[1], 'hint': q[2], 'ans': q[3], 'why': q[4]}

def short(g, lv):
    v = g.get('v')
    if not v:
        return None
    d = DRV.get(v['f'])
    return {'f': v['f'], 'file': f"m/{v['f']}.mp4", 'poster': f"p/{v['f']}.jpg", 'meta': v['m'],
            'drv': d}

def sec(s):
    page, label, title, kind, body = s[:5]
    r = {'page': page, 'label': label, 'title': title, 'kind': kind, 'body': body}
    if len(s) > 5:
        r['note'] = s[5]
    return r

import importlib, subprocess, re as _re
sys.path.insert(0, '/home/claude/gs')
def em(ch):
    return _re.sub(r'\[([^\]]+)\]', r'<em>\1</em>', ''.join(ch))
def dur(f):
    t = round(float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f])))
    return f'{t // 60}분 {t % 60:02}초'
levels = []
# 레벨1
u1 = []
for i, (l, g, q) in enumerate(flat(L), 1):
    month = (i - 1) // 8 + 1
    u = {'n': i, 'month': month, 'card': card(g), 'quiz': quiz(q), 'short': short(g, 1), 'recordings': []}
    if i <= 8:
        m = M1[i - 1]
        a, b = m['pages']
        u.update(title=m['unit'], sub=m['g'], goal=m['cp']['sub'], cp=m['cp'],
                 practice=[sec(s) for s in m['sec']],
                 cover={'file': f'p/cp/u{i:02}.jpg', 'page': a, 'alt': f"교재 {a}쪽 UNIT {i:02} {m['unit']} 첫 쪽: " + ' · '.join(x[0] for x in m['cp']['pts']) + ' 그림과 예문 ' + m['cp']['ex'][0]},
                 pdf={'file': f'd/unit{i:02}.pdf', 'name': f'UNIT {i:02} 교재', 'desc': f"{m['unit']} · 교재 {a}~{b}쪽 ({b - a + 1}쪽)"})
        # 2026-12-28: 쇼츠 g01~g08을 교재 기준으로 다시 제작(cfg61~68). 카드도 그 내용(예문 10개)으로.
        c = importlib.import_module(f'cfg{60 + i}')
        u['card'] = {'h': c.TITLE, 'd': m['cp']['sub'], 'f': [[v['f'][1], ' '.join(v['f'][0])] for v in c.EXPL.values()],
                     'ex': [[em(e[2]), e[3]] for e in c.EX], 'tip': ' · '.join(v['tip'] for v in c.EXPL.values())}
        u['short']['meta'] = f'설명 + 교재 예문 10개 · {dur(f"/home/claude/gL1r/out{60 + i}/final.mp4")}'
    else:
        u.update(title=g['h'], sub=l['t'], goal=g['d'], cp=None, practice=[],
                 pdf={'file': 'm/handout.pdf', 'name': '핵심문법 정리 학습지', 'desc': '문법 24개 정리 · 바로 연습 · 정답과 해설 · 10쪽'})
    u1.append(u)
levels.append({'id': 1, 'name': '레벨1 · 기초', 'short': '레벨1', 'period': '3개월 과정 · 24회',
               'months': [{'m': 1, 'name': '1개월차', 'desc': '교재 1~8단원'}, {'m': 2, 'name': '2개월차', 'desc': '9~16회'}, {'m': 3, 'name': '3개월차', 'desc': '17~24회'}],
               'book': {'title': '레벨1 전체 교재', 'desc': '1개월차 1~8단원 · 71쪽', 'file': 'd/level1-month1.pdf'},
               'folder': DRV['folder'], 'units': u1})
# 레벨2 (1~8회 = 교재 8회-1, 쇼츠 h01~h08 교재 기준으로 다시 제작)
import importlib, re as _re
sys.path.insert(0, '/home/claude/gs')
from l2m1 import L2M1
L2T = [('ます＋はじめる / つづける / おわる', '~하기 시작하다 / 계속하다 / 끝나다'), ('ことができる', '~할 수 있다 (가능)'), ('降るそうだ', '~라고 한다 (전언)'),
       ('そうだ / ようだ / みたいだ', '~인 것 같다 (추측)'), ('なくて / ないで', '~하지 않아서 / ~하지 않고'), ('～たほうがいい / ～ないほうがいい', '~하는 편이 좋다 / ~하지 않는 편이 좋다 (조언)'),
       ('ことになる / ことになっている', '~하게 되다 / ~하기로 되어 있다 (결정·규칙)'), ('ことにする', '~하기로 하다 (본인의 결심)')]
def em(ch):
    return _re.sub(r'\[([^\]]+)\]', r'<em>\1</em>', ''.join(ch))
REDO = {1: '3분 27초', 2: '3분 12초', 3: '3분 27초', 4: '3분 15초', 5: '3분 24초', 6: '3분 22초', 7: '3분 31초', 8: '3분 25초'}
u2 = []
for i, (l, g, q) in enumerate(flat(L2), 1):
    u = {'n': i, 'month': (i - 1) // 8 + 1, 'title': g['h'], 'sub': l['t'], 'goal': g['d'], 'cp': None, 'practice': [],
         'card': card(g), 'quiz': quiz(q), 'short': short(g, 2), 'recordings': [],
         'pdf': {'file': 'd/level2-book.pdf', 'name': '레벨2 교재', 'desc': '교재 8회-1 (1~8단원) · 8회-2 · 8회-3 차례 · 77쪽'}}
    if i <= 8:
        m = L2M1[i - 1]; c = importlib.import_module(f'cfg{50 + i}'); a, b = m['pages']
        ex = [[em(e[2]), e[3]] for e in c.EX]
        u.update(title=L2T[i - 1][0], sub=m['unit'], goal=L2T[i - 1][1], cp=dict(sub=m['cp']['sub'], pts=m['cp']['pts']),
                 practice=[sec(s) for s in m['sec']],
                 card={'h': L2T[i - 1][0], 'd': m['cp']['sub'], 'f': [[v['f'][1], ' '.join(v['f'][0])] for v in c.EXPL.values()], 'ex': ex,
                       'tip': ' · '.join(v['tip'] for v in c.EXPL.values())},
                 cover={'file': f'p/cp2/u{i:02}.jpg', 'page': a, 'alt': f"레벨2 교재 {a}쪽 UNIT {i:02} {m['unit']} 첫 쪽: " + ' · '.join(x[0] for x in m['cp']['pts'])},
                 pdf={'file': f'd/l2/unit{i:02}.pdf', 'name': f'UNIT {i:02} 교재', 'desc': f"{m['unit']} · 교재 {a}~{b}쪽 ({b - a + 1}쪽)"})
        u['short']['meta'] = f'설명 + 교재 예문 10개 · {REDO[i]}'
    u2.append(u)
levels.append({'id': 2, 'name': '레벨2 · 초급', 'short': '레벨2', 'period': '24회',
               'months': [{'m': 1, 'name': '1개월차', 'desc': '교재 8회-1'}, {'m': 2, 'name': '2개월차', 'desc': '교재 8회-2'}, {'m': 3, 'name': '3개월차', 'desc': '교재 8회-3'}],
               'book': {'title': '레벨2 전체 교재', 'desc': '8회-1 · 1~8단원 · 77쪽', 'file': 'd/level2-book.pdf'},
               'folder': DRV['folder2'], 'units': u2})

C = {
  'storageKey': 'jp-basic-1',
  'brand': 'EASY JAPANESE', 'academy': '이지어학원', 'program': '이지회화 일본어', 'mark': 'J.',
  'steps': ['핵심문법 카드의 공식과 예문을 소리 내어 읽어요.', '문법 쇼츠를 보며 한국어가 나오면 1.5초 안에 먼저 일본어로 말해요.',
            '바로 연습 문제를 풀고, 교재 말하기 연습을 해요.', '학습 완료를 눌러 진도를 기록해요.'],
  'recordingNote': '녹화 비밀번호는 강사님께 안내받은 것을 사용해 주세요.',
  'levels': levels,
  'teacher': {
    'name': '일본어 최우연 강사님', 'photo': 'p/teacher.jpg', 'photoAlt': '일본어 최우연 강사님 소개 이미지와 수업 포인트',
    'lead': '시험을 위한 일본어에서 실제로 말할 수 있는 일본어까지. 문법과 어휘를 외우기만 하는 수업이 아니라, 왜 그렇게 쓰는지 이해하고 오래 기억하도록 가르쳐요.',
    'points': [['JLPT 맞춤 시험 대비', '목표 등급에 꼭 필요한 부분을 정확하게'], ['문법 · 어휘 · 독해 · 청해 꼼꼼하게', ''],
               ['실전에서 바로 쓰는 일본어 회화', '시험이 끝난 뒤에도 쓸 수 있게 회화까지 연결'], ['학생의 수준과 목표에 맞춘 수업', ''], ['어려운 일본어를 쉽고 재미있게', '']],
    'quote': '잘 가르치는 강사는, 어려운 내용을 쉽게 설명합니다.'},
  'schedule': {'title': '방학특강 수업 시간 (1~2월)', 'note': '스피킹반은 4명 정원 · 등록 상담은 학원으로 문의하세요.', 'days': DAYS},
  'faq': [
    ['어떤 순서로 공부하면 좋아요?', '① 핵심문법 카드에서 공식과 예문을 소리 내어 읽고 → ② 문법 쇼츠를 보면서 한국어가 나오면 1.5초 안에 먼저 일본어로 말해 보고 → ③ 바로 연습 문제를 풀어 정답을 확인해요. 하루에 문법 1개씩이면 충분해요.'],
    ['한자 위의 작은 글씨는 뭐예요?', '후리가나예요. 한자를 어떻게 읽는지 히라가나로 알려 줘요. 처음엔 후리가나를 보고 읽고, 익숙해지면 ‘후리가나’ 스위치를 꺼서 읽어 보세요.'],
    ['쇼츠 영상은 몇 개예요?', '문법마다 1편씩이에요. 레벨1은 1~24회 24편이 모두 올라와 있고, 레벨2는 1~12회 12편이 올라와 있어요. 한 편은 자세한 설명과 예문 10개로 2분 20초~3분 30초 정도예요.'],
    ['레벨1과 레벨2는 어떻게 달라요?', '레벨1은 3개월 과정으로 24회예요. 1개월차는 교재 1~8단원(です, 지시어, 형용사, 존재, 동사, たい, ている)이고, 2·3개월차에 부탁·허락·과거·경험·의무·가능 표현을 배워요. 레벨2는 레벨1을 마친 분을 위한 초급 문법 24개예요.'],
    ['SRT 파일은 뭐예요?', '영상 자막 파일이에요. 컴퓨터 영상 플레이어에서 영상과 같은 이름으로 두면 자막이 함께 나와요. 휴대폰으로 볼 때는 필요 없어요.'],
  ],
}
# 2026-12-24 선생님 요청: 1개월차(1~8회)만 보이고, 2027-01-04부터 매주 월요일 오전 8시(한국 시간)에 2회씩 열림.
# 전체 교재 PDF와 드라이브 폴더 링크는 넣지 않는다(2·3개월차 자료가 드러나지 않게).
OPEN = ['2027-01-04', '2027-01-04', '2027-01-11', '2027-01-11', '2027-01-18', '2027-01-18', '2027-01-25', '2027-01-25']
for L in C['levels']:
    L['units'] = [u for u in L['units'] if u['month'] == 1]
    for u in L['units']: u['open'] = OPEN[u['n'] - 1]
    L['months'] = L['months'][:1]
    L['period'] = '1개월차 · 8회 · 매주 월요일 2회씩'
    L.pop('book', None); L.pop('folder', None)
C['openTime'] = '08:00'
json.dump(C, open('/home/claude/jpx/site/data/course.json', 'w'), ensure_ascii=False, indent=1)
print('units', len(u1), len(u2), 'shorts', sum(1 for u in u1 + u2 if u['short']))
