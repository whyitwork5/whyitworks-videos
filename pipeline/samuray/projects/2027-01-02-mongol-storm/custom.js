// The Kōan invasion, 1281: Yuan fleet of battened-sail junks, the Hakata Bay stone wall, night raids in small boats,
// the typhoon, debris on the water, the Takashima wreck on the seabed
const SEA='#35566a';
const water=(g,S,c=SEA,rough=1,seed=91)=>{const m=new S.THREE.Mesh(new S.THREE.PlaneGeometry(220,220),new S.THREE.MeshPhongMaterial({color:c,specular:'#cfe0ea',shininess:50}));m.rotation.x=-Math.PI/2;m.position.y=-.04;m.receiveShadow=true;g.add(m);
  const r=S.rng(seed);S.many(g,1200,new S.THREE.PlaneGeometry(.9,.06),['#9fbfcc','#6e93a8','#c9dbe2','#557a90'],()=>[(r()-.5)*60,-.02,-r()*60+8,(.6+r()*1.6)*rough,-Math.PI/2,0,(r()-.5)*.2],r,false);};
// big storm swells: rounded dark humps with white crests
const swells=(g,S,seed=4,n=40)=>{const r=S.rng(seed);for(let i=0;i<n;i++){const x=(r()-.5)*40,z=-r()*34+4,s=.8+r()*1.8;const b=S.mesh(new S.THREE.SphereGeometry(1,24,12,0,Math.PI*2,0,Math.PI/2),'#2a4352',x,-.1,z,g);b.scale.set(s*2.2,s*.55,s*.9);b.castShadow=false;
  S.many(g,14,new S.THREE.IcosahedronGeometry(.09,1),['#e8eef0','#c8d6dc'],(j)=>[x+(r()-.5)*s*3,s*.5-.05+r()*.08,z+(r()-.5)*s*.6,.7+r(),0,0,0],r,false);}};
const rockIsle=(g,S,x,z,s=1,seed=2)=>{const r=S.rng(seed);for(let i=0;i<6;i++){const b=S.ball(.9+r()*.8,['#4c4a48','#5b5753','#3e3c3b'][i%3],x+(r()-.5)*2.6*s,.1,z+(r()-.5)*1.4*s,g);b.scale.set(s*(1+r()*.5),s*(.9+r()*1.2),s);}};
// a Yuan junk: planked hull, high stern castle, two masts with battened brown sails, rudder; o.lamp for night
function junk(par,S,o={}){const g=new S.THREE.Group();par.add(g);const H='#4a3424',D='#6a4a30';const hull=new S.THREE.Group();g.add(hull);
  const h=S.box(7,1.3,2.4,H,0,.45,0,hull);const bow=S.box(1.6,1.2,2.2,H,3.9,.75,0,hull);bow.rotation.z=.4;const sp=S.box(1.8,1.2,2.3,H,-3.6,.8,0,hull);sp.rotation.z=-.22;
  for(const sz of [-1,1])for(let i=0;i<5;i++)S.box(7.3,.05,.04,'#2e2018',0,.02+i*.24,sz*1.21,hull);
  S.box(7.6,.12,2.6,D,0,1.14,0,hull);const cast=S.box(2.2,1.2,2.5,'#5a3e29',-3.2,1.75,0,hull);S.box(2.6,.12,2.8,'#2f2a28',-3.2,2.42,0,hull);
  for(const sz of [-1,1])for(let i=0;i<7;i++)S.box(.08,.45,.08,'#2e2018',-2+i*.85,1.42,sz*1.22,hull);for(const sz of [-1,1])S.box(6,.07,.1,'#2e2018',1,1.66,sz*1.22,hull);
  S.box(.3,1.8,.1,'#2e2018',-4.5,.2,0,hull);for(const sz of [-1,1]){const e=S.ball(.16,'#e3d8c0',3.9,.95,sz*1.15,hull,2);e.scale.z=.3;S.ball(.07,'#1a1410',3.95,.95,sz*1.2,hull,1);}
  const masts=[];for(const [mx,mh,sw] of [[.8,6.2,3.2],[2.9,4.6,2.3]]){const m=new S.THREE.Group();m.position.set(mx,1.1,0);hull.add(m);S.cyl(.08,.11,mh,'#3e2c1e',0,mh/2,0,m,10);
    const sail=new S.THREE.Group();sail.position.set(-.1,mh*.55,0);m.add(sail);S.box(sw,mh*.72,.04,o.sail||'#b4724a',-sw*.32,0,0,sail);for(let i=0;i<7;i++)S.box(sw+.1,.06,.08,'#2e2018',-sw*.32,-mh*.36+i*mh*.12,0,sail);masts.push(m);}
  let lamp=null;if(o.lamp){lamp=S.mesh(new S.THREE.BoxGeometry(.3,.4,.3),S.glow('#ffc870'),-3.2,2.75,0,hull);lamp.castShadow=false;const L=new S.THREE.PointLight('#ffb060',3,10,1.5);L.position.set(-3.2,2.9,.6);hull.add(L);}
  return {g,hull,masts};}
const banner=(par,S,x,z,col,h=3.2,y=0)=>{const b=new S.THREE.Group();b.position.set(x,y,z);par.add(b);S.cyl(.035,.04,h,'#6b5238',0,h/2,0,b,8);S.cyl(.02,.02,.7,'#6b5238',.35,h-.05,0,b,6).rotation.z=Math.PI/2;
  S.box(.66,1.6,.02,col,.36,h-.9,0,b);S.box(.66,.14,.03,'#20202a',.36,h-.22,0,b);return b;};
// the stone wall (boruii): a slope of fitted stones facing the sea (+z side sheer), top walkway at y 2.4
const WALLH=2.4;
function wall(par,S,z=-1.5,len=40,seed=6,x0=0){const g=new S.THREE.Group();g.position.set(x0,0,z);par.add(g);const r=S.rng(seed);
  S.box(len,WALLH,1.6,'#6f6a62',0,WALLH/2,-.4,g);const ramp=S.box(len,.2,2.6,'#7c715e',0,WALLH*.55,-1.9,g);ramp.rotation.x=-.75;S.box(len,.12,1.8,'#86796a',0,WALLH+.06,-.4,g);
  const geo=new S.THREE.DodecahedronGeometry(.32,1);S.many(g,Math.round(len*20),geo,['#7b766d','#8c867b','#66625b','#9a9286','#5e5a54'],(i)=>{const col=i%Math.round(len*2.5),row=Math.floor(i/Math.round(len*2.5));return [-len/2+col*.4+(row%2)*.2+(r()-.5)*.05,.22+row*.3,.42+(r()-.5)*.04,.75+r()*.35,r()*3,r()*3,r()*3];},r);
  return g;}
const sand=(g,S,z0=0,c='#c6b08a')=>{const m=S.mesh(new S.THREE.PlaneGeometry(120,30),c,0,0,z0-10,g);m.rotation.x=-Math.PI/2;m.castShadow=false;const f=S.mesh(new S.THREE.PlaneGeometry(120,.5),'#f0ece0',0,.01,z0+5,g);f.rotation.x=-Math.PI/2;f.castShadow=false;
  const r=S.rng(13);for(let i=0;i<30;i++){const s=S.ball(.15+r()*.3,['#6f6c66','#85807a','#5c5a55'][i%3],(r()-.5)*24,.03,z0+r()*4,g);s.scale.y=.45;}};
const pine=(par,S,x,z,s=1,r)=>{const t=new S.THREE.Group();t.position.set(x,0,z);t.scale.setScalar(s);par.add(t);const tr=S.cyl(.12,.2,3,'#4a3226',0,1.5,0,t,10);tr.rotation.z=.15;for(let i=0;i<4;i++){const c=S.ball(.9-i*.12,['#2f4a2c','#3a5733','#2a4228'][i%3],.3+(r()-.5)*.8,2.5+i*.55,(r()-.5)*.5,t,2);c.scale.y=.45;}};
const fleet=(g,S,n,z0,z1,w,seed,lamp)=>{const r=S.rng(seed);for(let i=0;i<n;i++){const j=junk(g,S,{lamp});const d=z0+r()*(z1-z0);j.g.position.set((r()-.5)*w*(1+(-d)/30),0,d);j.g.rotation.y=(r()-.5)*.8+(r()<.5?0:Math.PI);j.g.scale.setScalar(.8+r()*.4);}};
const defenders=(par,S,n,x0,x1,z,y,seed)=>{const r=S.rng(seed);for(let i=0;i<n;i++){const p=new S.THREE.Group();p.position.set(x0+(x1-x0)*i/(n-1)+(r()-.5)*.3,y,z+(r()-.5)*.3);par.add(p);
  S.cyl(.2,.3,1.1,'#2f3640',0,.55,0,p,10);S.cyl(.15,.19,.3,'#2f3640',0,1.25,0,p,10);S.ball(.14,'#c69570',0,1.52,0,p,2);S.cyl(.02,.3,.14,'#2a2622',0,1.66,0,p,12);S.cyl(.015,.015,2.2,'#6b5238',.25,1.1,0,p,6);S.cyl(0,.04,.2,'#a7b0b8',.25,2.3,0,p,6);}};
export default {
  sets:{
    // open sea with the fleet to the horizon
    fleet(g,S){water(g,S);S.ridge(g,-70,5,'#7d8aa0',3);fleet(g,S,30,-10,-60,16,5,false);},
    // the fleet at anchor at night, lanterns on the stern castles, the dark Hakata shore beyond
    nightsea(g,S){water(g,S,'#22344a');S.ridge(g,-60,6,'#1c2436',4);fleet(g,S,20,-16,-55,14,9,true);},
    // typhoon sea: dark swells, rocks, foam
    stormsea(g,S){water(g,S,'#24394a',1.8,7);swells(g,S,4,46);rockIsle(g,S,6,-10,1.3,3);rockIsle(g,S,-9,-18,1.6,5);S.ridge(g,-60,5,'#2e3740',6);},
    // Hakata Bay: beach, the long stone wall with defenders and banners, pines behind, sea in front
    hakata(g,S){const r=S.rng(21);water(g,S,SEA,1,33);sand(g,S,0);wall(g,S,-1.5,60,6);
      defenders(g,S,26,-14,14,-1.9,WALLH,4);for(let i=0;i<9;i++)banner(g,S,-12+i*3,-2.4,i%2?'#efe9dc':'#2f3a5a',3.2,WALLH);
      for(let i=0;i<14;i++)pine(g,S,-16+i*2.5+(r()-.5),-6-r()*3,1.1+r()*.4,r);S.ridge(g,-40,7,'#6f7e8e',3);
      fleet(g,S,10,18,60,8,12,false);},
    // the wall under construction: stones in piles, baskets, a half-built section
    wallyard(g,S){const r=S.rng(8);sand(g,S,3,'#b8a27c');wall(g,S,-3,14,9,-6);const lo=new S.THREE.Group();lo.position.set(5,0,-3);g.add(lo);S.box(8,1,1.6,'#6f6a62',0,.5,-.4,lo);
      for(let i=0;i<5;i++){const p=new S.THREE.Group();p.position.set(-4+i*2.2,0,-6-r()*2);g.add(p);for(let j=0;j<12;j++){const s=S.ball(.25+r()*.15,['#7b766d','#8c867b','#66625b'][j%3],(r()-.5)*1.2,.2+Math.floor(j/5)*.3,(r()-.5)*.8,p,1);}}
      for(let i=0;i<10;i++)pine(g,S,-12+i*2.6,-10-r()*2,1.2,r);S.ridge(g,-40,7,'#6f7e8e',3);},
    // a rocky headland over the sea where Kaze stands
    headland(g,S){water(g,S,SEA,1.2,55);const r=S.rng(3);const top=S.ball(4,'#5f5a52',0,-3.6,0,g,3);top.scale.set(2.2,1,1.6);rockIsle(g,S,-5,-14,1.4,7);rockIsle(g,S,8,-22,1,9);
      S.many(g,400,new S.THREE.ConeGeometry(.04,.3,4),['#6e7a44','#58663a','#8a8a50'],()=>{const a=r()*6.3,d=r()*3.6;return [Math.cos(a)*d,.05,Math.sin(a)*d*.8+1,1,0,0,(r()-.5)*.4];},r,false);
      pine(g,S,-3.2,-2.2,1.3,r);S.ridge(g,-60,5,'#6f7e8e',3);},
    // the deck of a junk with troops: planks, rail, masts, more ships around
    deck(g,S){water(g,S);const d=S.box(14,.2,7,'#5a3e29',0,-.1,-1,g);for(let i=0;i<14;i++)S.box(14,.012,.03,'#3e2b1d',0,.005,-4.4+i*.5,g);
      for(let i=0;i<12;i++)S.box(.1,.8,.1,'#2e2018',-6.5+i*1.2,.4,-4.3,g);S.box(14,.1,.12,'#2e2018',0,.82,-4.3,g);S.cyl(.13,.16,9,'#3e2c1e',3.6,4.5,-3.2,g,12);
      const sail=new S.THREE.Group();sail.position.set(3,5.5,-3.3);g.add(sail);S.box(4,5,.05,'#b4724a',-1,0,0,sail);for(let i=0;i<7;i++)S.box(4.1,.07,.09,'#2e2018',-1,-2.4+i*.8,0,sail);
      fleet(g,S,10,-12,-45,14,3,false);},
    // the court of the Khan: red lacquered pillars, gold screen, carpet
    court(g,S){const f=S.box(16,.1,14,'#5a2d22',0,-.05,-2,g);S.box(5,.02,10,'#8e2324',0,.01,0,g);for(let i=0;i<6;i++){S.box(5,.025,.1,'#c9a34a',0,.015,-4.5+i*1.8,g);}
      S.box(14,6,.2,'#3a2420',0,3,-4,g);for(let i=0;i<5;i++){S.box(1.9,3.4,.05,'#b08a3a',-4+i*2,2.6,-3.88,g);S.box(1.9,.1,.07,'#3a2420',-4+i*2,4.32,-3.86,g);}
      for(const x of [-3.6,3.6])for(const z of [-3,-.5]){S.cyl(.22,.24,6,'#9e2228',x,3,z,g,16);S.cyl(.3,.3,.2,'#c9a34a',x,.1,z,g,16);S.cyl(.3,.3,.2,'#c9a34a',x,5.8,z,g,16);}
      S.box(14,.5,.4,'#6a3a2a',0,6,-2,g);for(const x of [-2.6,2.6]){const l=S.mesh(new S.THREE.CylinderGeometry(.3,.3,.7,16),S.glow('#ffcf80'),x,3.6,-3.5,g);l.castShadow=false;}},
    // the shallow seabed off Takashima: sand, weeds, scattered timbers
    seabed(g,S){const r=S.rng(71);const m=S.mesh(new S.THREE.PlaneGeometry(80,80),'#6f7a68',0,0,-10,g);m.rotation.x=-Math.PI/2;for(let i=0;i<40;i++){const s=S.ball(.2+r()*.6,['#4f5a50','#5d665a','#3f4a44'][i%3],(r()-.5)*20,0,-r()*20+3,g);s.scale.y=.5;}
      S.many(g,500,new S.THREE.ConeGeometry(.05,.9,4),['#3d6a4a','#4d7a52','#2e5a40'],()=>[(r()-.5)*22,.3,-r()*18+3,.6+r(),(r()-.5)*.4,0,(r()-.5)*.4],r,false);
      S.many(g,300,new S.THREE.IcosahedronGeometry(.03,0),['#cfe8e6','#a8d4d8'],()=>[(r()-.5)*14,.5+r()*6,-r()*12+3,.6+r(),0,0,0],r,false);
      for(let i=0;i<5;i++){const sh=S.mesh(new S.THREE.PlaneGeometry(1.6,14),new S.THREE.MeshBasicMaterial({color:'#bfe6e8',transparent:true,opacity:.08,depthWrite:false}),-4+i*2.2,6,-6,g);sh.rotation.z=.25;sh.castShadow=false;}},
  },
  props:{
    // one junk; o.rock sway, o.sail colour, o.lamp, o.breakAt: the main mast snaps, o.tilt: capsizes over the shot
    junk(o,S){const j=junk({add(){}},S,o);const g=j.g;return {group:g,update(t,k){const R=o.rock??.4;j.hull.position.y=Math.sin(t*1.6)*.12*R;j.hull.rotation.z=Math.sin(t*1.2)*.08*R;j.hull.rotation.x=Math.sin(t*1.9+1)*.1*R;
      if(o.breakAt!=null){const b=Math.max(0,Math.min(1,(k-o.breakAt)*3));j.masts[0].rotation.x=b*b*1.3;j.masts[0].position.y=1.1-b*.4;}
      if(o.tilt){j.hull.rotation.x+=k*k*o.tilt;j.hull.position.y-=k*k*(o.sink??0);}}};},
    // a small Japanese raid boat with four rowers and a torch; oars sweep
    raidboat(o,S){const g=new S.THREE.Group(),W='#5e4029',L=4;const hull=new S.THREE.Group();g.add(hull);S.box(L,.1,1.1,W,0,.12,0,hull);
      for(const s of [-1,1]){const p=S.box(L,.5,.07,W,0,.36,s*.58,hull);p.rotation.x=s*.22;S.box(L+.05,.07,.12,'#47301f',0,.62,s*.64,hull);}S.box(.08,.62,1.24,W,L/2,.38,0,hull).rotation.z=-.35;S.box(.08,.5,1.16,W,-L/2,.33,0,hull);
      const oars=[];for(let i=0;i<4;i++){const x=-1.3+i*.85,p=new S.THREE.Group();p.position.set(x,.2,0);hull.add(p);S.cyl(.2,.26,.7,'#2f3640',0,.5,0,p,10);S.ball(.13,'#c69570',0,1.0,0,p,2);S.cyl(.02,.27,.13,'#2a2622',0,1.13,0,p,12);
        for(const s of [-1,1]){const oa=new S.THREE.Group();oa.position.set(0,.6,s*.55);p.add(oa);const sh=S.cyl(.03,.03,1.8,'#b99a5a',0,0,s*.8,oa,6);sh.rotation.x=Math.PI/2+s*.5;oars.push([oa,s,i]);}}
      if(o.torch!==false){S.cyl(.03,.03,1.2,'#5a4030',L/2-.3,.9,0,hull,6);const f=S.mesh(new S.THREE.IcosahedronGeometry(.16,1),S.glow('#ffb050'),L/2-.3,1.55,0,hull);f.castShadow=false;const Lt=new S.THREE.PointLight('#ff9a40',5,8,1.5);Lt.position.set(L/2-.3,1.7,.3);hull.add(Lt);}
      return {group:g,update(t){hull.position.y=Math.sin(t*2)*.05;hull.rotation.z=Math.sin(t*1.5)*.04;oars.forEach(([oa,s,i])=>{oa.rotation.z=Math.sin(t*3.2)*.5;oa.rotation.x=Math.cos(t*3.2)*.15*s;});}};},
    // stones being lifted into the wall: a column of stones rises and settles by k
    buildstones(o,S){const g=new S.THREE.Group();const r=S.rng(4);const st=[];for(let i=0;i<(o.n||10);i++){const s=S.mesh(new S.THREE.DodecahedronGeometry(.3,1),['#7b766d','#8c867b','#66625b'][i%3],0,0,0,g);s.userData.p=[-1.8+(i%5)*.6,.3+Math.floor(i/5)*.5+1,0];s.rotation.set(r()*3,r()*3,r()*3);st.push(s);}
      return {group:g,update(t,k){st.forEach((s,i)=>{const a=Math.max(0,Math.min(1,k*1.6-i*.06));const [x,y,z]=s.userData.p;s.position.set(x,y*a-.5*(1-a)+Math.sin(a*Math.PI)*.5,z+(1-a)*1.5);s.visible=a>0;});}};},
    // a map of the sea between China, Korea and Japan with the fleet arrow moving east by k
    map(o,S){const g=new S.THREE.Group();S.box(3.4,.08,2.4,'#5a3e29',0,0,0,g);const sea=S.box(3.2,.02,2.2,'#8fa8ac',0,.05,0,g);
      const land=(x,z,w,d,rot=0)=>{const b=S.mesh(new S.THREE.CylinderGeometry(1,1,.03,20),'#d2bf92',x,.07,z,g);b.scale.set(w,1,d);b.rotation.y=rot;};land(-1.25,0,.45,1.05);land(-.35,-.55,.2,.42,.2);land(.9,.15,.18,.7,-.6);land(1.2,-.55,.15,.35,-.4);land(.55,.6,.18,.28,-.5);
      const ar=new S.THREE.Group();g.add(ar);const shaft=S.box(1,.03,.06,'#b3262b',0,.1,0,ar);const hd=S.mesh(new S.THREE.ConeGeometry(.1,.22,3),'#b3262b',.58,.1,0,ar);hd.rotation.z=-Math.PI/2;
      const ar2=ar.clone();g.add(ar2);
      return {group:g,update(t,k){const a=Math.min(1,k*1.3);ar.position.set(-.9+a*1.0,0,.35-a*.1);ar.rotation.y=.25;ar.scale.set(.3+a*.7,1,1);ar2.position.set(-.2+a*.55,0,-.4+a*.2);ar2.rotation.y=-.3;ar2.scale.set(.2+a*.5,1,1);}};},
    lightning(o,S){const g=new S.THREE.Group(),r=S.rng(o.seed||7);const pts=[];let x=0,y=0;for(let i=0;i<9;i++){pts.push([x,y]);x+=(r()-.5)*1.4;y-=1.1+r()*.6;}
      const bolt=new S.THREE.Group();g.add(bolt);for(let i=0;i<pts.length-1;i++){const [x1,y1]=pts[i],[x2,y2]=pts[i+1];const len=Math.hypot(x2-x1,y2-y1);const m=S.mesh(new S.THREE.BoxGeometry(.12,len,.12),S.glow('#eef4ff'),(x1+x2)/2,(y1+y2)/2,0,bolt);m.rotation.z=Math.atan2(x2-x1,y1-y2)*-1;m.castShadow=false;}
      const L=new S.THREE.PointLight('#dfe8ff',0,80,1);L.position.set(0,-4,4);g.add(L);
      return {group:g,update(t,k){const a=o.at??.3;const d=k-a;const on=(d>0&&d<.06)||(d>.1&&d<.14);bolt.visible=on;L.intensity=on?60:0;}};},
    splash(o,S){const g=new S.THREE.Group();const r=S.rng(8);S.many(g,90,new S.THREE.IcosahedronGeometry(.08,1),['#f1ece0','#bcd7e0'],()=>[(r()-.5)*1.4,r()*.3,(r()-.5)*.8,.6+r(),0,0,0],r);
      return {group:g,update(t,k){const s=Math.max(0,(k-(o.at??.5))/(1-(o.at??.5)));g.scale.set(1+s*2.5,.2+Math.sin(Math.min(1,s*1.5)*Math.PI)*4,1+s*2.5);g.visible=s>0;}};},
    // floating wreckage after the storm: planks, a broken mast with torn sail, a fallen banner
    debris(o,S){const g=new S.THREE.Group();const r=S.rng(o.seed||5);const items=[];for(let i=0;i<(o.n||14);i++){const p=S.box(1+r()*1.6,.1,.25+r()*.2,['#4a3424','#5a3e29','#3e2c1e'][i%3],(r()-.5)*9,.02,(r()-.5)*7,g);p.rotation.y=r()*3;items.push(p);}
      const m=new S.THREE.Group();m.position.set(.5,0,.5);g.add(m);S.cyl(.1,.1,4.5,'#3e2c1e',0,.05,0,m,10).rotation.z=Math.PI/2;const sl=S.box(2.2,.04,1.6,'#b4724a',-.6,.06,.9,m);sl.rotation.y=.3;for(let i=0;i<4;i++)S.box(2.3,.05,.06,'#2e2018',-.6,.08,.3+i*.4,m);
      const fl=S.box(.7,.03,1.6,'#9e2228',-2.5,.03,-1.5,g);return {group:g,update(t){items.forEach((p,i)=>{p.position.y=.02+Math.sin(t*1.3+i)*.04;});m.rotation.y=t*.05;m.position.y=Math.sin(t*1.1)*.04;}};},
    // the wreck on the seabed: keel timber, ribs, a stone-stocked wooden anchor, pottery jars
    wreck(o,S){const g=new S.THREE.Group();S.box(8,.35,.5,'#3b3a30',0,.18,0,g);for(let i=0;i<9;i++){const rb=S.box(.2,1.2+((i*37)%5)*.15,.22,'#46443a',-3.6+i*.9,.6,-.4+((i*13)%3)*.2,g);rb.rotation.z=((i*7)%5-2)*.1;rb.rotation.x=-.3;}
      const an=new S.THREE.Group();an.position.set(2.5,.15,1.6);an.rotation.y=-.5;g.add(an);S.box(3,.18,.18,'#4a4236',0,.12,0,an);S.box(.9,.3,.32,'#7e7a70',.4,.2,0,an).rotation.y=Math.PI/2;for(const s of [-1,1]){const f=S.box(1,.15,.15,'#4a4236',-1.3,.12,s*.35,an);f.rotation.y=s*.6;}
      for(let i=0;i<4;i++){const j=S.cyl(.16,.22,.5,'#7a5a40',-2+i*.55,.25,1.3+(i%2)*.3,g,14);j.rotation.z=i===2?1.4:0;S.cyl(.09,.16,.12,'#7a5a40',-2+i*.55,.55,1.3+(i%2)*.3,g,14).visible=i!==2;}
      return {group:g,update(){}};},
    // ranks of Yuan troops on deck or beach
    troops(o,S){const g=new S.THREE.Group();const r=S.rng(o.seed||3);for(let i=0;i<(o.n||24);i++){const p=new S.THREE.Group();p.position.set(((i%(o.cols||8))-(o.cols||8)/2)*.75+(r()-.5)*.2,0,-Math.floor(i/(o.cols||8))*.9);g.add(p);
      S.cyl(.2,.32,1.15,['#5a4a3a','#4a3e34','#6a543c'][i%3],0,.58,0,p,10);S.cyl(.16,.2,.32,'#3a3230',0,1.3,0,p,10);S.ball(.15,'#b88a64',0,1.58,0,p,2);const h=S.cyl(.06,.2,.3,'#5a5048',0,1.78,0,p,12);S.ball(.05,'#8e2324',0,1.95,0,p,1);
      S.cyl(.015,.015,2.3,'#6b5238',.26,1.1,0,p,6);S.cyl(0,.045,.22,'#a7b0b8',.26,2.35,0,p,6);}
      return {group:g,update(t){g.children.forEach((p,i)=>{p.rotation.z=Math.sin(t*1.6+i)*.03;});}};},
    rocks(o,S){const g=new S.THREE.Group();rockIsle(g,S,0,0,o.s||1,o.seed||3);return g;},
  },
  cast:{
    khan:{ skin:'#d2a67e', kimono:'#8a6a1e', trim:'#e0c060', hakama:'#4a2a1e', sash:'#8e2324', hair:'#1a1412', hat:'band', hairstyle:'topknot', beard:'long', age:2 },
    tokimune:{ skin:'#dcae88', kimono:'#2a3a5a', trim:'#d9cfb8', hakama:'#1e2636', sash:'#d9cfb8', hair:'#14100f', hat:null, hairstyle:'topknot', beard:null, armor:true, swords:true, guard:'#1e2636', age:0 },
    mongol:{ skin:'#c08a62', kimono:'#5a4a3a', trim:'#8e2324', hakama:'#3a3028', sash:'#8e2324', hair:'#17120f', hat:'jingasa', hairstyle:'wild', beard:'mustache', armor:true, swords:true, guard:'#3a3028', age:1 },
    samurai:{ skin:'#c69570', kimono:'#2f3a5a', trim:'#efe9dc', hakama:'#1f2430', sash:'#efe9dc', hair:'#17120f', hat:'band', hairstyle:'topknot', beard:'stubble', armor:true, swords:true, guard:'#1f2430', age:1 },
  }
};
