// Rend anim.html image par image puis encode en MP4 (12 s, 30 i/s, sans son)
const {chromium}=require('playwright'),fs=require('fs'),{spawn}=require('child_process');(async()=>{const d=__dirname;const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1080}});
await p.goto('file://'+d+'/anim.html');await p.evaluate(x=>init(x),JSON.parse(fs.readFileSync(d+'/scenes.json')));
const f=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',d+'/../maquette_video_animee_12s.mp4'],{stdio:['pipe','inherit','inherit']});
for(let i=0;i<360;i++){await p.evaluate(t=>frame(t),i/30);const s=await p.screenshot({type:'jpeg',quality:97});if(!f.stdin.write(s))await new Promise(r=>f.stdin.once('drain',r))}
f.stdin.end();await new Promise(r=>f.on('close',r));await b.close()})()
