import sys, json
sys.path.insert(0, '/home/claude/jp')
from jcommon import *
from jwords import sl

# ---- new shorts style (2026-12-14) ----
BG = (16, 24, 40); CARD = (29, 41, 57); WH = (255, 255, 255); YL = (255, 218, 85)
GR = (152, 162, 179); DIM = (71, 84, 103)
CX = 490          # centre of safe area x 80..900
SAFE_W = 800
SLOW = 0.85
REPEAT = 2.3
THINK = 1.5

import importlib
C = importlib.import_module(os.environ.get('GCFG', 'cfg02'))
WJ = json.load(open(C.WORDS))
NARR = [tuple(x) for x in WJ[C.NARR_KEY]]
def scaled(ws): return [(t, s / SLOW, e / SLOW) for t, s, e in ws]
SA, SB = scaled(WJ['a']), scaled(WJ['b'])
def segs(ws):
    out, cur = [], []
    for t, s0, e in ws:
        cur.append((t, s0, e))
        if t.endswith('。'): out.append([cur[0][1], cur[-1][2]]); cur = []
    for i in range(len(out) - 1): out[i][1] = out[i + 1][0]
    out[-1][1] += 0.05
    return [tuple(x) for x in out]
SEGA, SEGB = segs(WJ['a']), segs(WJ['b'])
EX = C.EX
def idx_after(t0):
    return next(i for i, w in enumerate(NARR) if w[1] >= t0 - 1e-6)
mi = []
for m in ['첫째,', '둘째,', '셋째,', '넷째,', '그럼']:
    mi.append(next(i for i, w in enumerate(NARR) if w[0] == m and (not mi or i > mi[-1])))
starts = [0] + mi
HN = []
for j, i in enumerate(starts):
    if j + 1 < len(starts): ei = starts[j + 1] - 1
    else: ei = next(k for k in range(i, len(NARR)) if NARR[k][0].endswith('보세요.'))
    HN.append((max(0.0, NARR[i][1] - 0.02), NARR[ei][2] + 0.02))
qstart = ei + 1
QS, cur = [], []
for w in NARR[qstart:]:
    cur.append(w)
    if w[0].endswith(('.', '?', '!')):
        QS.append(cur); cur = []
Q = QS[:10]
CLOSE = [w for g in QS[10:] for w in g]
assert len(Q) == 10, len(Q)

PIECES = []
for a, b in HN:
    PIECES.append(dict(src='h', a=a, b=b, post=0.3))
EXP = []
for k, (src, si, ch, ko) in enumerate(EX):
    qa, qb = Q[k][0][1], Q[k][-1][2]
    PIECES.append(dict(src='h', a=qa - 0.02, b=qb + 0.02, post=THINK, q=k))
    a, b = (SEGA if src == 'a' else SEGB)[si]
    p = dict(src=src, a=a / SLOW, b=b / SLOW, chunks=ch, ko=ko, post=REPEAT + 0.4, k=k)
    PIECES.append(p); EXP.append(p)
CLOSEP = dict(src='h', a=CLOSE[0][1] - 0.02, b=CLOSE[-1][2] + 0.1, post=3.0)
PIECES.append(CLOSEP)
# ---- snap every cut to real silence so first/last sounds are never clipped ----
import numpy as _np, subprocess as _sp
def _load(f):
    r = _sp.run(['ffmpeg', '-loglevel', 'error', '-i', f, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True)
    return _np.frombuffer(r.stdout, _np.float32)
_AUD = {k: _load(v) for k, v in C.AUDIO.items()}
_WL = {'h': NARR, 'a': SA, 'b': SB}
def _db(x):
    n = len(x) // 160
    fr = x[:n * 160].reshape(n, 160)
    return 20 * _np.log10(_np.sqrt((fr ** 2).mean(1)) + 1e-9)   # 10 ms frames
_DB = {k: _db(v) for k, v in _AUD.items()}
QUIET = -48
def _runs(db, f0, f1):
    """quiet runs (start_frame, length) inside [f0, f1)"""
    out, st = [], None
    for f in range(max(0, f0), min(f1, len(db))):
        if db[f] < QUIET:
            if st is None: st = f
        elif st is not None: out.append((st, f - st)); st = None
    if st is not None: out.append((st, min(f1, len(db)) - st))
    return out
def snap(p):
    """Word timestamps are unreliable at sentence edges (a sentence-final word's span swallows the pause,
    onsets start before the stamp), so cut inside the longest real silence around each boundary."""
    src = p['src']; ws = _WL[src]; db = _DB[src]; L = len(db) / 100
    i0 = next(i for i, w in enumerate(ws) if w[1] >= p['a'] - 0.06)
    i1 = max(i for i, w in enumerate(ws) if w[1] < p['b'] - 0.03)
    s0, e0 = ws[i0][1], ws[i1][2]
    lo = ws[i0 - 1][1] + 0.1 if i0 > 0 else 0.0
    hi = ws[i1 + 1][1] + 0.05 if i1 + 1 < len(ws) else L
    rs = [r for r in _runs(db, int(lo * 100), int((s0 + 0.08) * 100)) if r[1] >= 4]
    if i0 == 0 and db[0] < QUIET: a = 0.0
    elif rs:
        st, n = max(rs, key=lambda r: (r[1], r[0])); a = (st + n - min(4, n // 2)) / 100
    else:
        r = range(int(lo * 100), max(int(lo * 100) + 1, int(s0 * 100) + 1)); a = min(r, key=lambda k: db[k]) / 100
    re_ = [r for r in _runs(db, int((ws[i1][1] + 0.08) * 100), int(hi * 100)) if r[1] >= 4]
    if re_:
        st, n = max(re_, key=lambda r: (r[1], -r[0])); b = (st + min(12, n // 2)) / 100
    else:
        r = range(int(e0 * 100) - 5, max(int(e0 * 100) - 4, int(hi * 100))); b = min(r, key=lambda k: db[min(k, len(db) - 1)]) / 100
    a = min(a, s0); b = max(b, ws[i1][1] + 0.05)
    p['a'], p['b'] = max(a, 0.0), min(b, L)
    p['cut_db'] = (round(float(db[int(p['a']*100)]),0), round(float(db[min(int(p['b']*100), len(db)-1)]),0))
for p in PIECES: snap(p)
# narration that runs straight on (no real pause between two pieces): keep it continuous instead of cutting mid-breath
for p, q in zip(PIECES, PIECES[1:]):
    if p['src'] == q['src'] == 'h' and 'q' not in p and 'q' not in q and abs(p['b'] - q['a']) < 0.05 and max(p['cut_db'][1], q['cut_db'][0]) > -45:
        m = (p['b'] + q['a']) / 2; p['b'] = q['a'] = m; p['post'] = 0.0; p['cut_db'] = (p['cut_db'][0], -99); q['cut_db'] = (-99, q['cut_db'][1])
for p in PIECES:
    if p['cut_db'][0] > -45: p['fin'] = 0.04
    if p['cut_db'][1] > -45: p['fout'] = 0.06
PIECES[0]['pre'] = 0.35          # short lead-in so the very first syllable is never eaten by the player
END = build_timeline(PIECES)
for p in EXP:
    p['ch'] = time_chunks(p['chunks'], sl(SA if p['src'] == 'a' else SB, p['a'], p['b']), offset=p['off'], a=p['a'])
    p['end'] = p['off'] + p['b'] - p['a']
HP = [p for p in PIECES if p['src'] == 'h']
for p in HP:
    if 'q' in p: EXP[p['q']]['qoff'] = p['off']; EXP[p['q']]['qend'] = p['off'] + p['b'] - p['a']
def hv(tn):
    for p in HP:
        if p['a'] <= tn <= p['b']: return p['off'] + tn - p['a']
    for p in HP:
        if p['a'] - 0.1 <= tn <= p['b'] + 0.1: return p['off'] + min(max(tn, p['a']), p['b']) - p['a']
    return None
def find(prefix, after=0.0):
    for w, s, e in NARR:
        if s >= after and w.startswith(prefix): return hv(s)
    raise ValueError(prefix)
SEC = [0] + [hv(HN[i][0]) for i in range(1, 6)] + [EXP[0]['qoff'], CLOSEP['off'], END]

# narration captions (explanation part only; example Korean is shown big instead)
def _nw(ws):
    out = []
    for w, s, e in ws:
        a = hv(s)
        if a is None: continue
        b = hv(e)
        out.append((w, a, b if b is not None else a + (e - s)))
    return out
NW = _nw(NARR[:qstart]) + _nw(CLOSE)
phrases, cur = [], []
for w in NW:
    cur.append(w)
    if w[0].rstrip('"\'').endswith(('.', '?', '!', ',')): phrases.append(cur); cur = []
if cur: phrases.append(cur)
for i, p in enumerate(phrases):
    nxt = phrases[i + 1][0][1] if i + 1 < len(phrases) else p[-1][2] + 0.5
    phrases[i] = (p[0][1], min(nxt, p[-1][2] + 1.0), p)

def chunk_w(d, segs, size):
    return sum(d.textlength(t, font=jfont(size)) for t, r, k in segs)

def draw_chunk_dark(d, segs, x, y, size, col, keycol, ruby=True, under=False):
    f = jfont(size); rf = jfont(size * 0.42, 'Medium'); cx = x
    for t, r, k in segs:
        w = d.textlength(t, font=f)
        d.text((cx, y), t, font=f, fill=keycol if k else col)
        if r and ruby: d.text((cx + w / 2, y - 2), r.rstrip('!'), font=rf, fill=GR, anchor='md')
        cx += w
    if under:
        d.rectangle([x, y + size * 1.32, cx, y + size * 1.32 + 6], fill=YL)

def jp_block(d, chunks, t, size, cy, mode='kara', maxw=SAFE_W):
    lines = layout_chunks(d, chunks, size, maxw)
    lh = size * 2.0
    y0 = cy - lh * len(lines) / 2 + size * 0.5
    for li, (cs, lw) in enumerate(lines):
        x0 = CX - lw / 2
        for (i, xo, cw) in cs:
            c = chunks[i]
            if mode == 'static':
                draw_chunk_dark(d, c['segs'], x0 + xo, y0 + li * lh, size, WH, YL)
            else:
                said = t >= c['start']
                now = c['start'] <= t < c['end'] + 0.06
                draw_chunk_dark(d, c['segs'], x0 + xo, y0 + li * lh, size, WH if said else DIM, YL if said else DIM, under=now)
    return y0 + lh * len(lines)

def static_chunks(s):
    return [dict(segs=parse_chunk(x), start=0, end=0) for x in s.split(' ')]

def ko_center(d, text, size, cy, col, weight='ko_b', maxw=SAFE_W):
    lines = []
    for para in text.split('\n'):
        lines += [' '.join(w for _, w, _, _ in ws) for ws, lw in layout_words(d, para.split(' '), size, maxw, 'b')]
    lh = size * 1.35
    y0 = cy - lh * len(lines) / 2
    for i, ln in enumerate(lines):
        d.text((CX, y0 + i * lh + lh / 2), ln, font=font(weight, size), fill=col, anchor='mm')

def formula(d, t, t0, y, parts, ko):
    sc = pop_scale(t, t0)
    if not sc: return
    d.rounded_rectangle([80, y, 900, y + 230], radius=32, fill=CARD)
    x = 120; tot = 0
    k = 1.0
    while True:   # shrink a long formula until it fits inside the card
        fs = []; tot = 0
        for p in parts:
            f = font('ko_b', int(56 * k)) if HANGUL.search(p) else (font('en', int(52 * k)) if p == '+' else jfont(int(66 * k)))
            fs.append((p, f)); tot += d.textlength(p, font=f) + 18
        if tot <= 760 or k < 0.6: break
        k -= 0.05
    x = CX - tot / 2
    for p, f in fs:
        col = WH if HANGUL.search(p) else (GR if p == '+' else YL)
        d.text((x, y + 80), p, font=f, fill=col, anchor='lm'); x += d.textlength(p, font=f) + 18
    d.text((CX, y + 172), ko, font=font('ko_b', 56), fill=WH, anchor='mm')

EXPL = C.EXPL

def mixed(d, x, y, text, size, col):
    runs, cur, kk = [], '', None
    for ch in text:
        k = not ('぀' <= ch <= 'ヿ' or '一' <= ch <= '鿿' or ch in '。、')
        if kk is None or k == kk: cur += ch; kk = k
        else: runs.append((cur, kk)); cur, kk = ch, k
    if cur: runs.append((cur, kk))
    fs = [(r, font('ko', size) if k else jfont(size, 'Bold')) for r, k in runs]
    w = sum(d.textlength(r, font=f) for r, f in fs); x0 = x - w / 2
    for r, f in fs:
        d.text((x0, y), r, font=f, fill=col, anchor='lm'); x0 += d.textlength(r, font=f)

THUMB_IMG = None
def _load_thumb():
    global THUMB_IMG
    p = C.IMG
    if THUMB_IMG is None and os.path.exists(p):
        im = Image.open(p).convert('RGB')
        w, h = 820, 547
        r = max(w / im.width, h / im.height)
        im = im.resize((int(im.width * r + 1), int(im.height * r + 1)), Image.LANCZOS)
        x0, y0 = (im.width - w) // 2, (im.height - h) // 2
        im = im.crop((x0, y0, x0 + w, y0 + h))
        m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=36, fill=255)
        THUMB_IMG = (im, m)
    return THUMB_IMG

def thumb(img, d):
    d.rounded_rectangle([80, 228, 520, 300], radius=36, fill=YL)
    d.text((300, 264), f"{getattr(C, 'LABEL', '일본어 핵심문법')} {C.NO}", font=font('ko_b', 38), fill=BG, anchor='mm')
    d.text((900, 264), getattr(C, 'LEVEL', '이지회화 레벨1'), font=font('ko', 32), fill=GR, anchor='rm')
    ti = _load_thumb()
    if ti:
        img.paste(ti[0], (80, 340), ti[1])
    else:
        d.rounded_rectangle([80, 340, 900, 887], radius=36, fill=CARD)
    d.text((CX, 1000), C.THUMB[0], font=jfont(min(130, int(800 / max(1, d.textlength(C.THUMB[0], font=jfont(100))) * 100))), fill=WH, anchor='mm')
    d.text((CX, 1135), C.THUMB[1], font=jfont(min(96, int(800 / max(1, d.textlength(C.THUMB[1], font=jfont(100))) * 100))), fill=YL, anchor='mm')
    d.text((CX, 1240), C.THUMB[2], font=font('ko_b', 54), fill=WH, anchor='mm')
    d.rounded_rectangle([290, 1300, 690, 1360], radius=30, outline=YL, width=3)
    d.text((CX, 1330), '설명 + 예문 10개', font=font('ko_b', 34), fill=YL, anchor='mm')

def sec_of(t):
    for i in range(len(SEC) - 1):
        if SEC[i] <= t < SEC[i + 1]: return i
    return len(SEC) - 2

def frame(t):
    img = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(img)
    s = sec_of(t)
    if s != 0:
        d.text((80, 150), f"{getattr(C, 'LABEL', '일본어 핵심문법')} {C.NO}", font=font('ko_b', 36), fill=YL, anchor='lm')
        d.text((900, 150), C.TITLE, font=jfont(34), fill=GR, anchor='rm')
    if s == 0:
        thumb(img, d)
    elif 1 <= s <= 4:
        e = EXPL[s]
        for i in range(4):  # step chips
            cx = 80 + 46 + i * 112
            on = i < s
            d.ellipse([cx - 40, 210, cx + 40, 290], fill=YL if i == s - 1 else (DIM if on else CARD))
            d.text((cx, 250), str(i + 1), font=font('en', 40), fill=BG if i == s - 1 else WH, anchor='mm')
        formula(d, t, SEC[s], 340, *e['f'])
        ts = find(e['ex_t'][0], HN[s][0])
        if t >= ts:
            sc_ = static_chunks(e['ex']); es = 64
            while es > 50 and len(layout_chunks(d, sc_, es, SAFE_W)) > 1: es -= 4
            yb = jp_block(d, sc_, t, es, 720, mode='static')
            d.text((CX, yb + 34), e['exk'], font=font('ko', 46), fill=GR, anchor='mm')
        if e['tip'] and t >= find(e['tip_t'][0], HN[s][0]):
            d.rounded_rectangle([80, 960, 900, 1070], radius=24, outline=YL, width=3)
            mixed(d, CX, 1015, e['tip'], 40, YL)
        for k, (txt, anc) in enumerate(e.get('more', [])):   # extra points that pop in as the narration reaches them
            if t >= find(anc, HN[s][0]):
                y = 1125 + k * 78
                d.rounded_rectangle([80, y - 32, 900, y + 32], radius=18, fill=CARD)
                mixed(d, CX, y, txt, 36, WH)
    elif s == 5:
        sc = pop_scale(t, SEC[5])
        if sc: d.text((CX, 600), '예문 10개', font=font('ko_b', int(120 * sc)), fill=WH, anchor='mm')
        sc2 = pop_scale(t, find('한국어를'))
        if sc2:
            ko_center(d, '한국어를 듣고\n일본어로 먼저 말해 보세요', 56, 820, YL)
    elif s == 6:
        k = max(i for i, p in enumerate(EXP) if t >= p['qoff'] - 0.05)
        p = EXP[k]
        d.text((CX, 260), f'예문 {k + 1} / 10', font=font('ko_b', 48), fill=YL, anchor='mm')
        for i in range(10):
            cx = CX - 9 * 22 + i * 44
            d.ellipse([cx - 9, 320 - 9, cx + 9, 320 + 9], fill=YL if i <= k else CARD)
        ko_center(d, p['ko'], 84 if len(p['ko']) < 14 else 72, 560, WH)
        if t < p['off']:
            if t >= p['qend']:
                n = int((t - p['qend']) / 0.4) % 4
                d.text((CX, 860), '· ' * n, font=font('en', 90), fill=YL, anchor='mm')
                d.text((CX, 1000), '일본어로 말해 보세요', font=font('ko', 40), fill=GR, anchor='mm')
        else:
            jp_block(d, p['ch'], t, 76 if len(p['ch']) < 4 else 64, 900)
            d.text((CX, 1110), '남자 원어민' if p['src'] == 'a' else '여자 원어민', font=font('ko', 32), fill=GR, anchor='mm')
            if t >= p['end']:
                pr = min(1, (t - p['end']) / REPEAT)
                d.text((CX, 1230), '따라 말해 보세요', font=font('ko_b', 46), fill=YL, anchor='mm')
                d.rounded_rectangle([200, 1300, 780, 1316], radius=8, fill=CARD)
                d.rounded_rectangle([200, 1300, 200 + 580 * pr, 1316], radius=8, fill=YL)
    else:
        d.text((CX, 330), '오늘의 정리', font=font('ko_b', 72), fill=WH, anchor='mm')
        rows = C.RECAP
        for i, (jp, ko) in enumerate(rows):
            sc = pop_scale(t, SEC[7] + 0.2 + i * 0.3, 0.2)
            if not sc: continue
            y = 450 + i * 170
            d.rounded_rectangle([80, y, 900, y + 140], radius=28, fill=CARD)
            mixed(d, CX, y + 48, jp, 48, YL)
            d.text((CX, y + 106), ko, font=font('ko', 40), fill=WH, anchor='mm')
    # captions
    for (a, b, p) in phrases:
        if a <= t < b and t >= 0.4:
            texts = [w[0] for w in p]
            lines = layout_words(d, texts, 52, SAFE_W)
            y0 = (1440 if t < SEC[1] else 1400) - len(lines) * 72 / 2
            for li, (ws, lw) in enumerate(lines):
                x0 = CX - lw / 2
                for (i, word, xo, ww) in ws:
                    st = p[i][1]
                    if t < st: continue
                    col = YL if st <= t < p[i][2] + 0.08 else WH
                    d.text((x0 + xo, y0 + li * 72), word, font=font('ko_b', 52), fill=col)
    return img

if __name__ == '__main__':
    if sys.argv[1] == 'thumb':
        im = Image.new('RGB', (W, H), BG); dd = ImageDraw.Draw(im); thumb(im, dd)
        os.makedirs(C.OUT, exist_ok=True); im.save(C.OUT + '/thumb.png'); sys.exit()
    if sys.argv[1] == 'still':
        for t in map(float, sys.argv[2:]): frame(t).save(f'/home/claude/gs/st_{t}.png')
    else:
        os.makedirs(C.OUT, exist_ok=True)
        render(frame, END, C.OUT + '/video.mp4')
        mix_audio(PIECES, END, C.OUT + '/audio.wav',
                  C.AUDIO)
        items = [(a, b, ' '.join(w[0] for w in p)) for a, b, p in phrases]
        for p in EXP:
            items.append((p['qoff'], p['off'], p['ko'].replace('\n', ' ')))   # Korean only during think time
            items.append((p['off'], p['end'] + REPEAT, ''.join(''.join(sg[0] for sg in c['segs']) for c in p['ch']) + '\n' + p['ko'].replace('\n', ' ')))
        write_srt(C.OUT + '/subs.srt', sorted(items))
        print('END', END)
