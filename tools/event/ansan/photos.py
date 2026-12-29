"""기존 홈페이지의 강사 사진(photoNN.jpg)을 다듬어 teachers.json을, 학원 안내 페이지 사진을 about/i/에 만든다.
사용: python3 -I tools/event/ansan/photos.py <저장해 둔 폴더(files, posts, ext)>
김만수·김지윤·스즈키 아야코는 기존 홈페이지에서 사진 파일이 다른 강사 것으로 덮여 있어 넣지 않는다(이름만 나온다).
"""
import base64, html, io, json, re, sys
from pathlib import Path
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[3]
ARC = Path(sys.argv[1])
RAW = ARC / 'files/data/images/_sub'
WHO = {'이교희': '00', '이민아': '01', 'Jerollyn': '02', '공미영': '03', 'Tina': '04', '유키나': '04', '권미화': '05', '진희라': '06', 'Cody': '07', '현지인': '08',
       '장세진': '09', '서정아': '10', '이정은': '11', '김은영': '12', '히토시': '13', '김연주': '15', '권은정': '16', '하홍금': '17', '정다윤': '18', '아유카': '19',
       '증란청': '20', '이선주': '21', 'Duy James': '22', '박은진': '23', '심혜인': '40', '장원원': '44', '문찬미': '46', '사사키 치카': '47', '김상준': '48',
       '김규린': '52', '김효정': '53', '송윤정': '54', '조미히로': '55', '손주연': '56', '윤현경': '57'}
INSET = {'01', '02', '06', '07', '09', '11', '13', '18', '19', '21', '22', '23', '47', '48', '52', '53', '55', '57'}  # 회색 바탕 안에 작은 사진
out = {}
for name, n in WHO.items():
    m = Image.open(RAW / f'photo{n}.jpg').convert('RGB')
    if n in INSET:
        d = ImageChops.difference(m, Image.new('RGB', m.size, m.getpixel((2, 2)))).convert('L').point(lambda v: 255 * (v > 9))
        x1, y1, x2, y2 = d.getbbox()
        m = m.crop((x1 + 3, y1 + 3, x2 - 3, y2 - 3))
    if name == 'Jerollyn':  # 회색 바탕이 두 겹이다
        m = m.crop((m.width * 17 // 100, m.height * 13 // 100, m.width * 83 // 100, m.height * 98 // 100))
    m = m.resize((300, m.height * 300 // m.width), Image.LANCZOS)
    b = io.BytesIO(); m.save(b, 'WEBP', quality=80)
    out[name] = 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
Path(__file__).with_name('teachers.json').write_text(json.dumps(out, ensure_ascii=False, indent=0))

# ---------- 학원 사진: 갤러리(sketch) 글 번호_그림 순서 -> 이름. 얼굴이 알아보이는 수강생 사진은 쓰지 않는다 ----------
PIC = {'38_0': 'desk', '38_1': 'lobby', '3_0': 'sign', '3_1': 'building', '3_2': 'hall', '3_3': 'lounge', '3_4': 'room1', '3_5': 'room2', '3_6': 'room3', '3_7': 'room4',
       '40_1': 'locker', '40_2': 'water', '978_2': 'room5', '978_6': 'class', '849_5': 'class2', '1655_2': 'books', '1653_1': 'share', '1652_4': 'gift',
       '1669_1': 'library', '171_0': 'library2', '264_0': 'nsu', '163_3': 'dongnam'}
OUT = ROOT / 'public/preview/ansan/about/i'
OUT.mkdir(parents=True, exist_ok=True)
for k, name in PIC.items():
    n, q = k.split('_')
    t = (ARC / f'posts/sketch_{n}.html').read_text(errors='replace')
    u = html.unescape(re.findall(r'<img[^>]*?src="([^"]+)"', t[t.index('class="content"'):])[int(q)])
    if u.startswith('data:'):
        m = Image.open(io.BytesIO(base64.b64decode(u.split(',', 1)[1])))
    else:
        p = ARC / ('files' + re.sub(r'https?://[^/]+', '', u))
        m = Image.open(p if p.exists() else ARC / 'ext' / u.split('/')[-1])
    m = m.convert('RGB')
    if name == 'library':  # 왼쪽에 옆얼굴이 보이는 수강생을 잘라 낸다
        m = m.crop((m.width * 22 // 100, 0, m.width, m.height))
    m.thumbnail((1100, 1100), Image.LANCZOS)
    m.save(OUT / f'{name}.webp', 'WEBP', quality=78)
    print(k, name, m.size)
# 찾아오시는 길 약도
m = Image.open(ARC / 'files/data/images/company/map01.jpg').convert('RGB')
m.save(OUT / 'map.webp', 'WEBP', quality=85)
