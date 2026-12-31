import collections,sys,json
from dump3 import run,dur,val,ORIG,SS,pitch
import pdfplumber
def uniq(cs,lw,tol=1e-3):
    seen={}
    for c in cs:
        if abs((c.get('linewidth') or 0)-lw)<tol:
            seen[(round(c['x0'],1),round(c['x1'],1),round(c['top'],1))]=c
    return list(seen.values())
def build():
    from cfg import C
    syslist=[]
    barno=1
    for pi,p in enumerate(C['pages']):
        o,pg=run(p,C['pdf']) if C.get('pdf') else run(p)
        H=pg.height
        cur=uniq(pg.curves,0.3100312536)
        txtchars=[(c['x0'],c['text'],c['fontname'].split('+')[-1],H-c['matrix'][5]) for c in pg.chars]
        hair=[l for l in pg.lines if abs(l['linewidth']-0.62)<0.01 and abs(l['x0']-l['x1'])>5 and abs(l['y0']-l['y1'])>0.3]
        for si,(T,edges,ev,txt) in enumerate(o):
            B=T+4*SS
            sysd=dict(T=T,page=p,pidx=pi,edges=edges,bars=[],page_sys=si,left=min(l['x0'] for l in pg.lines if abs(l['y0']-l['y1'])<0.01 and l['x1']-l['x0']>300))
            groups=collections.defaultdict(list)
            for e in ev:
                i=sum(1 for b in edges if b<=e[0]); groups[i].append(e)
            mrr=[r for r in pg.rects if r['width']>20 and 3.0<(r['bottom']-r['top'])<3.8 and abs((r['top']+r['bottom'])/2-(T+2*SS))<1.0]
            digs=[c for c in pg.chars if c['fontname'].endswith('OpusStd') and c['text'] in '23456789' and c['x0']>82 and T-30<H-c['matrix'][5]<T-2]
            nbars=len(edges)
            for i in range(nbars):
                lo=edges[i-1] if i>0 else 0; hi=edges[i]
                bd=dict(num=barno,ev=sorted(groups.get(i,[]),key=lambda e:e[0]))
                mr=[r for r in mrr if lo<=(r['x0']+r['x1'])/2<=hi]
                if mr:
                    ds=[c for c in digs if lo<=c['x0']<=hi]
                    bd['mr']=int(ds[0]['text']) if ds else 1
                    bd['ev']=[]
                sysd['bars'].append(bd)
                barno+=bd.get('mr',1)
            sysd['curves']=[c for c in cur if T-30<c['top']<B+14 and c['bottom']<B+25]
            sysd['txt']=txt
            sysd['hair']=[l for l in hair if T-5<l['top']<B+60]
            sysd['H']=H
            sysd['chars']=[t for t in txtchars if T-60<t[3]<B+60]
            sysd['pg']=pg
            syslist.append(sysd)
    return syslist
if __name__=='__main__':
    sl=build()
    for s in sl:

        print('SYS',s['page'],s['T'],[b['num'] for b in s['bars']],'curves',len(s['curves']))
        for c in sorted(s['curves'],key=lambda c:c['x0']):
            print('   ',round(c['x0'],1),round(c['x1'],1),round(c['top'],1),round(c['bottom'],1))
