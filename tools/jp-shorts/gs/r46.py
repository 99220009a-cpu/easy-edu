"""split render: intro (thumbnail) part and body part, so the thumbnail image can be swapped without re-rendering the body"""
import os, sys, subprocess
cfg, what = sys.argv[1], sys.argv[2]
os.environ['GCFG'] = cfg; sys.argv = ['x', 'none']
sys.path.insert(0, '/home/claude/gs')
import gshort as G
from common import ffmpeg_writer, FPS, write_srt
O = G.C.OUT; os.makedirs(O, exist_ok=True)
N = int(G.END * FPS); N0 = int(round(G.SEC[1] * FPS))
def part(name, f0, f1):
    p, tmp = ffmpeg_writer(f'{O}/{name}.mp4')
    for i in range(f0, f1): p.stdin.write(G.frame(i / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0; os.rename(tmp, f'{O}/{name}.mp4')
if what == 'intro': part('p0', 0, N0)
if what == 'body': part('p1', N0, N)
if what == 'audio':
    G.mix_audio(G.PIECES, G.END, f'{O}/audio.wav', G.C.AUDIO)
    items = [(a, b, ' '.join(w[0] for w in p)) for a, b, p in G.phrases]
    for p in G.EXP:
        items.append((p['qoff'], p['off'], p['ko'].replace('\n', ' ')))
        items.append((p['off'], p['end'] + G.REPEAT, ''.join(''.join(sg[0] for sg in c['segs']) for c in p['ch']) + '\n' + p['ko'].replace('\n', ' ')))
    write_srt(f'{O}/subs.srt', sorted(items))
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (G.W, G.H), G.BG); G.thumb(im, ImageDraw.Draw(im)); im.save(f'{O}/thumb.png')
if what == 'mux':
    open(f'{O}/list.txt', 'w').write(f"file 'p0.mp4'\nfile 'p1.mp4'\n")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{O}/list.txt', '-i', f'{O}/audio.wav',
                    '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', f'{O}/final.tmp.mp4'], check=True)
    os.rename(f'{O}/final.tmp.mp4', f'{O}/final.mp4'); print('END', G.END)
