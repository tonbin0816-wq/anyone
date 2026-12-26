import cv2,numpy as np
def remove_staff_inpaint(gray):
    h,w=gray.shape
    b=(gray<140)
    rows=np.where(b[:,int(w*.12):int(w*.9)].mean(axis=1)>0.5)[0]
    groups=[]
    for y in rows:
        if groups and y-groups[-1][-1]<=1: groups[-1].append(y)
        else: groups.append([y])
    mask=np.zeros_like(gray)
    for g in groups:
        mask[max(0,g[0]-1):g[-1]+2,:]=255
    # only inpaint across staff extent (full width ok)
    res=cv2.inpaint(gray,mask,3,cv2.INPAINT_TELEA)
    return res,groups
if __name__=='__main__':
    g=cv2.imread('/tmp/claude-0/s/993095746595/scratchpad/w/ref1-1.png',0)
    res,groups=remove_staff_inpaint(g)
    cv2.imwrite('ref_inp.png',res)
    cv2.imwrite('c2.png',cv2.resize(res[520:690,250:420],None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC))
