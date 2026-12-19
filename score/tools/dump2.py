import sys
from ext2 import *
def beamcount(sx,tip,bm):
    n=0
    for b in bm:
        if b[2]>=0 and b[3]-b[2]<1.5: continue
        if b[4]=='c' and len(b[5])>5: continue
        if b[0]-0.6<=sx<=b[1]+0.6:
            # y at tip within
            if min(abs(b[2]-tip),abs(b[3]-tip))<=14 and (b[3]-b[2])<6.5: 
                n+=1
    return n
def dump(pageno,pdfpath=ORIG):
    res,H=extract(pdfpath,pageno)
    out=[]
    for d in res:
        T=d['top']; B=T+4*SS
        bls=[x for x,w in d['barlines']]
        edges=[0]+bls+[9999]
        # skip clef/key area: first bar starts after first note region
        items=[]
        for x,t,f,y in d['chars']:
            if not f.endswith('OpusStd'): 
                if f.endswith('OpusTextStd') and t=='3': items.append((x,'TUP3',0))
                continue
            st=(B-y)/(SS/2)
            if t in 'œ˙w':
                # stem
                sd=None
                for sx,top,bot in d['stems']:
                    if abs(sx-(x+0.2))<1.0 or abs(sx-(x+6.3))<1.0 or abs(sx-x-5.9)<1.2:
                        if abs(y-top)<4 or abs(y-bot)<4 or top<y<bot:
                            sd=(sx,top,bot);break
                if sd:
                    sx,top,bot=sd
                    up= abs(y-bot)<abs(y-top)  # head near bottom => stem up
                    tip= top if up else bot
                    bc=beamcount(sx,tip,d['beams'])
                    items.append((x,f'{pitch(round(st))}{"" if t=="œ" else "(h)"}{"^" if up else "v"}b{bc}',st))
                else: items.append((x,f'{pitch(round(st))}{"(h)" if t=="˙" else ""}w',st))
            elif t in '#nb': items.append((x,{'#':'♯','n':'♮','b':'♭'}[t],st))
            elif t=='Œ': items.append((x,'r4',0))
            elif t=='‰': items.append((x,'r8',0))
            elif t=='≈': items.append((x,'r16',0))
            elif t in 'Jj': items.append((x,'FLAG',0))
            elif t in '.': items.append((x,'dot',0))
            elif t=='Ó' or t=='ˆ': items.append((x,'r2',0))
        items.sort()
        # skip items before first note in first system (clef etc.)
        bars=[[] for _ in range(len(edges)-1)]
        for x,s,st in items:
            for i in range(len(edges)-1):
                if edges[i]<=x<edges[i+1]: bars[i].append((x,s)); break
        out.append((d,bars))
    return out
if __name__=='__main__':
    for p in (10,11):
        print('=== page',p+1)
        for d,bars in dump(p):
            print('-- system top',d['top'],'barlines',[b for b in d['barlines']])
            for i,b in enumerate(bars):
                print(i, ' '.join(f'{s}' for x,s in b if True))
