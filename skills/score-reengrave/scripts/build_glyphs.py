import sys; sys.path.insert(0,'/tmp/claude-0/s/993095746595/scratchpad/w/glyph')
import pickle,numpy as np,cv2,tracelib as T,json
allc=pickle.load(open('allc.pkl','rb'))
SS=T.SS;UP=T.UP
def staff_of(c):
    """return (mid line y, g line y, top, bottom) in image px for the staff the instance belongs to"""
    ly=np.array(c['lines']); cy=c['y']+c['c'][1]
    # group lines into staves of 5 (consecutive spacing ~SS)
    staves=[];cur=[ly[0]]
    for v in ly[1:]:
        if v-cur[-1]<SS*1.5: cur.append(v)
        else: staves.append(cur);cur=[v]
    staves.append(cur)
    best=min(staves,key=lambda s:abs((s[0]+s[-1])/2-cy))
    if len(best)!=5: return None
    return dict(top=best[0],g=best[3],mid=best[2],bot=best[4])
for _c in allc:
    _c['st']=staff_of(_c)
    _c['off']=((_c['y']+_c['c'][1]-_c['st']['mid'])/SS) if _c['st'] else None
def pick(pred,key=lambda c:c['a'],thr=0.62):
    cand=[c for c in allc if c['off'] is not None and pred(c)]
    ex=sorted(cand,key=key)[len(cand)//2]
    cl=T.cluster_like(allc,ex,thr)
    return cl,ex
def build(name,pred,origin='center',thr=0.62,key=lambda c:c['a'],ref='mid'):
    cl,ex=pick(pred,key,thr)
    mean=T.avg_mask(cl)
    cont=T.potrace_paths(mean)
    bw=mean>0.5
    ys,xs=np.where(bw)
    x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max()
    # vertical reference from instances
    offs=[]
    for c in cl:
        st=staff_of(c)
        if not st: continue
        cy=c['y']+c['c'][1]
        offs.append(0 if ref=='self' else cy-st[ref])
    off=np.median(offs) if offs else 0
    if ref=='self': off=0
    # centroid in mean image is at center (W/2,H/2)
    H,W=mean.shape
    cx0,cy0=W/2,H/2
    # origin: x at left edge of bbox, y at reference line => centroid sits `off` px below ref line
    oy=cy0-off*UP
    path=T.to_scheme(cont,(x0,oy))
    width=(x1-x0)/(SS*UP)
    top=-(y0-oy)/(SS*UP);bot=-(y1-oy)/(SS*UP)
    print(f'{name}: {len(cl)} inst, size {width:.2f}x{(y1-y0)/(SS*UP):.2f}ss, y extent {bot:.2f}..{top:.2f}ss rel {ref}, centroid off {off/SS:.2f}ss')
    return dict(path=path,width=width,ymin=bot,ymax=top,n=len(cl)),mean
G={}
def run():
    G['qrest'],m=build('qrest',lambda c:17<=c['w']<=23 and 54<=c['h']<=60 and abs(c['off'])<0.5)
    cv2.imwrite('g_qrest.png',255-(np.clip(m,0,1)*255).astype(np.uint8))
    G['sharp'],m=build('sharp',lambda c:17<=c['w']<=21 and 49<=c['h']<=55 and abs(c['off']+2)<0.25,ref='self')
    cv2.imwrite('g_sharp.png',255-(np.clip(m,0,1)*255).astype(np.uint8))
    G['clef'],m=build('clef',lambda c:44<=c['w']<=50 and 115<=c['h']<=127,ref='g',thr=0.5)
    cv2.imwrite('g_clef.png',255-(np.clip(m,0,1)*255).astype(np.uint8))
    G['erest'],m=build('erest',lambda c:19<=c['w']<=24 and 30<=c['h']<=36 and c['a']>150)
    cv2.imwrite('g_erest.png',255-(np.clip(m,0,1)*255).astype(np.uint8))
    G['comtime'],m=build('comtime',lambda c:28<=c['w']<=33 and 33<=c['h']<=37,thr=0.55)
    cv2.imwrite('g_comtime.png',255-(np.clip(m,0,1)*255).astype(np.uint8))
    G['natural'],m=build('natural',lambda c:11<=c['w']<=13 and 50<=c['h']<=53 and 270<c['a']<340,ref='self',thr=0.5)
    cv2.imwrite('g_natural.png',255-(np.clip(m,0,1)*255).astype(np.uint8))
    for nm,(w0,w1,h0,h1) in {'dyn_f':(33,37,41,44),'dyn_p':(29,32,32,35),'dyn_m':(27,32,17,22),'dyn_mp':(52,56,31,35),'dyn_ff':(49,53,41,45)}.items():
        G[nm],m=build(nm,lambda c,w0=w0,w1=w1,h0=h0,h1=h1:c['off']>3 and w0<=c['w']<=w1 and h0<=c['h']<=h1,ref='self',thr=0.45)
        cv2.imwrite('g_%s.png'%nm,255-(np.clip(m,0,1)*255).astype(np.uint8))

    cand=[c for c in allc if c['off'] and c['off']>3 and 50<=c['w']<=54 and 41<=c['h']<=45]
    mfl=[c for c in cand if sum(T.iou_align(c,o) for o in cand if o is not c)/max(1,len(cand)-1)<0.45]
    print('mf candidates',len(cand),len(mfl))
    if mfl:
        mean=T.avg_mask(mfl[:1]);cont=T.potrace_paths(mean);bw=mean>0.5;ys,xs=np.where(bw)
        H,W=mean.shape;x0=xs.min()
        G['dyn_mf']=dict(path=T.to_scheme(cont,(x0,H/2)),width=(xs.max()-x0)/(SS*UP),ymin=0,ymax=0,n=1)
        cv2.imwrite('g_dyn_mf.png',255-(np.clip(mean,0,1)*255).astype(np.uint8))

run()
json.dump(G,open('glyphs.json','w'))
