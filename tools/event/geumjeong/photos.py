"""기존 홈페이지의 강사 사진(photoNN.jpg)을 다듬어 teachers.json을, 학원 안내 페이지 사진을 about/i/에 만든다.
사용: python3 tools/event/geumjeong/photos.py <저장해 둔 폴더(files)>
"""
import base64, io, json, sys
from pathlib import Path
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[3]
RAW = Path(sys.argv[1]) / 'files/data/images/_sub'
WHO = {'송윤정': '54', '김형진': '04', '이선주': '02', 'Jason': '03', 'Jerollyn': '01', 'Cody': '07', 'Sera': '00', '권미화': '09', 'Amy': '43',
       '공미영': '13', '진희라': '19', '박호임': '57', '서강원': '58', '이한나': '23', '히토시': '53', '조미히로': '15', '유키나': '47', '심혜인': '52',
       '김효정': '40', '서정아': '14', '김연주': '24', '이정은': '10', '김은영': '12', '권은정': '16', '아유카': '05', '하홍금': '17', '노정아': '08',
       '오금한': '20', '문찬미': '44', '현지인': '11', '김찬성': '56'}
INSET = {'00', '01', '02', '03', '05', '07', '10', '15', '19', '23', '40', '43', '53', '56'}  # 회색 바탕 안에 작은 사진
out = {}
for name, n in WHO.items():
    m = Image.open(RAW / f'photo{n}.jpg').convert('RGB')
    if n in INSET:
        d = ImageChops.difference(m, Image.new('RGB', m.size, m.getpixel((2, 2)))).convert('L').point(lambda v: 255 * (v > 9))
        x1, y1, x2, y2 = d.getbbox()
        m = m.crop((x1 + 3, y1 + 3, x2 - 3, y2 - 3))
    m = m.resize((300, m.height * 300 // m.width), Image.LANCZOS)
    b = io.BytesIO(); m.save(b, 'WEBP', quality=80)
    out[name] = 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
Path(__file__).with_name('teachers.json').write_text(json.dumps(out, ensure_ascii=False, indent=0))

# ---------- 학원 사진: 갤러리(sketch) 글마다 맨 위 큰 사진 ----------
import html, re
PIC = {64: 'desk', 65: 'desk2', 66: 'wall', 67: None, 69: None, 70: None, 72: None, 77: 'building', 188: None, 189: None, 190: 'station', 283: None, 284: None, 285: None, 330: 'gift'}
OUT = ROOT / 'public/preview/geumjeong/about/i'
OUT.mkdir(parents=True, exist_ok=True)
for n, name in PIC.items():
    t = next(f for f in (Path(sys.argv[1]) / 'posts').glob(f'*_{n}.html') if not f.name.startswith(('notice', 'sugang'))).read_text(errors='replace')
    u = re.search(r'<img[^>]+?src="(/data/board[^"]+)"', t[t.index('class="content"'):])[1]
    m = Image.open(Path(sys.argv[1]) / ('files' + html.unescape(u))).convert('RGB')
    m.thumbnail((1100, 1100), Image.LANCZOS)
    m.save(OUT / f'{name or n}.webp', 'WEBP', quality=78)
    print(n, name, m.size)
