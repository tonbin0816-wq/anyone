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
    bars=[]   # list of dict(num, items=[...], sys=index)
    syslist=[]
    barno=1
    for p in (10,11):
        o,pg=run(p)
        H=pg.height
        cur=uniq(pg.curves,0.3100312536)
        # texts
        txtchars=[(c['x0'],c['text'],c['fontname'].split('+')[-1],H-c['matrix'][5]) for c in pg.chars]
        hair=[l for l in pg.lines if abs(l['linewidth']-0.62)<0.01 and abs(l['x0']-l['x1'])>5]
        if p==11: barno=35
        for si,(T,edges,ev,txt) in enumerate(o):
            B=T+4*SS
            if p==10 and si==len(o)-1:  # multirest system
                syslist.append(dict(T=T,page=p,multirest=2,barnos=[33,34])); barno=35; continue
            nb=len(edges)
            sysd=dict(T=T,page=p,edges=edges,bars=[],page_sys=si)
            groups=collections.defaultdict(list)
            for e in ev:
                i=sum(1 for b in edges if b<=e[0]); groups[i].append(e)
            nbars=len(edges)
            for i in range(nbars):
                sysd['bars'].append(dict(num=barno+i,ev=sorted(groups.get(i,[]),key=lambda e:e[0])))
            barno+=nbars
            # slurs of this system
            sysd['curves']=[c for c in cur if T-30<c['top']<B+14 and c['bottom']<B+25]
            sysd['txt']=txt
            sysd['hair']=[l for l in hair if T-5<l['top']<B+60]
            sysd['H']=H
            sysd['chars']=[t for t in txtchars if T-60<t[3]<B+60]
            syslist.append(sysd)
    return syslist
if __name__=='__main__':
    sl=build()
    for s in sl:
        if 'multirest' in s: print('multirest',s); continue
        print('SYS',s['page'],s['T'],[b['num'] for b in s['bars']],'curves',len(s['curves']))
        for c in sorted(s['curves'],key=lambda c:c['x0']):
            print('   ',round(c['x0'],1),round(c['x1'],1),round(c['top'],1),round(c['bottom'],1))
