"""금정점 기존 홈페이지(gj-easy.co.kr)의 공지와 수강후기를 새 홈페이지 게시판 자료로 바꾼다.
사용: python3 tools/event/geumjeong/board.py <저장해 둔 폴더(lists, posts, files, ext)>
받아 둔 원본은 이 저장소(공개)에 넣지 않고 프로젝트 파일 geumjeong-archive/에 둔다. ext/에는 다른 지점 주소에 있던 그림을 파일 이름만으로 둔다.
공지는 SINCE부터 모두 옮긴다(2년치). 글과 그림에 적힌 수강료 금액만 지운다. 할인·환급·쿠폰 금액은 그대로 둔다.
후기는 65개를 모두 싣는다. 사진(성적표, 메일 화면, 출석부)은 옮기지 않고, 그림에만 있던 글은 typed.json에 옮겨 적었다(개인정보 제외).
"""
import base64, html, io, json, re, sys
from collections import defaultdict
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'public/preview/geumjeong/board'
RAW = Path(sys.argv[1])
SINCE = '2024.12.29'
FEE = [(512, r'\s*📌\s*수강료 할인: 117만원\s*>>>\s*87만원 \(30만원 할인\)', '\n📌수강료 30만원 할인'), (493, r'수강료: 650,000원', '수강료: 전화로 안내해 드립니다')]
OK = re.compile('쿠폰|할인|혜택|지원|환급')  # 이 말이 있는 줄의 금액은 수강료가 아니다
# 그림은 '글_순서'가 아니라 파일 이름 앞 12자로 찾는다(같은 그림을 여러 글에서 쓴다)
SKIP = {'6823a467d26d', '4a992208795e', 'c0b3f4b3a706'}  # 수강생 성적·대화 모음, 수강료 표
# 자를 높이(원본 px): 맨 아래 수강료 띠, 수강생 성적과 대화, 강사 자격증 원본
CROP = {'469a060019e8': 556, '07dbd99f2cb7': 2710, '68c6a70b9477': 2720, 'ca3fda67a25c': 2205, '2f53917bc6c7': 921, 'a21d362ee105': 925}
W = '#fff'
# 수강료 칸 덮기: (x1, y1, x2, y2, 글, 글자 크기, 바탕(None이면 왼쪽 위 색), 글자색)
PAINT = {
    'b9d964b4e4ff': [(1243, 745, 1520, 803, '', 0, W, '')],
    '927f5f2aa386': [(104, 846, 484, 1022, '수강료는 전화로\n안내해 드립니다', 40, W, '#3b41c4')],
    '4608d40d4445': [(130, 368, 330, 478, '금액은 전화로\n안내해 드립니다', 24, W, '#e8604a')],
    'd071b5c168d9': [(690, 2152, 1142, 2226, '전화로 안내', 48, None, '#5a4a9c'), (690, 2272, 1142, 2347, '전화로 안내', 48, None, '#b03a8c'), (690, 3070, 1146, 3144, '전화로 안내', 48, None, '#5a4a9c'), (690, 3188, 1146, 3263, '전화로 안내', 48, None, '#b03a8c')],
    '3bf62ba74556': [(700, 2181, 1168, 2255, '전화로 안내', 48, None, '#5a4a9c'), (700, 2301, 1168, 2375, '전화로 안내', 48, None, '#b03a8c'), (715, 3160, 1168, 3234, '전화로 안내', 48, None, '#5a4a9c'), (715, 3280, 1168, 3354, '전화로 안내', 48, None, '#b03a8c')],
    '0d79cae2b30a': [(150, 1010, 340, 1080, '전화 안내', 34, W, '#d9480f'), (382, 1010, 618, 1080, '전화 안내', 34, W, '#d9480f'), (655, 1010, 850, 1080, '전화 안내', 34, W, '#d9480f')],
    '92c2619a8060': [(870, 2515, 1870, 2640, '전화로 안내해 드립니다', 74, W, '#222')],
    '7802a3967a04': [(870, 2480, 1840, 2592, '전화로 안내해 드립니다', 74, W, '#222')],
    '426_0': [(400, 2415, 810, 2650, '전화로\n안내', 88, None, '#5bc8dc'), (1040, 2415, 1450, 2650, '전화로\n안내', 88, None, '#5bc8dc'), (1680, 2415, 2080, 2650, '전화로\n안내', 88, None, '#5bc8dc')],
    'ee5426c79fa9': [(612, 1400, 850, 1762, '', 0, '#dfe9f2', '')],  # 질문 메일 화면
}
PAINT['3c71fac8c888'] = PAINT['d071b5c168d9']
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
        p = re.sub(r'https?://(www\.)?gj-easy\.co\.kr', '', html.unescape(u))
        name = p.split('/')[-1][:12]
        f = RAW / 'ext' / p.split('/')[-1] if p.startswith('http') else RAW / ('files' + p)
        if not f.exists():
            lost.append((key, u)); return None
        im = Image.open(f)
    im = im.convert('RGBA'); bg = Image.new('RGBA', im.size, 'white'); bg.alpha_composite(im); im = bg.convert('RGB')
    if im.width < 200 or name in SKIP:
        return None
    pen = ImageDraw.Draw(im)
    for x1, y1, x2, y2, t, size, fill, ink in PAINT.get(name, []) + PAINT.get(key, []):
        pen.rectangle((x1, y1, x2, y2), fill=fill or im.getpixel((x1 + 2, y1 + 3)))
        if t:
            pen.multiline_text(((x1 + x2) // 2, (y1 + y2) // 2), t, font=pf(size), fill=ink, anchor='mm', align='center', spacing=size // 3)
    if name in CROP:
        im = im.crop((0, 0, im.width, CROP[name]))
    if im.width > 1000:
        im = im.resize((1000, im.height * 1000 // im.width), Image.LANCZOS)
    return im


lost = []
N, no = [], []
for i, title, _, d, t, img in load('notice'):
    if d < SINCE:
        continue
    for n, x, y in FEE:
        if n == i:
            t, c = re.subn(x, y, t)
            assert c == 1, (i, x)
    bad = [x for x in t.split('\n') if PRICE.search(x) and not OK.search(x)]
    assert not bad, (i, bad)
    title = title.replace('[-] ', '')
    pics = []
    k = -1
    for u in img:
        if 'emoticon' in u or u.startswith('data:') and len(u) < 9000:
            continue
        k += 1
        im = picture(u, f'{i}_{k}')
        if im is None:
            continue
        im.save(OUT / 'i' / f'{i}_{k}.webp', 'WEBP', quality=78)
        pics.append([f'{i}_{k}.webp', *im.size])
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
    m = re.findall(r'(?<![가-힣])([가-힣]) ?(\*{1,2})([가-힣]?)(?= ?(?:님|회원|수강생))', t)
    if name == '수강생' and len(set(m)) == 1:
        name = ''.join(m[0])
    t = re.sub(r'(故事\s+[一-龥])[一-龥]([一-龥])(?=\s)', r'\1*\2', t)
    t, k = re.subn(r'\[금정 민병철어학원 포워딩글입니다\.\]', '[금정 민병철어학원 때 후기입니다]', t)
    t = re.sub(r'(?m)^(\d{4}-\d\d-\d\d) \d\d:\d\d(?::\d\d)?', r'\1', t)
    t = re.sub(r'(?m)^[-_=―─ ]{4,}$', '', t)
    t = re.sub(r'\n{3,}', '\n\n', t).strip()
    if len(t) < 10:
        no.append((i, name, title, len(t))); continue
    t = re.sub(r'작성자([가-힣]\*[가-힣])등록일(\d{4}-\d\d-\d\d) [\d:]+', r'작성자 \1, \2', t).replace('[아래 사진은 현재 금정이지어학원에서 진행중인 1:1 영어 수업 실제 출석부입니다]\n', '')
    if name != '김*진':  # 김형진 강사 이름과 같은 꼴이라 그대로 둔다
        t, title = hide_name(name, t), hide_name(name, title)
    chunks[i // 100][i] = t
    flat = re.sub(r'\s+', ' ', re.sub(r'(?m)^\d\s?\..{0,40}$', '', t)).strip() or t
    k = 'eng' if i == 180 else 'toss' if i == 136 else 'etc' if re.search('중국어|HSK|지텔프|G-?TELP', title + t[:300], re.I) and not re.search('토익|JLPT', title) else subject(title, t)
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
sub('공지사항·수강후기 | 수원역 이지어학원', '공지사항·수강후기 | 금정이지어학원')
sub('만드는 방법은 tools/event/README.md', 'tools/event/geumjeong/board.py가 만든다')
sub('<p>${esc(T[id])}</p>', r'''<p>${esc(T[id]).replace(/https:\/\/blog\.naver\.com\/[\w/]+/,'<a href="$&" target="_blank" rel="noopener">$&</a>')}</p>''')
sub('../?b=suwon#news', '../#news')
sub('<span>수원역점</span>', '<span>금정점</span>')
sub('수강생이 수원역 이지어학원 홈페이지에 남긴', '수강생이 금정이지어학원 홈페이지에 남긴')
sub('<a href="tel:0312570582">031-257-0582</a>', '<a href="tel:0313932100">031-393-2100</a>')
if not any(r[1] == 'opic' for r in rows): sub(",opic:'오픽'", '')
sub("etc:'기타'", "etc:'중국어·기타'")
sub('https://pf.kakao.com/_exlxdKT', 'https://pf.kakao.com/_TAxnhxj')
sub('<meta charset="utf-8">', '<meta charset="utf-8">' + re.search(r'(?s)(<meta charset="utf-8">)(\n<!-- 구글.*?</script>\n.*?</script>)', (ROOT / 'public/preview/2026/index.html').read_text())[2])
sub('031-393-2100</a></b></div></footer>', '031-393-2100</a></b><p style="white-space:pre-line;font-size:14px;line-height:1.7;margin-top:18px">' + (Path(__file__).parent / 'biz.txt').read_text().strip() + '</p></div></footer>')
(OUT / 'index.html').write_text(b)
f = TTFont(ROOT / 'tools/event/PretendardVariable.woff2')
x = subset.Subsetter()
x.populate(text=''.join(set(''.join(p.read_text() for p in [OUT / 'index.html', *OUT.glob('*.json'), *OUT.glob('r/*.json')]))))
x.subset(f)
f.flavor = 'woff2'
f.save(OUT / 'b.woff2')
