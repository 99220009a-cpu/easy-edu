"""수원역점 비교용 화면 일곱 가지를 만든다.
- 노선도(public/preview/2026/line/, line.src.html): 과목을 고르고 수준을 골라 승차권으로 문의한다.
- 과목+시간(public/preview/2026/time/, time.src.html): 과목과 시간이 만나는 곳을 눌러 승차권으로 문의한다.
- 주간 시간표(public/preview/2026/plan/, plan.src.html): 요일과 시간이 있는 한 주 시간표에서 칸을 눌러 문의한다.
- 전체 개편안(public/preview/2026/home/, home.src.html): 수원역점 홈페이지 전체. 시간표는 plan.css, plan.js를 함께 쓴다.
- 돌려서 고르기(public/preview/2026/spin/, spin.src.html): 과목과 시간을 바퀴처럼 돌려 문장을 맞춘다. 사진을 쓰지 않는다.
- 불 켜진 교실(public/preview/2026/lit/, lit.src.html): 건물 그림의 창문이 반이고, 고른 요일과 시각에 수업하는 창문에 불이 켜진다.
- 세 문제(public/preview/2026/quiz/, quiz.src.html): 문제 세 개를 풀면 시작할 반이 나온다. 문제는 파일 안 Q 표.
  위 두 가지는 idea.css, idea.js, idea.html(아래 내용과 문의 단추)을 함께 쓴다.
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
 R.forEach(r=>r[1].split('\n').forEach(t=>dep.push({z:r[0],t,n:r[2],e:r[3],d:r[4],w:r[5],r:x.k==='toeic'?(r[6]?1:0):(HOME[r[5]]&&(r[8]||HOME[r[5]])!=='suwon'?1:0),g:((D.suwon[r[2]]||D.all[r[2]]||[])[1])||''})));
 const names=[...new Set(R.map(r=>r[2]))];
 return{k:x.k,n:x.n,c:x.c,l:x.l,lv:RD[x.k].map((v,i)=>({n:v[0],w:v[1],x:v[2],g:v[3],v:(VO[x.k]||[])[i]&&VO[x.k][i],c:x.k==='toeic'?TR[i]:['ko','one'].includes(x.k)?names:v[4]||[]})),dep}});
process.stdout.write(JSON.stringify({L:O,RV:get('RV')}));
'''
DATA = subprocess.run(['node', '-e', PICK, str(H / 'index.src.html')], check=True, capture_output=True, text=True).stdout

T = {k: IMG[k] for k in ('나수연', '이교희', '최경미', '신지은', '최우연', '윤은정')}
BAR = '''<nav class="bar" aria-label="바로 문의"><div class="bd"><a class="k" data-kk href="https://pf.kakao.com/_exlxdKT/chat" target="_blank" rel="noopener"><span>카카오톡으로 묻기</span><small id="bh">질문은 저절로 복사됩니다</small></a><a data-tel href="tel:0312570582">전화하기<small id="th"></small></a><a class="m" data-map href="https://map.naver.com/p/search/%EC%88%98%EC%9B%90%EC%97%AD%20%EC%9D%B4%EC%A7%80%EC%96%B4%ED%95%99%EC%9B%90" target="_blank" rel="noopener">길찾기</a></div></nav>
<dialog class="tk" id="tk" aria-labelledby="tn"></dialog>'''
PLAN = {'CSS': (H / 'plan.css').read_text(encoding='utf-8'), 'JS': (H / 'plan.js').read_text(encoding='utf-8'), 'BAR': BAR}
for name in ('line', 'time', 'plan', 'home', 'spin', 'lit', 'quiz'):
    page = (H / f'{name}.src.html').read_text(encoding='utf-8')
    if name in ('plan', 'home'):
        for k, v in PLAN.items():
            page = page.replace(f'@@{k}@@', v)
        page = page.replace('@@EV@@', name + '_ask')
        page = re.sub(r'@@IMG:(\w+)@@', lambda m: IMG[m[1]], page)
    if name in ('lit', 'quiz'):
        for k, x in {'CSS': 'css', 'JS': 'js', 'END': 'html'}.items():
            page = page.replace(f'@@{k}@@', (H / f'idea.{x}').read_text(encoding='utf-8'))
        page = page.replace('@@EV@@', name + '_ask')
    for k, v in {'LOGO': LOGO, 'PH': IMG['suwon'], 'DATA': DATA, 'TP': json.dumps(T, ensure_ascii=False)}.items():
        page = page.replace(f'@@{k}@@', v)
    assert '@@' not in re.sub(r'base64,[A-Za-z0-9+/=]+', '', page), name
    out = R / 'public/preview/2026' / name / 'index.html'
    out.parent.mkdir(exist_ok=True)
    out.write_text(page, encoding='utf-8')
    subprocess.run([sys.executable, R / 'tools/event/fontsub.py', out], check=True)
