# Dessins vectoriels (SVG, couleurs modifiables dans Canva) : un fichier par élément + boites.json
import sys,os,re,json,subprocess,numpy as np,potrace
from PIL import Image
from scipy import ndimage as nd
here=os.path.dirname(os.path.abspath(__file__)); O=sys.argv[1]; os.makedirs(O,exist_ok=True); box={}
B,R,Or,Y,G,P,N='#26408F','#EF3F34','#F89410','#FFCB1F','#36B995','#F597B8','#02091F'
def trace(m,tol=.4):
    f=lambda p:f'{p.x:.1f} {p.y:.1f}'; s=''
    for c in potrace.Bitmap(~m).trace(turdsize=12,opttolerance=tol):
        s+='M'+f(c.start_point)+''.join(('L'+f(g.c)+'L'+f(g.end_point)) if g.is_corner else 'C'+f(g.c1)+' '+f(g.c2)+' '+f(g.end_point) for g in c.segments)+'Z'
    return s
def save(n,w,h,body,vb=None): open(f'{O}/{n}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{vb or f"0 0 {w} {h}"}">{body}</svg>')
path=lambda d,c:f'<path fill="{c}" fill-rule="evenodd" d="{d}"/>'
names=['bleu','jaune','vert','orange','rose','rouge']; col=dict(zip(names,[B,Y,'#00B995','#F7931D','#FE95B5','#ED3B32']))
im={n:np.array(Image.open(f'{here}/perso_{n}.png').convert('RGBA')).astype(int) for n in names}
al={n:im[n][...,3]>110 for n in names}
for i,n in enumerate(names):
    a,m=im[n],al[n]; later=np.zeros_like(m)
    for k in names[i+1:]: later|=al[k]
    body=m|(nd.binary_dilation(m,iterations=4)&later)          # recouvrement sous le voisin : pas de liseré
    dark=m&(a[...,:3].sum(-1)<230)
    ys,xs=np.where(body); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1; c=np.s_[y0:y1,x0:x1]
    save('perso_'+n,x1-x0,y1-y0,path(trace(body[c]),col[n])+path(trace(dark[c]),N)); box['perso_'+n]=[int(v) for v in(x0,y0,x1-x0,y1-y0)]
# conseillère : aplats de couleur
a=np.array(Image.open(f'{here}/conseillere.png').convert('RGBA')); m=a[...,3]>128
q=Image.fromarray(a[...,:3]).quantize(24,kmeans=3); pal=np.array(q.getpalette()[:72]).reshape(-1,3); L=np.array(q)
cnt=sorted(((int((L[m]==i).sum()),i) for i in range(24)),reverse=True); keep=[]
for z,i in cnt:
    if z>m.sum()*.004 and all(((pal[i]-pal[j])**2).sum()>2600 for j in keep): keep.append(i)
keep=keep[:4]
D=((a[...,None,:3].astype(int)-pal[keep])**2).sum(-1).argmin(-1); D=nd.median_filter(D,5)
print('conseillere',a.shape,['#%02x%02x%02x'%tuple(pal[i]) for i in keep])
s=path(trace(m),'#%02x%02x%02x'%tuple(pal[keep[0]]))+''.join(path(trace(nd.binary_dilation((D==k),iterations=1)&m),'#%02x%02x%02x'%tuple(pal[i])) for k,i in enumerate(keep) if k)
save('conseillere',a.shape[1],a.shape[0],s)
# éléments dessinés
v=open(f'{here}/video.html').read(); defs={k:re.search(rf'<g id={k}>(.*?)</g>\n',v,re.S).group(1) for k in('picto','tasse','chat')}
fix=lambda s:re.sub(r'=([^"\s>/]+)(?=[\s/>])',r'="\1"',s)
pic,chat=defs['picto'],fix(defs['chat'])
logoTasse=fix(defs['tasse']).replace('currentColor','#fff')
circ=lambda x,y,r,c:f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'
save('bulle_chat',284,366-10,f'<g transform="translate(-239 -862)"><path fill="{Y}" d="M465 1115L487 1217L365 1144Z"/>{circ(381,1004,142,Y)}{chat}</g>')
save('bulle_cafe',284,356,f'<g transform="translate(-1369 -839)"><path fill="{P}" d="M1427 1092L1405 1194L1527 1121Z"/>{circ(1511,981,142,P)}<g transform="translate(1440 935)">{logoTasse}</g></g>')
save('bulle_sourire',280,350,f'<g transform="translate(-460 -40)"><path fill="{P}" d="M520 250L500 390L640 290Z"/>{circ(600,180,140,P)}<path d="M548 190Q600 262 652 190" fill="none" stroke="{B}" stroke-width="17" stroke-linecap="round"/>{circ(562,148,13,B)}{circ(638,148,13,B)}</g>')
save('tasse',811,423,f'<g transform="translate(-65 -429)"><path d="M660 500H715A130 130 0 0 1 715 760H590" fill="none" stroke="{R}" stroke-width="62"/><path fill="{R}" d="M80 430H720V640C720 800 610 850 500 850H300C190 850 80 800 80 640Z"/></g>')
save('picto_blanc',153,193,f'<g fill="#ffffff">{pic}</g>')
save('calendrier',200,200,f'<rect x="20" y="34" width="160" height="146" rx="20" fill="#ffffff"/><path d="M20 78V54a20 20 0 0 1 20-20H160a20 20 0 0 1 20 20V78Z" fill="{B}"/><path d="M62 18V50M138 18V50" stroke="{B}" stroke-width="14" stroke-linecap="round"/>'+''.join(circ(50+i%4*33,100+i//4*28,8,'#F9C4D7') for i in range(1,12))+circ(50,100,16,R))
save('horloge',200,200,f'{circ(100,100,86,"#ffffff")}<path fill="{Y}" d="M100 100V20A80 80 0 1 1 20 100Z"/><circle cx="100" cy="100" r="86" fill="none" stroke="{B}" stroke-width="13"/><path d="M100 100H36" stroke="{B}" stroke-width="12" stroke-linecap="round"/>{circ(100,100,10,B)}')
save('ordinateur',200,200,f'<rect x="22" y="32" width="156" height="108" rx="14" fill="#ffffff" stroke="{B}" stroke-width="13"/><path d="M10 164H190" stroke="{B}" stroke-width="15" stroke-linecap="round"/><g fill="{R}" transform="translate(76 50) scale(.31 .37)">{pic}</g>')
# bustes de la visio, recadrés dans leur vignette
face=dict(bleu=(238,150),jaune=(355,205),vert=(530,135),orange=(815,95),rose=(1040,120),rouge=(1243,80)); k=1.25; w,h=430,290; Z=3
for n in names:
    fx,fy=face[n]; l=dict(orange=215,bleu=238).get(n,140); r=dict(orange=190,rouge=215).get(n,140)
    a=im[n].copy(); s=a.shape[1]/1485; a[:,:max(0,int((fx-l)*s))]=0; a[:,int((fx+r)*s):]=0
    t=Image.fromarray(a.astype('uint8')).resize((int(1485*k*Z),int(a.shape[0]/s*k*Z)),Image.LANCZOS)
    cv=Image.new('RGBA',(w*Z,h*Z)); cv.paste(t,(int((w/2-fx*k)*Z),int((h/2-fy*k-8)*Z))); a=np.array(cv).astype(int); m=a[...,3]>110
    yy,xx=np.mgrid[:h*Z,:w*Z]/Z; W=360 if n=='bleu' else 420; cx=w/2-(170 if n=='bleu' else 210)+W/2; cy=h/2+(95 if n=='bleu' else 100)+210
    sil=m|(((xx-cx)/(W/2))**2+((yy-cy)/210)**2<1); q=nd.label(sil)[0]; sil=q==np.bincount(q[sil]).argmax()
    dx=np.maximum(np.maximum(28-xx,xx-(w-28)),0); dy=np.maximum(np.maximum(28-yy,yy-(h-28)),0); sil&=dx**2+dy**2<=784
    dark=m&sil&(a[...,:3].sum(-1)<230); ys,xs=np.where(sil); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1; c=np.s_[y0:y1,x0:x1]
    save('visio_'+n,x1-x0,y1-y0,path(trace(sil[c]),col[n])+path(trace(dark[c]),N)); box['visio_'+n]=[round(float(u)/Z,2) for u in(x0,y0,x1-x0,y1-y0)]
json.dump(box,open(O+'/boites.json','w'))
