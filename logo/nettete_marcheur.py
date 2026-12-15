"""Rend le marcheur net : agrandissement x4 puis remise en aplats (palette réelle du dessin)."""
import numpy as np, cv2, os
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__))
im=np.array(Image.open(os.path.join(D,'marcheur.png')).convert('RGBA')).astype(np.float32)
S=4; H,W=im.shape[:2]
big=cv2.resize(im,(W*S,H*S),interpolation=cv2.INTER_CUBIC)
rgb,a=big[...,:3],big[...,3]/255
pal=np.array([[38,64,141],[31,54,116],[17,22,48],[253,253,253],[239,63,53],[109,26,33],[246,147,20]],np.float32)
lab=np.argmin(((rgb[...,None,:]-pal)**2).sum(-1),-1).astype(np.uint8)
lab=cv2.medianBlur(lab,5)
out=pal[lab]
al=np.clip((cv2.GaussianBlur(a,(0,0),1.5)-0.5)*5+0.5,0,1)
Image.fromarray(np.dstack([out,al*255]).astype(np.uint8),'RGBA').save(os.path.join(D,'marcheur-hd.png'))
