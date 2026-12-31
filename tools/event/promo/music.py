import sys,random; sys.path.insert(0,'.')
import numpy as np
from sfx.synth import whoosh,pop,chime,impact,riser,click
SR=48000;D=38.4;N=int(D*SR);L=np.zeros(N);R=np.zeros(N);rng=np.random.default_rng(3);random.seed(3)
def put(t,s,g=1,pan=0):
    s=np.asarray(s,float);i=int(t*SR)
    if i<0: s=s[-i:];i=0
    s=s[:max(0,N-i)];L[i:i+len(s)]+=s*g*(1-max(0,pan));R[i:i+len(s)]+=s*g*(1+min(0,pan))
hz=lambda m:440*2**((m-69)/12)
def pluck(m,d=.7):
    t=np.arange(int(d*SR))/SR;f=hz(m);return sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(5+3*k))/k**1.4 for k in range(1,6))*np.minimum(1,t/.003)
def pad(ms,d):
    t=np.arange(int((d+.5)*SR))/SR;e=np.minimum(1,t/.35)*np.minimum(1,np.maximum(0,(d+.5-t)/.5));return sum(np.sin(2*np.pi*hz(m)*(1+x)*t+m)+.3*np.sin(4*np.pi*hz(m)*(1-x)*t) for m in ms for x in(-.002,.002))*e/len(ms)
def bass(m,d=.5):
    t=np.arange(int(d*SR))/SR;return np.tanh(1.6*np.sin(2*np.pi*hz(m)*t))*np.exp(-t*4)*np.minimum(1,t/.004)
def kick():
    t=np.arange(int(.28*SR))/SR;return np.sin(2*np.pi*(48*t+18*(1-np.exp(-t*30))/3))*np.exp(-t*13)
def hat(d=.05):
    n=rng.standard_normal(int(d*SR));return np.diff(n,prepend=0)*np.exp(-np.arange(len(n))/SR*80)
def clap():
    n=rng.standard_normal(int(.16*SR));return np.convolve(n,np.ones(6)/6,'same')*np.exp(-np.arange(len(n))/SR*26)
# D장조, 100 BPM. 한 마디 2.4초
bt=.6;CH=[([62,66,69],38),([57,61,64],33),([59,62,66],35),([55,59,62],31)]
for b in range(16):
    t=b*2.4;ch,bs=CH[b%4];put(t,pad([x for x in ch],2.4),.085)
    quiet=b in(0,1);full=2<=b<14
    for i in range(8):
        m=(ch+[ch[0]+12])[[0,1,2,3,2,1,3,2][i]]+12;put(t+i*.3,pluck(m),.10 if quiet else .12,pan=(-.35 if i%2 else .35))
    if not quiet and b<15:
        for q in(0,.9,1.2,2.1): put(t+q,bass(bs),.20)
        for q in range(4): put(t+q*bt,kick(),.42)
        for q in range(8): put(t+q*.3,hat(),.030 if q%2==0 else .05,pan=.2)
        for q in(1,3): put(t+q*bt,clap(),.13)
put(36,pad([62,66,69,74],2.2),.10);put(36,bass(38,1.6),.25)
B=dict(home=4.8,cls=9.6,tv=14.4,room=18.6,ai=23.4,sub=29.4,end=34.2)
put(1.2,whoosh(.5,500,2400,peak=.5),.10)
for k,t in B.items(): put(t-.25,whoosh(.7,400,2600,peak=.55),.13)
for i in range(4): put(B['cls']+.95+i*.22,pop(700+i*120,380),.12,pan=-.5+i*.33)
for i in range(3): put(B['room']+1.15+i*.2,pop(760+i*110,400),.11)
for i in range(4): put(B['ai']+1.12+i*.95,pop(900 if i%2 else 640,420),.13,pan=-.3 if i%2 else .3)
for i in range(10): put(B['sub']+.5+i*.17,click(1500+i*70),.09)
for i in range(3): put(B['end']+i*.2,pop(700+i*150,400),.14)
put(B['end']+1.45-1.1,riser(1.1),.07);put(B['end']+1.45,impact(),.26);put(B['end']+1.5,chime([hz(74),hz(78),hz(81)]),.15)
x=np.stack([L,R]);x*=np.minimum(1,(D-np.arange(N)/SR)/.9);x=np.tanh(x*1.5);x*=.8/np.abs(x).max()
import wave
w=wave.open('music.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x.T*32767).astype('<i2').tobytes());w.close()
