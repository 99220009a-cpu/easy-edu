"""fetch.py로 받은 글을 새 사이트 자료로 바꾼다.

사용: python3 build.py <받은 폴더> [공지 첫 해, 기본 2026]
만드는 것
  tools/event/2026/board/notice-all.json   공지 전체 보관본(글만, 공개 안 됨)
  public/preview/2026/board/notice.json    새 사이트에 보이는 공지
  public/preview/2026/board/review.json    후기 목록
  public/preview/2026/board/r/<n>.json     후기 본문(번호를 100으로 나눈 몫마다 한 파일)
  public/preview/2026/board/i/             공지 이미지
  public/preview/2026/board/b.woff2        위 글에 쓰인 글자만 담은 글꼴
notice.json에 이미 있는 글은 덮어쓰지 않으므로 손으로 고치거나 새로 쓴 공지는 그대로 남는다.
필요: pip install pillow fonttools brotli --break-system-packages
"""
import base64, html, io, json, re, sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote, urljoin
from urllib.request import Request, urlopen

from fontTools import subset
from fontTools.ttLib import TTFont
from PIL import Image

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[3] / 'public/preview/2026/board'
SITE = 'https://www.easyedu.net/board/'
# 수강료가 적힌 공지는 새 사이트에 보이지 않는다 (8065: 이미지에 수강료)
HIDE = {8065}
# 후기가 아니라 한 사람에게 연락을 부탁한 글
HIDE_REVIEW = {4549}
PRICE = re.compile(r'\d[\d,]*\s*만?\s*원(?![가-힣])')
# 후기 양식에 있던 안내 문구
FORM = re.compile(r'다최?수강생 수업|수험번호\(Registration|수강 후 성적표 인증|간식선물|사진\s*2-3장 첨부|^후기 작성 양식')


def text_of(body):
    t = re.sub(r'(?i)<br\s*/?>|</(p|div|li|tr|h\d)>', '\n', body)
    t = html.unescape(re.sub(r'(?s)<!--.*?-->|<(style|script).*?</\1>|<[^>]+>', '', t))
    t = re.sub(r'[\u200b\ufeff\u00a0\u3000\t\r ]+', ' ', t)
    t = re.sub(r'https?://\S+|www\.\S+', '', t)
    t = re.sub(r'01\d[-. ]?\d{3,4}[-. ]?\d{4}', '', t)
    t = re.sub(r'[\w.+-]+@([\w-]+\.[\w.]+|네이버|다음|한메일|지메일)', '', t)
    return re.sub(r'\n{3,}', '\n\n', '\n'.join(x.strip() for x in t.split('\n'))).strip()


def priced(text):
    # 근로자 환급 금액은 수강료 안내가 아니므로 남긴다
    return any(PRICE.search(x) and '환급' not in x for x in text.split('\n'))


def mask(name):
    name = name.strip()
    if '관리자' in name or not name:
        return '이지어학원'
    if '*' in name or len(name) < 2:
        return name
    return name[0] + '*' + name[2:]


def subject(title, text):
    """새 사이트의 후기 구분: 토익, 토스, 영어회화, 일본어, 오픽, 기타(중국어 포함)."""
    kinds = {'jp': r'일본어|jlpt|일어|히라가나|하령|\bn[1-5]\b', 'etc': r'중국어|hsk|중국인|tsc|토플|toefl',
             'toss': r'토스|토익\s?스피킹|스피킹 시험', 'opic': r'오픽|opic',
             'toeic': r'토익|toeic|\brc\b|\blc\b|\d{3}\s?점|립\s?(쌤|샘)|한립|박혜림|김신우|\d{3}\+',
             'eng': r'회화|영어|스피킹|원어민|패턴|문법'}
    for k, p in kinds.items():
        if re.search(p, title, re.I):
            return k
    # 제목에 과목이 없으면 글에서 가장 먼저 나오는 과목으로 본다. '영어'는 토익 후기에도 흔해 마지막에 본다
    found = [(m.start(), k) for k, p in kinds.items() if k != 'eng' and (m := re.search(p, text[:400], re.I))]
    if found:
        return min(found)[1]
    if re.search(kinds['eng'], text[:400], re.I):
        return 'eng'
    return 'etc'


def hide_name(name, text):
    """가린 이름(김*수)의 주인이 글 속에 이름을 그대로 쓴 곳도 똑같이 가린다."""
    m = re.fullmatch(r'([가-힣])\*([가-힣])', name)
    return re.sub(rf'(?<![가-힣]){m[1]}[가-힣]{m[2]}', name, text) if m else text


def parse(f):
    s = f.read_text()
    row, page = s.split('ROW-->', 1)
    i = page.find('<div class="content">') + 21
    body = page[i:i + re.search(r'</div>\s*</td>', page[i:]).start()]
    title = re.search(r'(?s)boad_view_btn[^>]*>(.*?)</span>', row)[1]
    title = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', title))).strip()
    date = re.search(r'class="date">([\d.-]{10})', row) or re.search(r'class="date">([\d-]{10})', page[:i])
    return dict(id=int(f.stem), title=title, date=date[1].replace('-', '.'),
                name=mask(re.search(r'class="name[^"]*"\s*>([^<]*)', row)[1]),
                text=text_of(body), img=[html.unescape(x) for x in re.findall(r'<img[^>]+src="([^"]+)', body)])


def load(folder):
    with ThreadPoolExecutor(4) as pool:
        return sorted(pool.map(parse, folder.glob('*.html')), key=lambda r: -r['id'])


def picture(job):
    name, src = job
    out = OUT / 'i' / f'{name}.webp'
    if not out.exists():
        try:
            if src.startswith('data:'):
                raw = base64.b64decode(src.split(',', 1)[1])
            else:
                url = quote(urljoin(SITE, src), safe=':/?&=%')
                raw = urlopen(Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=30).read()
            m = Image.open(io.BytesIO(raw)).convert('RGB')
        except OSError as e:
            print('이미지 없음', name, e)
            return None
        if m.width > 1000:
            m = m.resize((1000, m.height * 1000 // m.width), Image.LANCZOS)
        m.save(out, 'WEBP', quality=78)
    with Image.open(out) as m:
        return [out.name, *m.size]


def dump(path, data):
    path.write_text('[\n' + ',\n'.join(json.dumps(r, ensure_ascii=False) for r in data) + '\n]\n')


def notices(raw, since):
    rows = load(raw / 'notice')
    dump(HERE / 'notice-all.json', rows)
    path = OUT / 'notice.json'
    have = {r['id']: r for r in json.loads(path.read_text())} if path.exists() else {}
    new = [r for r in rows if r['date'] >= since and r['id'] not in have
           and r['id'] not in HIDE and not priced(r['text'])]
    jobs = [(f"{r['id']}_{n}", x) for r in new for n, x in enumerate(r['img'])]
    with ThreadPoolExecutor(6) as pool:
        got = dict(zip([j[0] for j in jobs], pool.map(picture, jobs)))
    for r in new:
        r['img'] = [g for n in range(len(r['img'])) if (g := got[f"{r['id']}_{n}"])]
        r['text'] = re.sub(r' ?바로가기', '', r['text']).replace('\n\n', '\n')
        del r['name']
        have[r['id']] = r
    dump(path, sorted(have.values(), key=lambda r: (r['date'], r['id']), reverse=True))
    print('공지', len(rows), '중 공개', len(have))


def reviews(raw):
    rows, chunks = [], defaultdict(dict)
    for r in load(raw / 'sugang_after'):
        t = '\n'.join(x for x in r['text'].split('\n') if not FORM.search(x))
        t = re.sub(r'\n{3,}', '\n\n', t).strip()
        if len(t) < 10 or r['id'] in HIDE_REVIEW:
            continue
        t, title = hide_name(r['name'], t).replace('李在涓', '李*涓'), hide_name(r['name'], r['title'])
        chunks[r['id'] // 100][r['id']] = t
        flat = re.sub(r'\s+', ' ', re.sub(r'(?m)^\d\s?\..{0,40}$', '', t)).strip() or t
        rows.append([r['id'], subject(title, t), title, r['name'], flat[:90] + '…' * (len(flat) > 90)])
    dump(OUT / 'review.json', rows)
    (OUT / 'r').mkdir(exist_ok=True)
    for k, v in chunks.items():
        (OUT / 'r' / f'{k}.json').write_text(json.dumps(v, ensure_ascii=False))
    print('후기', len(rows))


def font():
    files = [OUT / 'index.html', OUT.parent / 'direct/index.html', *OUT.glob('*.json'), *OUT.glob('r/*.json')]
    f = TTFont(HERE.parents[1] / 'PretendardVariable.woff2')
    x = subset.Subsetter()
    x.populate(text=''.join(set(''.join(p.read_text() for p in files))))
    x.subset(f)
    f.flavor = 'woff2'
    f.save(OUT / 'b.woff2')


def main():
    raw = Path(sys.argv[1])
    (OUT / 'i').mkdir(parents=True, exist_ok=True)
    notices(raw, sys.argv[2] if len(sys.argv) > 2 else '2026')
    reviews(raw)
    font()


main()
