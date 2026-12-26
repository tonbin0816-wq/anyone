import sys,collections
from ext2 import *
import pdfplumber
def span(b,x):
    """連桁bのx位置での縦の範囲(上端,下端)。傾いた連桁は多角形との交点から求める"""
    if b[4] is None: return b[2],b[3]
    pts=b[4]; ys=[]
    for (xa,ya),(xb,yb) in zip(pts,pts[1:]):
        if xa==xb:
            if abs(xa-x)<0.01: ys+=[ya,yb]
        elif min(xa,xb)<=x<=max(xa,xb):
            ys.append(ya+(yb-ya)*(x-xa)/(xb-xa))
    return (min(ys),max(ys)) if ys else (b[2],b[3])
def run(pageno,pdfpath=ORIG,cover=False):
    pg=pdfplumber.open(pdfpath).pages[pageno]; H=pg.height
    tops=systems(pg)
    allstems=[(l['x0'],l['top'],l['bottom']) for l in pg.lines if abs(l['x0']-l['x1'])<0.01 and abs(l['linewidth']-0.465)<0.01 and 8<(l['bottom']-l['top'])<45]
    beams=[]
    for r in pg.rects:
        if r['width']>3 and r['height']<4: beams.append((r['x0'],r['x1'],r['top'],r['bottom'],None))
    for cv in pg.curves:
        if cv.get('fill') and len(cv['pts'])==5 and cv['height']>1.5: beams.append((cv['x0'],cv['x1'],cv['top'],cv['bottom'],cv['pts']))
    slurs=[cv for cv in pg.curves if len(cv['pts'])!=5]
    out=[]
    def nearest(y): return min(tops,key=lambda t:abs(t+2*SS-y))
    for T in tops:
        B=T+4*SS
        yl,yh=T-24,B+22
        ch=[]
        for c in pg.chars:
            fn=c['fontname'].split('+')[-1]
            y=H-c['matrix'][5]
            if yl<y<yh and fn in('OpusStd','OpusSpecialStd','OpusTextStd') and (not cover or nearest(y)==T): ch.append((c['x0'],c['text'],fn,y))
        ch.sort()
        if cover:
            lefts=min(l['x0'] for l in pg.lines if abs(l['y0']-l['y1'])<0.01 and l['x1']-l['x0']>300)
            bls=sorted(set(round(l['x0'],1) for l in pg.lines if abs(l['x0']-l['x1'])<0.01 and l['top']<=T+1.0 and l['bottom']>=B-1.0 and l['linewidth']>0.7 and l['x0']>lefts+3))
        else:
            bls=sorted(set(round(l['x0'],1) for l in pg.lines if abs(l['x0']-l['x1'])<0.01 and abs(l['top']-T)<1.0 and l['linewidth']>0.7 and abs((l['bottom']-l['top'])-4*SS)<1.0))
        # drop barline x within 4 of another (double)
        edges=[]
        for x in bls:
            if not edges or x-edges[-1]>4: edges.append(x)
        flags=[(x,t,y) for x,t,f,y in ch if t in 'JjrR' and f=='OpusStd']
        dots=[(x,y) for x,t,f,y in ch if t=='™']
        ev=[]
        for x,t,f,y in ch:
            if f!='OpusStd': continue
            st=(B-y)/(SS/2)
            if t in 'œ˙':
                best=None
                for sx,top,bot in allstems:
                    for off,up in ((0.2,False),(6.7,True)):
                        if abs(sx-(x+off))<0.9 and top-2.5<=y<=bot+2.5:
                            best=(sx,top,bot,up)
                if best:
                    sx,top,bot,up=best
                    tip=top if up else bot
                    cand=[]
                    for bi,b in enumerate(beams):
                        if b[0]-0.6<=sx<=b[1]+0.6:
                            tt,bb=span(b,sx)
                            if cover and nearest((tt+bb)/2)!=T: continue
                            dd=min(abs(tt-tip),abs(bb-tip))
                            if dd<=16: cand.append((dd,bi,b[1]-b[0]))
                    nb=len(cand); gid=(pageno,max(cand,key=lambda c:c[2])[1]) if cand else None
                    nf=sum(1 for fx,ft,fy in flags if abs(fx-sx)<1.5 and ft in 'Jj' )
                    nf2=sum(1 for fx,ft,fy in flags if abs(fx-sx)<1.5 and ft in 'rR')
                else: sx=None;up=None;nb=nf=nf2=0;gid=None
                nd=sum(1 for dx,dy in dots if 2<dx-x<14 and abs(dy-y)<8)
                ev.append((x,'N',round(st),t=='˙',nb,(nf,nf2),nd,up,y,sx,gid))
            elif t in '#nb': ev.append((x,'A',{'#':'s','n':'n','b':'f'}[t],round(st)))
            elif t in 'Œ‰≈':
                nd=sum(1 for dx,dy in dots if 2<dx-x<14 and abs(dy-y)<8)
                ev.append((x,'R',{'Œ':4,'‰':8,'≈':16}[t],nd))
            elif t=='Ó':
                nd=sum(1 for dx,dy in dots if 2<dx-x<14 and abs(dy-y)<8)
                ev.append((x,'R',2,nd))
            elif t=='∑': ev.append((x,'R',1,0))
        out.append((T,edges,ev,[ (x,t,round(y,1)) for x,t,f,y in ch if f=='OpusTextStd']))
    return out,pg

def dur(e):
    if e[1]=='R': return e[2],e[3]
    _,_,st,h,nb,(nf,nf2),nd,up,y=e[:9]
    if h: d=2
    elif nf2: d=16
    elif nf: d=8
    elif nb==1: d=8
    elif nb==2: d=16
    elif nb==3: d=32
    else: d=4
    return d,nd
def val(d,n):
    v=1/d
    return v*(2-0.5**n)
if __name__=='__main__':
    for p in (10,11):
        o,pg=run(p)
        print('=== page',p+1)
        for T,edges,ev,txt in o:
            print('-- sys',T,edges,'tup3 x:',[round(x) for x,t,y in txt if t=='3'])
            bars=collections.defaultdict(list)
            for e in ev:
                i=sum(1 for b in edges if b<=e[0])
                bars[i].append(e)
            for i in sorted(bars):
                s=[];tot=0
                for e in bars[i]:
                    if e[1]=='N':
                        d,n=dur(e); tot+=val(d,n)
                        s.append(f'{pitch(e[2])}:{d}{"."*n}')
                    elif e[1]=='A': s.append({'s':'#','n':'nat','f':'b'}[e[2]]+str(e[3]))
                    else:
                        d,n=dur(e); tot+=val(d,n); s.append(f'r:{d}{"."*n}')
                print(f'  {i} [{tot:.3f}]',' '.join(s))
