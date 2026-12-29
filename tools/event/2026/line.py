"""수원역에서 출발하는 노선도 디자인의 첫 화면 두 가지를 만든다.
- 노선도(public/preview/2026/line/, line.src.html): 과목을 고르고 수준을 골라 승차권으로 문의한다.
- 과목+시간(public/preview/2026/time/, time.src.html): 과목과 시간이 만나는 곳을 눌러 승차권으로 문의한다.
과목, 시간표, 레벨, 후기, 사진은 메인에서 가져온다. 메인이 바뀌면 다시 실행한다(node 필요): python3 tools/event/2026/line.py"""
import json, re, subprocess, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
H = R / 'tools/event/2026'
built = (R / 'public/preview/2026/index.html').read_text(encoding='utf-8')
IMG = json.loads(re.search(r'const IMG=(\{.*?\});', built, re.S)[1])
LOGO = re.search(r'<img src="(data:image/png;base64,[^"]+)" width="42"', built)[1]

# 메인의 자료를 읽어 이 페이지에 필요한 것만 남긴다
PICK = r'''
const s=require('fs').readFileSync(process.argv[1],'utf8');
const get=n=>{const m=s.match(new RegExp('(?:const |,|\\n)'+n+'=(?=[\\[{])')),i=m.index+m[0].length;let d=0,q='',k=i;for(;;k++){const c=s[k];if(q){if(c==='\\')k++;else if(c===q)q='';continue}if(c==="'"||c==='"'||c==='`')q=c;else if('[{'.includes(c))d++;else if(']}'.includes(c)&&!--d)break}return eval('('+s.slice(i,k+1)+')')};
const B=get('B').suwon,D=get('D'),TR=get('TR').suwon,RD=get('RD'),VO=get('VO'),HOME=get('HOME');
const O=get('SUBJ').map(x=>{const R=x.k==='toeic'?B.toeic:x.r.filter(r=>!r[7]||r[7]==='suwon'),dep=[];
 R.forEach(r=>r[1].split('\n').forEach(t=>dep.push({z:r[0],t,n:r[2],e:r[3],d:r[4],w:r[5],r:x.k==='toeic'?(r[6]?1:0):(HOME[r[5]]&&HOME[r[5]]!=='suwon'?1:0),g:((D.suwon[r[2]]||D.all[r[2]]||[])[1])||''})));
 const names=[...new Set(R.map(r=>r[2]))];
 return{k:x.k,n:x.n,c:x.c,l:x.l,lv:RD[x.k].map((v,i)=>({n:v[0],w:v[1],x:v[2],g:v[3],v:(VO[x.k]||[])[i]&&VO[x.k][i].slice(0,3),c:x.k==='toeic'?TR[i]:['ko','one'].includes(x.k)?names:v[4]||[]})),dep}});
process.stdout.write(JSON.stringify({L:O,RV:get('RV')}));
'''
DATA = subprocess.run(['node', '-e', PICK, str(H / 'index.src.html')], check=True, capture_output=True, text=True).stdout

T = {k: IMG[k] for k in ('나수연', '이교희', '최경미', '신지은', '최우연', '윤은정')}
for name in ('line', 'time'):
    page = (H / f'{name}.src.html').read_text(encoding='utf-8')
    for k, v in {'LOGO': LOGO, 'PH': IMG['suwon'], 'DATA': DATA, 'TP': json.dumps(T, ensure_ascii=False)}.items():
        assert f'@@{k}@@' in page, k
        page = page.replace(f'@@{k}@@', v)
    out = R / 'public/preview/2026' / name / 'index.html'
    out.parent.mkdir(exist_ok=True)
    out.write_text(page, encoding='utf-8')
    subprocess.run([sys.executable, R / 'tools/event/fontsub.py', out], check=True)
