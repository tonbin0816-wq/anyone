"""スコア(原譜の1〜8ページ)の各五線が、パート譜と同じ内容か照合し、さらに作成したスコアPDFが原譜のスコアと一致するか調べる。
使い方: PART=alto1 python3 verify_score.py [作成スコアstd.pdf]
"""
import sys,collections
sys.path.insert(0,'/home/user/anyone/score/tools')
import gen_part as G
from dump3 import run
from model2 import uniq
from cfg import PART
ORDER=['alto1','alto2','tenor','bari']; K=ORDER.index(PART)
SS=4.96
# --- 1. パート譜の要素 ---
sysP,elP,barsP,slP,dynP,hairP,accP=G.main()
mrbars=set()
for b in barsP:
    if 'mrest' in b:
        for k in range(b['mrest']): mrbars.add(b['num']+k)
# --- 2. 原譜スコアの該当五線 ---
import pdfplumber, json
def build_score(k):
    syslist=[]; gi=0
    starts=G.SCORE_STARTS
    for p in range(8):
        o,pg=run(p,cover=True); H=pg.height
        cur=uniq(pg.curves,0.3100312536)
        txtchars=[(c['x0'],c['text'],c['fontname'].split('+')[-1],H-c['matrix'][5]) for c in pg.chars]
        hair=[l for l in pg.lines if abs(l['linewidth']-0.62)<0.01 and abs(l['x0']-l['x1'])>5 and abs(l['y0']-l['y1'])>0.3]
        left=min(l['x0'] for l in pg.lines if abs(l['y0']-l['y1'])<0.01 and l['x1']-l['x0']>300)
        for si,(T,edges,ev,txt) in enumerate(o):
            sysidx=gi//4 if False else None
            gi+=1
            if (gi-1)%4!=k: continue
            sn=(gi-1)//4
            B=T+4*SS
            sysd=dict(T=T,page=p,pidx=p,edges=edges,bars=[],page_sys=si,left=left)
            groups=collections.defaultdict(list)
            for e in ev:
                i=sum(1 for b in edges if b<=e[0]); groups[i].append(e)
            for i in range(len(edges)):
                sysd['bars'].append(dict(num=starts[sn]+i,ev=sorted(groups.get(i,[]),key=lambda e:e[0])))
            sysd['curves']=[c for c in cur if T-16<(c['top']+c['bottom'])/2<B+14 and c['top']>T-30 and c['bottom']<B+25]
            sysd['txt']=txt
            sysd['hair']=[l for l in hair if B-2<l['top']<B+16]
            sysd['H']=H; sysd['pg']=pg
            sysd['chars']=[t for t in txtchars if T-16<t[3]<B+15]
            syslist.append(sysd)
    return syslist
G.build=lambda: build_score(K)
sysS,elS,barsS,slS,dynS,hairS,accS=G.main()
sysS_all=elS
elS=[e for e in elS if e['bar'] not in mrbars]
# index maps (part elem idx -> position), score elems filtered
def sig(e): return (e['kind'],e.get('step'),e.get('shown'),e['d'],e['n'],e['bar'])
a=[sig(e) for e in elP]; b=[sig(e) for e in elS]
print('要素数 パート',len(a),'スコア',len(b))
bad=0
for i,(x,y) in enumerate(zip(a,b)):
    if x!=y:
        bad+=1
        if bad<=15: print('  差',i,'パート',x,'スコア',y)
print('[原譜スコア vs 原譜パート] 要素 不一致:',bad if len(a)==len(b) else 'N/A')
def bypos(els,idxmap):
    cnt=collections.Counter(); out={}
    for e in els:
        out[e['idx']]=(e['bar'],cnt[e['bar']]); cnt[e['bar']]+=1
    return out
pp=bypos(elP,None); ps=bypos([e for e in elS],None)
def norm_sl(sl,pos): return sorted((pos[q['s']],pos[q['e']],q['side'],q['tie']) for q in sl if q['s'] in pos and q['e'] in pos)
ns,np_=norm_sl(slS,ps),norm_sl(slP,pp)
print('スラー/タイ パート',len(np_),'スコア',len(ns),'一致' if ns==np_ else '不一致')
if ns!=np_:
    c1=collections.Counter(np_);c2=collections.Counter(ns)
    for k in (c1-c2): print('  パートのみ',k)
    for k in (c2-c1): print('  スコアのみ',k)
def norm_dyn(dyn,els,pos):
    idx={e['idx']:e for e in els}
    return sorted((pos[i][0],pos[i][1],t,side) for i,v in dyn.items() if i in pos for t,side in v)
print('強弱記号 パート',len(norm_dyn(dynP,elP,pp)),'スコア',len(norm_dyn(dynS,elS,ps)),'一致' if norm_dyn(dynP,elP,pp)==norm_dyn(dynS,elS,ps) else '不一致')
def norm_acc(acc,pos): return sorted((pos[i][0],pos[i][1],t) for i,v in acc.items() if i in pos for t in v)
print('アクセント 一致' if norm_acc(accP,pp)==norm_acc(accS,ps) else 'アクセント 不一致',len(norm_acc(accP,pp)),len(norm_acc(accS,ps)))
def tups(bars): 
    return sorted((b['num'],i,a,sz) for b in bars if 'tuplets' in b for i,a,_,sz,br in b['tuplets'])
tp=tups(barsP); ts=tups(barsS)
print('連符 パート',len(tp),'スコア',len(ts),'一致' if [(n,i,sz) for n,i,a,sz in tp]==[(n,i,sz) for n,i,a,sz in ts] else '不一致')
elSall={e['idx']:e for e in sysS_all}
hp=sorted((elP[a]['bar'],elP[b]['bar']) for a,b,_,_,_ in hairP); hs_=sorted((elSall[a]['bar'],elSall[b]['bar']) for a,b,_,_,_ in hairS)
print('ヘアピン パート',hp,'スコア',hs_,'一致' if hp==hs_ else '不一致')
