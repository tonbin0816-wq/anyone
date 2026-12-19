import sys;sys.path.insert(0,'.')
src=open('build_glyphs.py').read().replace("run()\njson.dump(G,open('glyphs.json','w'))","")
exec(src)
UPS=T.UP
cand=[c for c in allc if 22<=c['w']<=27 and 69<=c['h']<=77 and c['a']>650]
print('flag cand',len(cand))
acc=None;n=0;sizes=[]
Hh=140*UPS;Ww=120*UPS
acc=np.zeros((Hh,Ww),np.float32)
anchor=(40*UPS,110*UPS)   # where stem end (x center, y end) is placed in acc
for c in cand:
    m=c['m'].copy();h,w=m.shape
    cols=m.sum(axis=0)
    stem=[x for x in range(w) if cols[x]>=0.55*h]
    if not stem: continue
    sx0,sx1=min(stem),max(stem)
    if sx1-sx0>6: continue
    scx=(sx0+sx1)/2+0.5
    rows=np.where(m[:,sx0:sx1+1].any(axis=1))[0]
    send=rows.max()+1
    fm=m.copy().astype(np.float32)
    fm[:24,:]=0                       # remove head
    fm[:max(0,send-12),sx0:sx1+1]=0    # remove stem (keep base overlap)
    g=(255-c['gray'].astype(np.float32))/255.0
    g=np.clip((g-0.15)/0.7,0,1)*cv2.dilate(fm.astype(np.uint8),np.ones((3,3),np.uint8))
    M=np.float32([[UPS,0,anchor[0]-scx*UPS],[0,UPS,anchor[1]-(send)*UPS]])
    # flag hangs above stem end for stem-down notes (stem end at bottom) -> put anchor near bottom
    acc+=cv2.warpAffine(g,M,(Ww,Hh),flags=cv2.INTER_CUBIC);n+=1
acc/=max(n,1)
print('instances',n)
# anchor at bottom: shift so flag extends upward: place anchor y near bottom of canvas
cv2.imwrite('g_flag_raw.png',255-(np.clip(acc,0,1)*255).astype(np.uint8))

import json
cont=T.potrace_paths(acc)
path=T.to_scheme(cont,anchor)
G=json.load(open('glyphs.json'))
G['flag_d']=dict(path=path)
json.dump(G,open('glyphs.json','w'))
print('flag path pts',len(path))
