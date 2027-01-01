// The Enemy Who Sent Salt (legend): Kenshin's snowy Echigo coast, Shingen's land-locked Kai valley,
// a closed road barrier, a snowy mountain pass, the Matsumoto crossroads with the ox-tethering stone.
// Props: ox with straw salt bales, an ox train, a pile of bales with spilled salt, a road barrier,
// the tethering stone with rope and paper streamers, a wooden salt box, banners.
const ground=(g,S,c,size=120)=>{const m=S.mesh(new S.THREE.PlaneGeometry(size,size),c,0,0,0,g);m.rotation.x=-Math.PI/2;m.castShadow=false;return m;};
const sea=(g,S,x,z,w,d,c='#4a5f72')=>{const m=new S.THREE.Mesh(new S.THREE.PlaneGeometry(w,d),new S.THREE.MeshPhongMaterial({color:c,specular:'#dfe8f0',shininess:70}));m.rotation.x=-Math.PI/2;m.position.set(x,.03,z);m.receiveShadow=true;g.add(m);
  const r=S.rng(71);S.many(g,500,new S.THREE.PlaneGeometry(1.2,.05),['#9fb0c0','#d2dce2','#7f93a5'],()=>[x+(r()-.5)*w*.9,.05,z+(r()-.5)*d*.9,.6+r()*1.5,-Math.PI/2,0,(r()-.5)*.15],r,false);return m;};
function pine(par,S,x,y,z,s=1,seed=1,snow=false){const r=S.rng(seed);const g=new S.THREE.Group();g.position.set(x,y,z);g.scale.setScalar(s);par.add(g);
  const t1=S.cyl(.16,.26,2.6,'#4a3628',0,1.3,0,g,10);t1.rotation.z=(r()-.5)*.25;const t2=S.cyl(.11,.16,2.0,'#4a3628',.25,3.2,0,g,10);t2.rotation.z=-.3+(r()-.5)*.3;
  for(let i=0;i<6;i++){const px=(r()-.5)*2.2,py=2.6+i*.42+r()*.3,pz=(r()-.5)*1.2,rad=.9+r()*.45;const p=S.ball(rad,['#2f4a34','#38563a','#2a4230'][i%3],px,py,pz,g,2);p.scale.set(1.2,.38,1);
    if(snow){const c=S.ball(rad*.92,'#eef2f4',px,py+.14,pz,g,2);c.scale.set(1.15,.18,.95);}}return g;}
const rocks=(g,S,n,f,seed,cols=['#6d6558','#7d7466','#5a554c','#8a8170'])=>{const r=S.rng(seed);S.many(g,n,new S.THREE.IcosahedronGeometry(.3,1),cols,(i)=>f(r,i),r);};
const snowCover=(g,S,n,seed,skip)=>{const r=S.rng(seed);const ge=new S.THREE.IcosahedronGeometry(.5,2);ge.scale(1,.16,1);S.many(g,n,ge,['#e9eef1','#dfe6ea','#f4f6f7'],()=>{let x,z;do{x=(r()-.5)*26;z=4-r()*22;}while(skip?.(x,z));return [x,0,z,.6+r()*1.6,0,r()*3,0];},r,false);};
function flag(par,S,x,z,col,h=3.6,lean=0,mark='#e8d9a8'){const b=new S.THREE.Group();b.position.set(x,0,z);b.rotation.z=lean;par.add(b);
  S.cyl(.035,.04,h,'#6b5238',0,h/2,0,b,8);S.cyl(.02,.02,.72,'#6b5238',.36,h-.05,0,b,6).rotation.z=Math.PI/2;const c=S.box(.68,1.7,.02,col,.37,h-.95,0,b);S.box(.68,.14,.03,mark,.37,h-.24,0,b);
  S.mesh(new S.THREE.CircleGeometry(.2,20),S.mat(mark),.37,h-.95,.015,b);return b;}
// a straw salt bale (tawara): a barrel of rice straw with rope rings and woven end caps
function bale(par,S,x,y,z,s=1,rz=Math.PI/2,seed=1){const g=new S.THREE.Group();g.position.set(x,y,z);g.scale.setScalar(s);g.rotation.z=rz;par.add(g);const r=S.rng(seed);
  const b=S.mesh(new S.THREE.CylinderGeometry(.3,.3,.75,22),'#cdb679',0,0,0,g);const pts=[];for(let i=0;i<=10;i++){const t=i/10;pts.push(new S.THREE.Vector2(.24+Math.sin(t*Math.PI)*.08,t*.78-.39));}
  g.remove(b);S.mesh(new S.THREE.LatheGeometry(pts,24),'#cdb679',0,0,0,g);
  for(const yy of [-.22,0,.22])S.mesh(new S.THREE.TorusGeometry(.315-Math.abs(yy)*.12,.022,6,28),'#8a6f3e',0,yy,0,g).rotation.x=Math.PI/2;
  for(const s2 of [-1,1]){const c=S.cyl(.25,.25,.04,'#b89c5c',0,s2*.39,0,g,20);for(let i=0;i<8;i++){const sp=S.box(.5,.012,.03,'#8f7845',0,s2*.415,0,g);sp.rotation.y=i*Math.PI/8;}}
  S.many(g,40,new S.THREE.PlaneGeometry(.02,.22),['#e0cc90','#b9a266'],()=>{const a=r()*6.3;return [Math.cos(a)*.33,(r()-.5)*.7,Math.sin(a)*.33,1,0,-a,(r()-.5)*.6];},r,false);return g;}
// an ox facing +x, with a pack saddle carrying two salt bales
function ox(par,S,o={}){const g=new S.THREE.Group();par.add(g);const C=o.color||'#4a3426',D='#221711';const body=new S.THREE.Group();g.add(body);
  const sph=(r,c,x,y,z,p,sx=1,sy=1,sz=1)=>{const m=S.mesh(new S.THREE.SphereGeometry(r,32,20),c,x,y,z,p);m.scale.set(sx,sy,sz);return m;};
  const tube=(a,b,h,c,x,y,z,p,rz=0)=>{const m=S.mesh(new S.THREE.CylinderGeometry(a,b,h,20),c,x,y,z,p);m.rotation.z=rz;return m;};
  sph(.55,C,0,1.05,0,body,1.5,.82,.78);sph(.5,C,.5,1.1,0,body,1,1,.86);sph(.5,C,-.55,1.05,0,body,1,.95,.84);sph(.34,C,.62,.82,0,body,.9,.7,.6);
  sph(.22,C,.9,1.45,0,body,1.2,.7,.9);const hd=new S.THREE.Group();hd.position.set(1.15,1.1,0);hd.rotation.z=-.35;body.add(hd);
  sph(.24,C,0,0,0,hd,1.1,1,.85);tube(.15,.2,.32,C,.18,-.2,0,hd,-.6);sph(.15,'#5b4436',.3,-.32,0,hd,1.1,.8,.95);
  for(const sz of [-1,1]){sph(.03,'#0c0806',.12,.06,sz*.18,hd);const hn=tube(.025,.055,.34,'#d9cfb5',-.02,.2,sz*.2,hd);hn.rotation.x=sz*-1.1;const e=sph(.08,C,-.1,.06,sz*.24,hd,1.4,.6,1);e.rotation.x=sz*.5;sph(.025,'#c9a34a',.34,-.36,sz*.06,hd);}
  S.mesh(new S.THREE.TorusGeometry(.05,.012,6,14),'#c9a34a',.38,-.38,0,hd);
  const tl=new S.THREE.Group();tl.position.set(-1.05,1.25,0);body.add(tl);tube(.03,.05,.85,C,-.06,-.42,0,tl,-.15);sph(.08,D,-.12,-.86,0,tl,1,1.6,1);
  const legs=[];for(const [x,z] of [[.55,.24],[.55,-.24],[-.6,.24],[-.6,-.24]]){const l=new S.THREE.Group();l.position.set(x,.8,z);body.add(l);tube(.1,.13,.45,C,0,-.22,0,l);tube(.075,.09,.35,C,0,-.6,0,l);sph(.09,'#1a120e',0,-.78,0,l,1,.55,1.1);legs.push(l);}
  // pack saddle: blanket, wooden frame, two bales and a rope
  const bl=S.box(1.1,.05,1.25,'#3d4f66',-.05,1.5,0,body);S.box(1.12,.06,1.27,'#8e2324',-.05,1.47,0,body).scale.set(1,1,1);
  for(const sx of [-.4,.3]){const f=S.mesh(new S.THREE.TorusGeometry(.42,.045,8,20,Math.PI),'#6b4a2e',sx,1.55,0,body);f.rotation.y=Math.PI/2;}
  S.box(.9,.06,.06,'#6b4a2e',-.05,1.97,0,body);
  if(o.load!==false){for(const sz of [-1,1])bale(body,S,-.05,1.55,sz*.55,.95,Math.PI/2,sz+3).rotation.set(0,0,Math.PI/2);bale(body,S,-.05,2.15,0,.8,Math.PI/2,7);}
  S.cyl(.012,.012,1.3,'#8a6f3e',.9,1.3,0,body,6).rotation.z=1.1;
  return {g,body,legs,hd,tl};}
const animOx=(u,t,w,ph=0)=>{u.body.position.y=Math.abs(Math.sin(t*w*2+ph))*.04*Math.min(1,w);u.hd.rotation.z=-.35+Math.sin(t*w*2+ph)*.06;u.tl.rotation.z=Math.sin(t*2+ph)*.18;
  u.legs.forEach((l,i)=>l.rotation.z=Math.sin(t*w*3+(i<2?0:1.6)+(i%2)*Math.PI+ph)*.35*Math.min(1,w));};
function house(par,S,x,z,w=4,ry=0){const g=new S.THREE.Group();g.position.set(x,0,z);g.rotation.y=ry;par.add(g);
  S.box(w,2.2,3,'#6a4d34',0,1.1,0,g);for(let i=0;i<=Math.round(w/1.1);i++)S.box(.14,2.3,.14,'#3d2c20',-w/2+i*w/Math.round(w/1.1),1.15,1.52,g);
  S.box(w-.4,1.5,.03,'#e6dcc2',0,1.2,1.53,g);for(let i=1;i<Math.round(w/.5);i++)S.box(.03,1.5,.04,'#5a4030',-w/2+.2+i*.5,1.2,1.55,g);S.box(w-.4,.03,.04,'#5a4030',0,1.2,1.55,g);
  const rf=new S.THREE.Group();rf.position.set(0,2.2,0);g.add(rf);for(const s of [1,-1]){const p=S.box(w+.6,.18,2.2,'#3e3a3a',0,.45,s*.85,rf);p.rotation.x=s*.5;}S.box(w+.7,.16,.3,'#2a2626',0,.95,0,rf);
  S.box(1.2,.5,.04,'#2c3a52',w*.25,1.85,1.56,g);return g;}
export default {
  sets:{
    // Echigo: a snowy coast on the Sea of Japan, grey waves, snow on the pines, Uesugi banners
    coast(g,S){ground(g,S,'#cfd6da',140);sea(g,S,0,-28,120,40);S.ridge(g,-62,6,'#8e9aae',4);const r=S.rng(12);snowCover(g,S,260,3,(x,z)=>z<-9);
      for(let i=0;i<8;i++){const sx=i%2?1:-1;pine(g,S,sx*(4+r()*5),0,-2-i*1.2,.8+r()*.4,i+4,true);}
      rocks(g,S,60,(r)=>[(r()-.5)*26,.05,-6-r()*4,.5+r()*1.5,r()*3,r()*3,r()*3],7,['#4c4d52','#5d5d61','#3f4045']);
      for(let i=0;i<4;i++)flag(g,S,-5.5+i*1.5,-5.5,'#eceae2',3.8,(r()-.5)*.06,'#1d2a44');S.hall(g,7,-9,6);},
    // Kai: a valley ringed by high mountains, terraced fields and farmhouses, no sea anywhere
    kai(g,S){ground(g,S,'#7b7048');S.ridge(g,-60,26,'#8c9ab8',2);S.ridge(g,-46,16,'#6c7c9c',7);S.ridge(g,-34,9,'#4f5f7a',13);const r=S.rng(21);
      for(let i=0;i<5;i++){const t=S.box(22-i*2,.35,2.6,['#8a8050','#7d7548','#93885a'][i%3],0,.17+i*.35,-6-i*2.6,g);}
      house(g,S,-4.5,-3.5,4,.2);house(g,S,4.8,-4.2,3.6,-.25);for(let i=0;i<6;i++)pine(g,S,(r()-.5)*24,0,-10-r()*8,.9,i+30);
      S.grass(g,2500,['#8b8440','#a3924a','#6f7038'],(x,z)=>Math.abs(x)<1.2,.7,S.rng(5));const p=S.mesh(new S.THREE.PlaneGeometry(2.2,30),'#8d7c5c',0,.012,-6,g);p.rotation.x=-Math.PI/2;p.castShadow=false;},
    // a road checkpoint in the foothills, the way south closed
    road(g,S){ground(g,S,'#8a7a5a');const p=S.mesh(new S.THREE.PlaneGeometry(3,40),'#a08e6c',0,.012,-10,g);p.rotation.x=-Math.PI/2;p.castShadow=false;
      S.ridge(g,-50,12,'#7d8ab0',3);S.ridge(g,-36,6,'#5a6890',9);const r=S.rng(17);for(let i=0;i<12;i++){const sx=i%2?1:-1;pine(g,S,sx*(3+r()*6),0,-1-i*2.2,.9+r()*.3,i+70);}
      S.grass(g,2200,['#7a7448','#8a8450','#5e5a3e'],(x,z)=>Math.abs(x)<1.7,.8,S.rng(6));rocks(g,S,50,(r)=>{let x=(r()-.5)*18;if(Math.abs(x)<2)x+=x<0?-2:2;return [x,.05,2-r()*16,.4+r()*1,r()*3,r()*3,r()*3];},3);},
    // a snowy mountain pass: a narrow track, rock, snow-laden pines
    pass(g,S){ground(g,S,'#d9dfe2');const p=S.mesh(new S.THREE.PlaneGeometry(40,2.4),'#a99a80',0,.015,0,g);p.rotation.x=-Math.PI/2;p.castShadow=false;
      S.ridge(g,-55,22,'#a9b6cc',4);S.ridge(g,-40,12,'#7f8eaa',9);snowCover(g,S,320,8,(x,z)=>Math.abs(z)<1.5);const r=S.rng(29);
      for(let i=0;i<16;i++){pine(g,S,(r()-.5)*28,0,-3-r()*10,.8+r()*.5,i+80,true);}
      rocks(g,S,90,(r)=>{let z=(r()-.5)*12;if(Math.abs(z)<1.6)z+=z<0?-1.8:1.8;return [(r()-.5)*24,.05,z-2,.5+r()*1.6,r()*3,r()*3,r()*3];},9,['#5d5a58','#6d6a66','#4f4c4a']);},
    // the Matsumoto crossroads: wooden houses with white paper screens, a market street
    town(g,S){ground(g,S,'#9a8466');for(const s of [-1,1])for(let i=0;i<4;i++)house(g,S,s*5.2,-1-i*4.2,3.8,-s*Math.PI/2);
      const c=S.mesh(new S.THREE.PlaneGeometry(40,3),'#a99372',0,.012,-5,g);c.rotation.x=-Math.PI/2;c.castShadow=false;S.ridge(g,-50,14,'#8f9cbc',5);S.ridge(g,-38,7,'#6a7898',12);
      for(const s of [-1,1])for(let i=0;i<3;i++)S.lantern(g,s*2.9,-.5-i*4.5,.9,i===0);const r=S.rng(33);for(let i=0;i<6;i++)bale(g,S,-3.3+(i%3)*.5,.28+Math.floor(i/3)*.5,-9+(r()-.5)*.2,.9,Math.PI/2,i+90).rotation.y=Math.PI/2;},
  },
  props:{
    // one ox; o.walk leg speed, o.load:false for an empty ox
    ox(o,S){const g=new S.THREE.Group();const u=ox(g,S,o);return {group:g,update(t){animOx(u,t,o.walk??0);}};},
    // a line of laden oxen walking along +x; posTo moves the whole line
    oxtrain(o,S){const g=new S.THREE.Group(),r=S.rng(o.seed||3),U=[];for(let i=0;i<(o.n||4);i++){const u=ox(g,S,{color:['#4a3426','#3b2b22','#5a4030','#2f2520'][i%4]});u.g.position.set(-i*(o.gap||2.6),0,(i%2?.35:-.2)+(r()-.5)*.2);U.push([u,r()*6]);}
      return {group:g,update(t){U.forEach(([u,ph])=>animOx(u,t,o.walk??1,ph));}};},
    // salt bales piled up, with spilled white salt in front
    bales(o,S){const g=new S.THREE.Group(),r=S.rng(o.seed||5);const n=o.n||6;let k=0;for(let row=0;k<n;row++)for(let i=0;i<3-row&&k<n;i++,k++)bale(g,S,(i-(2-row)/2)*.62,.3+row*.52,0,1,Math.PI/2,k+11).rotation.y=Math.PI/2;
      if(o.spill!==false){S.many(g,500,new S.THREE.IcosahedronGeometry(.018,0),['#f4f4f0','#e9e8e0','#ffffff'],()=>{const a=r()*6.3,d=Math.sqrt(r())*.55;return [Math.cos(a)*d*1.3,.02+r()*.03*(1-d),.55+Math.sin(a)*d*.6,1,r()*3,r()*3,r()*3];},r);
        const h=S.mesh(new S.THREE.ConeGeometry(.28,.16,24),'#f1f0ea',0,.08,.55,g);}
      return {group:g,update(t){g.rotation.y=Math.sin(t*.3)*.04*(o.sway??0);}};},
    // a road barrier: two posts, a crossbeam, a fence of sharpened stakes, a notice board, spears
    barrier(o,S){const g=new S.THREE.Group(),W='#5a4230';for(const s of [-1,1]){S.cyl(.14,.16,3.2,W,s*1.7,1.6,0,g,12);S.cyl(.2,.2,.12,'#3a2a1e',s*1.7,.06,0,g,12);}
      S.box(4.2,.24,.26,W,0,3.1,0,g);S.box(3.8,.16,.2,W,0,2.7,0,g);
      for(let i=0;i<13;i++){const x=-1.55+i*.26;S.cyl(.06,.07,1.6,'#6e5238',x,.8,0,g,8);S.mesh(new S.THREE.ConeGeometry(.07,.2,8),'#6e5238',x,1.7,0,g);}
      for(const y of [.45,1.2])S.box(3.4,.1,.12,'#4a3626',0,y,.08,g);
      const nb=new S.THREE.Group();nb.position.set(2.5,0,.4);g.add(nb);S.cyl(.05,.05,2,W,0,1,0,nb,8);S.box(.9,.6,.05,'#d9ccaa',0,1.8,.04,nb);for(let i=0;i<4;i++)S.box(.05,.42,.01,'#2a2222',-.27+i*.18,1.8,.075,nb);S.box(1,.08,.12,'#3e3a3a',0,2.15,.04,nb);
      for(let i=0;i<3;i++){const sp=S.cyl(.02,.02,3,'#5a4030',-2.3-i*.12,1.45,-.2,g,6);sp.rotation.z=-.15-i*.04;S.mesh(new S.THREE.ConeGeometry(.04,.25,6),'#aab3ba',-2.3-i*.12+.22+i*.0,2.95,-.2,g).rotation.z=-.15;}
      return {group:g};},
    // the tethering stone: a rounded boulder on a low base, a straw rope and white zigzag paper streamers
    stone(o,S){const g=new S.THREE.Group();const b=S.ball(.6,'#7d7a72',0,.55,0,g,4);b.scale.set(1.1,.85,.9);const t=S.ball(.38,'#6f6b63',.2,1.05,.05,g,3);t.scale.set(1,.8,.9);
      S.cyl(1,1.08,.2,'#8d857a',0,.1,0,g,28);S.mesh(new S.THREE.TorusGeometry(.62,.05,8,36),'#c9b27a',0,.72,0,g).rotation.x=Math.PI/2-.08;
      const sh=[];for(const a of [-.9,0,.9]){const p=new S.THREE.Group();p.position.set(Math.sin(a)*.62,.7,Math.cos(a)*.62);p.rotation.y=a;g.add(p);for(let i=0;i<4;i++){const q=S.box(.1,.1,.01,'#f7f5ee',(i%2?.05:-.05),-.06-i*.1,0,p);q.rotation.z=i%2?.3:-.3;}sh.push(p);}
      for(let i=0;i<7;i++){const f=S.cyl(.01,.02,.18,'#c9b27a',Math.sin(i*.9-2.7)*.64,.62,Math.cos(i*.9-2.7)*.64,g,5);}
      return {group:g,update(t){sh.forEach((p,i)=>p.rotation.z=Math.sin(t*2.2+i)*.12);}};},
    // a wooden salt box (masu); o.empty shows the bare wood
    saltbox(o,S){const g=new S.THREE.Group(),r=S.rng(4),W='#8a6a45';S.box(.9,.06,.9,W,0,.03,0,g);for(const [x,z,w,d] of [[0,.42,.9,.06],[0,-.42,.9,.06],[.42,0,.06,.9],[-.42,0,.06,.9]])S.box(w,.42,d,W,x,.24,z,g);
      if(!o.empty){const h=S.mesh(new S.THREE.ConeGeometry(.42,.34,28),'#f2f1ec',0,.42,0,g);S.many(g,220,new S.THREE.IcosahedronGeometry(.016,0),['#ffffff','#ecebe4'],()=>{const a=r()*6.3,d=.2+r()*.5;return [Math.cos(a)*d,.06+r()*.02,Math.sin(a)*d,1,r()*3,r()*3,r()*3];},r);}
      else S.many(g,6,new S.THREE.IcosahedronGeometry(.016,0),['#ffffff'],()=>[(r()-.5)*.6,.08,(r()-.5)*.6,1,0,0,0],r);
      return {group:g};},
    // a row of banners: white with a dark disc (Uesugi side) or red with a gold disc (Takeda side), waving
    banners(o,S){const g=new S.THREE.Group(),r=S.rng(o.seed||2),B=[];const n=o.n||5,w=o.w||6;for(let i=0;i<n;i++)B.push(flag(g,S,-w/2+i*w/Math.max(1,n-1),(r()-.5)*.6,o.color||'#9e2228',o.h||3.8,(r()-.5)*.06,o.mark||'#e8c45a'));
      return {group:g,update(t){B.forEach((b,i)=>{b.children[2].rotation.y=Math.sin(t*2+i)*.25;b.children[4].rotation.y=Math.sin(t*2+i)*.25;});}};},
    bale(o,S){const g=new S.THREE.Group();bale(g,S,0,.3,0,1,Math.PI/2,3).rotation.y=Math.PI/2;return {group:g};},
  },
  cast:{
    kenshin:{ skin:'#d8ae88', kimono:'#1f2433', trim:'#eceae2', hakama:'#181b26', sash:'#eceae2', hair:'#14100f', hat:null, hairstyle:'bald', beard:'stubble', armor:true, swords:true, guard:'#1f2433', age:1 },
    shingen:{ skin:'#cf9f78', kimono:'#8e2324', trim:'#d9b24c', hakama:'#2a1d1f', sash:'#d9b24c', hair:'#1a1210', hat:null, hairstyle:'bald', beard:'long', armor:true, swords:true, guard:'#2a1d1f', age:2 },
    drover:{ skin:'#b98258', kimono:'#5a5040', trim:'#a89a7c', hakama:'#3e342a', sash:'#2e2621', hair:'#17120f', hat:'band', hairstyle:'topknot', beard:'stubble', age:1 },
    townsman:{ skin:'#c79468', kimono:'#4c5f6a', trim:'#b9ab90', hakama:'#453a30', sash:'#2e2621', hair:'#17120f', hat:'band', hairstyle:'topknot', beard:null, age:2 },
    scholar:{ skin:'#d2a680', kimono:'#5b4a3a', trim:'#c9b890', hakama:'#2f2a26', sash:'#8a6f3e', hair:'#8c8780', hat:null, hairstyle:'topknot', beard:'long', age:3 },
  }
};
