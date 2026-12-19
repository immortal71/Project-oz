import re,json,html,math
code=open('code.ts').read().rstrip('\n').split('\n')
KW=set('import from export interface const let return async await function new if for of as true false void type'.split())
TY=set('THREE Promise GLTFLoader OrbitControls ScreenOptions'.split())
tok=re.compile(r"(//.*$|/\*\*.*?\*/|'[^']*'|\b\d+(?:\.\d+)?\b|[A-Za-z_$][\w$]*|[{}()\[\];:,.<>=+*/!?|&-]+|\s+|.)")
def hl(line):
  out=[];prev=''
  toks=tok.findall(line)
  for i,t in enumerate(toks):
    e=html.escape(t)
    nxt=next((x for x in toks[i+1:] if not x.isspace()),'')
    if t.startswith('//') or t.startswith('/*'): out.append(f'<span class="c">{e}</span>')
    elif t.startswith("'"): out.append(f'<span class="s">{e}</span>')
    elif re.fullmatch(r'\d+(\.\d+)?',t): out.append(f'<span class="num">{e}</span>')
    elif t in KW: out.append(f'<span class="k">{e}</span>')
    elif t in TY or (t[:1].isupper() and prev=='.') : out.append(f'<span class="t">{e}</span>')
    elif re.fullmatch(r'[A-Za-z_$][\w$]*',t) and nxt.startswith('('): out.append(f'<span class="f">{e}</span>')
    elif re.fullmatch(r'[A-Za-z_$][\w$]*',t) and prev=='.': out.append(f'<span class="pr">{e}</span>')
    elif re.fullmatch(r'[{}()\[\];:,.<>=+*/!?|&-]+',t): out.append(f'<span class="p">{e}</span>')
    else: out.append(e)
    if not t.isspace(): prev=t
  return ''.join(out)
rows=[]
for i,l in enumerate(code,1):
  h=hl(l)
  if i==29: h=h+'<span class="cursor"></span>'
  rows.append(f'<div class="ln{" cur" if i==29 else ""}"><span class="n">{i}</span><span>{h}</span></div>')
L=json.load(open('loss.json'))
def path(a,W,H,lo,hi):
  return 'M'+' L'.join(f'{4+i*(W-8)/(len(a)-1):.1f},{H-6-(v-lo)/(hi-lo)*(H-12):.1f}' for i,v in enumerate(a))
def smooth(a,k=.6):
  s=a[0];o=[]
  for v in a: s=k*s+(1-k)*v;o.append(s)
  return o
W,H=560,215
grid=''.join(f'<line x1="40" x2="{W}" y1="{y}" y2="{y}" stroke="#2b2d31"/><text x="32" y="{y+4}" fill="#6b7280" font-size="11" text-anchor="end" font-family="JB">{v:.1f}</text>' for v,y in [(2.0,6),(1.5,6+(H-12)*.25),(1.0,6+(H-12)*.5),(0.5,6+(H-12)*.75),(0.0,H-6)])
def pth(a,col,op=1,w=1.6): return f'<path d="{path(a,W-40,H,0,2)}" transform="translate(40,0)" fill="none" stroke="{col}" stroke-width="{w}" opacity="{op}"/>'
plot=f'<svg width="{W}" height="{H+28}" style="margin-top:8px">{grid}{pth(L["tr"],"#61afef",.25,1)}{pth(L["va"],"#f0a35e",.25,1)}{pth(smooth(L["tr"]),"#61afef")}{pth(smooth(L["va"]),"#f0a35e")}'+''.join(f'<text x="{40+i*(W-80)/4+4}" y="{H+16}" fill="#6b7280" font-size="11" font-family="JB">{i*6}k</text>' for i in range(5))+f'<rect x="{W-150}" y="12" width="140" height="46" rx="4" fill="#232529"/><line x1="{W-140}" x2="{W-118}" y1="28" y2="28" stroke="#61afef" stroke-width="2"/><text x="{W-110}" y="32" fill="#cdd1d8" font-size="12">train</text><line x1="{W-140}" x2="{W-118}" y1="46" y2="46" stroke="#f0a35e" stroke-width="2"/><text x="{W-110}" y="50" fill="#cdd1d8" font-size="12">val</text></svg>'
lr=[ (i/20 if i<20 else 0.5*(1+math.cos(math.pi*(i-20)/220))) for i in range(241)]
lrsvg=f'<svg width="{W}" height="80" style="margin-top:6px"><line x1="0" x2="{W}" y1="76" y2="76" stroke="#2b2d31"/><path d="{path(lr,W,80,0,1.05)}" fill="none" stroke="#7fd88f" stroke-width="1.6"/></svg>'
tree=[(0,'v','DESK-ROOM',''),(1,'>','.vscode',''),(1,'v','public',''),(2,'>','models',''),(2,'>','textures',''),(1,'v','src',''),(2,'v','render',''),(3,'','bloom.ts','ts'),(3,'','grade.ts','ts'),(3,'','screen.ts','ts*'),(3,'','shadows.ts','ts'),(2,'>','scene',''),(2,'','main.ts','ts'),(2,'','style.css','css'),(1,'v','ml',''),(2,'','dataset.py','py'),(2,'','model.py','py'),(2,'','train.py','py'),(1,'','index.html','html'),(1,'','package.json','json'),(1,'','tsconfig.json','json'),(1,'','vite.config.ts','ts'),(1,'','README.md','md')]
col={'ts':('#3178c6','TS'),'ts*':('#3178c6','TS'),'py':('#e5c07b','PY'),'css':('#c792ea','#'),'html':('#e06c75','<>'),'json':('#e5c07b','{}'),'md':('#61afef','M')}
tr=''
for d,ar,n,k in tree:
  ic=f'<span class="ic" style="color:{col[k][0]}">{col[k][1]}</span>' if k else ''
  ar_={'v':'&#x2304;','>':'&#x203a;','':''}[ar]
  tr+=f'<div class="tr{" sel" if n=="screen.ts" else ""}" style="padding-left:{6+d*14}px"><b>{ar_}</b>{ic}{html.escape(n)}{"<span style=\"float:right;margin-right:14px;color:#e5c07b\">M</span>" if k=="ts*" else ""}</div>'
act=''.join(f'<div class="{"on" if i==0 else ""}"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="{"#e1e5eb" if i==0 else "#7d828b"}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{p}</svg></div>' for i,p in enumerate(['<path d="M14 3H7a1 1 0 0 0-1 1v13a1 1 0 0 0 1 1h10a1 1 0 0 0 1-1V7z"/><path d="M14 3v4h4"/>','<circle cx="10.5" cy="10.5" r="6"/><path d="M15 15l5.5 5.5"/>','<circle cx="6" cy="5" r="2"/><circle cx="6" cy="19" r="2"/><circle cx="18" cy="8" r="2"/><path d="M6 7v10"/><path d="M18 10c0 4-6 3.5-11.5 7.5"/>','<path d="M7 4.5v15l12-7.5z"/>','<rect x="4" y="4" width="7" height="7"/><rect x="4" y="13" width="7" height="7"/><rect x="13" y="13" width="7" height="7"/>']))
term='''<span class="g">~/desk-room</span> <span class="b">main*</span> <span class="dim">$</span> npm run dev
<span class="dim">></span> desk-room@0.4.0 dev
<span class="dim">></span> vite --host
  <span class="g">VITE v5.4.11</span>  ready in <b>412 ms</b>

  <span class="g">&#x279c;</span>  <b>Local</b>:   <span class="b">http://localhost:5173/</span>
<span class="dim">7:41:09 PM</span> <span class="b">[vite]</span> <span class="g">hmr update</span> <span class="dim">/src/render/screen.ts</span>
<span class="dim">7:41:22 PM</span> <span class="b">[vite]</span> <span class="g">hmr update</span> <span class="dim">/src/render/screen.ts</span> <span class="dim">(x2)</span>
<span class="g">~/desk-room/ml</span> <span class="b">main*</span> <span class="dim">$</span> python train.py --run run_0412 --resume
<span class="y">step 23800</span> | loss 1.1912 | val 1.3447 | lr 3.12e-05 | 41.0k tok/s
<span class="y">step 23900</span> | loss 1.1874 | val 1.3431 | lr 3.06e-05 | 41.3k tok/s
<span class="y">step 24000</span> | loss 1.1861 | val 1.3420 | lr 3.00e-05 | 41.2k tok/s  <span class="g">&#x2713; saved ckpt_24000.pt</span>
<span class="dim">$</span> <span class="cursor" style="height:16px"></span>'''
h=open('tpl.html').read().replace('__CODE__',''.join(rows)).replace('__PLOT__',plot).replace('__LR__',lrsvg).replace('__TREE__',tr).replace('__ACT__',act).replace('__TERM__',term)
open('screen.html','w').write(h)
