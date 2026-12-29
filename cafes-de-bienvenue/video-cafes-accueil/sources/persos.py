# Sépare les 6 personnages de l'illustration pour les animer un par un
import sys,numpy as np
from PIL import Image
from scipy import ndimage as nd
a=np.array(Image.open(sys.argv[1]).convert('RGBA')).astype(int)[:1101]
cols=dict(bleu=(36,63,142),jaune=(254,202,35),vert=(0,185,149),orange=(247,147,29),rose=(254,149,181),rouge=(237,59,50))
names=list(cols); C=np.array([cols[n] for n in names]); d=((a[...,None,:3]-C)**2).sum(-1); lab=d.argmin(-1); ok=(d.min(-1)<900)&(a[...,3]>250)
idx=nd.distance_transform_edt(~ok,return_distances=False,return_indices=True); L=lab[tuple(idx)]
dark=a[...,:3].sum(-1)<200
for n,(x0,y0,x1,y1) in dict(jaune=(296,118,404,262),vert=(440,40,612,212),rose=(984,30,1086,192),rouge=(1188,0,1290,136),bleu=(155,60,310,212)).items():
    m=np.zeros_like(dark); m[2*y0:2*y1,2*x0:2*x1]=1; L[m&dark&(a[...,3]>0)]=names.index(n) if n!='bleu' else L[m&dark&(a[...,3]>0)]
# pixels isolés : rattachés (et recolorés) au personnage voisin
vis=a[...,3]>0; big=np.zeros_like(vis)
for i in range(6):
    q,_=nd.label((L==i)&vis); z=np.bincount(q.ravel()); big|=(q>0)&(z[q]>6000)
I=nd.distance_transform_edt(~big,return_distances=False,return_indices=True); small=vis&~big; L=np.where(small,L[tuple(I)],L)
rc=small&~dark; a[rc,:3]=C[L[rc]]
# œil gauche du personnage vert (absent de l'illustration d'origine) : copie de l'œil droit
a[304-9:304+9,1023-8:1023+8]=a[276-9:276+9,1100-8:1100+8].copy(); L[290:320,1010:1036]=names.index('vert')
for i,n in enumerate(names):
    o=a.copy(); o[L!=i]=0; Image.fromarray(o.astype('uint8')).save(f'perso_{n}.png')
