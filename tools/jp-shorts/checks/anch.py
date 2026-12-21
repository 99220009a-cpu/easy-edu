import os,sys
cfg=sys.argv[1]; os.environ['GCFG']=cfg; sys.argv=['x','none']; sys.path.insert(0,'/home/claude/gs')
import gshort as G
bad=[]
for s in range(1,5):
    e=G.EXPL[s]; lo,hi=G.HN[s][0], G.HN[s][1] if len(G.HN[s])>1 else 1e9
    for k in ('ex_t','tip_t'):
        t=G.find(e[k][0], G.HN[s][0])
        if not (lo-0.1 <= t <= G.SEC[s+1]+0.1): bad.append((s,k,e[k][0],round(t,1)))
    for txt,anc in e.get('more',[]):
        t=G.find(anc, G.HN[s][0])
        if not (lo-0.1 <= t <= G.SEC[s+1]+0.1): bad.append((s,'more',anc,round(t,1)))
print(cfg,'anchors outside section:',bad)
