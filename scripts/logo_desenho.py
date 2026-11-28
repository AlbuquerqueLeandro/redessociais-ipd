"""Desenho vetorial da logo do IPD (geometria medida da logo oficial, fontes Montserrat).
Gera brand/logo-mascara.png; depois rode scripts/logo.py para as cores de cada paleta."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
V=str(ROOT/'brand'/'fonts'/'Montserrat-VF.ttf')
K=10  # supersample over original px
def font(w,cap):
    lo,hi=5,3000
    while lo<hi:
        m=(lo+hi+1)//2; F=ImageFont.truetype(V,m); F.set_variation_by_name(w)
        b=F.getbbox('H'); 
        if b[3]-b[1]<=cap: lo=m
        else: hi=m-1
    F=ImageFont.truetype(V,lo); F.set_variation_by_name(w); return F
def glyph(ch,F):
    b=F.getbbox(ch); im=Image.new('L',(b[2]-b[0]+4,b[3]-b[1]+4)); ImageDraw.Draw(im).text((2-b[0],2-b[1]),ch,font=F,fill=255)
    return im.crop(im.getbbox())
W,H=1080*K,170*K
OX,OY=60,232   # original coords offset
def X(x): return int(round((x-OX)*K))
def Y(y): return int(round((y-OY)*K))
prim=Image.new('L',(W,H)); acc=Image.new('L',(W,H))
CAP=140
FB=font('Bold',CAP*K)
# I P D: geometria limpa medida da logo original (px da imagem original)
yy,xx=np.mgrid[0:H,0:W].astype(float)
ox=xx/K+OX; oy_=yy/K+OY   # coords originais
def cov(sd): return np.clip(0.5-sd*K,0,1)   # sd em px originais (negativo = dentro)
def rect(x0,y0,x1,y1,px,py): return np.maximum.reduce([x0-px,px-x1,y0-py,py-y1])
def circ(cx,cy,r,px,py): return np.hypot(px-cx,py-cy)-r
def U(*a): return np.minimum.reduce(a)
def I_(*a): return np.maximum.reduce(a)
TOP,BOT=246,386; S=34
# I
sdI=rect(81,TOP,81+S,BOT,ox,oy_)
# D: haste + semicirculo externo R70 centro (x0+64, meio), contraforma R36
dx0=264; cyD=(TOP+BOT)/2; cxD=dx0+64
outerD=U(rect(dx0,TOP,cxD+1,BOT,ox,oy_), I_(circ(cxD,cyD,70,ox,oy_), cxD-1-ox))
innerD=U(rect(dx0+S,cyD-36,cxD+1,cyD+36,ox,oy_), I_(circ(cxD,cyD,36,ox,oy_), cxD-1-ox))
sdD=I_(outerD,-innerD)
# P: haste + bojo (externo R45, contraforma R13, concentricos)
px0=135; cxP=px0+74; cyP=TOP+46
outerP=U(rect(px0,TOP,px0+S,BOT,ox,oy_), rect(px0,TOP,cxP+1,TOP+92,ox,oy_), I_(circ(cxP,cyP,46,ox,oy_), cxP-1-ox))
innerP=U(rect(px0+S,cyP-13,cxP+1,cyP+13,ox,oy_), I_(circ(cxP,cyP,13,ox,oy_), cxP-1-ox))
sdP=I_(outerP,-innerP)
# corte do P: parte inferior em destaque com canto arredondado, fresta e diagonal
lx,ly=ox-px0,oy_-TOP
ccx,ccy,cr,gap=S,(cyP-TOP)+13+35.5,35.5,9.5
yt=ccy-cr
Kq=U(I_(yt-ly, ccx-lx), circ(ccx,ccy,cr,lx,ly), I_(ccy-ly, lx-ccx))   # regiao "gancho" (sd)
d0=np.array([ccx,yt]); d1=np.array([ccx+0.7*(92-yt),92.0]); dv=d1-d0; nrm=np.array([dv[1],-dv[0]])/np.hypot(*dv)
sdiag=(lx-d0[0])*nrm[0]+(ly-d0[1])*nrm[1]   # >0 = lado direito (branco)
cyanSD=I_(sdP,Kq,sdiag)
gapSD=I_(U(circ(ccx,ccy,cr+gap,lx,ly), ccy-ly), lx-ccx)   # fresta: quarto de anel acima do gancho
whiteP=I_(sdP,-gapSD,-cyanSD)
whiteSD=U(sdI,sdD,whiteP)
prim=Image.fromarray((cov(whiteSD)*255).astype('uint8'))
acc=Image.fromarray((cov(cyanSD)*255).astype('uint8'))
# barra vertical
d=ImageDraw.Draw(prim); da=ImageDraw.Draw(acc)
bx0,bx1=426,435; by0,by1=242,390
da.rectangle([X(bx0),Y(by0),X(bx1),Y(by1)],fill=255)   # barra de uma cor só (cor de destaque)
# text
TX0,TX1=469,1119
def draw_line(text,F,cap_top,x0,x1=None,spacing=0,layer=prim,parts=None,center=False):
    # parts: list of (text,layer)
    parts=parts or [(text,layer)]
    tot=sum(sum(F.getlength(c) for c in t) for t,_ in parts)+spacing*(sum(len(t) for t,_ in parts)-1)
    if x1 is not None and not center:
        # stretch letter spacing to fill exactly x0..x1 measured on ink
        pass
    oy=F.getbbox('H')[1]
    x=X(x0) if not center else (X(x0)+X(x1))/2-tot/2
    for t,lay in parts:
        dd=ImageDraw.Draw(lay)
        for c in t:
            dd.text((x,Y(cap_top)-oy),c,font=F,fill=255); x+=F.getlength(c)+spacing
    return x
def ink_w(text,F,sp):
    im=Image.new('L',(int(F.getlength(text)+sp*len(text)+200),F.size*2)); dd=ImageDraw.Draw(im); x=10
    for c in text: dd.text((x,10),c,font=F,fill=255); x+=F.getlength(c)+sp
    b=im.getbbox(); return b[2]-b[0], b[0]-10
# PODER & DIREÇÃO: ExtraBold cap45, fit width 469..1119 by tracking
F2=font('ExtraBold',45*K)
t2='PODER & DIREÇÃO'
lo,hi=-50.0,200.0
for _ in range(40):
    m=(lo+hi)/2; wv,_o=ink_w(t2,F2,m)
    if wv>(TX1-TX0)*K: hi=m
    else: lo=m
sp2=lo; wv,o2=ink_w(t2,F2,sp2)
oy=F2.getbbox('H')[1]; x=X(TX0)-o2
for c in t2:
    lay=acc if c=='&' else prim
    ImageDraw.Draw(lay).text((x,Y(287)-oy),c,font=F2,fill=255); x+=F2.getlength(c)+sp2
#print('sp2',sp2/K)
# INSTITUTO: ExtraBold cap27, span 470..1051
F1=font('ExtraBold',27*K); t1='INSTITUTO'
lo,hi=0.0,800.0
for _ in range(40):
    m=(lo+hi)/2; wv,_o=ink_w(t1,F1,m)
    if wv>(817-470)*K: hi=m
    else: lo=m
wv,o1=ink_w(t1,F1,lo); x=X(470)-o1; oy=F1.getbbox('H')[1]
for c in t1: ImageDraw.Draw(prim).text((x,Y(246)-oy),c,font=F1,fill=255); x+=F1.getlength(c)+lo
# TREINAMENTO line: SemiBold cap17, centered on block, between rules
F3=font('SemiBold',17*K); t3='TREINAMENTO & DESENVOLVIMENTO'
sp3=0.96*K; wv,o3=ink_w(t3,F3,sp3)
#print('t3 width',wv/K,'orig ~',1043-544)
cxm=X((TX0+TX1)/2); x=cxm-wv/2-o3; oy=F3.getbbox('H')[1]
for c in t3: ImageDraw.Draw(acc).text((x,Y(360)-oy),c,font=F3,fill=255); x+=F3.getlength(c)+sp3
gapr=14*K; ly0,ly1=Y(366.5),Y(372.5)
lx_a=cxm-wv/2-gapr; lx_b=cxm+wv/2+gapr
da.rounded_rectangle([X(TX0),ly0,lx_a,ly1],radius=(ly1-ly0)//2,fill=255)
da.rounded_rectangle([lx_b,ly0,X(TX1),ly1],radius=(ly1-ly0)//2,fill=255)
p=np.asarray(prim).astype(float); a=np.asarray(acc).astype(float)
T=np.clip(p+a,0,255); f=np.where(T>0,a/np.maximum(T,1)*255,0)
im=Image.fromarray(np.dstack([f,f,f,T]).astype('uint8'),'RGBA'); im=im.crop(im.getbbox())
im=im.resize((round(im.width/5),round(im.height/5)),Image.LANCZOS)
im.save(ROOT/'brand'/'logo-mascara.png'); print('mascara',im.size)
