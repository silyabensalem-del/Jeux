# Génère les 3 pistes de logo (textes vectorisés, couleurs de la charte)
import re, math, json, os
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
H=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(H,'..','logos')
R,O,Y,B,G,P,N='#EF3F34','#F89410','#FFCB1F','#26408F','#36B995','#F597B8','#02091F'
F={w:TTFont(f'{H}/poppins-latin-{w}-normal.woff2') for w in (600,700)}
def text(s,x,y,size,w=700,fill=B,anchor='middle',track=0):
    f=F[w]; gs=f.getGlyphSet(); cm=f.getBestCmap(); k=size/f['head'].unitsPerEm; cur=0; d=[]
    for c in s:
        g=cm[ord(c)]; pen=SVGPathPen(gs); gs[g].draw(pen)
        d.append(f'<path transform="translate({cur:.1f} 0)" d="{pen.getCommands()}"/>'); cur+=gs[g].width+track/k
    cur-=track/k; ox=x-(cur*k/2 if anchor=='middle' else 0)
    return f'<g fill="{fill}" transform="translate({ox:.1f} {y}) scale({k:.5f} {-k:.5f})">'+''.join(d)+'</g>'
def picto(cx,top,h,fill):
    k=h/193
    return f'''<g fill="{fill}" transform="translate({cx-76.5*k:.2f} {top}) scale({k:.4f})"><circle cx="76.5" cy="33.5" r="33.5"/>
<path d="M0 35H31A45.5 45.5 0 0 0 122 35H153A76.5 76.5 0 0 1 0 35Z"/><path d="M0 193A76.5 76.5 0 0 1 153 193H122A45.5 45.5 0 0 0 31 193Z"/></g>'''
HEART='M0 34C-52 0-46-40-22-40C-9-40-2-31 0-24C2-31 9-40 22-40C46-40 52 0 0 34Z'
def bubble(x,y,r,fill,inner,flip=1):
    return f'<g transform="translate({x} {y})"><path fill="{fill}" d="M{flip*-r*.55:.1f} {r*.6:.1f}L{flip*-r*.75:.1f} {r*1.5:.1f}L{flip*r*.25:.1f} {r*.9:.1f}Z"/><circle r="{r}" fill="{fill}"/>{inner}</g>'
heart=lambda c,k:f'<path fill="{c}" transform="scale({k})" d="{HEART}"/>'
dots=lambda c,r:''.join(f'<circle cx="{i*r*2.9}" r="{r}" fill="{c}"/>' for i in(-1,0,1))
ill=re.sub(r'.*?<svg[^>]*>','',open(f'{H}/illustration_edlc.svg',encoding='utf8').read(),count=1,flags=re.S).rsplit('</svg>',1)[0]
ill=re.sub(r'<metadata.*?</metadata>','',ill,flags=re.S)
wrap=lambda b,vb='0 0 2000 2000':f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}">{b}</svg>'
# --- Piste 1 : la grande tasse partagée
cup=f'''<path d="M1590 960H1680A145 145 0 0 1 1680 1250H1420" fill="none" stroke="{B}" stroke-width="72"/>
<path fill="{B}" d="M250 880H1650C1650 1190 1440 1370 1200 1370H700C460 1370 250 1190 250 880Z"/>'''
saucer=f'<rect x="430" y="1396" width="1040" height="52" rx="26" fill="{R}"/>'
people=f'<g transform="translate(319 396) scale(.425)">{ill}</g>'
A=dict(people=f'<defs><clipPath id="rim"><rect x="0" y="0" width="2000" height="864"/></clipPath></defs><g clip-path="url(#rim)"><g id="people">{people}</g></g>',
 cup=f'<g id="cup">{cup}{picto(950,965,300,"#fff")}</g>', saucer=f'<g id="saucer">{saucer}</g>',
 b1=f'<g id="b1">{bubble(560,265,92,P,heart(R,1.15),-1)}</g>', b2=f'<g id="b2">{bubble(1290,250,92,Y,dots(B,13))}</g>',
 t1=f'<g id="t1">{text("Les Cafés",1000,1640,150,600)}</g>', t2=f'<g id="t2">{text("de Bienvenue",1000,1850,222,700)}</g>')
# --- Piste 2 : la vapeur devient conversation
cupB=f'''<path d="M1270 950H1330A130 130 0 0 1 1330 1210H1200" fill="none" stroke="{R}" stroke-width="66"/>
<path fill="{R}" d="M560 860H1320V1080C1320 1250 1210 1350 1060 1350H820C670 1350 560 1250 560 1080Z"/>
<rect x="470" y="1378" width="940" height="54" rx="27" fill="{B}"/>{picto(940,950,290,"#fff")}'''
steam=bubble(690,610,150,Y,dots(B,21),-1)+bubble(1215,575,160,G,heart('#fff',1.9))+bubble(890,300,135,P,f'<path d="M-52 8Q0 72 52 8" fill="none" stroke="{B}" stroke-width="17" stroke-linecap="round"/><circle cx="-38" cy="-32" r="13" fill="{B}"/><circle cx="38" cy="-32" r="13" fill="{B}"/>',-1)
BB=cupB+steam+A['t1']+A['t2']
# --- Piste 3 : la table ronde vue du dessus
def topcup(a,c,big=1):
    x,y=1000+415*math.cos(math.radians(a)),790+415*math.sin(math.radians(a))
    return f'<g transform="translate({x:.1f} {y:.1f})"><circle r="190" fill="{c}"/><g transform="rotate({a+40})"><rect x="90" y="-20" width="78" height="40" rx="20" fill="#fff"/></g><circle r="122" fill="#fff"/><circle r="96" fill="{N}"/><g transform="translate(0 6)">{heart("#fff",1.35)}</g></g>'
C=''.join(topcup(-90+i*60,c) for i,c in enumerate([R,O,Y,G,B,P]))+picto(1000,655,270,R)+A['t1']+A['t2']
order=['b1','b2','people','cup','saucer','t1','t2']
L={'piste1_grande-tasse':''.join(A[k] for k in order),'piste2_tasse-bulles':BB,'piste3_table-ronde':C}
os.makedirs(OUT,exist_ok=True)
for n,b in L.items(): open(f'{OUT}/{n}.svg','w').write(wrap(b))
if __name__=='__main__':
    lab=[('1','La grande tasse partagée'),('2','La vapeur devient conversation'),('3','La table ronde')]
    b=f'<rect width="6300" height="2700" fill="#fff"/>'
    for i,(n,c) in enumerate(L.items()):
        x=80+i*2080
        b+=f'<g transform="translate({x} 60)">{c}</g><circle cx="{x+1000}" cy="2170" r="62" fill="{B}"/>'+text(lab[i][0],x+1000,2196,74,700,'#fff')+text(lab[i][1],x+1000,2350,84,600,N)
        # test en petite taille
        b+=f'<g transform="translate({x+890} 2420) scale(.11)">{c}</g>'
    open(f'{H}/planche.svg','w').write(wrap(b,'0 0 6300 2700'))
    json.dump(dict(logo=wrap(L['piste1_grande-tasse']),tasse=wrap(cupB+steam),
      q1=wrap(text('Vous lancez',960,480,190,700,B)+text('votre activité ?',960,710,190,700,B),'0 0 1920 1080'),
      q2=wrap(text('Et si on prenait',0,480,130,700,'#fff','start')+text('un café ?',0,650,130,700,'#fff','start'),'0 0 1100 1080'),
      fin=wrap(text('Une fois par mois avec',0,100,62,600,B,'start')+text('Entrepreneurs',0,215,104,700,R,'start')+text('de la Cité',0,335,104,700,R,'start'),'0 0 850 380')),open(f'{H}/scenes.json','w'))
