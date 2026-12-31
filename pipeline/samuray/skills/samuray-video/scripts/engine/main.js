import * as THREE from 'three';
import {drawActor,INK,CAST} from './actor.js';
import * as S from './sets.js';
const q=new URLSearchParams(location.search), OW=+q.get('w')||1080, OH=Math.round(OW*16/9);
const video=await (await fetch('/proj/video.json')).json(), timing=await (await fetch('/proj/timing.json')).json();
let custom={}; if(q.get('custom')) custom=(await import('/proj/custom.js')).default;
Object.assign(CAST,custom.cast||{});
const f=new FontFace('Cap','url(/font)'); await f.load(); document.fonts.add(f);
const R=new THREE.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true}); R.setSize(OW,OH,false); R.shadowMap.enabled=true; R.shadowMap.type=THREE.PCFSoftShadowMap; R.toneMapping=THREE.ACESFilmicToneMapping; R.toneMappingExposure=1.05;
const out=document.createElement('canvas'); out.width=OW; out.height=OH; const g=out.getContext('2d'); document.body.append(out);
const ease=k=>k<0?0:k>1?1:k*k*(3-2*k), clamp=k=>Math.max(0,Math.min(1,k)), U=OW/1080;
// flatten lines -> shots with absolute times
const shots=[]; video.lines.forEach((L,i)=>{const T=timing.lines[i], list=L.shots, starts=list.map((s,j)=>{ if(j===0) return T.start; if(s.on){const n=String(s.on).toLowerCase(), w=T.words.find(w=>w.w.toLowerCase().replace(/[^a-z0-9']/g,'')===n); if(!w) throw Error(`line ${i}: word "${s.on}" is not in its text`); return w.s;} return T.start+(s.at??j/list.length)*(T.end-T.start);});
  list.forEach((s,j)=>{const a=starts[j],b=j+1<list.length?starts[j+1]:T.end; if(b-a<.25) throw Error(`line ${i} shot ${j} lasts only ${(b-a).toFixed(2)} s`); shots.push({...s,a,b,id:shots.length,line:i});});});
window.SHOTS=shots.map(s=>({id:s.id,line:s.line,a:s.a,b:s.b}));
function sky(T){const W=540,H=960,c=document.createElement('canvas');c.width=W;c.height=H;const x=c.getContext('2d'),gr=x.createLinearGradient(0,0,0,H);gr.addColorStop(0,T.sky[0]);gr.addColorStop(.56,T.sky[1]);gr.addColorStop(1,T.sky[1]);x.fillStyle=gr;x.fillRect(0,0,W,H);
  const r=S.rng(19);x.globalCompositeOperation='lighter';let q=x.createRadialGradient(W*.2,H*.36,0,W*.2,H*.36,W*.8);q.addColorStop(0,`rgba(${T.rim},.5)`);q.addColorStop(1,`rgba(${T.rim},0)`);x.fillStyle=q;x.fillRect(0,0,W,H);x.globalCompositeOperation='source-over';
  for(let b=0;b<9;b++){const cy=H*(.05+b*.052),cx=r()*W,l=W*(.35+r()*.5);for(let i=0;i<70;i++){const a=(r()+r()+r())/3-.5,px=cx+a*l*2,py=cy+(r()-.5)*22*(1-Math.abs(a)*1.6),z=14+r()*34;q=x.createRadialGradient(px,py,0,px,py,z);q.addColorStop(0,`rgba(${T.cloud},.075)`);q.addColorStop(1,`rgba(${T.cloud},0)`);x.fillStyle=q;x.save();x.translate(0,py*.62);x.scale(1,.38);x.fillRect(px-z,py-z,z*2,z*2);x.restore();}}
  const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;return t;}
// how much of the figure to draw, and how finely, for each framing (figure px, density)
const REG={close:{x:130,y:-60,w:640,h:760,d:2.1},pull:{x:-300,y:-420,w:1500,h:1620,d:1.35},crash:{x:-300,y:-420,w:1500,h:1620,d:1.35},mid:{x:-160,y:-420,w:1220,h:1560,d:1.35},low:{x:-160,y:-420,w:1220,h:1620,d:1.35}}, FULL={x:-300,y:-420,w:1500,h:1620,d:1};
const FX={embers:['#ffb13d',70,.05,1],petals:['#ffb3c7',60,.07,-1],snow:['#ffffff',130,.05,-1],rain:['#bcd0ff',260,.03,-9],dust:['#ffe2ad',50,.035,.2],sparks:['#ffe27a',110,.05,3]};
const dot=(()=>{const c=document.createElement('canvas');c.width=c.height=32;const x=c.getContext('2d');x.fillStyle='#fff';x.beginPath();x.arc(16,16,14,0,7);x.fill();return new THREE.CanvasTexture(c);})();
const cv=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c.getContext('2d');}, sm=cv(OW/2,OH/2), gl=cv(OW/6|0,OH/6|0);
let cur=null;
function build(s){
  const scene=new THREE.Scene(), T=S.TIMES[s.time||'dusk']; if(!T) throw Error('unknown time '+s.time); scene.background=sky(T); scene.fog=new THREE.Fog(T.fog,14,48);
  scene.add(new THREE.HemisphereLight(...T.hemi)); const sun=new THREE.DirectionalLight(T.sun,T.si); sun.position.set(...T.sp); sun.castShadow=true; sun.shadow.mapSize.set(2048,2048); sun.shadow.radius=3; Object.assign(sun.shadow.camera,{left:-7,right:7,top:7,bottom:-7,far:32}); sun.shadow.bias=-.002; sun.shadow.normalBias=.03; scene.add(sun); const bk=new THREE.DirectionalLight(T.back,.9); bk.position.set(5,5,-7); scene.add(bk);
  const set=(custom.sets||{})[s.set]||S.SETS[s.set||'dojo']; if(!set) throw Error('unknown set '+s.set); const sg=new THREE.Group(); set(sg,{THREE,...S}); scene.add(sg);
  const actors=(s.actors||[]).map((a,i)=>{if(typeof a.cast==='string'&&!CAST[a.cast])throw Error('unknown cast '+a.cast);const reg=(typeof s.cam==='object'?FULL:REG[s.cam||'mid'])||FULL,c=document.createElement('canvas');c.width=Math.round(reg.w*reg.d);c.height=Math.round(reg.h*reg.d);const tex=new THREE.CanvasTexture(c);tex.colorSpace=THREE.SRGBColorSpace;tex.anisotropy=4;tex.generateMipmaps=false;tex.minFilter=THREE.LinearFilter;const u=.002*(a.scale||1);
    const geo=new THREE.PlaneGeometry(reg.w*u,reg.h*u);geo.translate((reg.x+reg.w/2-450)*u,(1176-reg.y-reg.h/2)*u,0);const m=new THREE.Mesh(geo,new THREE.MeshBasicMaterial({map:tex,alphaTest:.5,color:T.tint,side:THREE.DoubleSide,toneMapped:false,fog:false}));m.castShadow=true;scene.add(m);return {...a,g:c.getContext('2d'),tex,m,reg,i};});
  const props=(s.props||[]).map(p=>{const mk=(custom.props||{})[p.type]||S.PROPS[p.type]; if(!mk) throw Error('unknown prop '+p.type); const r=mk(p,{THREE,...S}), o=r.group||r; const [x,y,z]=p.pos||[0,0,0]; const h=new THREE.Group(); h.add(o); h.position.set(x,y,z); h.scale.setScalar(p.scale||1); h.rotation.set(...(p.rot||[0,0,0])); scene.add(h); return {...p,h,update:r.update};});
  let pts=null; if(s.fx){const F=FX[s.fx]; if(!F) throw Error('unknown fx '+s.fx); const r=S.rng(77),geo=new THREE.BufferGeometry(),base=[];for(let i=0;i<F[1];i++)base.push([(r()-.5)*9,r()*6,(r()-.5)*7+1,r()]);geo.setAttribute('position',new THREE.BufferAttribute(new Float32Array(F[1]*3),3));const p=new THREE.Points(geo,new THREE.PointsMaterial({color:F[0],size:F[2],map:dot,alphaTest:.3,transparent:true,opacity:.9}));p.frustumCulled=false;scene.add(p);pts={p,base,F};}
  const cam=new THREE.PerspectiveCamera(38,9/16,.1,120); return {s,scene,sg,actors,props,pts,cam,T};
}
function camPath(s){ // named shots are framed on `focus` (an actor index or [x,y,z])
  const c=s.cam||'mid'; if(typeof c==='object') return {from:c.from,to:c.to||c.from,look:c.look,lookTo:c.lookTo||c.look};
  let fx=0,fy=1.5,fz=0; const F=s.focus??0; if(Array.isArray(F)){[fx,fy,fz]=F;} else if(s.actors?.[F]){const a=s.actors[F],p=a.pos||[0,0],k=a.scale||1;fx=p[0];fz=p[1];fy=1.5*k;}
  const v=(dx,dy,dz)=>[fx+dx,fy+dy,fz+dz];
  const P={wide:[v(-.5,.5,7.6),v(.3,.35,6.8),[fx,fy-.12,fz]],mid:[v(-.22,.2,3.9),v(.1,.15,3.45),[fx,fy+.08,fz]],close:[v(.12,.42,2.15),v(-.05,.42,1.85),[fx,fy+.32,fz]],low:[v(-.7,-1.1,3.9),v(-.35,-1.05,3.4),[fx,fy+.12,fz]],top:[v(.2,5.6,4.2),v(-.3,4.9,3.7),[fx,fy-.9,fz]],orbit:[v(-2.4,.4,4),v(2.4,.3,4),[fx,fy-.05,fz]],object:[v(-1.1,.6,4.9),v(.9,.45,4.3),[fx,fy-.1,fz]],pull:[v(0,.42,2.1),v(0,.6,7.4),[fx,fy+.2,fz]],crash:[v(0,.5,8),v(0,.36,2.5),[fx,fy+.26,fz]]}[c];
  if(!P) throw Error('unknown cam '+c); return {from:P[0],to:P[1],look:P[2],lookTo:P[2]};
}
const mouthAt=t=>timing.env[Math.floor(t*timing.envRate)]||0;
window.draw=(t)=>{
  const s=shots.find(s=>t<s.b)||shots.at(-1);
  if(!cur||cur.s!==s){ if(cur) cur.scene.traverse(o=>{if(o.geometry)o.geometry.dispose();if(o.material?.map&&o.material.map!==dot){o.material.map.dispose();o.material.dispose();}}); cur=build(s); }
  const lt=t-s.a, d=s.b-s.a, k=clamp(lt/d), P=camPath(s), e=s.cam==='crash'?1-Math.pow(1-clamp(lt/.55),3):ease(k)*.6+k*.4;
  const mix=(a,b)=>a.map((x,i)=>x+(b[i]-x)*e), sh=(s.shake||0)*Math.exp(-lt*3);
  cur.cam.position.set(...mix(P.from,P.to)); cur.cam.position.x+=Math.sin(t*1.1)*.03+Math.sin(t*71)*sh; cur.cam.position.y+=Math.cos(t*.9)*.02+Math.cos(t*83)*sh; cur.cam.lookAt(...mix(P.look,P.lookTo));
  for(const a of cur.actors){ const p0=a.pos||[0,0],p1=a.posTo||p0; const hop=a.enter==='jump'?Math.max(0,1-lt/.35):0, x=p0[0]+(p1[0]-p0[0])*ease(k), z=p0[1]+(p1[1]-p0[1])*ease(k), walk=a.posTo?Math.abs(Math.sin(t*9))*.07:0;
    const y0=a.y||0, y=y0+((a.yTo??y0)-y0)*ease(k); a.m.position.set(x,y+walk+hop*hop*2.5,z); a.m.rotation.y=Math.atan2(cur.cam.position.x-x,cur.cam.position.z-z)*.85; const sq=1+Math.sin(clamp((lt-.3)/.25)*Math.PI)*(a.enter==='jump'?-.12:0); a.m.scale.set((a.flip?-1:1)*(2-sq),sq,1);
    drawActor(a.g,{cast:a.cast||'kaze',mood:a.mood,pose:a.pose,poseTo:a.poseTo,k:ease((lt-(a.poseAt??.25)*d)/.22),mouth:a.talk?mouthAt(t):0,t,seed:a.i,swordLen:a.swordLen,wood:a.wood,reg:a.reg,rim:cur.T.rim}); a.tex.needsUpdate=true; }
  for(const p of cur.props){ if(p.spin) p.h.rotation.y=(p.rot?.[1]||0)+lt*p.spin; if(p.posTo) p.h.position.set(...p.pos.map((v,i)=>v+(p.posTo[i]-v)*ease(k))); if(p.pop) p.h.scale.setScalar((p.scale||1)*Math.max(.001,1-Math.exp(-lt*9)*Math.cos(lt*16))); p.update?.(lt,k,d); }
  if(cur.pts){const {p,base,F}=cur.pts,A=p.geometry.attributes.position;base.forEach((b,i)=>{const y=((b[1]+F[3]*t*(.5+b[3]*.7))%6+6)%6;A.setXYZ(i,b[0]+Math.sin(t*(.6+b[3])+i)*.4,y,b[2]);});A.needsUpdate=true;}
  const near=(s.actors?.length||s.props?.length)&&['mid','close',undefined,'object'].includes(s.cam)&&s.dof!==false;
  if(near){ const F=[...cur.actors.map(a=>a.m),...cur.props.map(p=>p.h)], bg=cur.scene.background, grounded=s.cam==='object';
    if(!grounded){for(const f of F)f.visible=false;} R.render(cur.scene,cur.cam); sm.filter=`blur(${s.cam==='close'?5:s.cam==='object'?1.6:3}px)`; sm.drawImage(R.domElement,0,0,OW/2,OH/2); sm.filter='none'; g.imageSmoothingQuality='high'; g.drawImage(sm.canvas,-OW*.02,-OH*.02,OW*1.04,OH*1.04);
    for(const f of F)f.visible=true; cur.sg.visible=false; cur.scene.background=null; const ps=cur.pts?.p; R.render(cur.scene,cur.cam); g.drawImage(R.domElement,0,0); cur.sg.visible=true; cur.scene.background=bg;
  } else { R.render(cur.scene,cur.cam); g.drawImage(R.domElement,0,0); }
  gl.filter='brightness(.72) contrast(2.6) blur(6px)'; gl.drawImage(out,0,0,gl.canvas.width,gl.canvas.height); gl.filter='none'; g.globalCompositeOperation='screen'; g.globalAlpha=.42; g.drawImage(gl.canvas,0,0,OW,OH); g.globalAlpha=1;
  g.globalCompositeOperation='soft-light'; const tone=g.createLinearGradient(0,0,OW*.5,OH); tone.addColorStop(0,`rgba(${cur.T.rim},.30)`); tone.addColorStop(1,'rgba(18,26,60,.42)'); g.fillStyle=tone; g.fillRect(0,0,OW,OH); g.globalCompositeOperation='source-over';
  const v=g.createRadialGradient(OW/2,OH*.46,OW*.45,OW/2,OH*.5,OH*.62); v.addColorStop(0,'rgba(10,4,20,0)'); v.addColorStop(1,'rgba(10,4,20,.55)'); g.fillStyle=v; g.fillRect(0,0,OW,OH);
  for(const L of s.labels||[]) label(L,lt,d);
  if(s.trans==='slash'&&lt<.3) slash(lt/.3); if(s.trans==='flash'&&lt<.16){g.fillStyle=`rgba(255,244,220,${.85*(1-lt/.16)})`;g.fillRect(0,0,OW,OH);}
  caption(t);
};
function slash(k){g.save();g.translate(OW/2,OH/2);g.rotate(-.95);const w=(1-k)*OH*.10,x=OH*(1.6*k-.1);g.fillStyle='rgba(255,250,238,.96)';g.beginPath();g.moveTo(-OH,0);g.quadraticCurveTo(0,-w,x,0);g.quadraticCurveTo(0,w,-OH,0);g.fill();g.strokeStyle='#d0312d';g.lineWidth=9*U*(1-k)+1;g.stroke();g.restore();}
function label(L,lt,d){ const a=(L.at||0)*d; if(lt<a)return; const k=1-Math.exp(-(lt-a)*14)*Math.cos((lt-a)*20); let x=(L.x??.5)*OW,y=(L.y??.3)*OH; if(L.pos){const p=new THREE.Vector3(...L.pos).project(cur.cam);x=(p.x+1)/2*OW;y=(1-p.y)/2*OH;}
  let fs=(L.size||62)*U; g.font=`${fs}px Cap`; let w=g.measureText(L.text).width; const max=OW*.8; if(w>max){fs*=max/w;g.font=`${fs}px Cap`;w=max;} const pw=w+fs*.9; x=Math.max(pw/2+30*U,Math.min(OW-pw/2-30*U,x));
  g.save();g.translate(x,y);g.scale(k,k);g.rotate(-.025);g.lineJoin='round';g.lineWidth=9*U;g.strokeStyle=INK;g.fillStyle=L.color||'#efe0b8';g.beginPath();g.roundRect(-pw/2,-fs*.8,pw,fs*1.6,14*U);g.fill();g.stroke();g.fillStyle=L.color?'#fff':'#8f1f24';g.textAlign='center';g.textBaseline='middle';g.fillText(L.text,0,fs*.04);g.restore(); }
function caption(t){ const c=timing.caps.find(c=>t>=c.s&&t<c.e); if(!c) return; const ws=timing.words.slice(c.i,c.j); let fs=84*U; g.font=`${fs}px Cap`; const gap=fs*.32; let tot=ws.reduce((a,w)=>a+g.measureText(w.w).width,0)+gap*(ws.length-1); const max=OW*.84; if(tot>max){fs*=max/tot;tot=max;g.font=`${fs}px Cap`;}
  const pop=1+.12*Math.exp(-(t-c.s)*18); g.save();g.translate(OW/2,OH*.70);g.scale(pop,pop);let x=-tot/2;g.textAlign='left';g.textBaseline='middle';g.lineJoin='round';
  for(const w of ws){const nx=ws[ws.indexOf(w)+1], on=t>=w.s&&t<(nx?nx.s:w.e+.1);g.lineWidth=fs*.26;g.strokeStyle=INK;g.strokeText(w.w,x,0);g.fillStyle=on?'#ffcf3f':'#fff8ea';g.fillText(w.w,x,0);x+=g.measureText(w.w).width+fs*.32;}g.restore(); }
window.frame=(t,qual=.92)=>{window.draw(t);return out.toDataURL('image/jpeg',qual).slice(23);};
window.ready=true;
