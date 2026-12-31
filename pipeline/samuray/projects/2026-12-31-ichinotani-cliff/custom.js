// Ichi-no-Tani (1184): a steep wooded cliff above the Taira camp and the sea, a mountain pass in pines,
// the camp with its curtain walls, red banners and moored ships, the shore where the ships pull away.
// Props: horse (with a braced, sliding stance), deer, riders sliding down the slope, riderless horses,
// flames, a Japanese ship, red Taira and white Minamoto banners, a curtain wall.
// the slope climbs toward +x (so it faces the sun): flat sand for x<XB, the face from XB to XT, the top beyond
const SL=.65, TN=Math.tan(SL), XB=-2, XT=6, TOP=(XT-XB)*TN;
export const sy=x=>x<=XB?0:x>=XT?TOP:(x-XB)*TN;
const ground=(g,S,c,size=120)=>{const m=S.mesh(new S.THREE.PlaneGeometry(size,size),c,0,0,0,g);m.rotation.x=-Math.PI/2;m.castShadow=false;return m;};
const sea=(g,S,x,z,w,d,c='#4f6a80')=>{const m=new S.THREE.Mesh(new S.THREE.PlaneGeometry(w,d),new S.THREE.MeshPhongMaterial({color:c,specular:'#ffe0c0',shininess:80}));m.rotation.x=-Math.PI/2;m.position.set(x,.03,z);m.receiveShadow=true;g.add(m);
  const r=S.rng(71);S.many(g,600,new S.THREE.PlaneGeometry(1.2,.05),['#9fb6c8','#d2dce2','#7f99ad'],()=>[x+(r()-.5)*w*.9,.05,z+(r()-.5)*d*.9,.6+r()*1.5,-Math.PI/2,0,(r()-.5)*.15],r,false);return m;};
// Japanese black pine
function pine(par,S,x,y,z,s=1,seed=1){const r=S.rng(seed);const g=new S.THREE.Group();g.position.set(x,y,z);g.scale.setScalar(s);par.add(g);
  const t1=S.cyl(.16,.26,2.6,'#4a3628',0,1.3,0,g,10);t1.rotation.z=(r()-.5)*.25;const t2=S.cyl(.11,.16,2.0,'#4a3628',.25,3.2,0,g,10);t2.rotation.z=-.3+(r()-.5)*.3;
  for(let i=0;i<6;i++){const p=S.ball(.9+r()*.45,['#2f4a34','#38563a','#2a4230'][i%3],(r()-.5)*2.2,2.6+i*.42+r()*.3,(r()-.5)*1.2,g,2);p.scale.set(1.2,.38,1);}return g;}
const rocks=(g,S,n,f,seed)=>{const r=S.rng(seed);S.many(g,n,new S.THREE.IcosahedronGeometry(.3,1),['#6d6558','#7d7466','#5a554c','#8a8170'],(i)=>f(r,i),r);};
// the slope as a height field: flat top, a 37 degree face, flat sand below
function slope(g,S,col){const geo=new S.THREE.PlaneGeometry(70,46,280,92);geo.rotateX(-Math.PI/2);const a=geo.attributes.position;
  for(let i=0;i<a.count;i++){const x=a.getX(i),z=a.getZ(i),on=x>XB-.4&&x<XT+.4,amp=Math.abs(z)<2.6?.035:on?.22:.05;a.setY(i,sy(x)+amp*(Math.sin(x*3.1+z*1.7)+Math.sin(z*4.3-x*2.2)*.7)+(on&&Math.abs(z)>3?Math.sin(z*.9+x*.5)*.5:0));}
  geo.computeVertexNormals();const m=S.mesh(geo,col,0,0,0,g);m.castShadow=false;return m;}
function curtain(par,S,x,z,len,ry=0,c='#e8e1d0',band='#8e2324'){const g=new S.THREE.Group();g.position.set(x,0,z);g.rotation.y=ry;par.add(g);const n=Math.max(1,Math.round(len/1.6));
  for(let i=0;i<=n;i++)S.cyl(.045,.05,2.3,'#5a4535',-len/2+i*len/n,1.15,0,g,8);
  for(let i=0;i<n;i++){const cx=-len/2+(i+.5)*len/n,w=len/n-.04;S.box(w,1.6,.03,c,cx,1.3,0,g);S.box(w,.22,.04,band,cx,1.75,0,g);S.box(w,.22,.04,band,cx,.92,0,g);}return g;}
function flag(par,S,x,z,col,h=3.6,lean=0,fallen=false){const b=new S.THREE.Group();b.position.set(x,fallen?.08:0,z);par.add(b);if(fallen){b.rotation.z=Math.PI/2-.05;b.rotation.y=lean;}else b.rotation.z=lean;
  S.cyl(.035,.04,h,'#6b5238',0,h/2,0,b,8);S.cyl(.02,.02,.72,'#6b5238',.36,h-.05,0,b,6).rotation.z=Math.PI/2;S.box(.68,1.7,.02,col,.37,h-.95,0,b);S.box(.68,.14,.03,col==='#ece6d6'?'#24222a':'#e8d9a8',.37,h-.24,0,b);return b;}
// Japanese ship: plank hull with raised bow, deck house, one mast with a mat sail
function ship(par,S,s=1,sail='#d8ccb0'){const g=new S.THREE.Group();g.scale.setScalar(s);par.add(g);const W='#6a4a30';
  const sh=new S.THREE.Shape();sh.moveTo(-2.6,.9);sh.lineTo(-2.3,0);sh.quadraticCurveTo(0,-.35,2.2,0);sh.lineTo(3.1,1.4);sh.lineTo(2.6,1.2);sh.quadraticCurveTo(0,.75,-2.6,.9);
  const hull=S.mesh(new S.THREE.ExtrudeGeometry(sh,{depth:1.5,bevelEnabled:true,bevelSize:.06,bevelThickness:.06,bevelSegments:2}),S.mat(W,{},'x'),0,0,-.75,g);
  for(let i=0;i<3;i++)S.box(5,.05,1.66,'#4a3322',-.1,.3+i*.2,0,g);S.box(4.8,.08,1.4,'#7d5a3a',0,.88,0,g);
  S.box(1.6,.9,1.2,'#7d5a3a',-1.2,1.35,0,g);const rf=S.box(1.9,.1,1.5,'#3d3530',-1.2,1.86,0,g);rf.rotation.z=.04;
  S.cyl(.06,.08,4.2,'#5a4030',.5,3,0,g,10);S.cyl(.04,.04,2.4,'#5a4030',.5,4.6,0,g,8).rotation.x=Math.PI/2;
  const sl=S.box(.05,2.6,2.2,sail,.55,3.2,0,g);for(let i=0;i<5;i++)S.box(.07,.04,2.24,'#8f7f62',.56,2.1+i*.55,0,g);
  S.mesh(new S.THREE.CircleGeometry(.45,24),S.glow('#8e2324'),.6,3.3,.01,g).rotation.y=Math.PI/2;
  for(let i=0;i<4;i++){const o=S.cyl(.03,.03,2.2,'#5a4030',-1.8+i*1.1,.5,.95,g,6);o.rotation.x=1.1;}return g;}
// a small 3D horseman for the slope: horse, rider in armour leaning back, optional banner on his back
function horseman(par,S,s,r,o){const g=new S.THREE.Group();g.scale.setScalar(s);par.add(g);const H=['#5a3a26','#3a2a20','#7a5232','#6b5a48'][Math.floor(r()*4)];
  const body=new S.THREE.Group();g.add(body);const b=S.ball(.5,H,0,1.15,0,body,2);b.scale.set(1.5,.8,.7);const n=S.cyl(.16,.24,.8,H,.72,1.55,0,body,10);n.rotation.z=-.7;const hd=S.cyl(.09,.15,.48,H,1.02,1.72,0,body,10);hd.rotation.z=-1.9;
  for(let i=0;i<6;i++){const m=S.ball(.06,'#1d1410',.6+i*.07,1.8-i*.05,0,body,1);m.scale.set(1,1.5,.5);}
  const tail=S.cyl(.04,.11,.7,'#1d1410',-.78,.95,0,body,8);tail.rotation.z=-.35;
  const legs=[];for(const [lx,lz] of [[.5,.18],[.5,-.18],[-.5,.18],[-.5,-.18]]){const l=new S.THREE.Group();l.position.set(lx,.95,lz);body.add(l);S.cyl(.07,.095,.5,H,0,-.25,0,l,8);S.cyl(.055,.07,.45,H,0,-.7,0,l,8);S.ball(.07,'#1a120e',0,-.94,0,l,1);legs.push(l);}
  const cl=S.cyl(.5,.5,.05,o.cloth||'#ece6d6',-.05,1.55,0,body,20);cl.scale.set(1,1,.75);
  let rider=null;if(o.rider!==false){rider=new S.THREE.Group();rider.position.set(-.05,1.55,0);rider.rotation.z=SL+.18;body.add(rider);const A=o.armor||'#33475e',K='#2a2426';
    for(const sz of [-1,1]){const th=S.cyl(.09,.08,.5,A,.12,-.05,sz*.26,rider,8);th.rotation.z=1.3;S.cyl(.07,.06,.45,K,.36,-.3,sz*.3,rider,8);}
    S.cyl(.2,.24,.7,A,0,.4,0,rider,12);S.box(.5,.18,.56,K,0,.1,0,rider);for(const sz of [-1,1]){const sp=S.box(.22,.28,.08,A,0,.62,sz*.27,rider);sp.rotation.x=sz*.3;const ar=S.cyl(.05,.05,.5,A,.2,.5,sz*.22,rider,8);ar.rotation.z=-1.1;}
    S.ball(.13,'#c99870',.02,.9,0,rider,2);const hm=S.mesh(new S.THREE.SphereGeometry(.17,20,10,0,Math.PI*2,0,Math.PI/2),K,0,.95,0,rider);S.cyl(.24,.26,.04,K,0,.92,0,rider,16);
    for(const sz of [-1,1]){const kw=S.box(.03,.24,.05,'#c9a34a',.08,1.14,sz*.08,rider);kw.rotation.x=-sz*.35;}
    if(o.flag)flag(rider,S,-.25,0,o.flag,1.5,0).position.set(-.22,.3,0);}
  return {g,body,legs,rider};}
export default {
  sets:{
    // the cliff seen from the side: pines on the top, a 37 degree face of rock and scrub, the Taira camp on the sand below, the sea beyond
    cliff(g,S){ground(g,S,'#b4a07a',140).position.y=-.02;slope(g,S,'#6e6352');sea(g,S,-48,0,64,90);S.ridge(g,-46,10,'#7d8aa8',3);
      const r=S.rng(8);for(let i=0;i<14;i++)pine(g,S,XT+1.5+r()*9,TOP,(r()-.5)*16-2,.9+r()*.5,i+2);
      for(let i=0;i<7;i++){const x=XT-r()*7.5;pine(g,S,x,sy(x)-.2,-3.2-r()*6,.6+r()*.3,i+40).rotation.z=-.12;}
      rocks(g,S,190,(r)=>{const x=XB+r()*(XT-XB),z=(r()-.5)*18;if(Math.abs(z)<2.2&&r()<.85)return [0,-9,0,.01,0,0,0];return [x,sy(x)+.05,z,.4+r()*1.4,r()*3,r()*3,r()*3];},12);
      S.many(g,260,new S.THREE.IcosahedronGeometry(.35,1),['#3f5134','#4b5d3a','#55623f','#6b6a44'],()=>{const x=XB+r()*(XT-XB),z=(r()-.5)*20;return [x,sy(x)+.1,Math.abs(z)<2.4?z+(z<0?-2.6:2.6):z,.4+r()*.8,0,r()*3,0];},r);
      S.grass(g,1600,['#7d7652','#6f6a48','#8c8458'],(x,z)=>false,.8,S.rng(5)).position.set(12,TOP,-3);
      curtain(g,S,-8.5,-2.6,7,0);curtain(g,S,-5,-.2,4.6,Math.PI/2);curtain(g,S,-12,-.2,4.6,Math.PI/2);for(let i=0;i<4;i++)flag(g,S,-11.4+i*1.9,-3.4,'#9e2228',3.8,(r()-.5)*.08);
      S.hall(g,-8.6,-6.5,6);for(let i=0;i<3;i++)S.lantern(g,-6-i*2.5,.8,.9,false);},
    // a mountain pass before dawn: rocky path between pines
    pass(g,S){ground(g,S,'#5d5444');const p=S.mesh(new S.THREE.PlaneGeometry(2.6,40),'#7a6c55',0,.015,-12,g);p.rotation.x=-Math.PI/2;p.castShadow=false;
      S.ridge(g,-55,9,'#55628a',4);S.ridge(g,-40,5,'#3f4b6e',9);const r=S.rng(19);
      for(let i=0;i<18;i++){const sx=i%2?1:-1;pine(g,S,sx*(2.6+r()*5),0,2-i*2.2-r(),.9+r()*.5,i+60);}
      rocks(g,S,120,(r)=>{let x=(r()-.5)*16;if(Math.abs(x)<1.4)x+=x<0?-1.6:1.6;return [x,.05,3-r()*24,.5+r()*1.6,r()*3,r()*3,r()*3];},23);
      S.grass(g,1600,['#5e5a3e','#6f6a48','#4e4c36'],(x,z)=>Math.abs(x)<1.5,.9,S.rng(4));},
    // the Taira camp on the beach: curtain walls, red banners, a hall, ships moored behind
    camp(g,S){ground(g,S,'#b09c76');sea(g,S,0,-30,90,36);S.ridge(g,-60,7,'#7d8aa8',5);const r=S.rng(31);
      curtain(g,S,0,-3.4,10,0);curtain(g,S,-5,-.6,5.6,Math.PI/2);curtain(g,S,5,-.6,5.6,Math.PI/2);
      for(let i=0;i<5;i++)flag(g,S,-4+i*2,-4.3,'#9e2228',4,(r()-.5)*.08);S.hall(g,0,-8,8);
      for(let i=0;i<3;i++){const s=ship(g,S,.9);s.position.set(-9+i*8,0,-16-r()*3);s.rotation.y=(r()-.5)*.5;}
      S.lantern(g,-2.6,-1.6,1,true);S.lantern(g,2.8,-1.8,1,true);for(let i=0;i<6;i++){const sp=S.cyl(.02,.02,2.6,'#5a4535',3.6+i*.12,1.2,-2.6,g,6);sp.rotation.z=.08;}
      rocks(g,S,40,(r)=>[(r()-.5)*20,.04,3-r()*6,.3+r()*.6,r()*3,r()*3,r()*3],7);},
    // the shore after the attack: wet sand, fallen red banners, the open sea
    shore(g,S){ground(g,S,'#a8946e');sea(g,S,0,-26,100,40,'#53708a');S.ridge(g,-70,8,'#8b84a6',5);S.ridge(g,-58,4,'#6a6a8e',11);const r=S.rng(52);
      for(let i=0;i<5;i++)flag(g,S,-5+i*2.6+r(),-1-r()*3,'#9e2228',3.4,r()*3,true);rocks(g,S,50,(r)=>[(r()-.5)*24,.04,2-r()*6,.3+r()*.8,r()*3,r()*3,r()*3],9);},
  },
  props:{
    // a horse facing +x. o.gallop leg speed, o.brace sits back on its haunches to slide, o.rider adds a 3D rider (for horses on the slope)
    horse(o,S){const g=new S.THREE.Group(),C=o.color||'#6a3f26',D='#22150f';const body=new S.THREE.Group();g.add(body);
      const sph=(r,c,x,y,z,par,sx=1,sy=1,sz=1)=>{const m=S.mesh(new S.THREE.SphereGeometry(r,36,24),c,x,y,z,par);m.scale.set(sx,sy,sz);return m;};
      const tube=(r0,r1,h,c,x,y,z,par,rz)=>{const m=S.mesh(new S.THREE.CylinderGeometry(r0,r1,h,24),c,x,y,z,par);m.rotation.z=rz||0;return m;};
      sph(.5,C,0,1.2,0,body,1.55,.85,.72);sph(.42,C,.55,1.24,0,body,1.05,1,.82);sph(.44,C,-.6,1.27,0,body,1,1,.86);
      tube(.19,.3,.95,C,.95,1.64,0,body,-.62);sph(.2,C,1.12,1.92,0,body,1.1,1,.8);const hd=new S.THREE.Group();hd.position.set(1.3,1.98,0);hd.rotation.z=-.5;body.add(hd);
      sph(.17,C,0,0,0,hd,1,1,.85);tube(.11,.15,.42,C,0,-.25,0,hd,0);sph(.12,'#3c241a',0,-.46,0,hd,1,1,1);
      for(const sz of [-1,1]){tube(.0,.05,.18,C,-.06,.2,sz*.07,hd,0);sph(.03,'#0c0806',.08,-.05,sz*.14,hd);}
      S.box(.03,.3,.36,'#8e2324',.05,-.2,0,hd);
      for(let i=0;i<10;i++){const m=sph(.07,D,.72+i*.055,1.92-i*.045,0,body,1.2,1.6,.5);m.rotation.z=-.6;}
      const tl=new S.THREE.Group();tl.position.set(-1.12,1.35,0);body.add(tl);tube(.05,.12,.9,D,-.12,-.42,0,tl,-.3);sph(.1,D,-.28,-.86,0,tl,1,1.5,1);
      const legs=[];for(const [x,z] of [[.6,.2],[.6,-.2],[-.6,.2],[-.6,-.2]]){const l=new S.THREE.Group();l.position.set(x,1.0,z);body.add(l);tube(.09,.12,.6,C,0,-.3,0,l,0);tube(.06,.075,.55,C,0,-.82,0,l,0);sph(.08,'#1a120e',0,-1.1,0,l,1,.6,1);legs.push(l);}
      const cl=S.mesh(new S.THREE.CylinderGeometry(.62,.62,.04,32),o.cloth||'#ece6d6',-.05,1.6,0,body);cl.scale.set(1,1,.78);
      sph(.36,'#2a1c18',-.05,1.6,0,body,1.1,.3,.8);for(const sz of [-1,1])tube(.015,.015,.5,'#3a2a20',-.05,1.3,sz*.42,body,0);
      const G=o.gallop??0,B=o.brace?1:0;
      return {group:g,update(t){body.position.y=Math.abs(Math.sin(t*G*2))*.08*Math.min(1,G)-B*.12;body.rotation.z=Math.sin(t*G*2)*.04*Math.min(1,G)+Math.sin(t*1.3)*.01+B*.12;tl.rotation.z=Math.sin(t*2.5)*.15+G*.1;hd.rotation.z=-.5+B*(.25+Math.sin(t*3)*.05);
        legs.forEach((l,i)=>l.rotation.z=B?(i<2?.5+Math.sin(t*5+i)*.08:.55+Math.sin(t*4+i)*.06):Math.sin(t*G*4+(i<2?0:1.6)+(i%2)*.5)*.55*Math.min(1,G));}};},
    // a deer bounding down the rocks, facing +x
    deer(o,S){const g=new S.THREE.Group(),C='#9a6a3e',W='#e8dcc4';const body=new S.THREE.Group();g.add(body);
      const b=S.ball(.36,C,0,.95,0,body,3);b.scale.set(1.45,.72,.62);const bl=S.ball(.3,W,-.05,.82,0,body,2);bl.scale.set(1.3,.4,.5);
      const r=S.rng(3);for(let i=0;i<14;i++)S.ball(.035,W,(r()-.5)*.8,1.08+r()*.1,(r()<.5?-1:1)*.2,body,1);
      const n=S.cyl(.08,.14,.55,C,.42,1.25,0,body,12);n.rotation.z=-.55;const hd=new S.THREE.Group();hd.position.set(.6,1.5,0);body.add(hd);
      const h=S.ball(.12,C,0,0,0,hd,2);h.scale.set(1.5,.9,.8);S.ball(.05,'#1a120e',.2,-.03,0,hd,1);for(const sz of [-1,1]){const e=S.cyl(0,.05,.18,C,-.05,.12,sz*.08,hd,8);e.rotation.x=sz*.6;S.ball(.02,'#0c0806',.08,.03,sz*.09,hd,1);
        const an=S.cyl(.015,.025,.35,'#d8c8a8',-.04,.28,sz*.06,hd,6);an.rotation.x=sz*.3;const t2=S.cyl(.01,.015,.16,'#d8c8a8',.02,.38,sz*.1,hd,6);t2.rotation.z=-.7;}
      S.ball(.07,W,-.52,1.05,0,body,1);
      const legs=[];for(const [x,z] of [[.36,.12],[.36,-.12],[-.36,.12],[-.36,-.12]]){const l=new S.THREE.Group();l.position.set(x,.8,z);body.add(l);S.cyl(.045,.06,.42,C,0,-.21,0,l,8);S.cyl(.025,.035,.4,C,0,-.6,0,l,8);S.ball(.035,'#1a120e',0,-.8,0,l,1);legs.push(l);}
      return {group:g,update(t){const ph=(t*1.6)%1,j=Math.sin(ph*Math.PI);body.position.y=j*.45;body.rotation.z=(ph<.5?.25:-.3)*j;
        legs.forEach((l,i)=>l.rotation.z=i<2?(ph<.5?.9:-.2)*j:(ph<.5?-.7:.5)*j);}};},
    // riders sliding down the 37 degree face; the prop sits at [0,0,0] and follows the slope by itself.
    // o.n riders, o.x0 start, o.dist how far they slide over the shot, o.rider:false for riderless horses, o.fall index of one that stumbles
    descent(o,S){const g=new S.THREE.Group(),r=S.rng(o.seed||5),U=[];const n=o.n||10;
      for(let i=0;i<n;i++){const u=horseman(g,S,o.s||.85,r,{rider:o.rider,flag:o.rider===false?null:(i%3===1?'#ece6d6':null),armor:['#33475e','#4a4f3a','#5a3f3a','#2f3a4a'][i%4],cloth:o.rider===false?'#8e2324':'#ece6d6'});
        U.push({u,x:(o.x0??6.5)+(i%(o.cols||4))*1.7+Math.floor(i/(o.cols||4))*.9+r()*.4,z:(o.z0??0)+((i%(o.cols||4))-1.5)*(o.zs??.75)+(r()-.5)*.3,ph:r()*6});}
      return {group:g,update(t,k){U.forEach((e,i)=>{const fall=i===o.fall;const x=Math.max(XB-3,e.x-(o.dist??4)*k*(fall?1.3:1)),onS=x>XB&&x<XT;e.u.g.position.set(x,sy(x),e.z);e.u.g.rotation.set(fall?Math.min(1.35,k*2.2):0,Math.PI,onS?-SL:0);
        const sl=onS?1:0;e.u.body.rotation.z=sl*.12+Math.sin(t*6+e.ph)*.03;e.u.body.position.y=-sl*.1+Math.abs(Math.sin(t*7+e.ph))*.03;
        e.u.legs.forEach((l,j)=>l.rotation.z=sl?(j<2?.5:.55)+Math.sin(t*5+j+e.ph)*.1:Math.sin(t*5+j*1.6+e.ph)*.3);});}};},
    // a group of horsemen standing or walking on flat ground (the climb, the edge)
    band(o,S){const g=new S.THREE.Group(),r=S.rng(o.seed||9),U=[];for(let i=0;i<(o.n||8);i++){const u=horseman(g,S,o.s||.85,r,{flag:i%3===0?'#ece6d6':null,armor:['#33475e','#4a4f3a','#5a3f3a','#2f3a4a'][i%4]});u.g.rotation.y=o.face||0;
        u.g.position.set(-(i%(o.cols||3))*1.9-r()*.5,0,-Math.floor(i/(o.cols||3))*1.4+(r()-.5)*.4);u.rider.rotation.z=.05;U.push(u);}
      return {group:g,update(t){U.forEach((u,i)=>{u.body.position.y=Math.abs(Math.sin(t*3+i))*.03*(o.walk??1);u.legs.forEach((l,j)=>l.rotation.z=Math.sin(t*4+j*1.6+i)*.3*(o.walk??1));});}};},
    // flames on a curtain wall / camp: glowing tongues that flicker, a warm light
    fire(o,S){const g=new S.THREE.Group(),r=S.rng(o.seed||4),F=[];const w=o.w||4;
      for(let i=0;i<(o.n||22);i++){const c=['#ff8a2a','#ffb347','#ff6a1a','#ffd27a'][i%4];const m=S.mesh(new S.THREE.ConeGeometry(.22+r()*.25,1+r()*1.4,8),S.glow(c),(r()-.5)*w,0,(r()-.5)*.6,g);m.castShadow=false;F.push([m,r()*6,.6+r()*.8]);}
      const l=new S.THREE.PointLight('#ff8a3a',14,12,1.4);l.position.set(0,1.5,1.2);g.add(l);
      return {group:g,update(t,k){const grow=Math.min(1,.35+k*1.3);F.forEach(([m,ph,s],i)=>{const f=1+Math.sin(t*9+ph)*.18+Math.sin(t*13+ph*2)*.1;m.scale.set(f*grow,s*f*grow,f*grow);m.position.y=m.geometry.parameters.height*s*f*grow/2;m.rotation.z=Math.sin(t*4+ph)*.12;});l.intensity=10+Math.sin(t*11)*3;}};},
    // a ship under sail; posTo moves it out to sea
    ship(o,S){const g=new S.THREE.Group();ship(g,S,1,o.sail);return {group:g,update(t){g.rotation.z=Math.sin(t*1.1)*.03;g.position.y=Math.sin(t*1.4)*.05;}};},
    // red (Taira) or white (Minamoto) banners in a row, waving
    banners(o,S){const g=new S.THREE.Group(),r=S.rng(o.seed||2),B=[];const n=o.n||5,w=o.w||6;for(let i=0;i<n;i++)B.push(flag(g,S,-w/2+i*w/Math.max(1,n-1),(r()-.5)*.6,o.color||'#9e2228',o.h||3.8,(r()-.5)*.06));
      return {group:g,update(t){B.forEach((b,i)=>b.children[2].rotation.y=Math.sin(t*2+i)*.25);}};},
    curtain(o,S){const g=new S.THREE.Group();curtain(g,S,0,0,o.len||6,0);return {group:g};},
    pine(o,S){const g=new S.THREE.Group();pine(g,S,0,0,0,o.s||1,o.seed||3);return {group:g};},
  },
  cast:{
    yoshitsune:{ skin:'#e2b994', kimono:'#e9e2d0', trim:'#8e2324', hakama:'#3b2f4a', sash:'#c9a34a', hair:'#120d0c', hat:null, hairstyle:'topknot', beard:null, armor:true, swords:true, guard:'#3b2f4a', age:0 },
    hunter:{ skin:'#b98258', kimono:'#6b5338', trim:'#a89a7c', hakama:'#4a3d2e', sash:'#2e2621', hair:'#d6d0c4', hat:'band', hairstyle:'topknot', beard:'long', age:3 },
    taira:{ skin:'#d2a27b', kimono:'#8e2324', trim:'#e8d9a8', hakama:'#2a1d1f', sash:'#e8d9a8', hair:'#14100f', hat:'jingasa', hairstyle:'topknot', beard:'stubble', armor:true, swords:true, guard:'#2a1d1f', age:1 },
  }
};
