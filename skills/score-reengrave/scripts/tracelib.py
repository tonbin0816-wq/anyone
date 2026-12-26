import cv2,numpy as np,subprocess,re,os,tempfile
SS=17.75   # px per staff-space in the reference
UP=6
def avg_mask(instances,pad=6):
    """instances: list of dict(m=binary mask,gray=..,c=(cx,cy)). Align by centroid, upsample, average. Return (mean image, origin (cx,cy) in up px)"""
    maxw=max(i['w'] for i in instances)+2*pad; maxh=max(i['h'] for i in instances)+2*pad
    W=maxw*UP;H=maxh*UP
    acc=np.zeros((H,W),np.float32)
    for i in instances:
        g=(255-i['gray'].astype(np.float32))/255.0
        g=np.clip((g-0.15)/0.7,0,1)*cv2.dilate(i['m'],np.ones((3,3),np.uint8))
        cx,cy=i['c']
        M=np.float32([[UP,0,(W/2)-(cx+0.5)*UP],[0,UP,(H/2)-(cy+0.5)*UP]])
        acc+=cv2.warpAffine(g,M,(W,H),flags=cv2.INTER_CUBIC)
    acc/=len(instances)
    return acc
def potrace_paths(mask01,turd=40,alpha=1.1,opttol=0.4):
    """mask01: float array in [0,1]; threshold .5. returns list of contours each list of ('M',x,y)/('C',x1,y1,x2,y2,x,y)/('L',x,y) in px of mask coords (y down)"""
    bw=(mask01>0.5).astype(np.uint8)
    pbm=tempfile.mktemp(suffix='.pbm')
    h,w=bw.shape
    with open(pbm,'wb') as f:
        f.write(b'P4\n%d %d\n'%(w,h))
        rows=[]
        for y in range(h):
            bits=np.packbits(bw[y])
            f.write(bits.tobytes())
    out=tempfile.mktemp(suffix='.svg')
    subprocess.run(['potrace','-s','-t',str(turd),'-a',str(alpha),'-O',str(opttol),'-u','10','-o',out,pbm],check=True)
    svg=open(out).read()
    d=' '.join(re.findall(r' d="([^"]+)"',svg))
    tr=re.search(r'translate\(([-\d.]+),([-\d.]+)\) scale\(([-\d.]+),([-\d.]+)\)',svg)
    tx,ty,sx,sy=map(float,tr.groups())
    toks=re.findall(r'[MmLlCcZz]|-?\d+\.?\d*',d)
    segs=[];i=0;cx=cy=0;cmd=None;start=None
    def P(x,y): return (x*sx+tx, y*sy+ty)   # potrace: y flipped by scale; result in "px, y up from bottom" -> convert to y down
    cont=[]
    while i<len(toks):
        t=toks[i]
        if re.match(r'[A-Za-z]',t): cmd=t;i+=1
        if cmd in 'Mm':
            x,y=float(toks[i]),float(toks[i+1]);i+=2
            if cmd=='m': x+=cx;y+=cy
            cx,cy=x,y;start=(x,y);cont.append([('M',)+P(x,y)])
            cmd='l' if cmd=='m' else 'L'
        elif cmd in 'Ll':
            x,y=float(toks[i]),float(toks[i+1]);i+=2
            if cmd=='l': x+=cx;y+=cy
            cx,cy=x,y;cont[-1].append(('L',)+P(x,y))
        elif cmd in 'Cc':
            v=[float(t) for t in toks[i:i+6]];i+=6
            if cmd=='c': v=[v[0]+cx,v[1]+cy,v[2]+cx,v[3]+cy,v[4]+cx,v[5]+cy]
            cx,cy=v[4],v[5]
            cont[-1].append(('C',)+P(v[0],v[1])+P(v[2],v[3])+P(v[4],v[5]))
        elif cmd in 'Zz':
            cont[-1].append(('Z',));cx,cy=start
    # P returns y in image coords? potrace svg: transform translate(0,H*10)? scale(.1,-.1) => y_img = ty + sy*y  (sy negative) => image coords y-down already
    return cont
def to_scheme(cont,origin_xy,scale=1.0/(SS*UP),flip=True):
    """origin_xy in mask px (x right, y down). Output scheme path list in staff-spaces, y up."""
    ox,oy=origin_xy
    def X(x): return round((x-ox)*scale,4)
    def Y(y): return round(-(y-oy)*scale,4)
    out=[]
    for c in cont:
        for s in c:
            if s[0]=='M': out+=['moveto',X(s[1]),Y(s[2])]
            elif s[0]=='L': out+=['lineto',X(s[1]),Y(s[2])]
            elif s[0]=='C': out+=['curveto',X(s[1]),Y(s[2]),X(s[3]),Y(s[4]),X(s[5]),Y(s[6])]
            elif s[0]=='Z': out+=['closepath']
    return out
def scm(path):
    return "'("+" ".join(str(p) for p in path)+")"

def iou_align(a,b):
    """IoU of two instance masks aligned by centroid"""
    H=max(a['h'],b['h'])+10;W=max(a['w'],b['w'])+10
    def place(i):
        cv=np.zeros((H,W),np.uint8)
        ox=int(round(W/2-i['c'][0]-0.5));oy=int(round(H/2-i['c'][1]-0.5))
        y0=max(0,oy);x0=max(0,ox)
        h,w=i['m'].shape
        cv[y0:y0+h,x0:x0+w]=i['m'][:H-y0,:W-x0][:h,:w]
        return cv
    A=place(a);B=place(b)
    inter=(A&B).sum();uni=(A|B).sum()
    return inter/max(1,uni)
def cluster_like(allc,exemplar,thr=0.6):
    return [c for c in allc if abs(c['w']-exemplar['w'])<=4 and abs(c['h']-exemplar['h'])<=5 and iou_align(c,exemplar)>=thr]
