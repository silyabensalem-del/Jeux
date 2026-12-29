# Liste des formes (chemins absolus -> locaux) à recréer comme éléments natifs Canva
import json, math, logos as l
from fontTools.svgLib.path import parse_path
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.boundsPen import BoundsPen
circ=lambda x,y,r:f'M{x-r} {y}A{r} {r} 0 0 1 {x+r} {y}A{r} {r} 0 0 1 {x-r} {y}Z'
def shape(d,color,t=(1,0,0,1,0,0)):
    rec=RecordingPen(); parse_path(d,TransformPen(rec,t)); b=BoundsPen(None); rec.replay(b); x0,y0,x1,y1=b.bounds
    s=SVGPathPen(None,ntos=lambda v:f'{v:.1f}'.rstrip('0').rstrip('.')); rec.replay(TransformPen(s,(1,0,0,1,-x0,-y0)))
    return [round(x0,1),round(y0,1),round(x1-x0,1),round(y1-y0,1),color,s.getCommands()]
def rr(x,y,w,h): r=h/2; return f'M{x+r} {y}H{x+w-r}A{r} {r} 0 0 1 {x+w-r} {y+h}H{x+r}A{r} {r} 0 0 1 {x+r} {y}Z'
PIC=circ(76.5,33.5,33.5)+'M0 35H31A45.5 45.5 0 0 0 122 35H153A76.5 76.5 0 0 1 0 35ZM0 193A76.5 76.5 0 0 1 153 193H122A45.5 45.5 0 0 0 31 193Z'
def pic(cx,top,h,c): k=h/193; return shape(PIC,c,(k,0,0,k,cx-76.5*k,top))
def bub(x,y,r,c,f): return shape(f'M{-f*r*.55} {r*.6}L{-f*r*.75} {r*1.5}L{f*r*.25} {r*.9}Z'+circ(0,0,r),c,(1,0,0,1,x,y))
def heart(x,y,k,c): return shape(l.HEART,c,(k,0,0,k,x,y))
def dots(x,y,r,c): return shape(''.join(circ(i*r*2.9,0,r) for i in(-1,0,1)),c,(1,0,0,1,x,y))
W='#ffffff'
p1=[[bub(560,265,92,l.P,-1),heart(560,265,1.15,l.R)],[bub(1290,250,92,l.Y,1),dots(1290,250,13,l.B)],'IMG',
 [shape('M250 880H1650C1650 1190 1440 1370 1200 1370H700C460 1370 250 1190 250 880Z',l.B),shape('M1590 924H1680A181 181 0 0 1 1680 1286H1420V1214H1680A109 109 0 0 0 1680 996H1590Z',l.B),pic(950,965,300,W)],[shape(rr(430,1396,1040,52),l.R)]]
smile='M-60 6A8.5 8.5 0 0 1 -45 2Q0 56 45 2A8.5 8.5 0 0 1 60 6Q0 88 -60 6Z'+circ(-38,-32,13)+circ(38,-32,13)
p2=[[shape('M560 860H1320V1080C1320 1250 1210 1350 1060 1350H820C670 1350 560 1250 560 1080Z',l.R),shape('M1270 917H1330A163 163 0 0 1 1330 1243H1200V1177H1330A97 97 0 0 0 1330 983H1270Z',l.R),pic(940,950,290,W)],
 [shape(rr(470,1378,940,54),l.B)],[bub(690,610,150,l.Y,-1),dots(690,610,21,l.B)],[bub(1215,575,160,l.G,1),heart(1215,575,1.9,W)],[bub(890,300,135,l.P,-1),shape(smile,l.B,(1,0,0,1,890,300))]]
p3=[]
for i,c in enumerate([l.R,l.O,l.Y,l.G,l.B,l.P]):
    a=math.radians(-90+i*60); x,y=1000+415*math.cos(a),790+415*math.sin(a); q=a+math.radians(40)
    p3.append([shape(circ(x,y,190),c),shape(rr(90,-20,78,40),W,(math.cos(q),math.sin(q),-math.sin(q),math.cos(q),x,y)),shape(circ(x,y,122),W),shape(circ(x,y,96),l.N),heart(x,y+6,1.35,W)])
p3.append([pic(1000,655,270,l.R)])
print(json.dumps([p1,p2,p3],separators=(',',':')))
