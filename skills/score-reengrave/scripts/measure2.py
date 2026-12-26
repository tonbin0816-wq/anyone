import pdfplumber,sys
pdf=pdfplumber.open(sys.argv[1])
for pn,pg in enumerate(pdf.pages):
    ys=sorted(set(round(l['top'],2) for l in pg.lines if abs(l['y0']-l['y1'])<0.01 and l['x1']-l['x0']>300))
    ys=[l for l in ys]
    tops=[y for i,y in enumerate(ys) if i%5==0] if len(ys)%5==0 else ys
    print('page',pn+1,len(ys),[round(t,1) for t in tops])
    # right edge
    L=[l for l in pg.lines if abs(l['y0']-l['y1'])<0.01 and l['x1']-l['x0']>300]
    print(' x range',round(min(l['x0'] for l in L),1),round(max(l['x1'] for l in L),1))
