import os,sys
cfg=sys.argv[1]; os.environ['GCFG']=cfg; sys.argv=['x','none']; sys.path.insert(0,'/home/claude/gs')
import gshort as G
from PIL import Image
ts=[G.SEC[i+1]-0.4 for i in range(1,5)]+[G.EXP[6]['end']+1.0]
ims=[G.frame(t).resize((216,384)) for t in ts]
M=Image.new('RGB',(216*5,384)); [M.paste(im,(i*216,0)) for i,im in enumerate(ims)]
M.save(f'/tmp/row_{cfg}.png')
