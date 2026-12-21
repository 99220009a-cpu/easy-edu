"""페이지 글자가 바뀐 뒤 실행: 페이지에 실제로 쓰인 글자만 담은 Pretendard 글꼴로 다시 넣는다.
사용: python3 tools/event/fontsub.py public/event/suwon/index.html  (여러 파일 가능)
필요: pip install fonttools brotli --break-system-packages"""
import re, io, base64, sys, os
from fontTools import subset
from fontTools.ttLib import TTFont
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'PretendardVariable.woff2')
for p in sys.argv[1:]:
    s = open(p, encoding='utf-8').read()
    if 'font/woff2;base64,' not in s:
        print('skip (글꼴 없음):', p); continue
    used = re.sub(r'base64,[A-Za-z0-9+/=]+', '', s)
    f = TTFont(SRC); o = subset.Options(); o.flavor = 'woff2'
    o.layout_features = ['kern', 'liga', 'calt', 'tnum', 'ccmp']
    x = subset.Subsetter(o); x.populate(text=''.join(set(used)) + ''.join(map(chr, range(32, 127))) + '“”→·~')
    x.subset(f); f.flavor = 'woff2'; b = io.BytesIO(); f.save(b)
    s = re.sub(r'font/woff2;base64,[A-Za-z0-9+/=]+', lambda m: 'font/woff2;base64,' + base64.b64encode(b.getvalue()).decode(), s, count=1)
    open(p, 'w', encoding='utf-8').write(s); print('ok:', p)
