// Composite overlays onto the interpolated Blender frames.
// Usage (run inside the video folder, which holds overlay.html, overlay_shots.js, node_modules, timing.json, labels.json, titles.json, anchors/, bg/):
//   node compose.js <from> <to>      → writes out/00000.jpg ... (30 fps, resumable)
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const D=process.cwd();const [a,b]=process.argv.slice(2).map(Number);
(async()=>{
 const T=JSON.parse(fs.readFileSync(D+'/timing.json'));const L=JSON.parse(fs.readFileSync(D+'/labels.json'));const TI=JSON.parse(fs.readFileSync(D+'/titles.json'));
 const an=[];for(const f of fs.readdirSync(D+'/anchors').sort()){an[parseInt(f)]=JSON.parse(fs.readFileSync(D+'/anchors/'+f));}
 fs.mkdirSync(D+'/out',{recursive:true});
 const br=await chromium.launch({args:['--allow-file-access-from-files']});const pg=await br.newPage({viewport:{width:1080,height:1920}});
 pg.on('pageerror',e=>console.error('PAGEERR',e.message));
 await pg.addInitScript(`window.TIMING=${JSON.stringify(T)};window.LABELS=${JSON.stringify(L)};window.ANCHORS=${JSON.stringify(an)};window.TITLES=${JSON.stringify(TI)};`);
 await pg.goto('file://'+D+'/overlay.html');await pg.waitForFunction('window.READY===true');
 const N=Math.ceil(T.total*30);const end=Math.min(b||N,N);
 for(let f=a||0;f<end;f++){const p=`${D}/out/${String(f).padStart(5,'0')}.jpg`;if(fs.existsSync(p))continue;
  const bg=`${D}/bg/${String(f+1).padStart(5,'0')}.jpg`;
  const d=await pg.evaluate(([f,bg])=>window.renderFrame(f,bg),[f,fs.existsSync(bg)?'file://'+bg:null]);
  fs.writeFileSync(p+'.tmp',Buffer.from(d.split(',')[1],'base64'));fs.renameSync(p+'.tmp',p);if(f%60==0)console.log('compose',f);}
 await br.close();})();
