// Yasuke (1579-1582): Kyoto street with crowd, Jesuit house door, nanban ship, wash tub, Honno-ji in flames, stipend tray, fallen banner
const ground=(g,S,c,size=70)=>{const m=S.mesh(new S.THREE.PlaneGeometry(size,size),c,0,0,0,g);m.rotation.x=-Math.PI/2;m.castShadow=false;return m;};
const water=(g,S,c='#2f5f78')=>{const m=new S.THREE.Mesh(new S.THREE.PlaneGeometry(160,160),new S.THREE.MeshPhongMaterial({color:c,specular:'#cfe6f0',shininess:70}));m.rotation.x=-Math.PI/2;m.position.y=-.04;m.receiveShadow=true;g.add(m);
  const r=S.rng(91);S.many(g,900,new S.THREE.PlaneGeometry(.9,.05),['#8fb7c8','#bcd7e0','#6e9bb0'],()=>[(r()-.5)*40,-.02,-r()*40+6,.6+r()*1.4,-Math.PI/2,0,(r()-.5)*.2],r,false);};
// little townsperson: body, head, hair knot; used in instanced-free groups for variety
const person=(par,S,x,z,s,c,skin,r)=>{const p=new S.THREE.Group();p.position.set(x,0,z);p.scale.setScalar(s);par.add(p);
  const b=S.cyl(.2,.34,1.25,c,0,.62,0,p,12);S.cyl(.13,.2,.3,c,0,1.32,0,p,12);S.ball(.17,skin,0,1.62,0,p,2);S.ball(.14,'#16110e',0,1.71,-.03,p,2).scale.y=.6;
  for(const sx of [-1,1]){const a=S.cyl(.06,.08,.65,c,sx*.26,1.05,0,p,8);a.rotation.z=sx*.25;}p.rotation.y=(r()-.5)*.6;return p;};
const machiya=(g,S,x,z,w,rot,r)=>{const h=new S.THREE.Group();h.position.set(x,0,z);h.rotation.y=rot;g.add(h);
  S.box(w,2.4,2.6,'#d9c8a4',0,1.2,0,h);for(let i=0;i<=4;i++)S.box(.14,2.5,.14,'#4e3a2c',-w/2+i*w/4,1.25,1.32,h);
  for(let i=0;i<4;i++){const cx=-w/2+(i+.5)*w/4;S.box(w/4-.25,.9,.05,'#5a4130',cx,1.5,1.33,h);for(let j=0;j<6;j++)S.box(.03,.9,.07,'#3a2a20',cx-(w/4-.25)/2+(j+.5)*(w/4-.25)/6,1.5,1.36,h);}
  S.box(w,.12,.4,'#4e3a2c',0,2.45,1.35,h);const rf=S.box(w+.4,.12,2.0,'#3d4350',0,2.75,.75,h);rf.rotation.x=.38;const rf2=S.box(w+.4,.12,2.0,'#3d4350',0,2.75,-.75,h);rf2.rotation.x=-.38;S.box(w+.5,.16,.2,'#2a303b',0,3.12,0,h);
  const nr=S.box(w*.3,1.0,.03,['#33405f','#6e1f22','#3f5236'][Math.floor(r()*3)],-w*.25,2.0,1.42,h);nr.castShadow=false;return h;};
const flames=(par,S,n,spread,seed)=>{const r=S.rng(seed);const g=new S.THREE.Group();par.add(g);const L=[];
  for(let i=0;i<n;i++){const c=new S.THREE.Mesh(new S.THREE.ConeGeometry(.35+r()*.35,1.4+r()*1.6,10),S.glow(['#ff8a2a','#ffb347','#ff5a1f','#ffd27a'][i%4]));c.position.set((r()-.5)*spread,.7+r()*.6,(r()-.5)*1.2);c.castShadow=false;g.add(c);L.push([c,r()*6,c.position.y]);}
  return {g,step(t){for(const [c,ph,y] of L){const s=1+.25*Math.sin(t*9+ph);c.scale.set(1/s*1.1,s,1/s*1.1);c.position.y=y+.15*Math.sin(t*7+ph);}}};};
export default {
  sets:{
    kyoto(g,S){const r=S.rng(57);ground(g,S,'#9a8160');const p=S.mesh(new S.THREE.PlaneGeometry(3.2,40),'#b19a76',0,.01,-6,g);p.rotation.x=-Math.PI/2;
      for(const s of [-1,1])for(let i=0;i<5;i++)machiya(g,S,s*5.4,-1-i*4.6,4.2,-s*Math.PI/2,r);
      S.ridge(g,-40,7,'#7d8bb0',4);S.ridge(g,-32,4,'#5d6c93',11);for(const s of [-1,1])for(let i=0;i<3;i++)S.lantern(g,s*2.6,-.5-i*5,.9,i===0);
      S.tree(g,-3.2,-14,1.4,'#e98aa4',r);},
    harbor(g,S){water(g,S,'#2b5670');S.ridge(g,-44,8,'#7c8aa6',3);S.ridge(g,-34,4.5,'#5b6a87',7);
      const pier=new S.THREE.Group();pier.position.set(-2.5,0,3);g.add(pier);S.box(3,.18,12,'#6b4a30',0,.3,-3,pier);for(let i=0;i<7;i++)for(const s of [-1,1])S.cyl(.1,.1,1.2,'#4a3226',s*1.35,-.2,2-i*1.7,pier,8);
      const q=S.box(30,.5,12,'#8d8270',0,-.24,5,g);const r=S.rng(4);for(let i=0;i<14;i++)S.box(1.4,.04,.7,['#9a8f7c','#7f7564'][i%2],(r()-.5)*12,.02,(r()-.2)*8,g);S.box(30,.3,.4,'#5e564a',0,.15,-.9,g);for(const x of [-3.5,3.8])S.cyl(.3,.3,.6,'#7a5638',x,.3,-.2,g,12);},
    honnoji(g,S){const r=S.rng(73);ground(g,S,'#5a4a3e');S.hall(g,0,-4.5,11);S.hall(g,-7.5,-8,7).rotation.y=.6;
      const wall=(x,z,w,ry)=>{const h=new S.THREE.Group();h.position.set(x,0,z);h.rotation.y=ry;g.add(h);S.box(w,1.9,.45,'#cfc2a6',0,.95,0,h);S.box(w+.3,.18,.8,'#39404d',0,2.0,0,h);};
      wall(-6.5,1,6,Math.PI/2);wall(6.5,1,6,Math.PI/2);for(let i=0;i<8;i++){const st=S.ball(.3+r()*.3,'#6f6c66',(r()-.5)*10,.05,-1+r()*4,g);st.scale.y=.5;}
      for(const s of [-1,1])S.lantern(g,s*2.6,-1.2,1.1,true);S.tree(g,5,-8,1.5,'#3f5f33',r);},
  },
  props:{
    ship(o,S){const g=new S.THREE.Group(),H='#4e3424';const hull=S.box(9,1.6,2.6,H,0,.6,0,g);const bow=S.box(2.6,1.6,2.0,H,5.0,.9,0,g);bow.rotation.z=.32;const st=S.box(2.4,2.6,2.6,'#5e4029',-3.8,1.6,0,g);
      S.box(9.4,.14,2.8,'#3a2a20',0,1.45,0,g);for(let i=0;i<6;i++)S.box(.5,.32,.04,'#2a1e16',-2+i*1.2,.85,1.32,g);
      const masts=[[-1.2,7,3.4],[2.2,6,2.8],[-4,4,1.8]];for(const [x,h,w] of masts){S.cyl(.12,.15,h,'#3a2a20',x,1.4+h/2,0,g,10);for(let k=0;k<2;k++){const sail=S.mesh(new S.THREE.CylinderGeometry(3,3,h*.32,24,1,true,-w/5,w/2.5),'#e4dcc8',x+.1,2.4+k*h*.36+h*.16,-2.9,g);sail.rotation.y=Math.PI/2;S.box(.08,.08,w*1.2,'#3a2a20',x,2.4+k*h*.36+h*.33,0,g);}}
      const flag=S.box(.03,.5,.9,'#e9e2d0',-1.2,8.6,.45,g);S.box(.035,.12,.5,'#a8221f',-1.2,8.6,.45,g);S.box(.035,.4,.12,'#a8221f',-1.2,8.6,.45,g);
      return {group:g,update(t){g.position.y=Math.sin(t*1.1)*.08;g.rotation.x=Math.sin(t*.9)*.02;flag.rotation.y=Math.sin(t*3)*.3;}};},
    crowd(o,S){const g=new S.THREE.Group(),r=S.rng(o.seed||17),n=o.n||22;const cols=['#4c5f45','#5b4231','#33405f','#6e5b3a','#7c2023','#4a4650','#8a6d4a'];const P=[];
      for(let i=0;i<n;i++){const x=(r()-.5)*(o.w||5),z=-r()*(o.d||3);P.push([person(g,S,x,z,.95+r()*.12,cols[i%cols.length],['#c79468','#b88560','#d2a27b'][i%3],r),r()*6]);}
      return {group:g,update(t,k){for(const [p,ph] of P){p.position.y=Math.abs(Math.sin(t*5+ph))*.07*(o.surge||1);p.rotation.z=Math.sin(t*3+ph)*.05;}g.position.z=(o.surge?k*.6:0);}};},
    door(o,S){const g=new S.THREE.Group();for(const s of [-1,1]){S.box(.28,3.2,.3,'#4e3a2c',s*1.45,1.6,0,g);}S.box(3.4,.3,.36,'#4e3a2c',0,3.2,0,g);
      const L=[];for(const s of [-1,1]){const lf=new S.THREE.Group();lf.position.set(s*1.3,0,0);g.add(lf);const pan=S.box(1.28,2.9,.1,'#7a5638',-s*.64,1.47,0,lf);for(let j=0;j<5;j++)S.box(1.2,.06,.14,'#5a3e28',-s*.64,.4+j*.62,0,lf);S.cyl(.05,.05,.12,'#2a2320',-s*1.1,1.5,.1,lf,8).rotation.x=Math.PI/2;L.push([lf,s]);}
      const r=S.rng(3);const chips=S.many(g,40,new S.THREE.BoxGeometry(.18,.05,.04),['#8a6545','#6b4a30'],()=>[(r()-.5)*2,.4+r()*2.4,.3+r()*1.6,.8+r()*1.2,r()*3,r()*3,r()*3],r);
      return {group:g,update(t,k){const o2=Math.min(1,Math.max(0,(k-.3)*3));for(const [lf,s] of L)lf.rotation.y=s*o2*1.4*(1+.08*Math.sin(t*20)*(1-o2));chips.visible=k>.32;chips.position.z=o2*.8;chips.position.y=-o2*.3;g.position.x=k<.3?Math.sin(t*40)*.03:0;}};},
    tub(o,S){const g=new S.THREE.Group();const n=14;for(let i=0;i<n;i++){const a=i/n*Math.PI*2;const s=S.box(.24,.7,.08,'#8b6a45',Math.cos(a)*.62,.35,Math.sin(a)*.62,g);s.rotation.y=-a+Math.PI/2;}
      for(const y of [.15,.58]){const b=S.mesh(new S.THREE.TorusGeometry(.65,.03,6,32),'#3a2e28',0,y,0,g);b.rotation.x=Math.PI/2;}S.cyl(.62,.62,.05,'#6b4a30',0,.04,0,g,24);
      const w=new S.THREE.Mesh(new S.THREE.CircleGeometry(.6,32),new S.THREE.MeshPhongMaterial({color:'#5f8fa8',specular:'#ffffff',shininess:90}));w.rotation.x=-Math.PI/2;w.position.y=.55;g.add(w);
      const r=S.rng(12);const foam=S.many(g,50,new S.THREE.IcosahedronGeometry(.05,1),['#f3f6f8','#dfe8ee'],()=>{const a=r()*6.3,d=r()*.55;return [Math.cos(a)*d,.57,Math.sin(a)*d,.6+r()*1.2,0,0,0];},r);
      const drops=S.many(g,24,new S.THREE.IcosahedronGeometry(.035,1),['#cfe6f0'],()=>[(r()-.5)*1.2,.7+r()*.9,(r()-.5)*.6,1,0,0,0],r);
      return {group:g,update(t,k){w.position.y=.55+Math.sin(t*4)*.01;drops.position.y=-((t*1.3)%1)*.5;foam.rotation.y=t*.3;}};},
    stipend(o,S){const g=new S.THREE.Group();S.box(1.6,.08,1.0,'#2a1a14',0,.04,0,g);S.box(1.5,.06,.9,'#6e1f22',0,.1,0,g);
      const GOLD=new S.THREE.MeshPhongMaterial({color:'#c8932a',specular:'#fff0b0',shininess:60,emissive:'#3a2400'});const r=S.rng(9);
      for(let i=0;i<12;i++){const c=S.cyl(.12,.12,.03,GOLD,-.45+(i%4)*.3,.15+Math.floor(i/4)*.035,-.15+(i%2)*.04,g,14);c.rotation.z=(r()-.5)*.1;}
      const sc=S.cyl(.06,.06,.9,'#e9e2d0',.1,.17,.28,g,14);sc.rotation.z=Math.PI/2;S.cyl(.07,.07,.08,'#3a2a20',.58,.17,.28,g,14).rotation.z=Math.PI/2;S.cyl(.07,.07,.08,'#3a2a20',-.38,.17,.28,g,14).rotation.z=Math.PI/2;
      return g;},
    fire(o,S){const g=new S.THREE.Group();const f=flames(g,S,o.n||26,o.w||8,o.seed||5);const l=new S.THREE.PointLight('#ff8a3a',14,14,1.4);l.position.set(0,2,1.5);g.add(l);
      const r=S.rng(8);const em=S.many(g,70,new S.THREE.IcosahedronGeometry(.04,0),['#ffd27a','#ff8a2a'],()=>[(r()-.5)*(o.w||8),r()*4,(r()-.5)*2,1,0,0,0],r,false);
      return {group:g,update(t){f.step(t);l.intensity=12+3*Math.sin(t*13);em.position.y=(t*.8)%2;}};},
    banner(o,S){const g=new S.THREE.Group();const pole=new S.THREE.Group();g.add(pole);S.cyl(.04,.04,3.6,'#3a2a20',0,1.8,0,pole,8);const cl=S.box(.04,2.2,.85,'#e9e2d0',0,2.3,.45,pole);
      const crest=S.mesh(new S.THREE.CircleGeometry(.26,5),S.mat('#1d1719'),0.03,2.6,.45,pole);crest.rotation.y=Math.PI/2;crest.castShadow=false;
      return {group:g,update(t,k){const f=o.fall?Math.min(1,k*1.6):0;pole.rotation.x=f*f*1.45;cl.rotation.x=Math.sin(t*3)*.04;}};},
  },
  cast:{
    yasuke:{ skin:'#4f3124', kimono:'#3b4a3e', trim:'#c9bda3', hakama:'#2b282d', sash:'#7a5a2a', hair:'#0e0b0a', hat:null, hairstyle:'bald', beard:null, guard:'#2b282d', age:0 },
    yasukesw:{ skin:'#4f3124', kimono:'#3b4a3e', trim:'#c9bda3', hakama:'#2b282d', sash:'#7a5a2a', hair:'#0e0b0a', hat:null, hairstyle:'bald', beard:null, swords:true, guard:'#2b282d', age:0 },
    nobunaga:{ skin:'#d8ae88', kimono:'#1d1719', trim:'#b8913d', hakama:'#5a1a1e', sash:'#b8913d', hair:'#14100f', hat:null, hairstyle:'topknot', beard:'mustache', swords:true, age:2 },
    mitsuhide:{ skin:'#d2a27b', kimono:'#2e3d5c', trim:'#8fa3c8', hakama:'#1d2230', sash:'#8fa3c8', hair:'#1a1210', hat:'jingasa', hairstyle:'topknot', beard:'mustache', swords:true, armor:true, guard:'#1d2230', age:2 },
    jesuit:{ skin:'#e8c4a4', kimono:'#1b1a1e', trim:'#2a2830', hakama:'#1b1a1e', sash:'#2a2830', hair:'#6a5440', hat:null, hairstyle:'bald', beard:'long', age:2 },
  }
};
