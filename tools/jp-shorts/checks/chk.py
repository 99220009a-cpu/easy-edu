import os,sys,numpy as np,subprocess
cfg=sys.argv[1]; os.environ['GCFG']=cfg; sys.argv=['x','none']; sys.path.insert(0,'/home/claude/gs')
import gshort as G
x=G._load(G.C.OUT+'/audio.wav'); db=G._db(x)
bad=[]
for p in G.PIECES:
    s=int(p['off']*100); e=int((p['off']+p['b']-p['a'])*100)
    v=(db[s], db[max(e-1,0)])
    if max(v)>-45: bad.append((p['src'],round(p['off'],2),[int(t) for t in v]))
print(cfg,'len %.1f'%(len(x)/16000),'loud edges in mix:',bad)
