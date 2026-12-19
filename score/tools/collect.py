import cv2,numpy as np,glob,collections,pickle
from nostaff2 import remove_staff_inpaint
imgs=[f for f in sorted(glob.glob('im-*.png')+glob.glob('s2-*.png')) if cv2.imread(f,0).shape[0]>500]
allc=[]
for f in imgs:
    g=cv2.imread(f,0)
    res,groups=remove_staff_inpaint(g)
    b=(res<150).astype(np.uint8)
    lines=[ (gr[0]+gr[-1])/2 for gr in groups]
    n,lab,st,cen=cv2.connectedComponentsWithStats(b,connectivity=8)
    for i in range(1,n):
        x,y,w,h,a=st[i]
        if a<40 or w>130 or h>140: continue
        m=(lab[y:y+h,x:x+w]==i).astype(np.uint8)
        gray=res[y:y+h,x:x+w]
        allc.append(dict(lines=lines,f=f,x=x,y=y,w=w,h=h,a=a,m=m,gray=gray,c=(cen[i][0]-x,cen[i][1]-y)))
print(len(allc))
pickle.dump(allc,open('allc.pkl','wb'))
# natural candidates: h 40-56, w 9-16
cl=collections.Counter((c['w']//2,c['h']//3) for c in allc if 38<=c['h']<=58 and 8<=c['w']<=17)
print(cl.most_common(10))
