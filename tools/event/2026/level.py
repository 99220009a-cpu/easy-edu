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
font = TTFont(os.path.join(here, '../PretendardVariable.woff2'))
opts = subset.Options()
opts.flavor = 'woff2'
s = subset.Subsetter(opts)
s.populate(text=''.join(set(page) | set(map(chr, range(32, 127)))))
s.subset(font)
os.makedirs(out, exist_ok=True)
font.save(os.path.join(out, 'l.woff2'))
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(page)
