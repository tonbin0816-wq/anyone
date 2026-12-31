"""参考譜(300dpiラスタ)から二分音符の候補を集めて cands.pkl に保存し、目で選ぶための一覧画像 cand_tiles.png を作る。
使い方: python3 find_half_notes.py <参考譜から pdfimages -png で取った画像>...
次に fit_half_head.py の sel に、五線や符幹が穴に重なっていないきれいな候補の番号を入れて当てはめる。
(白い穴=面積45〜130px・横長の連結成分、の周りが黒い輪になっているものを探す)"""
import sys,pickle,numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
cands=[]
yy,xx=np.mgrid[-9:10,-14:15]; e=((xx/12.5)**2+(yy/8.2)**2)<=1
for fn in sys.argv[1:]:
    g=np.array(Image.open(fn).convert('L'),float)/255; im=g<0.5
    lab,n=ndi.label(~im)
    for i,sl in enumerate(ndi.find_objects(lab)):
        ar=(lab[sl]==i+1).sum(); h=sl[0].stop-sl[0].start; w=sl[1].stop-sl[1].start
        if 45<=ar<=130 and 5<=h<=13 and 9<=w<=18 and w>h:
            cy0,cx0=ndi.center_of_mass(lab[sl]==i+1); cy=sl[0].start+cy0; cx=sl[1].start+cx0
            iy,ix=int(round(cy)),int(round(cx)); win=im[iy-9:iy+10,ix-14:ix+15]
            if win.shape==(19,29) and win[e].mean()>0.55: cands.append((fn,iy,ix,cy,cx))
pickle.dump(cands,open('cands.pkl','wb'))
T=[];cache={}
for k,(fn,iy,ix,cy,cx) in enumerate(cands):
    im=cache.setdefault(fn,Image.open(fn).convert('L'))
    t=im.crop((ix-18,iy-12,ix+19,iy+13)).resize((148,100),Image.LANCZOS).convert('RGB')
    ImageDraw.Draw(t).text((2,2),str(k),fill=(255,0,0)); T.append(t)
cols=10; rows=(len(T)+cols-1)//cols; W=Image.new('RGB',(148*cols,100*rows),'white')
for k,t in enumerate(T): W.paste(t,((k%cols)*148,(k//cols)*100))
W.save('cand_tiles.png'); print(len(cands),'candidates -> cand_tiles.png')
