import sys,collections,pdfplumber
from pypdf import PdfReader
sys.path.insert(0,'/home/user/anyone/score/tools')
import gen_part as G
from dump3 import span
from cfg import C,PART
from dump3 import val
NAMES='CDEFGAB'
def pn(step):
    d=step+2; return NAMES[d%7]+str(4+d//7)
syslist,elems,bars,sl,dyn,hairs,accents=G.main()
# ---------- 原譜側 ----------
orig=[]
for e in elems:
    if e['kind']=='N':
        orig.append(('N',e['step'],e['shown'],e['d'],e['n'],e['bar']))
    else: orig.append(('R',None,None,e['d'],e['n'],e['bar']))
orig_slur=sorted((q['s'],q['e'],q['side'],q['tie']) for q in sl)
# ---------- 作成物 ----------
PDF=sys.argv[1]
rd=PdfReader(PDF); pdf=pdfplumber.open(PDF)
CTX=[]
mine=[];mine_slur=[];tup=0;nbars_per_sys=[]
glob_idx=0
heads_all=[]
for pi,pg in enumerate(pdf.pages):
    H=pg.height
    GL={}
    for k,v in rd.pages[pi]['/Resources']['/Font'].items():
        f=v.get_object()
        if f['/BaseFont'].endswith('Emmentaler-18') and '/Encoding' in f:
            code=0
            for it in f['/Encoding'].get_object()['/Differences']:
                if isinstance(it,int): code=it
                else: GL[(k,code)]=str(it)[1:];code+=1
    ys=sorted(set(round(l['top'],2) for l in pg.lines if abs(l['y0']-l['y1'])<0.01 and l['x1']-l['x0']>300))
    tops=ys[0::5]; assert len(ys)%5==0
    ss=(ys[4]-ys[0])/4
    glyphs=[]
    for c in pg.chars:
        if 'Emmentaler-18' in c['fontname'] and c['text'].startswith('(cid:'):
            # find font key via fontname mapping
            glyphs.append(c)
    # build fontname->key map: pdfplumber fontname like 'ABCDEF+Emmentaler-18'; resources keyed /F1.. Use per-page unique Emmentaler font
    keys=[k for k,v in rd.pages[pi]['/Resources']['/Font'].items() if v.get_object()['/BaseFont'].endswith('Emmentaler-18')]
    key=keys[0]
    def name(c): return GL.get((key,int(c['text'][5:-1])))
    stems=[(r['x0'],r['top'],r['bottom']) for r in pg.rects if r['width']<0.8 and r['height']>8]
    beams=[(r['x0'],r['x1'],r['top'],r['bottom'],None) for r in pg.rects if r['width']>3 and 1.2<r['height']<2.2]
    for x in pg.curves:
        ops=''.join(p[0] for p in x['path'])
        if ops=='mlllh' and x['fill']:
            pp=[tuple(p) for p in x['pts']]; pp=pp+[pp[0]]
            beams.append((x['x0'],x['x1'],x['top'],x['bottom'],pp))
    _seen={}
    for b in beams: _seen.setdefault((round(b[0],1),round(b[1],1),round(b[2],1),round(b[3],1)),b)
    beams=[v for k,v in sorted(_seen.items())]
    stems=sorted(set((round(a,1),round(b,1),round(c,1)) for a,b,c in stems))
    slurs=[x for x in pg.curves if ''.join(p[0] for p in x['path'])=='mclc' and x['fill']]
    for si,T in enumerate(tops):
        B=T+4*ss
        lo,hi=T-40,B+40
        mid_lo=T-(60.5-17.04)/2 if si>0 else T-40
        # restrict to glyphs belonging to this system: y within [T-24, B+24]
        gl=[c for c in glyphs if T-26<(H-c['matrix'][5])<B+26 and name(c) is not None]
        items=[]
        for c in gl:
            nm=name(c); y=H-c['matrix'][5]; st=(B-y)/(ss/2)
            items.append((c['x0'],nm,y,st,c))
        items.sort(key=lambda t:t[0])
        heads=[]
        for x,nm,y,st,c in items:
            if nm in('noteheads.s2','noteheads.s1','noteheads.s0'):
                # stem
                sd=None
                for sx,top,bot in stems:
                    if (abs(sx-(x+0.2))<1.0 or abs(sx-(x+ss*1.3))<1.6 ) and top-2<=y<=bot+2 and abs(sx-x-0)<12 and x-3<sx<x+12:
                        if abs(sx-x)<2.0 or abs(sx-(x+ss*1.2))<2.0: sd=(sx,top,bot); break
                heads.append(dict(x=x,y=y,step=round(st),nm=nm,stem=sd))
        rests=[(x,nm) for x,nm,y,st,c in items if nm.startswith('rests.')]
        accs=[(x,nm,round(st)) for x,nm,y,st,c in items if nm.startswith('accidentals.')]
        dots=[(x,y) for x,nm,y,st,c in items if nm=='dots.dot']
        flags=[(x,nm) for x,nm,y,st,c in items if nm.startswith('flags.')]
        seq=[]
        for h in heads:
            nb=0;fl=0;up=None;gid=None
            if h['stem']:
                sx,top,bot=h['stem']
                up= abs(h['y']-bot)<abs(h['y']-top)
                tip=top if up else bot
                cand=[]
                for bi,b in enumerate(beams):
                    if b[0]-0.7<=sx<=b[1]+0.7:
                        tt,bb=span(b,sx); dd=min(abs(tt-tip),abs(bb-tip))
                        if dd<=2*ss: cand.append((dd,bi,b[1]-b[0]))
                nb=len(cand); gid=(pi,max(cand,key=lambda c:c[2])[1]) if cand else None
                fl=sum(1 for fx,fn in flags if abs(fx-sx)<2.0)
                # flag glyph names flags.u3/d3 ; count by name
                fn=[fn for fx,fn in flags if abs(fx-sx)<3.0]
                fl=max([int(n[-1])-2 for n in fn],default=0)
            if h['nm']=='noteheads.s1': d=2
            elif h['nm']=='noteheads.s0': d=1
            elif fl: d=2**(fl+2)
            elif nb: d=2**(nb+2)
            else: d=4
            nd=sum(1 for dx,dy in dots if 0<dx-h['x']<ss*2.2 and abs(dy-h['y'])<ss*0.8)
            sh=None
            for ax,anm,ast in accs:
                if ast==h['step'] and 0<h['x']-ax<ss*2.2: sh={'accidentals.sharp':'s','accidentals.natural':'n','accidentals.flat':'f'}.get(anm,anm)
            seq.append((h['x'],'N',h['step'],sh,d,nd,up,gid))
        for x,nm in rests:
            if nm not in ('rests.0','rests.1','rests.2','rests.3','rests.4'): continue
            d={'rests.0':1,'rests.1':2,'rests.2':4,'rests.3':8,'rests.4':16}.get(nm,nm)
            yv=[y for xx,n2,y,st,c in items if n2==nm and xx==x][0]
            nd=sum(1 for dx,dy in dots if 0<dx-x<ss*2.2)
            seq.append((x,'R',None,None,d,nd,None,None))
        seq.sort(key=lambda t:t[0])
        for s in seq: mine.append((s[1],s[2],s[3],s[4],s[5],None,s[6],s[7],s[0]))
        CTX.append(dict(pi=pi,si=si,T=T,B=B,ss=ss,base=len(mine)-len(seq),n=len(seq),pg=pg,items=items,H=H))
        # slurs
        hs=[h for h in heads]
        hs.sort(key=lambda h:h['x'])
        base=len(mine)-len(seq)
        # map head order index among seq (notes+rests) -> global index
        nidx=[(i,s) for i,s in enumerate(seq) if s[1]=='N']
        for c in slurs:
            if not (T-30<c['top'] and c['bottom']<B+30): continue
            # side from control point vs endpoints
            p=c['path']; y0=p[0][1][1]; c1=p[1][1][1]; c2=p[1][2][1]; y3=p[1][3][1]
            side='above' if (y0+3*c1+3*c2+y3)/8 < (y0+y3)/2 else 'below'
            def near(xv): return min(nidx,key=lambda t:abs(t[1][0]+ss*0.65-xv))[0]
            a=near(c['x0']); b=near(c['x1'])
            mine_slur.append((base+a,base+b,side,pi,si,c['x0'],c['x1']))
        tup+=sum(1 for c in pg.chars if 'italic' in c['fontname'].lower() and 0)  # placeholder
        heads_all.append((pi,si,len(seq)))
# slurs open across systems: mine has segments; chain similar to original
print('原譜要素数',len(orig),'作成物要素数',len(mine))
bad=0
for i,(a,b) in enumerate(zip(orig,mine)):
    oa=(a[0],a[1],a[2],a[3],a[4])
    ma=(b[0],b[1],b[2],b[3],b[4])
    if oa!=ma:
        bad+=1
        if bad<=40: print('  差異',i,'bar',a[5],'原譜',oa,'作成',ma)
print('要素(音高/臨時記号/休符/音価/付点) 不一致:',bad)
import pickle
pickle.dump((orig_slur,mine_slur),open('/tmp/slurs_%s.pkl' % PART,'wb'))

# ---- slur / tie comparison ----
bysys=collections.defaultdict(list)
for q in mine_slur: bysys[(q[3],q[4])].append(dict(a=q[0],b=q[1],side=q[2],k=(q[3],q[4]),x0=q[5],x1=q[6],openE=False))
keys=sorted(set((cx['pi'],cx['si']) for cx in CTX))
redge={}
for cx in CTX:
    hl=[l['x1'] for l in cx['pg'].lines if abs(l['y0']-l['y1'])<0.01 and l['x1']-l['x0']>300]
    redge[(cx['pi'],cx['si'])]=max(hl)
for q in sum(bysys.values(),[]): q['openS']=q['x0']<70
for ki in range(1,len(keys)):
    nxt=[q for q in bysys[keys[ki]] if q['openS']]
    cand=[q for q in bysys[keys[ki-1]] if q['x1']>=redge[keys[ki-1]]-12]
    for g2 in nxt:
        m=[c for c in cand if not c['openE'] and c['side']==g2['side']] or [c for c in cand if not c['openE']]
        if m: max(m,key=lambda c:c['x1'])['openE']=True
chain=[];carry=[]
for k in keys:
    for q in sorted(bysys[k],key=lambda t:t['x0']):
        a,b,side=q['a'],q['b'],q['side']
        if q['openS']:
            c=[c for c in carry if c[2]==side] or carry
            if not c: print('open start w/o carry',k,q['x0']); continue
            c0=c[0]; carry.remove(c0); a=c0[0]
        if q['openE']: carry.append((a,b,side))
        else: chain.append((a,b,side))
mine_set=collections.Counter(chain)
orig_set=collections.Counter((q['s'],q['e'],q['side']) for q in sl)
print('スラー/タイ 原譜',sum(orig_set.values()),'作成物',sum(mine_set.values()))
d1=orig_set-mine_set; d2=mine_set-orig_set
for k in sorted(d1): print('  原譜のみ',k,'bar',elems[k[0]]['bar'],'->',elems[k[1]]['bar'])
for k in sorted(d2): print('  作成物のみ',k,'bar',elems[k[0]]['bar'],'->',elems[k[1]]['bar'])
print('スラー/タイ 一致' if not d1 and not d2 else 'スラー/タイ 不一致')

# ---- stems / beam groups ----
print('--- 符幹の向き・連桁グルーピング ---')
bad=0
for i,(o,m) in enumerate(zip(elems,mine)):
    if o['kind']=='N':
        if o['up']!=m[6]: bad+=1; print('  符幹向き差',i,'bar',o['bar'],'原譜',o['up'],'作成',m[6])
print('符幹の向き 不一致:',bad)
if '--write-stemfix' in sys.argv:
    import json,os
    fix={}
    sf='/home/user/anyone/score/stemfix_%s.json'%PART
    if os.path.exists(sf): fix=json.load(open(sf))
    for i,(o,m) in enumerate(zip(elems,mine)):
        if o['kind']=='N' and o['up']!=m[6]: fix[str(i)]='Up' if o['up'] else 'Down'
    json.dump(fix,open(sf,'w')); print('stemfix 書き出し',len(fix))
def partition(gs):
    d=collections.defaultdict(list)
    for i,g in gs:
        if g is not None: d[g].append(i)
    return sorted(tuple(v) for v in d.values())
po=partition([(e['idx'],(e['sys'],e['gid']) if e['gid'] is not None else None) for e in elems if e['kind']=='N'])
pm=partition([(i,m[7]) for i,m in enumerate(mine) if m[0]=='N'])
print('連桁グループ 原譜',len(po),'作成',len(pm),'一致' if po==pm else '不一致')
if po!=pm:
    for g in set(po)^set(pm): print('  差',g,'bar',elems[g[0]]['bar'], 'orig' if g in po else 'mine')
# ---- text: dynamics / tuplets / marks / bar numbers ----
print('--- 強弱記号・連符・練習番号・小節番号 ---')
mdyn=[];mtup=[];mmark=[];mnum=[]
for cx in CTX:
    pg=cx['pg'];H=cx['H'];T=cx['T'];B=cx['B'];ss=cx['ss'];base=cx['base']
    xs=[(i,m[8]) for i,m in enumerate(mine[base:base+cx['n']],base)]
    def near(xv,notesonly=False):
        c=[(i,x) for i,x in xs if (not notesonly or mine[i][0]=='N')]
        return min(c,key=lambda t:abs(t[1]+ss*0.6-xv))[0]
    chars=[c for c in pg.chars if 'Emm' not in c['fontname'] and T-26<c['top']+4<B+26]
    # dynamics (BoldItalic m,f,p) grouped
    di=sorted([c for c in pg.chars if 'Emmentaler-18' in c['fontname'] and c['text'] in ('m','f','p') and T-26<c['top']+4<B+26],key=lambda c:c['x0'])
    cur=[]
    grp=[]
    for c in di:
        if cur and c['x0']-cur[-1]['x1']<3: cur.append(c)
        else:
            if cur: grp.append(cur)
            cur=[c]
    if cur: grp.append(cur)
    for g in grp:
        txt=''.join(c['text'] for c in g); xc=(g[0]['x0']+g[-1]['x1'])/2
        mdyn.append((near(xc),txt))
    for c in chars:
        if 'BoldItalic' in c['fontname'] and c['text']=='3':
            xc=(c['x0']+c['x1'])/2
            e=near(xc); above= (c['top']+c['bottom'])/2 < T+2*ss
            mtup.append((e,above))
        if c['fontname'].endswith('P052-Bold') and c['text'].isalpha() and T-30<c['top']<T:
            mmark.append((cx['pi'],cx['si'],c['text'],near(c['x0']+3)))
        if 'Italic' in c['fontname'] and 'Bold' not in c['fontname'] and c['text'].isdigit() and c['x0']<60:
            pass
    # bar numbers: italic digits left of staff start
    nums=sorted([c for c in pg.chars if c['fontname'].endswith('P052-Italic') and c['text'].isdigit() and T-18<c['bottom']<T+2 and c['x0']<80],key=lambda c:c['x0'])
    if nums: mnum.append(int(''.join(c['text'] for c in nums)))
od=sorted((e,t) for e,v in dyn.items() for t,side in v)
print('強弱記号 原譜',len(od),'作成',len(mdyn),'一致' if od==sorted(mdyn) else '不一致')
if od!=sorted(mdyn): print('  差',set(od)^set(mdyn))
ot=[]
for bd in bars:
    if 'tuplets' in bd:
        for i,a,_,size,br in bd['tuplets']: ot.append((frozenset(e['idx'] for e in bd['els'][i:i+size]),a))
used=set(); okt=True
for (e,a) in mtup:
    m=[k for k,(g,ga) in enumerate(ot) if e in g and ga==a and k not in used]
    if m: used.add(m[0])
    else: okt=False; print('  作成の連符数字が原譜と合わない',elems[e]['bar'],a)
if len(ot)!=len(mtup): okt=False
print('連符数字 原譜',len(ot),'作成',len(mtup),'一致' if okt else '不一致')
# 練習番号: 原譜の枠付き文字(Times Bold)の小節位置が G.REH と一致するか + 作成物の枠の数
orig_marks=[]
for si_,sy in enumerate(syslist):
    for x,t,f,y in sy['chars']:
        if f=='TimesNewRomanPS-BoldMT' and t.isalpha() and len(t)==1 and sy['T']-30<y<sy['T']:
            i=sum(1 for e in sy['edges'] if e<=x+13)
            orig_marks.append((t,sy['bars'][min(i,len(sy['bars'])-1)]['num']))
orig_marks=sorted(set(orig_marks))
mine_boxes=0
for cx in CTX:
    pg=cx['pg']
    bx=set()
    for o in list(pg.curves)+list(pg.rects):
        w=o['x1']-o['x0']; h=o['bottom']-o['top']
        if 13.5<w<15.5 and 13.5<h<15.5 and cx['T']-35<o['top']<cx['T']: bx.add((round(o['x0'],1),round(o['top'],1)))
    mine_boxes+=len(bx)
want=sorted((v,k) for k,v in G.REH.items())
print('練習番号 原譜',orig_marks,'設定',[(v,k) for v,k in want],'一致' if [(v,k) for v,k in want]==orig_marks else '不一致','/ 作成物の枠の数',mine_boxes)
print('小節番号(各段頭) 作成',mnum)
exp=[b['ev'] for b in []]
sysfirst=[]
for si,sy in enumerate(syslist):
    sysfirst.append(sy['bars'][0]['num'])
sysfirst=[n for n in sysfirst if n>1]
print('小節番号 原譜',sysfirst,'一致' if sysfirst==mnum else '不一致')

# ---- accents / hairpins ----
macc=[];mhair=[]
for cx in CTX:
    pg=cx['pg'];T=cx['T'];B=cx['B'];ss=cx['ss'];base=cx['base']
    xs=[(i,m[8]) for i,m in enumerate(mine[base:base+cx['n']],base)]
    def nearN(xv): return min([(i,x) for i,x in xs if mine[i][0]=='N'],key=lambda t:abs(t[1]+ss*0.6-xv))[0]
    for x,nm,y,st,c in cx['items']:
        if nm=='scripts.sforzato':
            i=nearN(x+ss*0.6)
            hy=cx['B']-mine[i][1]*ss/2
            macc.append((i,'^' if y<hy else '_'))
    ls=[l for l in pg.lines if abs(l['x0']-l['x1'])>5 and abs(l['top']-l['bottom'])>0.5 and T-8<l['top']<B+30]
    # LilyPond hairpin: two lines
    seen=set()
    for l in ls:
        k=(round(l['x0']),round(l['x1']))
        if k in seen: continue
        seen.add(k)
        mhair.append((nearN(l['x0']),nearN(l['x1']-1)))
oacc=sorted((i,d[0]) for i,v in accents.items() for d in v)
print('アクセント 原譜',oacc,'作成',sorted(macc),'一致' if oacc==sorted(macc) else '不一致')
oh=sorted((a,b) for a,b,_,_,_ in hairs)
print('ヘアピン 原譜(小節)',[(elems[a]['bar'],elems[b]['bar']) for a,b in oh],'作成',[(elems[a]['bar'],elems[b]['bar']) for a,b in sorted(mhair)])

# ---- コード記号(あるパートだけ) ----
if C.get('chords'):
    exp=collections.defaultdict(list)
    for idx,lst in G.CHORDS.items():
        for rt,ac,ql,ex,off in lst:
            e=elems[idx]; exp[e['sys']].append((e['x']+3.3+off*4.96,rt+('#' if ac=='s' else '')+ql+ex))
    expstr={k:''.join(t for x,t in sorted(v)) for k,v in exp.items()}
    got={}
    for sidx,cx in enumerate(CTX):
        pg=cx['pg']; T=cx['T']
        cs=sorted([c for c in pg.chars if 'P052' in c['fontname'] and 'Italic' not in c['fontname'] and 'Bold' not in c['fontname'] and T-36<c['top']<T-3 and c['x0']>70 and c['text'].strip()],key=lambda c:c['x0'])
        # 同じ高さ(コード行)だけ: 最頻の top 付近
        if cs:
            got[sidx]=''.join(c['text'] for c in cs)
    # 原譜の段番号(syslist index) と作成物の段番号(CTX index) は別物なので、全体の連結文字列で比べる
    o=''.join(expstr[k] for k in sorted(expstr))
    m=''.join(got[k] for k in sorted(got))
    m_clean=m.replace('♯','#')
    print('コード記号 原譜',o)
    print('コード記号 作成',m_clean,'一致' if o.replace('#','')==m_clean.replace('#','').replace('=124','') else '不一致')
    nsharp_o=o.count('#')
    print('  (♯の数 原譜',nsharp_o,')')
