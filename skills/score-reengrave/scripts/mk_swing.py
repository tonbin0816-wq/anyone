import cv2,numpy as np,sys
sys.path.insert(0,'.')
from tracelib import potrace_paths,to_scheme,scm
UP=6; SSPX=17.6
g=cv2.imread('/tmp/claude-0/s/993095746595/scratchpad/w/rp3-000.png',0)
Y0=130
r=g[Y0:250,870:1090].astype(np.float32)
bw=(r<128).astype(np.uint8)
# 偶数拍の8分2つにする: 付点と第2連桁(16分)を消す
bw[74:84,28:42]=0          # dot
bw[48:63,50:66]=0          # second (16th) beam stub
bw[62:72,64:66]=0          # ragged bit left of right stem
def part(x0,x1,y0=0,y1=120):
    m=np.zeros_like(bw); m[y0:y1,x0:x1]=bw[y0:y1,x0:x1]; return m
def trace(m):
    big=cv2.resize(m.astype(np.float32),None,fx=UP,fy=UP,interpolation=cv2.INTER_CUBIC)
    big=cv2.GaussianBlur(big,(0,0),UP*0.5)
    cont=potrace_paths((big>0.5).astype(np.float32),turd=20,alpha=1.1,opttol=0.4)
    return cont
OX=13*UP; OY=76*UP
def sc(cont): return to_scheme(cont,(OX,OY),scale=1.0/(SSPX*UP))
pair=part(0,72,0,100); eq=part(72,96,60,90); trip=part(96,200,0,100)
out=['% 見本(添付)の「♫=♩³♪」記号を取り出したもの (単位: 譜線間隔, 原点=左の音符の左端・符頭中心高さ)']
for name,m in (('p-sw-pair',pair),('p-sw-eq',eq),('p-sw-trip',trip)):
    out.append('#(define %s %s)'%(name,scm(sc(trace(m)))))
out.append('#(define sw-eq-x %.4f)'%((72+ (np.where(bw[60:90,72:96].any(axis=0))[0].min()) -13)/SSPX))
out.append('#(define sw-trip-x %.4f)'%((96+np.where(bw[0:100,96:200].any(axis=0))[0].min()-13)/SSPX))
open('/home/user/anyone/score/glyph_data2.ily','w').write('\n'.join(out)+'\n')
print(out[-2:], len(out[1]))
cv2.imwrite('/tmp/claude-0/s/993095746595/scratchpad/w/sw_clean.png',bw*255)
