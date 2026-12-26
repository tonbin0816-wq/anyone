import cv2,numpy as np,json,sys
sys.path.insert(0,'.')
from tracelib import potrace_paths,to_scheme,scm
W='/tmp/claude-0/s/993095746595/scratchpad/w/'
B=json.load(open(W+'refboxes.json'))
names={2:'A',3:'B',4:'C',5:'D',6:'E',7:'G',8:'H',9:'I',10:'J',11:'K',12:'L',13:'M',14:'N',15:'O',16:'P',17:'R',18:'S',19:'T',20:'U',21:'W',22:'V',23:'X'}
items=[(names[k],B[k][0],B[k][2],B[k][1],B[k][3],B[k][4]) for k in names]   # letter,page,x,y,w,h
items+= [('F',2,216,455,60,59),('Q',4,1592,1351,60,59)]
UP=6; SS=17.6
res={}; dims=[]; ths=[]
for L,pg,x,y,w,h in items:
    g=cv2.imread(W+'rf-%d.png'%pg,0)
    # refine box bbox: search tight bbox of ring pixels near the nominal
    c=g[y-6:y+h+6,x-6:x+w+6]<140
    # ring thickness via mid row/col run
    mid=c[c.shape[0]//2]; 
    xs=np.where(c[:, :].sum(axis=0)>0.7*h)[0]; ys=np.where(c.sum(axis=1)>0.7*w)[0]
    if len(xs)<2 or len(ys)<2: print('skip',L); continue
    # left/right border columns
    l=xs[xs<c.shape[1]/2]; r=xs[xs>=c.shape[1]/2]; t=ys[ys<c.shape[0]/2]; b=ys[ys>=c.shape[0]/2]
    X0,X1=l.min(),r.max()+1; Y0,Y1=t.min(),b.max()+1
    def run(arr):
        k=0
        while k<len(arr) and arr[k]: k+=1
        return k
    rows=[Y0+int(h*f) for f in (0.2,0.35,0.65,0.8)]
    th=np.mean([run(c[ry,X0:]) for ry in rows]+[run(c[ry,:X1][::-1]) for ry in rows])
    dims.append((X1-X0,Y1-Y0)); ths.append(th)
    ins=int(round(th))+2
    letter=np.zeros_like(c,np.uint8); letter[Y0+ins:Y1-ins,X0+ins:X1-ins]=c[Y0+ins:Y1-ins,X0+ins:X1-ins]
    res[L]=(letter,(X0+X1)/2,(Y0+Y1)/2)
BW=float(np.mean([d[0] for d in dims])); BH=float(np.mean([d[1] for d in dims])); TH=float(np.mean(ths))
print('box',BW,BH,TH,len(res))
out=['% 見本の練習番号(枠+文字)。単位: 譜線間隔, 原点=枠の中心']
out.append('#(define reh-box-w %.4f)'%(BW/SS)); out.append('#(define reh-box-h %.4f)'%(BH/SS)); out.append('#(define reh-box-t %.4f)'%(TH/SS))
ent=[]
for L,(m,cx,cy) in sorted(res.items()):
    big=cv2.resize(m.astype(np.float32),None,fx=UP,fy=UP,interpolation=cv2.INTER_CUBIC)
    big=cv2.GaussianBlur(big,(0,0),UP*0.55)
    cont=potrace_paths((big>0.5).astype(np.float32),turd=30,alpha=1.1,opttol=0.4)
    p=to_scheme(cont,(cx*UP+UP/2,cy*UP+UP/2),scale=1.0/(SS*UP))
    ent.append('(cons "%s" %s)'%(L,scm(p)))
out.append('#(define reh-letters (list\n'+'\n'.join(ent)+'))')
open('/home/user/anyone/score/glyph_data3.ily','w').write('\n'.join(out)+'\n')
