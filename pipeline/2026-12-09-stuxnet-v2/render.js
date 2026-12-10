const {chromium}=require('playwright');const fs=require('fs');const {spawn}=require('child_process');
const [mode,a,b,outp,scale]=process.argv.slice(2); // mode: frames|video
(async()=>{
 const timing=JSON.parse(fs.readFileSync(__dirname+'/timing.json'));const cuts=JSON.parse(fs.readFileSync(__dirname+'/cuts.json'));
 const br=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--allow-file-access-from-files']});
 const pg=await br.newPage({viewport:{width:1080,height:1920}});
 pg.on('console',m=>{if(m.type()==='error')console.error('PAGE',m.text())});pg.on('pageerror',e=>console.error('PAGEERR',e.message));
 await pg.addInitScript(`window.TIMING=${JSON.stringify(timing)};window.CUTS=${JSON.stringify(cuts.cuts)};window.CUT6=${cuts.cut6};window.CUT5=${cuts.cut5};window.CUT3=${cuts.cut3};window.GLSCALE=${scale||0.75};`);
 await pg.goto('file://'+__dirname+'/index.html');await pg.waitForFunction('window.READY===true');
 if(mode==='jpgs'){for(let f=+a;f<+b;f++){const p=`${outp}/${String(f).padStart(5,'0')}.jpg`;if(fs.existsSync(p))continue;const d=await pg.evaluate(f=>window.renderFrame(f),f);fs.writeFileSync(p+'.tmp',Buffer.from(d.split(',')[1],'base64'));fs.renameSync(p+'.tmp',p);}}
 else if(mode==='frames'){const fr=a.split(',').map(Number);for(const f of fr){const t0=Date.now();const d=await pg.evaluate(f=>window.renderFrame(f),f);fs.writeFileSync(`${outp}/f${f}.jpg`,Buffer.from(d.split(',')[1],'base64'));console.log(f,Date.now()-t0,'ms');}}
 else{const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-preset','veryfast','-crf','14','-pix_fmt','yuv420p',outp],{stdio:['pipe','inherit','inherit']});
  for(let f=+a;f<+b;f++){const d=await pg.evaluate(f=>window.renderFrame(f),f);const ok=ff.stdin.write(Buffer.from(d.split(',')[1],'base64'));if(!ok)await new Promise(r=>ff.stdin.once('drain',r));if(f%60==0)console.log(outp,f);}
  ff.stdin.end();await new Promise(r=>ff.on('close',r));}
 await br.close();})();
