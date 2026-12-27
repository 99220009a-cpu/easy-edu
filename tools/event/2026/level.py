"""레벨 표현 비교 페이지(/preview/2026/level/)를 만든다: python3 tools/event/2026/level.py"""
import os
from fontTools import subset
from fontTools.ttLib import TTFont

here = os.path.dirname(os.path.abspath(__file__))
out = os.path.join(here, '../../../public/preview/2026/level')
main = open(os.path.join(here, 'index.src.html'), encoding='utf-8').read()


def table(name):
    start = main.index(f'const {name}={{')
    return main[start:main.index('};', start) + 2]


page = open(os.path.join(here, 'level.src.html'), encoding='utf-8').read()
page = page.replace('@@DATA@@', table('RD') + '\n' + table('EX'))
os.makedirs(out, exist_ok=True)


def cut(src, text, name):
    font = TTFont(src)
    opts = subset.Options()
    opts.flavor = 'woff2'
    s = subset.Subsetter(opts)
    s.populate(text=text)
    s.subset(font)
    font.save(os.path.join(out, name))


cut(os.path.join(here, '../PretendardVariable.woff2'), ''.join(set(page) | set(map(chr, range(32, 127)))), 'l.woff2')
# 일본어 글꼴 원본은 저장소에 없다. JPFONT로 경로를 주면 j.woff2를 다시 만든다
if os.environ.get('JPFONT'):
    cut(os.environ['JPFONT'], ''.join(c for c in set(page) if '\u3000' <= c <= '\u9fff' or c == '…'), 'j.woff2')
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(page)
