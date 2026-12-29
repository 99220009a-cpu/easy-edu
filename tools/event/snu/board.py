"""서울대점 기존 홈페이지(snu-easy.co.kr)의 공지와 수강후기를 새 홈페이지 게시판 자료로 바꾼다.
사용: python3 tools/event/snu/board.py <저장해 둔 폴더(lists, posts, files)>
받아 둔 원본은 이 저장소(공개)에 넣지 않고 프로젝트 파일 snu-archive/에 둔다.
공지는 SINCE부터 모두 옮긴다(안양점과 같은 1년분). 글과 그림에 적힌 수강료 금액만 지운다. 후기는 글만 옮기고 사진(성적표, 손글씨)은 옮기지 않는다.
"""
import html, io, json, re, sys
from collections import defaultdict
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'public/preview/snu/board'
RAW = Path(sys.argv[1])
SINCE = '2025.12.29'
DISCOUNT = {2670}  # 금액이 할인·환급뿐이라 그대로 싣는다
FEE = []  # 수강료 금액: (글 번호, 지울 글)
PAINT = {'2570_1': [(1141, 1183), (2172, 2214)]}  # 그림 속 수강료 줄: '글_그림' -> [(y1, y2)] (가로 1000px 기준)
PAINT2 = {'2591_0': (190, 478, 390, 532)}  # 그림 속 수강료 칸(x1, y1, x2, y2)
SKIP = {'2565_2', '2565_3', '2565_4', '2523_1', '2523_2'}  # 수강생 성적과 수험번호가 보이는 그림
src = (ROOT / 'tools/event/2026/board/build.py').read_text().replace('\nmain()\n', '\n')
ns = {'__file__': str(ROOT / 'tools/event/2026/board/build.py'), '__name__': 'b'}
exec(compile(src, 'build', 'exec'), ns)
text_of, mask, subject, hide_name, priced, FORM, dump = (ns[k] for k in ('text_of', 'mask', 'subject', 'hide_name', 'priced', 'FORM', 'dump'))


def clean(x):
    return re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', '', x))).strip()


def load(b):
    date = {}
    for f in (RAW / 'lists').glob(b + '_*.html'):
        for m in re.finditer(r'(?s)board_seq="(\d+)".*?class="date">([\d.]+)', f.read_text(errors='replace')):
            date[int(m[1])] = m[2]
    for f in sorted((RAW / 'posts').glob(b + '_*.html'), key=lambda f: -int(f.stem.split('_')[-1])):
        s = f.read_text(errors='replace').replace('\r', '')
        m = re.search(r'<div class="content"[^>]*>', s)
        if not m:
            continue
        depth, p = 1, len(s)
        for t in re.finditer(r'<(/?)div\b', s[m.end():]):
            depth += -1 if t[1] else 1
            if not depth:
                p = m.end() + t.start()
                break
        i = int(f.stem.split('_')[-1])
        title = clean(re.search(r'property="og:title" content="([^"]*)"', s)[1])
        name = mask(clean(re.search(r'class="name[^"]*"\s*>(.*?)</td>', s)[1]))
        body = s[m.end():p]
        name = name if re.search('[가-힣A-Za-z]', name) else '수강생'
        yield i, title.lstrip('★ '), name, date.get(i, ''), text_of(body), re.findall(r'<img[^>]+src="(/data/board[^"]+)', body)


(OUT / 'r').mkdir(parents=True, exist_ok=True)
(OUT / 'i').mkdir(exist_ok=True)
f = TTFont(ROOT / 'tools/event/PretendardVariable.woff2'); f.flavor = None
buf = io.BytesIO(); f.save(buf); buf.seek(0)
PF = ImageFont.truetype(buf, 23); PF.set_variation_by_axes([600])
N, no = [], []
for i, title, _, d, t, img in load('notice'):
    if d < SINCE:
        continue
    for n, x in FEE:
        if n == i:
            t, c = re.subn(x, '', t)
            assert c == 1, (i, x)
    if priced(t) and i not in DISCOUNT:
        no.append((i, title)); continue
    title = title.replace('[-] ', '')
    pics = []
    for k, u in enumerate(img):
        if f'{i}_{k}' in SKIP:
            continue
        im = Image.open(RAW / ('files' + html.unescape(u))).convert('RGB')
        if im.width > 1000:
            im = im.resize((1000, im.height * 1000 // im.width), Image.LANCZOS)
        for a, b in PAINT.get(f'{i}_{k}', []):
            pen = ImageDraw.Draw(im)
            pen.rectangle((305, a, 838, b), fill=im.getpixel((301, a + 20)))
            pen.text((571, (a + b) // 2), '수강료는 전화로 안내해 드립니다', font=PF, fill='#333', anchor='mm')
        if f'{i}_{k}' in PAINT2:
            x1, y1, x2, y2 = PAINT2[f'{i}_{k}']
            pen = ImageDraw.Draw(im)
            pen.rectangle((x1, y1, x2, y2), fill=im.getpixel((x2 + 6, y1 + 20)))
            pen.text((x1 + 8, (y1 + y2) // 2), '전화로 안내해 드립니다', font=PF, fill='#222', anchor='lm')
        im.save(OUT / 'i' / f'{i}_{k}.webp', 'WEBP', quality=78)
        pics.append([f'{i}_{k}.webp', *im.size])
    t = re.sub(r'(?m)^.*위를 클릭하여.*$|↑[↑ ]*', '', t)  # 새 사이트에는 누를 링크가 없다
    N.append(dict(id=i, title=title, date=d, text=re.sub(r'\n{2,}', '\n', t).strip(), img=pics))
dump(OUT / 'notice.json', N)
print('공지', len(N), '제외', no)

rows, chunks, no = [], defaultdict(dict), []
for i, title, name, d, t, _ in load('sugang_after'):
    t = '\n'.join(x for x in t.split('\n') if not FORM.search(x))
    t = re.sub(r'(?m)^[-_=―─ ]{4,}$', '', re.sub(r'\(\d{4}\)', '', t))
    t = re.sub(r'\n{3,}', '\n\n', t).strip()
    if len(t) < 10 or name == '이지어학원' or i in (1978, 1939):  # 1978은 개설 문의, 1939는 1945와 같은 글  # 예전 학원(글로벌어학원) 때 글을 옮겨 적은 것
        no.append((i, name, title, len(t))); continue
    t, title = hide_name(name, t), hide_name(name, title)
    chunks[i // 100][i] = t
    flat = re.sub(r'\s+', ' ', re.sub(r'(?m)^\d\s?\..{0,40}$', '', t)).strip() or t
    k = subject(title, t)
    if re.search('이민우|최경미|토익', title) and k in ('etc', 'eng'):
        k = 'toeic'
    elif re.search('(?i)워홀|step', title):
        k = 'eng'
    rows.append([i, k, title, name, flat[:90] + '…' * (len(flat) > 90)])
dump(OUT / 'review.json', rows)
for f in (OUT / 'r').glob('*.json'):
    f.unlink()
for k, v in chunks.items():
    (OUT / 'r' / f'{k}.json').write_text(json.dumps(v, ensure_ascii=False))
print('후기', len(rows), '제외', no)

b = (ROOT / 'public/preview/2026/board/index.html').read_text()
def sub(o, n, c=1):
    global b
    assert b.count(o) == c, (b.count(o), o)
    b = b.replace(o, n)
sub('공지사항·수강후기 | 수원역 이지어학원', '공지사항·수강후기 | 서울대이지어학원')
sub('만드는 방법은 tools/event/README.md', 'tools/event/snu/board.py가 만든다')
sub('../?b=suwon#news', '../#news')
sub('<span>수원역점</span>', '<span>서울대점</span>')
sub('수강생이 수원역 이지어학원 홈페이지에 남긴', '수강생이 서울대이지어학원 홈페이지에 남긴')
sub('<a href="tel:0312570582">031-257-0582</a>', '<a href="tel:028770000">02-877-0000</a>')
if not any(r[1] == 'opic' for r in rows): sub(",opic:'오픽'", '')
sub("etc:'기타'", "etc:'중국어·기타'")
sub('href="https://pf.kakao.com/_exlxdKT">카카오톡으로 묻기', 'href="tel:028770000">전화로 묻기')  # 서울대점은 카카오톡 채널이 없다
sub('<meta charset="utf-8">', '<meta charset="utf-8">' + re.search(r'(?s)(<meta charset="utf-8">)(\n<!-- 구글.*?</script>\n.*?</script>)', (ROOT / 'public/preview/2026/index.html').read_text())[2])
(OUT / 'index.html').write_text(b)
f = TTFont(ROOT / 'tools/event/PretendardVariable.woff2')
x = subset.Subsetter()
x.populate(text=''.join(set(''.join(p.read_text() for p in [OUT / 'index.html', *OUT.glob('*.json'), *OUT.glob('r/*.json')]))))
x.subset(f)
f.flavor = 'woff2'
f.save(OUT / 'b.woff2')
