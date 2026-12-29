# Version importable dans Canva : textes vivants (Poppins), personnages en PNG, reste en vectoriel
import base64, logos as l, subprocess, os
H=l.H
open(f'{H}/personnages.svg','w').write(l.wrap(f'<g clip-path="url(#c)"><clipPath id="c"><rect width="2000" height="864"/></clipPath>{l.people}</g>','319 396 1262 468'))
js='''const {chromium}=require('playwright'),fs=require('fs');(async()=>{const H=process.argv[2],b=await chromium.launch();let p=await b.newPage({viewport:{width:2524,height:936}});
await p.setContent('<style>body{margin:0}svg{display:block;width:100vw}</style>'+fs.readFileSync(H+'/personnages.svg','utf8'));await p.screenshot({path:H+'/../logos/personnages.png',omitBackground:true});
p=await b.newPage();await p.goto('file://'+H+'/import_canva.html');await p.evaluate(()=>document.fonts.ready);await p.pdf({path:H+'/import_canva.pdf',width:'2000px',height:'2000px',printBackground:true});await b.close()})()'''
T='<text x="1000" y="1640" font-size="150" font-weight="600">Les Cafés</text><text x="1000" y="1850" font-size="222" font-weight="700">de Bienvenue</text>'
strip=lambda s:s.replace(l.A['t1'],'').replace(l.A['t2'],'')
A=l.A; one=A['b1']+A['b2']+'<image href="../logos/personnages.png" x="319" y="396" width="1262" height="468"/>'+A['cup']+A['saucer']
pages=[one,strip(l.BB),strip(l.C)]
open(f'{H}/import_canva.html','w').write('<!doctype html><meta charset="utf-8"><title>Les Cafés de Bienvenue – logos</title><style>'+''.join(f'@font-face{{font-family:Poppins;font-weight:{w};src:url(poppins-latin-{w}-normal.woff2)}}' for w in(600,700))+f'@page{{size:2000px 2000px;margin:0}}body{{margin:0}}svg{{display:block;width:2000px;height:2000px;break-after:page}}svg:last-child{{break-after:auto}}text{{font-family:Poppins;fill:{l.B};text-anchor:middle}}</style>'+''.join(l.wrap(p+T) for p in pages))
open(f'{H}/canva_pdf.js','w').write(js); subprocess.run(['node',f'{H}/canva_pdf.js',H],check=True)
