// Clips animés sans texte, un par scène : les textes sont ajoutés en éléments modifiables dans Canva
// node clips_canva.js <dossier de sortie>
const {chromium}=require('playwright'),{spawn,execFileSync}=require('child_process'),d=__dirname,o=process.argv[2],F=30;
// [début, durée, décalage, couleur d'où part le cercle (null = pas de cercle)]
const C=[[0,3,0,'#fff'],[3,3.6,0,'#fff'],[6.6,5.4,0,'#26408F'],[12,6,.4,null],[18,6,0,'#26408F'],[24,6,.4,null],[30,5.4,0,'#26408F'],[35.4,6.6,.3,null]];
(async()=>{execFileSync('python3',[d+'/musique.py','42',o+'/m.wav']);const b=await chromium.launch();
const run=async i=>{const [a,len,off,bg]=C[i];const p=await b.newPage({viewport:{width:1920,height:1080}});await p.goto('file://'+d+'/video.html');await p.evaluate(()=>document.fonts.ready);await p.evaluate(()=>Promise.all([...document.images].map(i=>i.decode())));
await p.evaluate(([i,bg])=>{document.body.style.background=bg||'#fff';const st=document.createElement('style');st.textContent='h1,h2,.lt,.card b,.card span,.txt{visibility:hidden!important}';document.head.append(st);
 [...document.querySelectorAll('.s')].forEach((s,j)=>{if(j!=i)s.style.display='none'});const s=document.querySelectorAll('.s')[i];
 if(i==4)[...s.children].forEach(x=>{const n=x.lastChild;if(n&&n.nodeType==3){n.remove();x.classList.add('pill')}});
 if(i==6)s.lastElementChild.classList.add('txt');
 window.go=(t,a,l)=>{frame(t);s.style.visibility='visible';s.style.clipPath=bg?`circle(${io(P(l,0,.7))*1150}px at 960px 540px)`:'none';
  s.querySelectorAll('.pill').forEach((x,k)=>{const q=out(P(l,.9+k*.45,.6));x.style.opacity=q>0?1:0;x.style.transform='none';x.style.clipPath=`inset(0 ${(1-q)*100}% 0 0 round 70px)`})}},[i,bg]);
await p.evaluate(a=>go(a+2,a,2),a);await p.waitForTimeout(400);
const n=Math.round(len*F),f=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate',''+F,'-c:v','mjpeg','-i','-','-ss',''+a,'-t',''+len,'-i',o+'/m.wav','-vf','scale=in_range=pc:in_color_matrix=bt601:out_range=tv:out_color_matrix=bt709,format=yuv420p','-af',`afade=t=in:d=0.01,afade=t=out:st=${len-.01}:d=0.01`,'-c:v','libx264','-crf','14','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-t',''+len,'-movflags','+faststart',`${o}/scene${i+1}.mp4`],{stdio:['pipe','inherit','inherit']});
for(let k=0;k<n;k++){const l=k/F;await p.evaluate(([t,a,l])=>go(t,a,l),[a+off+l,a,l]);if(!f.stdin.write(await p.screenshot({type:'jpeg',quality:100})))await new Promise(r=>f.stdin.once('drain',r))}
f.stdin.end();await new Promise(r=>f.on('close',r));await p.close()};
await Promise.all([[2,0],[3,1],[4,6],[5,7]].map(async g=>{for(const i of g)await run(i)}));await b.close()})()
