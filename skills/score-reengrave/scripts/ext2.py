import pdfplumber,sys,collections,json
ORIG='/root/.claude/uploads/d2bf4373-3a2c-587c-bb9e-8f6ad7a6a539/1621a540-Aux-Champs-Elysees-sax-quartet-.pdf'
NAMES=['C','D','E','F','G','A','B']
def pitch(step):
    d=step+2; return NAMES[d%7]+str(4+d//7)
SS=4.96
def systems(pg):
    hl=sorted(set(round(l['top'],2) for l in pg.lines if abs(l['y0']-l['y1'])<0.01 and l['x1']-l['x0']>300))
    tops=[]
    for y in hl:
        if not tops or y-tops[-1]>SS*4+1: tops.append(y)
    return tops
def extract(pdfpath,pageno):
    pg=pdfplumber.open(pdfpath).pages[pageno]; H=pg.height
    res=[]
    for T in systems(pg):
        B=T+4*SS
        sysd={'top':T,'bars':[]}
        # barlines
        bl=sorted(set((round(l['x0'],1),round(l['linewidth'],2)) for l in pg.lines if abs(l['x0']-l['x1'])<0.01 and abs(l['top']-T)<1.0 and abs((l['bottom']-l['top'])-4*SS)<1.0))
        sysd['barlines']=bl
        chars=[]
        for c in pg.chars:
            fn=c['fontname'].split('+')[-1]
            y=H-c['matrix'][5]
            if T-45<y<B+45 and (fn.startswith('Opus')):
                chars.append((c['x0'],c['text'],fn,y))
        # stems
        stems=[l for l in pg.lines if abs(l['x0']-l['x1'])<0.01 and abs(l['linewidth']-0.465)<0.01 and l['top']>T-60 and l['bottom']<B+60 and (l['bottom']-l['top'])<45 and (l['bottom']-l['top'])>8 and abs((l['bottom']-l['top'])-4*SS)>1.0]
        sysd['stems']=[(l['x0'],l['top'],l['bottom']) for l in stems]
        # beams
        bm=[]
        for r in pg.rects:
            if T-60<r['top'] and r['bottom']<B+60 and r['width']>3 and r['height']<4:
                bm.append((r['x0'],r['x1'],r['top'],r['bottom'],'r'))
        for cv in pg.curves:
            if cv.get('fill') and T-60<cv['top'] and cv['bottom']<B+60:
                bm.append((cv['x0'],cv['x1'],cv['top'],cv['bottom'],'c',[(round(p[0],1),round(p[1],1)) for p in cv['pts']]))
        sysd['beams']=bm
        sysd['chars']=sorted(chars)
        res.append(sysd)
    return res,H
if __name__=='__main__':
    p=int(sys.argv[1]); s=int(sys.argv[2])
    res,H=extract(ORIG,p)
    d=res[s]; T=d['top']; B=T+4*SS
    print('top',T,'barlines',d['barlines'])
    for x,t,f,y in d['chars']:
        st=(B-y)/(SS/2)
        print(f'{x:7.2f} {t!r} {f[-12:]:12} y={y:7.2f} step={st:6.2f} {pitch(round(st)) if t in "œ˙" else ""}')
    print('stems',[(round(a,1),round(b,1),round(c,1)) for a,b,c in d['stems']])
    for b in d['beams']: print('beam',b[:5], b[5] if len(b)>5 else '')
