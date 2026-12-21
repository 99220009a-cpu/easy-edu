import re, subprocess, os
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
NAVY = (30, 42, 74); PAPER = (247, 245, 239); SKY = (228, 236, 248)
ORANGE = (194, 65, 12); YELLOW = (255, 214, 107); GRAY = (170, 174, 184)
WHITE = (255, 255, 255); SOFT = (90, 100, 125)

GF = '/usr/share/fonts/truetype/google-fonts/'
_cache = {}
def font(kind, size):
    size = max(8, int(size))
    key = (kind, size)
    if key not in _cache:
        if kind.startswith('ko'):
            w = {'ko': 'Bold', 'ko_m': 'Medium', 'ko_b': 'Black', 'ko_r': 'Regular'}[kind]
            _cache[key] = ImageFont.truetype(f'/usr/share/fonts/opentype/noto/NotoSansCJK-{w}.ttc', size, index=1)
        else:
            w = {'en': 'Bold', 'en_m': 'Medium', 'en_r': 'Regular'}[kind]
            _cache[key] = ImageFont.truetype(GF + f'Poppins-{w}.ttf', size)
    return _cache[key]

HANGUL = re.compile('[가-힣~]')
def wfont(word, size, weight='b'):
    if HANGUL.search(word):
        return font({'b': 'ko', 'm': 'ko_m', 'r': 'ko_r'}[weight], size)
    return font({'b': 'en', 'm': 'en_m', 'r': 'en_r'}[weight], size)

def tw(d, s, f):
    return d.textlength(s, font=f)

def layout_words(d, words, size, maxw, weight='b', gap=None):
    """words: list of str. returns lines: list of list of (idx, word, x_offset, width), and line width."""
    sp = gap if gap is not None else size * 0.32
    lines, cur, x = [], [], 0
    for i, w in enumerate(words):
        f = wfont(w, size, weight)
        ww = tw(d, w, f)
        if cur and x + ww > maxw:
            lines.append((cur, x - sp)); cur, x = [], 0
        cur.append((i, w, x, ww)); x += ww + sp
    if cur: lines.append((cur, x - sp))
    return lines

def ease(t):
    t = min(1, max(0, t)); return 1 - (1 - t) ** 3

def pop_scale(t, start, dur=0.14):
    if t < start: return 0
    p = (t - start) / dur
    if p >= 1: return 1.0
    # overshoot pop
    return 0.55 + 0.6 * ease(p) - 0.15 * max(0, p - 0.6) / 0.4 * ease(p)

def draw_word(img, d, word, x, y, size, color, scale=1.0, weight='b', hl=None, cx=None):
    """draws word with left x baseline-top y at given base size; scale pops around center."""
    f0 = wfont(word, size, weight)
    w0 = tw(d, word, f0)
    if scale <= 0: return
    s = size * scale
    f = wfont(word, s, weight)
    w = tw(d, word, f)
    ox = x + (w0 - w) / 2; oy = y + (size - s) * 0.55
    if hl:
        pad = size * 0.14
        d.rounded_rectangle([ox - pad, oy + s * 0.08, ox + w + pad, oy + s * 1.28], radius=int(size * 0.2), fill=hl)
    d.text((ox, oy), word, font=f, fill=color)

def snowball(d, cx, cy, r, label=None):
    if r <= 2: return
    d.ellipse([cx - r + 6, cy - r + 10, cx + r + 6, cy + r + 10], fill=(214, 220, 232))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=WHITE, outline=(190, 205, 228), width=4)
    d.ellipse([cx - r * 0.55, cy - r * 0.6, cx - r * 0.15, cy - r * 0.25], fill=(236, 242, 251))
    for (a, b, rr) in [(0.3, 0.2, 0.08), (-0.2, 0.4, 0.06), (0.45, -0.35, 0.05)]:
        x, y = cx + a * r, cy + b * r
        d.ellipse([x - rr * r, y - rr * r, x + rr * r, y + rr * r], fill=SKY)

def ffmpeg_writer(path, dur_audio=None):
    tmp = path + '.tmp.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                          '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast',
                          '-crf', '18', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    return p, tmp

def srt_time(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f'{h:02}:{m:02}:{s:02},{ms:03}'

def write_srt(path, items):
    with open(path, 'w', encoding='utf-8') as f:
        for i, (a, b, txt) in enumerate(items, 1):
            f.write(f'{i}\n{srt_time(a)} --> {srt_time(b)}\n{txt}\n\n')

def top_bar(d, title, sub):
    f = font('ko', 34)
    w = tw(d, title, f)
    d.rounded_rectangle([60, 90, 60 + w + 64, 160], radius=35, fill=NAVY)
    d.text((92, 99), title, font=f, fill=WHITE)
    f2 = font('en', 30)
    d.text((W - 60 - tw(d, sub, f2), 104), sub, font=f2, fill=ORANGE)
