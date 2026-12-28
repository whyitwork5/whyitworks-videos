// Tsukahara Bokuden and the "school of no sword" (legend, Lake Biwa): calm lake with misty ridges, pebble shore,
// Kashima shrine with a red torii, the ferry with a straw canopy, the rocky islet with a pine, the oar, ripples, the chronicle scroll
const LAKE='#567f93';
const water=(g,S,c=LAKE,n=900)=>{const m=new S.THREE.Mesh(new S.THREE.PlaneGeometry(200,200),new S.THREE.MeshPhongMaterial({color:c,specular:'#d8e8ee',shininess:70}));m.rotation.x=-Math.PI/2;m.position.y=-.04;m.receiveShadow=true;g.add(m);
  const r=S.rng(57);S.many(g,n,new S.THREE.PlaneGeometry(.8,.04),['#9cbccb','#c4dbe3','#74a0b3'],()=>[(r()-.5)*50,-.02,-r()*55+8,.5+r()*1.5,-Math.PI/2,0,(r()-.5)*.15],r,false);};
const pine=(par,S,x,y,z,s=1,seed=3)=>{const r=S.rng(seed);const t=new S.THREE.Group();t.position.set(x,y,z);t.scale.setScalar(s);par.add(t);const tr=S.cyl(.08,.16,2.4,'#4a3528',0,1.2,0,t,10);tr.rotation.z=.22;
  for(let i=0;i<4;i++){const c=S.ball(.72-i*.1,'#32502f',.3+(r()-.5)*.7,2.0+i*.42,(r()-.5)*.4,t);c.scale.set(1.6,.42,1.1);}return t;};
const rockMound=(par,S,seed=5,s=1)=>{const r=S.rng(seed);const g=new S.THREE.Group();g.scale.setScalar(s);par.add(g);
  const cols=['#6f6a62','#7f786d','#5e5a54','#8a8276'];
  const top=S.ball(1.3,'#7a7368',0,-.35,0,g,4);top.scale.set(1.35,.62,1.05);
  for(let i=0;i<11;i++){const a=r()*6.3,d=1.1+r()*.7;const b=S.ball(.32+r()*.42,cols[i%4],Math.cos(a)*d,.0,Math.sin(a)*d*.8,g,3);b.scale.y=.55+r()*.3;}
  S.many(g,40,new S.THREE.ConeGeometry(.05,.22,5),['#5d6a3a','#6f7a44','#4f5c33'],()=>{const a=r()*6.3,d=r()*1.0;return [Math.cos(a)*d,.42-d*.12,Math.sin(a)*d*.7,1+r(),0,r()*3,(r()-.5)*.3];},r);
  const foam=S.rng(seed+2);S.many(g,80,new S.THREE.IcosahedronGeometry(.05,1),['#eef4f4','#cfe1e6'],()=>{const a=foam()*6.3,d=1.75+foam()*.5;return [Math.cos(a)*d,.0,Math.sin(a)*d*.8,.7+foam(),0,0,0];},foam,false);
  return g;};
const lanternStone=(par,S,x,z,s=1)=>{const g=new S.THREE.Group();g.position.set(x,0,z);g.scale.setScalar(s);par.add(g);const C='#8b867c';
  S.cyl(.32,.4,.18,C,0,.09,0,g,8);S.cyl(.09,.11,.9,C,0,.6,0,g,10);S.box(.5,.12,.5,C,0,1.1,0,g);S.box(.36,.36,.36,'#77726a',0,1.33,0,g);S.mesh(new S.THREE.BoxGeometry(.2,.2,.38),S.glow('#ffd590'),0,1.33,0,g);
  const roof=S.mesh(new S.THREE.ConeGeometry(.5,.3,4),C,0,1.66,0,g);roof.rotation.y=Math.PI/4;S.ball(.07,C,0,1.85,0,g,2);return g;};
function torii(par,S,x,z,s=1){const g=new S.THREE.Group();g.position.set(x,0,z);g.scale.setScalar(s);par.add(g);const R='#b8382a',K='#1f1a1a';
  for(const sx of [-1.5,1.5]){S.cyl(.17,.2,4.2,R,sx,2.1,0,g,20);S.cyl(.24,.24,.35,K,sx,.17,0,g,20);}
  const kasagi=S.box(4.9,.26,.42,K,0,4.35,0,g);for(const sx of [-1,1]){const tip=S.box(.6,.24,.42,K,sx*2.6,4.42,0,g);tip.rotation.z=sx*.12;}
  S.box(4.5,.22,.36,R,0,4.12,0,g);S.box(4.0,.22,.3,R,0,3.45,0,g);S.box(.3,.6,.32,R,0,3.8,0,g);S.box(.5,.68,.06,'#2a2422',0,3.78,.2,g);return g;}
function cedar(par,S,x,z,s=1){const g=new S.THREE.Group();g.position.set(x,0,z);g.scale.setScalar(s);par.add(g);S.cyl(.18,.3,6,'#5a3b2a',0,3,0,g,10);
  for(let i=0;i<5;i++)S.mesh(new S.THREE.ConeGeometry(1.4-i*.22,1.6,10),'#2f4a2e',0,2.6+i*1.0,0,g);return g;}
export default {
  sets:{
    // Lake Biwa by day: wide calm water, layered misty ridges, a far islet
    lake(g,S){water(g,S);S.ridge(g,-60,7,'#9aa8bb',3);S.ridge(g,-48,4.5,'#7f8ea6',7);S.ridge(g,-38,2.4,'#62728c',11);
      const far=new S.THREE.Group();far.position.set(-9,0,-24);g.add(far);rockMound(far,S,9,1.1);pine(far,S,.2,.3,0,1,4);},
    // pebble shore where Kaze stands; reeds, a moored skiff, the lake behind
    shore(g,S){water(g,S,'#4f7488',700);S.ridge(g,-58,6.5,'#8d93b0',5);S.ridge(g,-44,3.4,'#646d8c',9);
      const b=S.mesh(new S.THREE.PlaneGeometry(60,14),'#9c917e',0,.0,6,g);b.rotation.x=-Math.PI/2;b.castShadow=false;
      const r=S.rng(17);S.many(g,260,new S.THREE.IcosahedronGeometry(.09,1),['#7b766c','#8f887b','#655f57','#a39a8a'],()=>[(r()-.5)*22,.02,-.6+r()*8,.6+r()*1.8,r()*3,r()*3,0],r);
      S.many(g,900,new S.THREE.ConeGeometry(.025,1.4,4),['#7d7a44','#958d55','#6a6a3a'],()=>{let x;do{x=(r()-.5)*20;}while(Math.abs(x)<2.2);return [x,.6,-.6-r()*1.4,.7+r()*.7,(r()-.5)*.25,0,(r()-.5)*.25];},r,false);
      lanternStone(g,S,-2.6,-1.6,1.1);const sk=new S.THREE.Group();sk.position.set(3.4,0,-3.2);sk.rotation.y=.5;g.add(sk);S.box(3,.1,.8,'#5e4029',0,.1,0,sk);for(const s of [-1,1]){const p=S.box(3,.36,.06,'#4f3624',0,.28,s*.42,sk);p.rotation.x=s*.2;}},
    // Kashima: gravel, red torii, cedars, stone lanterns
    shrine(g,S){const gr=S.mesh(new S.THREE.PlaneGeometry(80,80),'#b9ae98',0,0,0,g);gr.rotation.x=-Math.PI/2;gr.castShadow=false;
      const r=S.rng(23);S.many(g,700,new S.THREE.IcosahedronGeometry(.04,0),['#a59b86','#c8bfaa','#8d8574'],()=>[(r()-.5)*16,.01,4-r()*16,.8+r(),r()*3,r()*3,0],r,false);
      const path=S.mesh(new S.THREE.PlaneGeometry(2.4,40),'#d3cab4',0,.01,-10,g);path.rotation.x=-Math.PI/2;path.castShadow=false;
      torii(g,S,0,-5,1.1);torii(g,S,0,-16,.9);for(const z of [-2,-8,-12])for(const sx of [-1,1])lanternStone(g,S,sx*2.2,z,1);
      for(let i=0;i<14;i++){const sx=i%2?1:-1;cedar(g,S,sx*(4.5+r()*4),-2-i*2.2-r()*2,1+r()*.5);}
      const hall=new S.THREE.Group();hall.position.set(0,0,-26);g.add(hall);S.box(8,2.6,4,'#7a3a2a',0,1.6,0,hall);const rf=S.mesh(new S.THREE.ConeGeometry(6.4,2.4,4),'#3a3430',0,4.0,0,hall);rf.rotation.y=Math.PI/4;rf.scale.set(1,1,.55);},
  },
  props:{
    // the ferry: long planked hull, straw canopy on posts at the stern, rocking; o.rock scales the motion
    ferry(o,S){const g=new S.THREE.Group(),W='#5e4029',L=6.2;const hull=new S.THREE.Group();g.add(hull);
      S.box(L,.1,1.5,W,0,.12,0,hull);for(const s of [-1,1]){const p=S.box(L,.55,.08,'#5a3d27',0,.38,s*.78,hull);p.rotation.x=s*.22;S.box(L+.05,.08,.14,'#47301f',0,.67,s*.86,hull);for(let i=0;i<3;i++)S.box(L,.012,.09,'#3e2a1b',0,.2+i*.16,s*.79+s*.02,hull);}
      const bw=S.box(.1,.75,1.7,W,L/2+.08,.45,0,hull);bw.rotation.z=-.42;S.box(.1,.6,1.6,W,-L/2,.38,0,hull);for(const x of [-.4,1.0,2.2])S.box(.14,.07,1.6,'#7a5638',x,.45,0,hull);
      const can=new S.THREE.Group();can.position.set(-2.45,0,0);hull.add(can);for(const [x,z] of [[-.55,-.7],[-.55,.7],[.55,-.7],[.55,.7]])S.cyl(.04,.045,2.5,'#6b5238',x,1.45,z,can,8);
      for(const s of [-1,1]){const rf=S.box(1.4,.08,1.05,'#b49a62',0,2.76,s*.45,can);rf.rotation.x=s*.38;const rr=S.rng(4);S.many(can,26,new S.THREE.BoxGeometry(.02,.02,1.0),['#9c8450','#c2a96f'],()=>[-.65+rr()*1.3,2.8,s*.45,1,s*.38,0,0],rr);}
      S.box(1.5,.06,.08,'#6b5238',0,2.96,0,can);
      // cargo: bundles and a barrel
      S.cyl(.24,.24,.5,'#6c4a2e',1.6,.42,.35,hull,14);S.box(.5,.32,.4,'#a89670',2.4,.33,-.35,hull);
      const R=o.rock??1;return {group:g,update(t){hull.position.y=Math.sin(t*1.5)*.05*R;hull.rotation.z=Math.sin(t*1.1)*.03*R;hull.rotation.x=Math.sin(t*1.7)*.025*R;}};},
    // the rocky islet with a pine; standing top near y .5
    islet(o,S){const g=new S.THREE.Group();rockMound(g,S,o.seed||5,1);if(o.pine!==false)pine(g,S,-1.0,.25,-.5,.9,6);return g;},
    // the oar driven against the rock: o.push animates the shove (tip hits, shaft bends forward)
    oar(o,S){const g=new S.THREE.Group(),a=new S.THREE.Group();g.add(a);S.cyl(.05,.055,3.2,'#8b6a45',0,1.6,0,a,14);const bl=S.mesh(new S.THREE.CylinderGeometry(.13,.17,.8,16),'#7d5d3c',0,-.2,0,a);bl.scale.z=.28;S.cyl(.06,.06,.2,'#3a2a20',0,3.1,0,a,12);
      return {group:g,update(t,k){const p=o.push?Math.min(1,Math.max(0,(k-.25)/.35)):0;a.rotation.z=(o.lean??-.5)-p*.3;a.position.x=p*.15;}};},
    // expanding ripples on the water
    ripple(o,S){const g=new S.THREE.Group();const rings=[];for(let i=0;i<4;i++){const m=new S.THREE.Mesh(new S.THREE.RingGeometry(.9,1,48),new S.THREE.MeshBasicMaterial({color:'#e6f1f3',transparent:true,opacity:.6,side:S.THREE.DoubleSide}));m.rotation.x=-Math.PI/2;m.position.y=.02;g.add(m);rings.push(m);}
      return {group:g,update(t){rings.forEach((m,i)=>{const s=((t*.6+i*.25)%1);m.scale.setScalar(.3+s*3);m.material.opacity=.6*(1-s);});}};},
    // the old chronicle: an open scroll with columns of ink
    chronicle(o,S){const g=new S.THREE.Group();const p=S.box(3.2,.02,1.3,'#e8dcc0',0,0,0,g);for(const x of [-1.65,1.65]){S.cyl(.07,.07,1.45,'#5a3a22',x,.04,0,g,14).rotation.x=Math.PI/2;S.cyl(.09,.09,.06,'#c9a34a',x,.04,.74,g,14).rotation.x=Math.PI/2;}
      const r=S.rng(12);for(let c=0;c<13;c++)for(let i=0;i<7;i++)if(r()>.2)S.box(.09,.012,.09+r()*.06,'#231c1a',1.35-c*.22,.015,-.45+i*.15,g);S.box(.14,.012,.14,'#b3262b',-1.2,.016,.42,g);
      return {group:g,update(t){g.rotation.y=Math.sin(t*.4)*.04;}};},
  },
  cast:{
    bokuden:{ skin:'#c99a72', kimono:'#34465a', trim:'#cfc6b0', hakama:'#262a31', sash:'#cfc6b0', hair:'#8f8a84', hat:null, hairstyle:'topknot', beard:'long', swords:true, guard:'#262a31', age:2 },
    challenger:{ skin:'#d8a982', kimono:'#7a2f24', trim:'#d9b46a', hakama:'#2b2326', sash:'#d9b46a', hair:'#130e0c', hat:null, hairstyle:'wild', beard:'stubble', swords:true, scar:true, guard:'#2b2326', age:0 },
    ferryman:{ skin:'#b9875d', kimono:'#6f6a58', trim:'#a59a7c', hakama:'#4a4538', sash:'#3a342c', hair:'#17120f', hat:'kasa', hairstyle:'topknot', beard:'stubble', age:1 },
  }
};
