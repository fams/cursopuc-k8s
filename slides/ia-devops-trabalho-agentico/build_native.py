import html,json,sys
from pathlib import Path
root=Path(__file__).resolve().parent
data=json.loads((root/'native.json').read_text())

assets={i['id']:i['asset'] for i in data['images']}
def f(x): return f'{x:.6f}'.rstrip('0').rstrip('.') or '0'
def px(x): return (x or 0)/9525
def cqw(p): return f(p*100/1280)+'cqw'
def pct(p,d): return f(p*100/d)+'%'
def he(v): return html.escape(str(v),quote=True)
def box(b):
 return ';'.join(k+':'+pct(px(b.get(e+'Emu')),d) for k,e,d in [('left','x',1280),('top','y',720),('width','width',1280),('height','height',720)])
def color(fill,default='transparent'):
 v=(fill or {}).get('color',{}).get('value')
 return '#'+v if v and len(v) in (3,6,8) else default
def border(edge):
 edge=edge or {};co=color(edge.get('fill'));w=px(edge.get('widthEmu'))
 return f'{cqw(w)} solid {co}' if co!='transparent' and w else 'none'
def tc(st):
 face=st.get('typeface') or 'Calibri'
 size=cqw((st.get('fontSize',1800) or 1800)/75)
 co=color(st.get('fill'),'#000311')
 wt=700 if st.get('bold') else 400
 al={1:'left',2:'center',3:'right',4:'justify'}.get(st.get('alignment'),'left')
 italic='italic' if st.get('italic') else 'normal'
 return f'font-family:"{face}",Arial,sans-serif;font-size:{size};font-weight:{wt};color:{co};text-align:{al};font-style:{italic}'
def pars(ps,outer):
 out=[]
 for p in ps:
  st={**outer,**p.get('textStyle',{})};ml=px(p.get('marginLeft'));ind=px(p.get('indent'))
  frag=''.join(f'<span style="{he(tc({**st,**r.get("textStyle",{})}))}">{he(r["text"])}</span>' for r in p.get('runs',[])) or '&nbsp;'
  bullet=p.get('bulletCharacter'); mark=f'<span class="v10-bullet" style="left:{cqw(ml+ind)}">{he(bullet)}</span>' if bullet else ''
  css=f'{tc(st)};padding-left:{cqw(ml)};padding-bottom:{cqw((p.get("spaceAfter") or 0)/75)}'
  out.append(f'<p class="v10-para" style="{he(css)}">{mark}{frag}</p>')
 return ''.join(out)
def conn(e,i):
 b=e['bbox'];x,y,w,h=(px(b[k+'Emu']) for k in ('x','y','width','height'))
 lx=(x+w,x) if b.get('horizontalFlip') else (x,x+w)
 ly=(y+h,y) if b.get('verticalFlip') else (y,y+h)
 sh=e['shape'];co=color(sh['line'].get('fill'),'#4A6B9E')
 ln=e.get('connector',{}).get('lineStyle',{});a=f'native-arrow-{i}'
 marker=f'<marker id="{a}" markerUnits="userSpaceOnUse" markerWidth="13" markerHeight="13" refX="11.5" refY="6.5" orient="auto-start-reverse"><path fill="none" stroke="{co}" stroke-width="2" d="M1 1.7 L11.5 6.5 L1 11.3"/></marker>'
 tail=f' marker-end="url(#{a})"' if ln.get('tail',{}).get('type') else ''
 head=f' marker-start="url(#{a})"' if ln.get('head',{}).get('type') else ''
 d=f'M {f(lx[0])} {f(ly[0])} L {f(lx[1])} {f(ly[1])}'
 if sh['geometry']==98: d=f'M {f(lx[0])} {f(ly[0])} H {f(x+w/2)} V {f(ly[1])} H {f(lx[1])}'
 return f'<svg class="v10-el" style="inset:0;width:100%;height:100%;pointer-events:none" viewBox="0 0 1280 720" aria-hidden="true"><defs>{marker}</defs><path fill="none" stroke="{co}" stroke-width="{f(px(sh["line"].get("widthEmu")) or 1)}" d="{d}"{head}{tail}/></svg>'
def table(e):
 t=e['table']; width=sum(t['columnWidths'])
 cols=''.join(f'<col style="width:{pct(w,width)}">' for w in t['columnWidths'])
 rows=[]
 for row in t['rows']:
  cells=[]
  for cell in row['cells']:
   edges=';'.join(f'border-{side}:{border(ed)}' for side,ed in cell.get('lines',{}).items() if side in ('top','right','bottom','left'))
   padding=' '.join(cqw(px(cell.get('margin'+k))) for k in ('Top','Right','Bottom','Left'))
   st=cell.get('textStyle',{});css=f'background:{color(cell.get("fill"))};padding:{padding};{edges};'+tc(st)
   cells.append(f'<td style="{he(css)}">'+(pars(cell.get('paragraphs',[]),st) or he(cell.get('text','')))+'</td>')
  rows.append(f'<tr style="height:{cqw(px(row.get("heightEmu")))}">'+''.join(cells)+'</tr>')
 return f'<table class="v10-el v10-table" style="{box(e["bbox"])}"><colgroup>{cols}</colgroup><tbody>'+''.join(rows)+'</tbody></table>'
def slide(s,n):
 out=[]
 for i,e in enumerate(s['elements']):
  b=box(e['bbox']);typ=e['type']
  if typ==7:
   im=assets[e['imageReference']['id']]
   out.append(f'<img src="/native-assets/{im}" alt="" class="v10-el" style="{b}" draggable="false" />')
  elif typ==9: out.append(table(e))
  elif typ==5:
   sh=e['shape']
   if sh.get('geometry') in (96,98): out.append(conn(e,f'{n}-{i}')); continue
   css=f'{b};background:{color(sh.get("fill"))};border:{border(sh.get("line"))}'
   cls='v10-el';content=''
   if e.get('paragraphs'):
    st=e.get('textStyle',{});cls+=' v10-text'
    j={1:'flex-start',2:'center',3:'flex-end'}.get(st.get('anchor'),'flex-start')
    p=' '.join(cqw(px(st.get(k))) for k in ('topInset','rightInset','bottomInset','leftInset'))
    css+=f';justify-content:{j};padding:{p};'+tc(st)
    content=pars(e['paragraphs'],st)
   out.append(f'<div class="{cls}" data-native-name="{he(e.get("name",""))}" style="{he(css)}">{content}</div>')
  else: raise ValueError(typ)
 return f'<section class="v10-scene" data-v10-slide="{n}">\n  '+'\n  '.join(out)+'\n</section>'
nums=[int(n) for n in sys.argv[1:]] or range(1,87)
deck='---\ntheme: none\ntitle: IA em DevOps — geometria nativa\ncanvasWidth: 1280\ntransition: none\nwakeLock: false\nlayout: native\nfonts:\n  provider: none\n---\n'
for i,n in enumerate(nums):
 if i: deck+='\n---\nlayout: native\n---\n'
 deck+='\n'+slide(data['slides'][n-1],n)+'\n'
(root/'slides.md').write_text(deck)
print(f'Generated {len(nums)} slides / {len(assets)} image placements')
