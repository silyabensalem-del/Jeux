const {chromium}=require('playwright'),fs=require('fs'),path=require('path');(async()=>{const d=__dirname,o=path.join(d,'..');const b=await chromium.launch();
const shot=async(svg,png,w,h,t)=>{const p=await b.newPage({viewport:{width:w,height:h}});await p.setContent('<style>body{margin:0}svg{display:block;width:100vw;height:100vh}</style>'+fs.readFileSync(svg,'utf8'));await p.screenshot({path:png,omitBackground:t});await p.close()};
for(const f of fs.readdirSync(o+'/logos').filter(f=>f.endsWith('.svg')))await shot(`${o}/logos/${f}`,`${o}/logos/${f.replace('.svg','.png')}`,2000,2000,true);
await shot(d+'/planche.svg',o+'/planche_3_pistes.png',2520,1080,false);await b.close()})()
