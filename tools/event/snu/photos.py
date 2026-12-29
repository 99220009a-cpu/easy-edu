"""기존 홈페이지의 강사 사진(242x300, 회색 바탕에 작은 사진)에서 사진만 잘라 teachers.json을 만든다.
사용: python3 tools/event/snu/photos.py <저장해 둔 폴더(files)>
"""
import base64, io, json, sys
from pathlib import Path
from PIL import Image, ImageChops

RAW = Path(sys.argv[1]) / 'files/data/images/_sub'
WHO = {'Peter': '01', '김윤정': '08', '최성모': '27', '이정훈': '06', '이제이': '26', '정혜윤': '07', '이다예': '25', 'Dillon': '09',
       '김진아': '29', '노영인': '14', '김유희': '24', '전수나': '32'}
out = {}
for name, n in WHO.items():
    m = Image.open(RAW / f'photo{n}.jpg').convert('RGB')
    if name == 'Peter':  # 동그란 사진이라 안쪽 네모만 쓴다
        m = m.crop((71, 78, 171, 208))
    elif name not in ('Dillon', '노영인'):  # 이 둘은 배경 없이 꽉 찬 사진
        d = ImageChops.difference(m, Image.new('RGB', m.size, m.getpixel((2, 2)))).convert('L').point(lambda v: 255 * (v > 9))
        x1, y1, x2, y2 = d.getbbox()
        m = m.crop((x1 + 3, y1 + 3, x2 - 3, y2 - 3))
    m = m.resize((300, m.height * 300 // m.width), Image.LANCZOS)
    b = io.BytesIO(); m.save(b, 'WEBP', quality=82)
    out[name] = 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
Path(__file__).with_name('teachers.json').write_text(json.dumps(out, ensure_ascii=False, indent=0))
