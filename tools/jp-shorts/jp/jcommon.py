import re, sys
sys.path.insert(0, '/home/claude')
from common import *

_jc = {}
def jfont(size, w="Bold"):
    size = max(8, int(size)); key = ('jp', w, size)
    if key not in _jc:
        _jc[key] = ImageFont.truetype(f"/usr/share/fonts/opentype/noto/NotoSansCJK-{w}.ttc", size, index=0)
    return _jc[key]

PUNCT = set('、。？！ 「」')

def parse_chunk(s):
    """'{何|なん}ですか。' / '[これ]は' -> list of (text, ruby, key)"""
    segs = []
    for m in re.finditer(r'\{([^|}]+)\|([^}]+)\}|\[([^\]]+)\]|([^{\[]+)', s):
        if m.group(1): segs.append((m.group(1), m.group(2), False))
        elif m.group(3): segs.append((m.group(3), None, True))
        else: segs.append((m.group(4), None, False))
    return segs

def nchars(segs):
    n = 0
    for t, r, _ in segs:
        src = r[:-1] if (r and r.endswith('!')) else t
        n += sum(1 for c in src if c not in PUNCT)
    return n

def time_chunks(chunks, words, offset=0.0, a=0.0):
    """chunks: list of markup strings; words: char-timing entries (text,start,end) for this line.
    returns list of dict(segs,start,end) in video time (offset + t - a)."""
    seq = []
    for w, s, e in words:
        n = sum(1 for c in w if c not in PUNCT)
        for k in range(max(1, n)):
            seq.append((s + (e - s) * k / max(1, n), s + (e - s) * (k + 1) / max(1, n)))
    out, i = [], 0
    for ch in chunks:
        segs = parse_chunk(ch); n = nchars(segs)
        part = seq[i:i + n]; i += n
        out.append(dict(segs=segs, start=offset + part[0][0] - a, end=offset + part[-1][1] - a))
    assert i == len(seq), (i, len(seq), chunks)
    return out

def chunk_width(d, segs, size):
    f = jfont(size)
    w = 0
    for t, r, k in segs:
        w += d.textlength(t, font=f)
    return w

def layout_chunks(d, chunks, size, maxw, gap=None):
    gap = size * 0.22 if gap is None else gap
    lines, cur, x = [], [], 0
    for i, c in enumerate(chunks):
        cw = chunk_width(d, c['segs'], size)
        if cur and x + cw > maxw:
            lines.append((cur, x - gap)); cur, x = [], 0
        cur.append((i, x, cw)); x += cw + gap
    if cur: lines.append((cur, x - gap))
    return lines

def draw_chunk(img, d, segs, x, y, size, scale=1.0, base=NAVY, key=ORANGE, hl=None, ruby=True, alpha_color=None):
    """y is top of base text line; ruby drawn above (space reserved by caller)."""
    if scale <= 0: return
    w0 = chunk_width(d, segs, size)
    s = size * scale
    w = chunk_width(d, segs, s)
    ox = x + (w0 - w) / 2; oy = y + (size - s) * 0.55
    if hl:
        pad = size * 0.12
        d.rounded_rectangle([ox - pad, oy + s * 0.12, ox + w + pad, oy + s * 1.32], radius=int(size * 0.18), fill=hl)
    f = jfont(s); rf = jfont(s * 0.42, 'Medium')
    cx = ox
    for t, r, k in segs:
        tw_ = d.textlength(t, font=f)
        col = alpha_color or (key if k else base)
        d.text((cx, oy), t, font=f, fill=col)
        if r and ruby:
            d.text((cx + tw_ / 2, oy - s * 0.02), r.rstrip('!'), font=rf, fill=alpha_color or SOFT, anchor='md')
        cx += tw_

def draw_jp_block(img, d, chunks, t, size, cx, cy, maxw, mode='pop', kara=None, hl_on=True, align='center', x_left=None):
    lines = layout_chunks(d, chunks, size, maxw)
    lh = size * 1.95
    y0 = cy - lh * len(lines) / 2 + size * 0.45
    for li, (cs, lw) in enumerate(lines):
        x0 = cx - lw / 2 if align == 'center' else x_left
        for (i, xo, cw) in cs:
            c = chunks[i]
            if mode == 'pop':
                sc = pop_scale(t, c['start'])
                hl = YELLOW if hl_on and c['start'] <= t < c['end'] + 0.06 else None
                draw_chunk(img, d, c['segs'], x0 + xo, y0 + li * lh, size, sc, hl=hl)
            elif mode == 'static':
                draw_chunk(img, d, c['segs'], x0 + xo, y0 + li * lh, size, 1.0)
            else:
                ks, ke = kara[i]
                hl = YELLOW if ks <= t < ke else None
                draw_chunk(img, d, c['segs'], x0 + xo, y0 + li * lh, size, 1.0, hl=hl,
                           alpha_color=None if t >= ks else GRAY)
    return y0 + lh * len(lines)

def build_timeline(pieces, gap_after=0.25):
    """pieces: list of dict(src, a, b, ...). assigns 'off' (video time of a). returns end time."""
    T = 0.0
    for p in pieces:
        T += p.get('pre', 0)
        p['off'] = T
        T += (p['b'] - p['a']) + p.get('post', gap_after)
    return T

def mix_audio(pieces, end, out_wav, files):
    ins, fc, labels = [], [], []
    for k, p in enumerate(pieces):
        if p['src'] not in files: continue
        ins += ['-i', files[p['src']]]
        n = len(labels)
        ms = int(p['off'] * 1000); dur = p['b'] - p['a']
        fc.append(f"[{n}:a]atrim={p['a']}:{p['b']},asetpts=PTS-STARTPTS,afade=t=in:d={p.get('fin',0.008)},afade=t=out:st={max(0,dur-p.get('fout',0.03))}:d={p.get('fout',0.03)},adelay={ms}|{ms}[s{n}]")
        labels.append(f'[s{n}]')
    fc.append(''.join(labels) + f'amix=inputs={len(labels)}:normalize=0,apad,atrim=0:{end}[aout]')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *ins, '-filter_complex', ';'.join(fc), '-map', '[aout]',
                    '-c:a', 'pcm_s16le', out_wav], check=True)

def render(frame_fn, end, out):
    p, tmp = ffmpeg_writer(out)
    for i in range(int(end * FPS)):
        p.stdin.write(frame_fn(i / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0
    os.rename(tmp, out)
