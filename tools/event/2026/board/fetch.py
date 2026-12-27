"""기존 사이트(easyedu.net)의 공지사항·수강후기를 내려받는다.

사용: python3 fetch.py <받을 폴더>
이미 받은 글은 건너뛰므로, 다시 실행하면 새로 올라온 글만 받는다.
"""
import re, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import Request, urlopen

BASE = 'https://www.easyedu.net/board'
BOARDS = ('notice', 'sugang_after')
WORKERS = 6


def get(url):
    for n in range(4):
        try:
            with urlopen(Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=40) as r:
                return r.read().decode('utf-8', 'replace')
        except OSError as e:
            err = e
            time.sleep(2 * (n + 1))
    print('실패', url, err, flush=True)


def main():
    out = Path(sys.argv[1])
    with ThreadPoolExecutor(WORKERS) as pool:
        for board in BOARDS:
            (out / board).mkdir(parents=True, exist_ok=True)
            first = get(f'{BASE}/?id={board}')
            total = int(re.search(r'총 ([\d,]+)개', first)[1].replace(',', ''))
            lists = pool.map(get, [f'{BASE}/?id={board}&page={p}' for p in range(0, total, 15)])
            rows = {}
            for page in lists:
                for tr in re.findall(r'(?s)<tr[^>]*datalist.*?</tr>', page or ''):
                    seq = re.search(r'board_seq="(\d+)"', tr)
                    if seq:
                        rows[seq[1]] = tr
            print(board, '전체', total, '목록', len(rows), flush=True)

            def save(item):
                seq, tr = item
                f = out / board / f'{seq}.html'
                if f.exists():
                    return
                page = get(f'{BASE}/view?id={board}&seq={seq}')
                if page:
                    # 글 아래에 붙는 목록은 빼고 본문까지만 남긴다
                    i = page.find('<div class="content">')
                    j = page.find('datalist', i)
                    f.write_text(f'<!--ROW{tr}ROW-->' + page[max(0, i - 6000):j if j > 0 else None])

            list(pool.map(save, rows.items()))
            print(board, '저장', len(list((out / board).glob('*.html'))), flush=True)


main()
