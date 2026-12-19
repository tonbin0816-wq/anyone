import json,math
G=json.load(open('glyphs.json'))
def tr(path,dx,dy):
    out=[];i=0;cmdlen={'moveto':2,'lineto':2,'curveto':6,'closepath':0}
    while i<len(path):
        c=path[i];out.append(c);i+=1
        n=cmdlen[c]
        for k in range(n):
            out.append(round(path[i+k]+(dx if k%2==0 else dy),4))
        i+=n
    return out
def scm(p): return "'("+" ".join(str(x) for x in p)+")"
# ---- ellipse notehead (measured from 809 filled heads in the reference) ----
a,b,th=0.723,0.522,math.radians(35)
hw=math.sqrt((a*math.cos(th))**2+(b*math.sin(th))**2)
def ell(cx,cy,a,b,th):
    K=0.5523
    pts=[]
    def R(x,y): return (cx+x*math.cos(th)-y*math.sin(th), cy+x*math.sin(th)+y*math.cos(th))
    P=[R(a,0),R(a,b*K),R(a*K,b),R(0,b),R(-a*K,b),R(-a,b*K),R(-a,0),R(-a,-b*K),R(-a*K,-b),R(0,-b),R(a*K,-b),R(a,-b*K),R(a,0)]
    path=['moveto',round(P[0][0],4),round(P[0][1],4)]
    for k in range(4):
        for j in (1,2,3):
            pass
        q=P[1+3*k:4+3*k]
        path+=['curveto']+[round(v,4) for pt in q for v in pt]
    path+=['closepath']
    return path
head=ell(hw,0,a,b,th)
f_off=(G['dyn_m']['width']-0.10, -0.11)
m=G['dyn_m'];f=G['dyn_f']
# dynamics are stored with x=0 at left edge, y=0 at glyph centre
mf_path=m['path']+tr(f['path'],f_off[0],f_off[1]) if False else None
lines=[]
lines.append('% generated from reference glyph tracing (units: staff-spaces)')
def defp(name,path): lines.append(f"#(define {name} {scm(path)})")
defp('p-head',head)
defp('p-qrest',G['qrest']['path']); defp('p-erest',G['erest']['path'])
defp('p-sharp',G['sharp']['path']); defp('p-natural',G['natural']['path'])
defp('p-clef',G['clef']['path'])
for k in ('f','p','mp','ff','m'): defp('p-dyn-'+k,G['dyn_'+k]['path'])
# mf composite (m + f)
mfp=m['path']+tr(f['path'],m['width']-0.10,-0.11)
defp('p-dyn-mf',mfp)
def flipy(path):
    out=[];i=0;cmdlen={'moveto':2,'lineto':2,'curveto':6,'closepath':0}
    while i<len(path):
        c=path[i];out.append(c);i+=1
        n=cmdlen[c]
        for k in range(n):
            v=path[i+k]; out.append(-v if k%2==1 else v)
        i+=n
    return out
fd=G['flag_d']['path']
defp('p-flag-d',fd); defp('p-flag-u',flipy(fd))
lines.append(f"#(define head-halfwidth {round(hw,4)})")
lines.append(f"#(define sharp-width {round(G['sharp']['width'],4)})")
lines.append(f"#(define natural-width {round(G['natural']['width'],4)})")
open('glyph_data.ily','w').write("\n".join(lines)+"\n")
print('ok',len(lines),'head half width',hw)
