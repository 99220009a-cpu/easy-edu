"""안산점 기존 홈페이지(as-easy.co.kr)의 공지와 수강후기를 새 홈페이지 게시판 자료로 바꾼다.
사용: python3 tools/event/ansan/board.py <저장해 둔 폴더(lists, posts, files, ext)>
받아 둔 원본은 이 저장소(공개)에 넣지 않고 프로젝트 파일 ansan-archive/에 둔다. ext/에는 다른 지점 주소에 있던 그림을 파일 이름만으로 둔다.
공지는 SINCE부터 모두 옮긴다(2년치). 글과 그림에 적힌 수강료 금액만 지운다. 할인·환급·쿠폰 금액은 그대로 둔다.
후기는 389개를 모두 싣는다. 사진(성적표, 대화 화면, 손편지)은 옮기지 않고, 그림에만 있던 글은 typed.json에 옮겨 적었다(이름 제외).
"""
import base64, html, io, json, re, sys
from collections import defaultdict
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'public/preview/ansan/board'
RAW = Path(sys.argv[1])
SINCE = '2024.12.29'
FEE = [(1938, r'117만원\s*-+>\s*87만원 \(30만원 할인\)', '수강료 30만원 할인'), (1938, r'126만원\s*-+>\s*86만원 \(40만원 할인\)', '수강료 40만원 할인')]
OK = re.compile('쿠폰|할인|혜택|지원|환급')  # 이 말이 있는 줄의 금액은 수강료가 아니다
# 그림은 (파일 이름 앞 12자, 원본 가로, 세로)로 찾는다. 앞 12자가 같아도 내용이 다른 그림이 많아 크기까지 본다
SKIP = {'43fc77125f58', '6e45294990a6', 'a4c97f2738bd', '904803bdca46', '1859_1'}  # 수강료 표, 수강생 성적·대화 모음, 수강생 단체 사진
# 자를 높이(원본 px): 수강생 성적과 대화, 강사 자격증 원본, 수강생 단체 사진
CROP = {('9f6ca9f795f7', 1000, 5500): 2205, ('68c6a70b9477', 1000, 7000): 2720, ('b23faf8a9ec2', 860, 6020): 2335, ('b75d9eab0a18', 1000, 2100): 925, ('4ca924dceee4', 1000, 1414): 1130}
MID = {('05528b69c2ee', 800, 3657): (610, 2245)}  # 가운데 성적표 부분을 뺀다
BLUR = {('9c9066f51e0f', 750, 1725): (160, 965, 580, 1185), ('3e7190889fce', 750, 1725): (160, 965, 580, 1185), ('fdc7b5333f9c', 1000, 2300): (215, 1265, 775, 1565)}  # 대화 화면
W = '#fff'
CALL, V, P = '전화로 안내', '#5a4a9c', '#b03a8c'
# 수강료 칸 덮기: (x1, y1, x2, y2, 글, 글자 크기, 바탕(None이면 왼쪽 위 색), 글자색)
PAINT = {
    ('ceab45dc3e6c', 800, 1126): [(100, 881, 328, 925, '6개월 수강료로', 30, W, '#1b2a5c'), (468, 881, 694, 925, '6개월 수강료로', 30, W, '#1b2a5c'), (130, 945, 312, 1005, '1년 수강', 42, None, W), (495, 945, 682, 1005, '1년 수강', 42, None, W)],
    ('3bf62ba74556', 1200, 1697): [(300, 1018, 588, 1056, CALL, 26, None, V), (300, 1077, 588, 1115, CALL, 26, None, P), (300, 1463, 588, 1500, CALL, 26, None, V), (300, 1521, 588, 1558, CALL, 26, None, P)],
    ('3f373a115e5a', 850, 1020): [(92, 714, 408, 870, '수강료는 전화로\n안내해 드립니다', 34, W, '#3b41c4'), (454, 714, 778, 870, '수강료는 전화로\n안내해 드립니다', 34, W, '#c8328c')],
    ('d071b5c168d9', 1000, 1414): [(250, 868, 490, 899, CALL, 22, None, V), (250, 916, 461, 947, CALL, 22, None, P), (250, 1237, 490, 1268, CALL, 22, None, V), (250, 1285, 461, 1316, CALL, 22, None, P)],
    ('d0096ec6c835', 1000, 1414): [(259, 878, 500, 910, CALL, 22, None, V), (259, 926, 471, 958, CALL, 22, None, P), (259, 1273, 500, 1304, CALL, 22, None, V), (259, 1321, 471, 1352, CALL, 22, None, P)],
    ('73a60e36a20c', 800, 2400): [(296, 2152, 499, 2190, '', 0, None, ''), (296, 2199, 499, 2237, '', 0, None, ''), (368, 2255, 606, 2288, '최대 4개월 수강', 24, None, '#1d5c0c')],
    ('73a60e36a20c', 1000, 3400): [(186, 3050, 296, 3098, '전화 안내', 26, None, '#d9480f')] + [(a, 3024, b, 3101, '전화 안내', 26, None, '#d9480f') for a, b in ((351, 472), (520, 639), (690, 812))],
    ('73a60e36a20c', 1000, 3000): [(374, 2694, 623, 2736, '', 0, None, ''), (374, 2752, 623, 2796, '', 0, None, ''), (460, 2824, 755, 2860, '최대 4개월 수강', 30, None, '#1d5c0c')],
    ('c583315263b5', 750, 1060): [(384, 556, 645, 602, '', 0, W, '')],
    ('c28ff2c7c627', 1000, 2300): [(a, 1015, b, 1075, '전화 안내', 34, W, '#d9480f') for a, b in ((85, 268), (292, 483), (502, 693), (712, 895))],
    ('4ca924dceee4', 1000, 1414): [(348, 1015, 800, 1060, '전화로 안내해 드립니다', 28, W, '#222')],
    ('4f0f6681c59c', 1000, 1414): [(345, 995, 760, 1043, '전화로 안내해 드립니다', 28, W, '#222')],
    ('ae5382e6cb37', 1000, 6300): [(a, 2362, b, 2452, '수강료는\n전화로 안내', 28, W, '#1f2f7a') for a, b in ((110, 340), (398, 632), (690, 925))],
}
# 관리자나 다른 사람이 쓴 후기에 그대로 적힌 수강생 이름을 가린다
KIND = {}
REAL = {1318: [('김정안', '김*안')], 729: [('홍세영', '홍*영')], 728: [('유희진', '유*진')], 695: [('유미의', '*미의')], 694: [('다현 씨', '*현 씨')]}
KEEP = {628, 1392, 1391, 1205, 1213}  # 강사가 쓴 글, 이름 대신 '수강생'인 글
TYPED = {int(k): v for k, v in json.loads((Path(__file__).parent / 'typed.json').read_text()).items()}
src = (ROOT / 'tools/event/2026/board/build.py').read_text().replace('\nmain()\n', '\n')
ns = {'__file__': str(ROOT / 'tools/event/2026/board/build.py'), '__name__': 'b'}
exec(compile(src, 'build', 'exec'), ns)
text_of, mask, subject, hide_name, PRICE, FORM, dump = (ns[k] for k in ('text_of', 'mask', 'subject', 'hide_name', 'PRICE', 'FORM', 'dump'))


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
        yield i, html.unescape(title).strip('★ '), name, date.get(i, ''), text_of(body), re.findall(r'<img[^>]*?src="([^"]+)"', body)


(OUT / 'r').mkdir(parents=True, exist_ok=True)
(OUT / 'i').mkdir(exist_ok=True)
for f in (OUT / 'i').glob('*'):
    f.unlink()
f = TTFont(ROOT / 'tools/event/PretendardVariable.woff2'); f.flavor = None
buf = io.BytesIO(); f.save(buf); buf.seek(0)
FONT = buf.getvalue()


def pf(size):
    x = ImageFont.truetype(io.BytesIO(FONT), size); x.set_variation_by_axes([700])
    return x


def picture(u, key):
    """그림 주소를 연다. 이모티콘, QR코드는 싣지 않고, 받지 못한 그림은 None."""
    global lost
    if u.startswith('data:'):
        im = Image.open(io.BytesIO(base64.b64decode(u.split(',', 1)[1]))); name = key
    else:
        p = re.sub(r'https?://(www\.|m\.|www\.m\.)?as-easy\.co\.kr', '', html.unescape(u))
        name = p.split('/')[-1][:12]
        f = RAW / 'ext' / p.split('/')[-1] if p.startswith('http') else RAW / ('files' + p)
        if not f.exists():
            lost.append((key, u)); return None
        im = Image.open(f)
    im = im.convert('RGBA'); bg = Image.new('RGBA', im.size, 'white'); bg.alpha_composite(im); im = bg.convert('RGB')
    if im.width < 200 or name in SKIP or key in SKIP:
        return None
    pen = ImageDraw.Draw(im)
    at = (name, *im.size)
    if at in BLUR:
        im.paste(im.crop(BLUR[at]).filter(ImageFilter.GaussianBlur(9)), BLUR[at][:2])
    for x1, y1, x2, y2, t, size, fill, ink in PAINT.get(at, []):
        pen.rectangle((x1, y1, x2, y2), fill=fill or im.getpixel((x1 + 2, y1 + 3)))
        if t:
            pen.multiline_text(((x1 + x2) // 2, (y1 + y2) // 2), t, font=pf(size), fill=ink, anchor='mm', align='center', spacing=size // 3)
    if at in CROP:
        im = im.crop((0, 0, im.width, CROP[at]))
    if at in MID:
        a, z = MID[at]
        two = Image.new('RGB', (im.width, im.height - z + a))
        two.paste(im.crop((0, 0, im.width, a)), (0, 0)); two.paste(im.crop((0, z, im.width, im.height)), (0, a))
        im = two
    if im.width > 1000:
        im = im.resize((1000, im.height * 1000 // im.width), Image.LANCZOS)
    return im


lost = []
N, no, seen = [], [], {}
for i, title, _, d, t, img in load('notice'):
    if d < SINCE:
        continue
    for n, x, y in FEE:
        if n == i:
            t, c = re.subn(x, y, t)
            assert c == 1, (i, x)
    bad = [x for x in t.split('\n') if PRICE.search(x) and not OK.search(x)]
    assert not bad, (i, bad)
    if any('6e45294990a6' in u or '43fc77125f58' in u for u in img):  # 빼는 수강료 표 대신 할인만 적는다
        t += '\n수강료는 전화(031-439-0550)로 안내해 드립니다.' + ('\n할인: 스파르타 1개월 3만원, 2개월 20만원 / 스파르타 Plus 1개월 10만원, 2개월 30만원과 교재 4권 / 정규 2개월 3만원, 4개월 20만원, 6개월 30만원과 교재 3권' if i > 1970 else '')
    title = title.replace('[공지]', '').strip('★ ')
    pics = []
    k = -1
    for u in img:
        if 'emoticon' in u or u.startswith('data:') and len(u) < 9000:
            continue
        k += 1
        if u not in seen:  # 같은 그림을 여러 공지에서 쓰면 파일은 하나만 둔다
            im = picture(u, f'{i}_{k}')
            seen[u] = im and [f'{i}_{k}.webp', *im.size]
            if im:
                im.save(OUT / 'i' / f'{i}_{k}.webp', 'WEBP', quality=78)
        if seen[u]:
            pics.append(seen[u])
    t = re.sub(r'(?m)^.*위를 클릭하여.*$|↑[↑ ]*', '', t)  # 새 사이트에는 누를 링크가 없다
    N.append(dict(id=i, title=title, date=d, text=re.sub(r'\n{2,}', '\n', t).strip(), img=pics))
dump(OUT / 'notice.json', N)
print('공지', len(N), '그림', sum(len(n['img']) for n in N), '못 받은 그림', [(a, b.split('/')[2] if b.startswith('http') else '404') for a, b in lost])

rows, chunks, no = [], defaultdict(dict), []
for i, title, name, d, t, _ in load('sugang_after'):
    t = t + ('\n\n' + TYPED[i] if i in TYPED else '')
    if name == '이지어학원':
        name = '수강생'
    # 관리자가 옮겨 적은 후기에는 실명이 그대로 있어 모두 가린다: '작성자 : 이름' 또는 날짜 다음 이름
    real = re.findall(r'작성자\s*:\s*([가-힣]{2,4})(?=\s|$)', t) + re.findall(r'\d{4}-\d\d-\d\d \d\d:\d\d(?::\d\d)?\s*([가-힣]{2,4})(?=\s|$)', t)
    real = re.findall(r'(?m)^([가-힣]{3})\n+\d{4}-\d\d-\d\d', t) or real
    for x in dict.fromkeys(real):
        t, title = t.replace(x, mask(x)), title.replace(x, mask(x))
    if len(set(real)) == 1:
        name = mask(real[0])
    elif '관' in name:
        name = '수강생'
    t = re.sub(r'(?m)^(\d{4}-\d\d-\d\d) \d\d:\d\d(?::\d\d)?', r'\1', t)
    t = re.sub(r'(?m)^[-_=―─ ]{4,}$', '', t)
    t = re.sub(r'\n{3,}', '\n\n', t).strip()
    if len(t) < 10:
        no.append((i, name, title, len(t))); continue
    for x, y in REAL.get(i, []):
        assert x in t + title, (i, x)
        t, title = t.replace(x, y), title.replace(x, y)
    if i not in KEEP:
        t, title = hide_name(name, t), hide_name(name, title)
    chunks[i // 100][i] = t
    flat = re.sub(r'\s+', ' ', re.sub(r'(?m)^\d\s?\..{0,40}$', '', t)).strip() or t
    k = KIND.get(i) or subject(title, t)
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
sub('공지사항·수강후기 | 수원역 이지어학원', '공지사항·수강후기 | 안산이지어학원')
sub('만드는 방법은 tools/event/README.md', 'tools/event/ansan/board.py가 만든다')
sub('<p>${esc(T[id])}</p>', r'''<p>${esc(T[id]).replace(/https:\/\/blog\.naver\.com\/[\w/]+/,'<a href="$&" target="_blank" rel="noopener">$&</a>')}</p>''')
sub('../?b=suwon#news', '../#news')
sub('<span>수원역점</span>', '<span>안산점</span>')
sub('수강생이 수원역 이지어학원 홈페이지에 남긴', '수강생이 안산이지어학원 홈페이지에 남긴')
sub('<a href="tel:0312570582">031-257-0582</a>', '<a href="tel:0314390550">031-439-0550</a>')
if not any(r[1] == 'opic' for r in rows): sub(",opic:'오픽'", '')
sub("etc:'기타'", "etc:'중국어·기타'")
sub('https://pf.kakao.com/_exlxdKT', 'https://pf.kakao.com/_yTRFC')
sub('<meta charset="utf-8">', '<meta charset="utf-8">' + re.search(r'(?s)(<meta charset="utf-8">)(\n<!-- 구글.*?</script>\n.*?</script>)', (ROOT / 'public/preview/2026/index.html').read_text())[2])
sub('031-439-0550</a></b></div></footer>', '031-439-0550</a></b><p style="white-space:pre-line;font-size:14px;line-height:1.7;margin-top:18px">' + (Path(__file__).parent / 'biz.txt').read_text().strip() + '</p></div></footer>')
(OUT / 'index.html').write_text(b)
f = TTFont(ROOT / 'tools/event/PretendardVariable.woff2')
x = subset.Subsetter()
x.populate(text=''.join(set(''.join(p.read_text() for p in [OUT / 'index.html', *OUT.glob('*.json'), *OUT.glob('r/*.json')]))))
x.subset(f)
f.flavor = 'woff2'
f.save(OUT / 'b.woff2')
