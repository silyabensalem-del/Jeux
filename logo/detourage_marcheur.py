import numpy as np, cv2, os
D=os.path.dirname(os.path.abspath(__file__))
from scipy import ndimage as nd
from PIL import Image, ImageDraw
src=np.array(Image.open(os.path.join(D,'logo-original.png')).convert('RGB')).astype(float)
im=src.astype(int); H,W,_=im.shape
def dist(c): return np.sqrt(((im-np.array(c))**2).sum(-1))
def poly(pts):
    m=Image.new('L',(W,H),0); ImageDraw.Draw(m).polygon(pts,fill=1); return np.array(m).astype(bool)
dn,dm=dist((15,25,86)),dist((32,57,105))
navy=(dn<40)&(dn<dm)
red=(dist((214,37,38))<70)|(dist((178,43,59))<45)
orng=dist((232,150,44))<50
core=(navy|red|orng)
box=np.zeros((H,W),bool); box[265:925,355:880]=True
core&=box
core[:380,:595]&=~navy[:380,:595]
core=nd.binary_closing(core,iterations=3)
lab,n=nd.label(core); sizes=nd.sum(core,lab,range(1,n+1)); m=lab==(np.argmax(sizes)+1)
head=poly([(598,312),(612,290),(640,280),(668,284),(690,296),(706,312),(712,332),(706,350),(696,370),(680,388),(665,402),(610,402),(605,380),(596,356),(598,336)])
hand=poly([(783,585),(800,578),(822,592),(842,612),(840,620),(828,624),(842,640),(836,648),(820,648),(808,650),(800,656),(790,652),(782,636),(776,615)])
green=(dist((61,145,116))<60)|(dist((90,170,140))<50)
yel=dist((229,186,96))<55
m|=head&~green; m|=hand&~yel
m=nd.binary_fill_holes(m)
m=nd.binary_opening(m,iterations=1)
# recolor
out=src.copy()
def recolor(cls,base,target):
    r=src[cls]/np.array(base,float); out[cls]=np.clip(r*np.array(target,float),0,255)
hair=head&(dist((15,25,86))<60)&(np.arange(H)[:,None]<350)
navycls=m&(dist((15,25,86))<70)&~hair
recolor(navycls,(15,25,86),(38,64,143))
recolor(m&(dist((214,37,38))<80),(214,37,38),(239,63,52))
recolor(m&(dist((232,150,44))<60),(232,150,44),(248,148,16))
recolor(hair,(15,25,86),(18,24,56))
# alpha with feather + white halo
alpha=cv2.GaussianBlur(m.astype(np.float32),(0,0),0.8)
halo=cv2.GaussianBlur(nd.binary_dilation(m,iterations=7).astype(np.float32),(0,0),1.2)
rgb=out*alpha[...,None]+255*(1-alpha[...,None])
A=np.maximum(alpha,halo)
ys,xs=np.where(halo>0.01); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
rgba=np.dstack([rgb,A*255]).astype(np.uint8)[y0:y1,x0:x1]
Image.fromarray(rgba,'RGBA').save(os.path.join(D,'marcheur.png'))
print(x0,y0,x1-x0,y1-y0)
