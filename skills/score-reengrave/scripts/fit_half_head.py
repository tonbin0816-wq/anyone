"""二分音符の頭を、参考のきれいな実物サンプルに二重の楕円(外側と穴)として当てはめる。
前提: find_half_notes.py で cands.pkl を作り、cand_tiles.png を見てきれいな番号を選ぶ。
結果(外側a,b,傾き / 穴a,b)を glyph_data.ily の p-half-outer / p-half-hole に反映する(単位=譜線間隔)。
"""
import numpy as np, pickle, math, random, sys
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
cands=pickle.load(open('cands.pkl','rb'))
ss=17.75; S=4
def target(k):
    fn,iy,ix,cy,cx=cands[k]
    g=np.array(Image.open(fn).convert('L'))<128
    W,H=45,33
    m=g[iy-16:iy+17,ix-22:ix+23].copy()
    # remove long horizontal runs (staff/ledger) and long vertical runs (stems): mark as ignore
    ign=np.zeros_like(m)
    for ax in (0,1):
        mm=m if ax==1 else m.T; ig=np.zeros_like(mm)
        for r in range(mm.shape[0]):
            row=mm[r]; c=0
            for x in range(len(row)+1):
                if x<len(row) and row[x]: c+=1
                else:
                    if c>=13: ig[r,x-c:x]=True
                    c=0
        ign|= ig if ax==1 else ig.T
    ign=ndi.binary_dilation(ign,iterations=1)
    return m,ign,(cy-iy+16,cx-ix+22)
def ellmask(cx,cy,a,b,th):
    W,H=45,33
    im=Image.new('L',(W*S,H*S),0); d=ImageDraw.Draw(im)
    t=np.linspace(0,2*math.pi,120); x=a*np.cos(t); y=b*np.sin(t)
    px=cx+x*math.cos(th)-y*math.sin(th); py=cy-(x*math.sin(th)+y*math.cos(th))
    d.polygon([(p*S,q*S) for p,q in zip(px,py)],fill=255)
    return np.array(im.resize((W,H),Image.BOX))>127
def model(p):
    cx,cy,a,b,th,dt,da,db,dx,dy=p
    o=ellmask(cx,cy,a,b,th); h=ellmask(cx+dx,cy+dy,a-da,b-db,th+dt)
    return o&~h
def fit(k,seed=0):
    m,ign,c=target(k); random.seed(seed)
    ok=~ign
    def sc(p):
        R=model(p); return ((R&m)&ok).sum()/(((R|m)&ok).sum()+1e-9)
    p=[c[1],c[0],13,7.5,math.radians(35),0,3,3,0,0]
    bv=sc(p)
    for it in range(1500):
        q=[x+random.gauss(0,s) for x,s in zip(p,[.5,.5,.4,.3,.04,.03,.3,.3,.3,.3])]
        if q[2]<q[3] or q[6]<0 or q[7]<0 or q[2]-q[6]<=0.5 or q[3]-q[7]<=0.3: continue
        v=sc(q)
        if v>bv: bv,p=v,q
    return bv,p,c
if __name__=='__main__':
    for k in (42,34,16,66,46,35):
        bv,p,c=fit(k)
        cx,cy,a,b,th,dt,da,db,dx,dy=p
        print(k,round(bv,3),'a,b(ss)',round(a/ss,3),round(b/ss,3),'deg',round(math.degrees(th),1),'inner a,b',round((a-da)/ss,3),round((b-db)/ss,3),'inner dtheta',round(math.degrees(dt),1),'shift',round(dx/ss,3),round(dy/ss,3))
