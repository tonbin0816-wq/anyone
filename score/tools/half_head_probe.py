import cv2,numpy as np,glob,pickle
from nostaff2 import remove_staff_inpaint
files=sorted(glob.glob('../ref2/*.png'))
hal=[];rest16=[]
for f in files:
    g=cv2.imread(f,0)
    res,groups=remove_staff_inpaint(g)
    b=(res<150).astype(np.uint8)
    cnts,hier=cv2.findContours(b,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
    for i,c in enumerate(cnts):
        if hier[0][i][3]!=-1: continue
        x,y,w,h=cv2.boundingRect(c)
        if hier[0][i][2]==-1: continue
        if 20<=w<=34 and 14<=h<=26:   # hollow candidate (head w/o stem would be ~26x19)
            hal.append((f,x,y,w,h))
print(len(hal)); print(hal[:30])
