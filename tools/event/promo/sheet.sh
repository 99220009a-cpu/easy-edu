rm -rf st; mkdir st; node film.js still "$@"; python3 - "$@" <<'P'
import sys
from PIL import Image,ImageDraw,ImageFont
n=sys.argv[1:];c=6;w=320;h=569;m=Image.new('RGB',(c*(w+6),((len(n)+c-1)//c)*(h+6)))
d=ImageDraw.Draw(m)
for i,k in enumerate(n):
    x,y=i%c*(w+6),i//c*(h+6);m.paste(Image.open(f'st/{k}.jpg').resize((w,h)),(x,y));d.rectangle([x,y,x+60,y+18],fill='black');d.text((x+3,y+3),k,fill='yellow')
m.save('sheet.jpg',quality=88)
P
