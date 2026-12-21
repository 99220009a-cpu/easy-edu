import os,sys
os.environ['GCFG']=sys.argv[1]; sys.argv=['x','none']
sys.path.insert(0,'/home/claude/gs')
import gshort as G
bad=[(p['src'],round(p['a'],2),round(p['b'],2),p['cut_db']) for p in G.PIECES if max(p['cut_db'])>-45]
print(len(G.PIECES),'pieces; loud cuts:',bad, 'END',round(G.END,1))
