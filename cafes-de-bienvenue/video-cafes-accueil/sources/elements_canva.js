// Un clip transparent (webm) par élément animé, pour une vidéo Canva où tout est séparé
// node elements_canva.js <dossier de sortie>  ->  *.webm + boites.json
const {chromium}=require('playwright'),{spawn,execFileSync}=require('child_process'),fs=require('fs'),d=__dirname,o=process.argv[2],F=30;
// scène : [début dans video.html, durée, décalage, couleur d'où part le cercle]
const C=[[0,3,0,'#fff'],[3,3.6,0,'#fff'],[6.6,6,0,'#26408F'],[12,6,.4,null],[18,6,0,'#26408F'],[24,6,.4,null],[30,5.4,0,'#26408F'],[35.4,6,.3,null]];
const B={bleu:[356,678,263,402],jaune:[487,730,244,350],vert:[713,666,264,414],orange:[850,627,477,453],rose:[1080,656,222,424],rouge:[1296,627,261,453]};
const J=[];const add=(nom,sc,mode,fin,box)=>J.push({nom,sc,mode,fin,box});
C.forEach((c,i)=>add('s'+(i+1)+'_transition',i,['tr'],.8,[0,0,1920,1080]));
add('s2_tasse',1,['big',-1],1.3);add('s2_bulle_jaune',1,['big',0],99);add('s2_bulle_rose',1,['big',1],99);
Object.keys(B).forEach((n,i)=>add('s3_'+n,2,['pp',i],3,B[n]));add('s3_bulle_jaune',2,['lb',0],99);add('s3_bulle_rose',2,['lb',1],99);
[0,1,2].forEach(i=>{add('s4_carte'+(i+1),3,['carte',i],3.4);add('s4_icone'+(i+1),3,['icone',i],4)});
[0,1,2,3].forEach(i=>add('s5_ligne'+(i+1),4,['pill',i],1.6));add('s5_conseillere',4,['img'],1.6);
[0,1,2].forEach(i=>add('s6_case'+(i+1),5,['carte',i],3));
[0,1,2,3,4,5].forEach(i=>add('s7_visio'+(i+1),6,['tile',i],99));add('s8_logo_edlc',7,['img'],3.4);
(async()=>{execFileSync('python3',[d+'/musique.py','42',o+'/m.wav']);const deb=C.map((c,i)=>C.slice(0,i).reduce((s,x)=>s+x[1],0));const b=await chromium.launch();
const run=async j=>{const [a,len,off,bg]=C[j.sc];const p=await b.newPage({viewport:{width:1920,height:1080}});await p.goto('file://'+d+'/video.html');await p.evaluate(()=>document.fonts.ready);await p.evaluate(()=>Promise.all([...document.images].map(i=>i.decode())));
await p.evaluate(([j,bg])=>{document.body.style.background='transparent';const ss=[...document.querySelectorAll('.s')],s=ss[j.sc];ss.forEach(x=>{x.style.background='none';if(x!=s)x.style.display='none'});
 const st=document.createElement('style');st.textContent='.ko{visibility:hidden!important}.ko *{visibility:hidden!important}';document.head.append(st);const ko=x=>x.classList.add('ko');const [m,i]=j.mode;let T=null;
 const seul=el=>{[...s.children].forEach(x=>{if(x!=el&&!x.contains(el))ko(x)});T=el};
 if(m=='tr'){[...s.children].forEach(ko);if(bg)s.insertAdjacentHTML('beforeend',`<svg width=1920 height=1080 style="left:0;top:0"><path class=trou fill="${bg}" fill-rule=evenodd /></svg>`)}
 if(m=='big'){const g=s.querySelector('svg[viewBox="0 0 900 900"]');seul(g.parentNode);[...g.children].forEach(x=>{const k=x.dataset.b;if(i<0?k!==undefined:k!=String(i))ko(x)});T=[...g.children].filter(x=>!x.classList.contains('ko'))}
 if(m=='pp'||m=='lb'){const g=s.querySelector('.logo');seul(g);const el=g.querySelectorAll('.'+m)[i];[...g.children].forEach(x=>{if(x!=el&&!(m=='pp'&&i==3&&x.classList.contains('pi')))ko(x)});T=el}
 if(m=='carte'||m=='icone'){const c=s.querySelectorAll('.card')[i];seul(c);const v=c.querySelector('svg');c.querySelectorAll('b,span').forEach(ko);if(m=='carte'){if(v)ko(v)}else{c.style.background='none';T=v}}
 if(m=='pill'){const c=s.children[i+1];seul(c);c.lastChild.remove()}
 if(m=='img')seul(s.querySelector('img').parentNode);if(m=='tile')seul(s.querySelectorAll('.tile')[i]);
 window.go=(t,l)=>{frame(t);s.style.visibility='visible';s.style.clipPath='none';if(m=='tr'&&bg)s.querySelector('.trou').setAttribute('d',`M0 0H1920V1080H0Z`+(r=>r>0?`M${960-r} 540a${r} ${r} 0 1 0 ${2*r} 0a${r} ${r} 0 1 0 ${-2*r} 0Z`:'')(io(P(l,0,.7))*1150));
  if(m=='pill'){const q=out(P(l,.3+i*.12,.45)),x=s.children[i+1];x.style.opacity=q>0?1:0;x.style.transform='none';x.style.clipPath=`inset(0 ${(1-q)*100}% 0 0 round 70px)`}};
 window.bb=()=>{const r=(Array.isArray(T)?T:[T]).map(x=>x.getBoundingClientRect()).filter(r=>r.width>2);return r.length?[Math.min(...r.map(r=>r.left)),Math.min(...r.map(r=>r.top)),Math.max(...r.map(r=>r.right)),Math.max(...r.map(r=>r.bottom))]:null}},[j,bg]);
let box=j.box;if(!box){const u=[9e9,9e9,-9e9,-9e9];for(let l=0;l<len;l+=1/15){const r=await p.evaluate(([t,l])=>{go(t,l);return bb()},[a+off+l,l]);if(r){u[0]=Math.min(u[0],r[0]);u[1]=Math.min(u[1],r[1]);u[2]=Math.max(u[2],r[2]);u[3]=Math.max(u[3],r[3])}}
 const m=j.mode[0]=='big'&&j.mode[1]<0?40:6,x=Math.max(0,Math.floor(u[0]-m)),y=Math.max(0,Math.floor(u[1]-m));box=[x,y,Math.min(1920,Math.ceil(u[2]+m))-x,Math.min(1080,Math.ceil(u[3]+m))-y]}
box=[box[0],box[1],box[2]&~1,box[3]&~1];const n=Math.round(len*F),au=j.mode[0]=='tr',f=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate',''+F,'-c:v','png','-i','-',...(au?['-ss',''+deb[j.sc],'-t',''+len,'-i',o+'/m.wav']:[]),'-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuva420p','-c:v','libvpx-vp9','-b:v','0','-crf','18','-deadline','realtime','-cpu-used','5','-auto-alt-ref','0','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',...(au?['-af',`afade=t=in:d=0.01,afade=t=out:st=${len-.01}:d=0.01`,'-c:a','libopus','-b:a','160k']:[]),'-t',''+len,`${o}/${j.nom}.webm`],{stdio:['pipe','inherit','inherit']});
let im;for(let k=0;k<n;k++){const l=k/F;if(!im||l<=j.fin+.1){await p.evaluate(([t,l])=>go(t,l),[a+off+l,l]);im=await p.screenshot({omitBackground:true,clip:{x:box[0],y:box[1],width:box[2],height:box[3]}})}if(!f.stdin.write(im))await new Promise(r=>f.stdin.once('drain',r))}
f.stdin.end();await new Promise(r=>f.on('close',r));await p.close();j.box=box;j.dur=len};
const q=[...J];await Promise.all(Array.from({length:6},async()=>{while(q.length)await run(q.shift())}));fs.writeFileSync(o+'/boites.json',JSON.stringify(Object.fromEntries(J.map(j=>[j.nom,j.box]))));await b.close();console.log(J.length)})()
