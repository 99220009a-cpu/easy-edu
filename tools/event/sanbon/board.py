"""산본점 수강후기를 새 홈페이지 게시판 자료로 바꾼다. 사용: python3 -I tools/event/sanbon/board.py <저장해 둔 posts 폴더>"""
import html, json, re, sys
from collections import defaultdict
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'public/preview/sanbon/board'
src = (ROOT / 'tools/event/2026/board/build.py').read_text().replace('\nmain()\n', '\n')
ns = {'__file__': str(ROOT / 'tools/event/2026/board/build.py'), '__name__': 'b'}
exec(compile(src, 'build', 'exec'), ns)
text_of, mask, subject, hide_name = ns['text_of'], ns['mask'], ns['subject'], ns['hide_name']
SKIP = {419, 415}  # 이벤트 모음, 강사가 쓴 글
rows, chunks, no = [], defaultdict(dict), []
for f in sorted(Path(sys.argv[1]).glob('sugang_after_*.html'), key=lambda f: -int(f.stem.split('_')[-1])):
    i, s = int(f.stem.split('_')[-1]), f.read_text(errors='replace').replace('\r', '')
    th = [re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', '', x))).strip() for x in re.findall(r'(?s)<th[^>]*>(.*?)</th>', s)]
    title, name = th[th.index('제목') + 1], mask(th[th.index('이름') + 1])
    m = re.search(r'<div class="content"[^>]*>', s)
    depth, p = 1, m.end()
    for t in re.finditer(r'<(/?)div\b', s[m.end():]):
        depth += -1 if t[1] else 1
        if not depth:
            p = m.end() + t.start(); break
    t = text_of(s[m.end():p])
    t = re.sub(r'(?m)^[-_=―─ ]{4,}$', '', t).strip()
    if len(t) < 10 or i in SKIP:
        no.append((i, title, len(t))); continue
    t, title = hide_name(name, t), hide_name(name, title)
    chunks[i // 100][i] = t
    flat = re.sub(r'\s+', ' ', t)
    rows.append([i, subject(title, t), title, name, flat[:90] + '…' * (len(flat) > 90)])
(OUT / 'r').mkdir(parents=True, exist_ok=True)
ns['dump'](OUT / 'review.json', rows)
for k, v in chunks.items():
    (OUT / 'r' / f'{k}.json').write_text(json.dumps(v, ensure_ascii=False))
b = (ROOT / 'public/preview/2026/board/index.html').read_text()
def sub(o, n):
    global b
    assert o in b, o
    b = b.replace(o, n)
sub('공지사항·수강후기 | 수원역 이지어학원', '수강후기 | 산본·군포 이지어학원')
sub('자료는 같은 폴더의 notice.json(공지), review.json(후기 목록), r/(후기 본문). 만드는 방법은 tools/event/README.md', '자료는 review.json(후기 목록), r/(후기 본문). tools/event/sanbon/board.py가 만든다')
sub('../?b=suwon#news', '../#news'); sub('<span>수원역점</span>', '<span>산본·군포</span>')
sub('<button type="button" role="tab" data-t="notice">공지사항</button>', '')
sub('수강생이 수원역 이지어학원 홈페이지에 남긴', '수강생이 산본이지어학원 홈페이지에 남긴')
sub('<a href="tel:0312570582">031-257-0582</a>', '<a href="tel:0313932100">031-393-2100</a>')
sub('상담 전화, 매일', '금정점 상담 전화, 매일')
sub('<a class="b k" href="https://pf.kakao.com/_exlxdKT">카카오톡으로 묻기</a>', '<a class="b" href="../#ask">상담 예약하기</a>')
sub("t=p.get('t')==='review'?'review':'notice'", "t='review'")
if not any(r[1] == 'opic' for r in rows): sub(",opic:'오픽'", '')
R = '<meta name="robots" content="noindex,nofollow">'
assert b.count(R) == 1
b = b.replace(R, '<link rel="canonical" href="https://sb-easy.co.kr/board/">')
(OUT / 'index.html').write_text(b)
f = TTFont(ROOT / 'tools/event/PretendardVariable.woff2'); x = subset.Subsetter()
x.populate(text=''.join(set(''.join(p.read_text() for p in [OUT / 'index.html', *OUT.glob('*.json'), *OUT.glob('r/*.json')]))))
x.subset(f); f.flavor = 'woff2'; f.save(OUT / 'b.woff2')
print(len(rows), '제외', no)
