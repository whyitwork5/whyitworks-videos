// Chihaya, 1333: mountain fortress, cliff + palisade, ravine with bridge, armoured straw dummies, boulders, logs, shields, army
const ground=(g,S,c,size=90)=>{const m=S.mesh(new S.THREE.PlaneGeometry(size,size),c,0,0,0,g);m.rotation.x=-Math.PI/2;m.castShadow=false;return m;};
const clamp=x=>Math.max(0,Math.min(1,x));
// a log palisade: pointed vertical logs with two rails; along x, centred at (x,y,z)
const palisade=(par,S,x,y,z,w,h=2.4)=>{const g=new S.THREE.Group();g.position.set(x,y,z);par.add(g);const n=Math.round(w/.3);
  for(let i=0;i<n;i++){const lx=-w/2+(i+.5)*w/n,lh=h*(.92+((i*37)%7)/60);S.cyl(.14,.15,lh,'#5e4430',lx,lh/2,0,g,9);const tip=new S.THREE.Mesh(new S.THREE.ConeGeometry(.14,.32,9),S.mat('#6b4e36'));tip.position.set(lx,lh+.16,0);tip.castShadow=true;g.add(tip);}
  for(const ry of [.55,h-.5])S.box(w,.12,.12,'#4a3526',0,ry,.17,g);return g;};
const tower=(par,S,x,y,z,s=1)=>{const g=new S.THREE.Group();g.position.set(x,y,z);g.scale.setScalar(s);par.add(g);
  for(const a of [-1,1])for(const b of [-1,1]){const l=S.cyl(.11,.13,4.2,'#4e3a2c',a*.8,2.1,b*.8,g,8);l.rotation.z=-a*.05;}
  S.box(2.1,.14,2.1,'#5a4535',0,3.3,0,g);for(const a of [-1,1]){S.box(2.1,.7,.08,'#6b4e36',0,3.7,a*1.0,g);S.box(.08,.7,2.1,'#6b4e36',a*1.0,3.7,0,g);}
  const rf=new S.THREE.Mesh(new S.THREE.ConeGeometry(1.75,1.0,4),S.mat('#3d3a34'));rf.position.set(0,4.6,0);rf.rotation.y=Math.PI/4;rf.castShadow=true;g.add(rf);
  S.cyl(.03,.03,2.2,'#3a2a20',.9,5.0,.9,g,6);S.box(.03,1.2,.5,'#e9e2d0',.9,5.4,1.15,g);return g;};
const rockface=(par,S,x,y,z,w,h,d,seed)=>{const r=S.rng(seed);S.box(w,h,d,'#6f675c',x,y+h/2,z,par);
  for(let i=0;i<Math.round(w*1.6);i++){const b=S.ball(.35+r()*.55,['#7a7266','#625b52','#857b6c'][i%3],x+(r()-.5)*w,y+r()*h,z+d/2+.05,par,1);b.scale.z=.45;}};
const mist=(g,S,y,z,c='#e8ecf0',o=.18)=>{const m=new S.THREE.Mesh(new S.THREE.PlaneGeometry(60,2.4),new S.THREE.MeshBasicMaterial({color:c,transparent:true,opacity:o,depthWrite:false}));m.position.set(0,y,z);g.add(m);return m;};
// a single armoured straw dummy, about 2.15 tall, on a stake
const STRAW=['#c8a85a','#b8964c','#d8bb6c','#a98a44'];
const dummyFigure=(par,S,x,z,r,o={})=>{const g=new S.THREE.Group();g.position.set(x,0,z);par.add(g);const L='#6e1f22',LACE='#c9a34a';
  S.cyl(.05,.06,1.0,'#4e3a2c',0,.5,0,g,8);
  const body=S.cyl(.2,.24,.85,'#c8a85a',0,1.15,0,g,12);S.many(g,90,new S.THREE.BoxGeometry(.012,.3,.012),STRAW,(i)=>{const a=r()*6.3,y=.8+r()*.75;return [Math.cos(a)*.24,y,Math.sin(a)*.24,.8+r()*.6,(r()-.5)*.6,a,(r()-.5)*.8];},r,false);
  // cuirass with lacing rows
  const d1=S.cyl(.3,.27,.62,L,0,1.3,0,g,16);for(let k=0;k<4;k++){const t=S.mesh(new S.THREE.TorusGeometry(.3-k*.008,.012,4,24),LACE,0,1.07+k*.15,0,g);t.rotation.x=Math.PI/2;}
  // skirt plates
  for(let k=0;k<5;k++){const a=-.9+k*.45;const p=S.box(.22,.42,.05,L,Math.sin(a)*.3,.86,Math.cos(a)*.3,g);p.rotation.y=a;p.rotation.x=.12;S.box(.22,.02,.06,LACE,Math.sin(a)*.31,.98,Math.cos(a)*.31,g).rotation.y=a;}
  // shoulder plates
  for(const s of [-1,1]){const sp=S.box(.08,.4,.32,L,s*.4,1.48,0,g);sp.rotation.z=s*.25;S.box(.09,.02,.33,LACE,s*.41,1.58,0,g).rotation.z=s*.25;
    const arm=S.cyl(.06,.07,.6,'#c8a85a',s*.42,1.18,.05,g,8);arm.rotation.z=s*.35;}
  // straw head (faceless) and helmet
  const head=S.ball(.17,'#c8a85a',0,1.82,0,g,2);head.scale.y=1.12;S.many(g,40,new S.THREE.BoxGeometry(.01,.16,.01),STRAW,()=>{const a=r()*6.3;return [Math.cos(a)*.16,1.72+r()*.12,Math.sin(a)*.16,1,(r()-.5)*.9,a,(r()-.5)*.9];},r,false);
  const helm=S.mesh(new S.THREE.SphereGeometry(.2,18,10,0,Math.PI*2,0,Math.PI/2),'#2a2224',0,1.93,0,g);S.cyl(.205,.205,.04,'#6e1f22',0,1.94,0,g,18);
  for(let k=0;k<3;k++){const sk=S.mesh(new S.THREE.CylinderGeometry(.22+k*.045,.25+k*.045,.06,18,1,true,Math.PI/2+.3,Math.PI-.6),new S.THREE.MeshLambertMaterial({color:'#2a2224',side:S.THREE.DoubleSide}),0,1.9-k*.06,-.02,g);}
  for(const s of [-1,1]){const f=S.box(.1,.1,.03,'#2a2224',s*.2,1.98,.05,g);f.rotation.y=s*.7;}
  if(!o.noCrest){const c=S.mesh(new S.THREE.TorusGeometry(.13,.018,4,16,Math.PI),'#d6ae4a',0,2.07,.16,g);}
  // spear held across
  if(!o.noSpear){const sp=S.cyl(.022,.022,2.6,'#3a2a20',.38,1.5,.15,g,6);sp.rotation.z=-.12;const tip=new S.THREE.Mesh(new S.THREE.ConeGeometry(.035,.25,6),S.mat('#b8bec4'));tip.position.set(.38+Math.sin(.12)*1.4,2.85,.15);g.add(tip);}
  return g;};
const flames=(par,S,n,spread,seed,depth=1.2)=>{const r=S.rng(seed);const g=new S.THREE.Group();par.add(g);const L=[];
  for(let i=0;i<n;i++){const c=new S.THREE.Mesh(new S.THREE.ConeGeometry(.25+r()*.3,1.0+r()*1.4,10),S.glow(['#ff8a2a','#ffb347','#ff5a1f','#ffd27a'][i%4]));c.position.set((r()-.5)*spread,.5+r()*.4,(r()-.5)*depth);c.castShadow=false;g.add(c);L.push([c,r()*6,c.position.y,c.position.x]);}
  return {g,L,step(t,amt=1){for(const [c,ph,y,x] of L){const vis=amt>=(Math.abs(x)/(spread/2+.01))*0.9;c.visible=vis;const s=1+.25*Math.sin(t*9+ph);c.scale.set(1/s*1.1,s*Math.max(.2,amt),1/s*1.1);c.position.y=y+.15*Math.sin(t*7+ph);}}};};
const tiny=(par,S,x,z,c,r,flag)=>{const p=new S.THREE.Group();p.position.set(x,0,z);par.add(p);S.cyl(.17,.26,1.1,c,0,.55,0,p,8);S.ball(.15,'#c69570',0,1.25,0,p,1);
  const hat=new S.THREE.Mesh(new S.THREE.ConeGeometry(.26,.12,10),S.mat('#2a2824'));hat.position.y=1.38;p.add(hat);
  if(flag){S.cyl(.015,.015,1.1,'#3a2a20',-.12,1.5,-.12,p,5);S.box(.02,.6,.28,flag,-.12,1.75,0,p);}p.rotation.y=(r()-.5)*.5;return p;};
export default {
  sets:{
    // establishing: a wooded mountain with the fort on top
    fortress(g,S){const r=S.rng(19);ground(g,S,'#5d6040');S.ridge(g,-60,14,'#8a97b4',2);S.ridge(g,-50,9,'#6a7898',6);
      const mound=new S.THREE.Group();mound.position.set(0,0,-16);g.add(mound);
      for(let k=0;k<5;k++){const rr=10-k*1.7;const c=S.cyl(rr-1.2,rr,1.6,['#55603a','#4d5836','#5a5a3c','#4a5234','#5e5a40'][k],0,k*1.55+.8,0,mound,28);}
      for(let i=0;i<70;i++){const a=r()*Math.PI*2,k=Math.floor(r()*5),rr=(10-k*1.7)-.8-r()*.6;const x=Math.cos(a)*rr,z=Math.sin(a)*rr;if(z>-4&&Math.abs(x)<5)continue;S.tree(mound,x,z,.9+r()*.6,['#3f5f33','#4a6b38','#35512c'][i%3],r).position.y=k*1.55+1.4;}
      S.cyl(3.6,3.9,.5,'#5e5a40',0,7.85,0,mound,28);const r2=S.rng(3);S.many(mound,120,new S.THREE.IcosahedronGeometry(.35,1),['#3f5f33','#4a6b38','#55603a'],()=>{const k=Math.floor(r2()*5),a=r2()*Math.PI*2,rr=10-k*1.7-.9;return [Math.cos(a)*rr,k*1.55+1.65,Math.sin(a)*rr,.7+r2()*.8,0,0,0];},r2);const top=8.1;palisade(mound,S,0,top,1.6,5.4,1.5);const pl=palisade(mound,S,-2.7,top,-.2,3.4,1.5);pl.rotation.y=Math.PI/2;const pr=palisade(mound,S,2.7,top,-.2,3.4,1.5);pr.rotation.y=Math.PI/2;
      tower(mound,S,-1.4,top,-.6,.7);tower(mound,S,1.5,top,-1.2,.75);
      mist(g,S,3.2,-9);mist(g,S,6.5,-11,'#dfe5ec',.14);
      for(let i=0;i<10;i++)S.tree(g,(r()<.5?-1:1)*(7+r()*5),-6-r()*5,1+r()*.5,['#3f5f33','#4a6b38'][i%2],r);},
    // the slope below the walls: rock cliff with palisade on top, trees, rocks
    slope(g,S){const r=S.rng(29);ground(g,S,'#6a6142');S.ridge(g,-45,8,'#7d8bb0',3);S.ridge(g,-36,5,'#5d6c93',9);
      rockface(g,S,0,0,-8,26,3.4,3,5);palisade(g,S,0,3.4,-6.9,26,2.2);tower(g,S,-3.5,3.4,-8,.9);tower(g,S,4.5,3.4,-8.2,.9);
      for(const [x,z,s] of [[-3.3,-2.8,1.3],[3.4,-3.4,1.4],[-5,-.5,1.5],[5.2,-1.2,1.3],[-2.2,-5.5,1.1],[2.4,-5.8,1.2],[0.6,-6.2,1]])S.tree(g,x,z,s,['#3f5f33','#4a6b38','#35512c'][Math.floor(r()*3)],r);
      for(let i=0;i<18;i++){const b=S.ball(.18+r()*.35,['#7a7266','#625b52'][i%2],(r()-.5)*12,.05,-r()*6+2,g,1);b.scale.y=.55;}
      S.grass(g,3500,['#7d7a44','#6a6a3a','#8d8650'],(x,z)=>z<-5.5,.8,r);},
    // inside the fort: plank walkway behind a low parapet, the enemy camp far below
    wall(g,S){const r=S.rng(37);ground(g,S,'#4c5a3a');S.ridge(g,-55,10,'#8a97b4',4);S.ridge(g,-42,6,'#6a7898',10);
      const deck=new S.THREE.Group();g.add(deck);for(let i=0;i<16;i++)S.box(14,.1,.42,i%2?'#6b4f36':'#5e4430',0,.05,1.5-i*.44,deck);
      S.box(16,8,1,'#6f675c',0,-4.05,-5.4,g);
      palisade(g,S,0,0,-2.2,14,1.45);
      for(let i=0;i<28;i++){const b=S.ball(.2+r()*.18,['#7a7266','#625b52','#857b6c'][i%3],-4.6+(i%7)*.28+(r()-.5)*.1,.2+Math.floor(i/7)*.22,-1.3+(r()-.5)*.4,g,1);}
      for(let i=0;i<5;i++){const l=S.cyl(.2,.2,2.6,'#6b4e36',4.3,.22+i*.38-(i>2?.76:0),-1.2+(i>2?.5:0)+(i%3)*.05,g,12);l.rotation.z=Math.PI/2;}
      const camp=new S.THREE.Group();camp.position.set(0,-6,-40);g.add(camp);S.many(camp,160,new S.THREE.ConeGeometry(.6,.9,6),['#e9e2d0','#d8cfb8','#7c2023'],()=>[(r()-.5)*60,.45,-r()*14,1,0,r()*3,0],r,false);
      for(const s of [-1,1])S.lantern(g,s*5.6,-1.4,1,true);},
    // a deep ravine; ground on both sides, the bridge prop spans x -3..3
    ravine(g,S){const r=S.rng(43);for(const s of [-1,1]){const m=S.mesh(new S.THREE.PlaneGeometry(40,60),'#5f5a3e',s*22.6,0,-10,g);m.rotation.x=-Math.PI/2;m.castShadow=false;
        S.box(1,16,60,'#5b5248',s*3.1,-8,-10,g);S.box(8,16,1,'#3e3832',0,-8,-16,g);for(let i=0;i<30;i++){const b=S.ball(.4+r()*.6,['#6f675c','#544c44'][i%2],s*(2.65+r()*.2),-r()*12,-r()*20+4,g,1);b.scale.x=.4;}
        for(let i=0;i<7;i++)S.tree(g,s*(4.5+r()*6),-1-r()*10,1.1+r()*.5,['#3f5f33','#4a6b38'][i%2],r);}
      const deep=S.mesh(new S.THREE.PlaneGeometry(6,60),S.mat('#1c1f22'),0,-16,-10,g);deep.rotation.x=-Math.PI/2;
      mist(g,S,-5,-6,'#8a93a0',.12);S.ridge(g,-50,10,'#7d8bb0',3);S.ridge(g,-40,6,'#5d6c93',7);},
  },
  props:{
    dummies(o,S){const g=new S.THREE.Group(),r=S.rng(o.seed||11),n=o.n||5,gap=o.gap||1.3,D=[];
      for(let i=0;i<n;i++){const x=(i-(n-1)/2)*gap,z=-(i%2)*.5;D.push(dummyFigure(g,S,x,z,r,o));}
      return {group:g,update(t,k){D.forEach((d,i)=>{d.rotation.z=Math.sin(t*1.3+i)*.02;if(o.topple!=null){const p=clamp((k-o.topple-i*.04)/.25);d.rotation.x=-p*p*1.45;}});}};},
    straw(o,S){const g=new S.THREE.Group(),r=S.rng(4);S.box(2.6,.03,1.6,'#8a7a4a',0,.015,0,g);
      for(let i=0;i<6;i++){const b=S.cyl(.17,.17,1.1,STRAW[i%4],-1+(i%3)*.45,.18+Math.floor(i/3)*.32,-.35+Math.floor(i/3)*.1,g,12);b.rotation.z=Math.PI/2;b.rotation.y=(r()-.5)*.3;for(const e of [-.3,.3])S.cyl(.18,.18,.05,'#6b4e36',-1+(i%3)*.45+e,.18+Math.floor(i/3)*.32,-.35+Math.floor(i/3)*.1,g,12).rotation.z=Math.PI/2;}
      S.many(g,160,new S.THREE.BoxGeometry(.01,.01,.35),STRAW,()=>[(r()-.5)*2.4,.02,(r()-.5)*1.4,1,0,r()*6.3,0],r,false);
      const h=S.mesh(new S.THREE.SphereGeometry(.22,18,10,0,Math.PI*2,0,Math.PI/2),'#2a2224',.75,.02,.4,g);const c=S.cyl(.3,.27,.5,'#6e1f22',.95,.26,-.2,g,16);c.rotation.z=1.2;
      return g;},
    boulders(o,S){const g=new S.THREE.Group(),r=S.rng(o.seed||7),n=o.n||6,h=o.h||4,B=[];
      for(let i=0;i<n;i++){const b=S.ball(.35+r()*.3,['#7a7266','#625b52','#857b6c'][i%3],0,0,0,g,2);B.push([b,(r()-.5)*(o.w||5),r()*.35,-r()*.6,.3+r()*.3,r()*3]);}
      return {group:g,update(t,k){for(const [b,x,del,z0,sz,ph] of B){const p=clamp((k-(o.start||0)-del)/(o.dur||.4));const fall=Math.min(1,p*1.6),roll=Math.max(0,p*1.6-1);
        b.position.set(x,h*(1-fall*fall)+.3+Math.abs(Math.sin(roll*6))*.4*(1-roll),z0+fall*2+roll*(o.roll||3));b.rotation.set(p*8+ph,p*5,0);b.visible=p>0||!o.hide;}}};},
    logs(o,S){const g=new S.THREE.Group(),n=o.n||4,L=[];for(let i=0;i<n;i++){const l=new S.THREE.Group();g.add(l);S.cyl(.32,.32,3.2,'#6b4e36',0,0,0,l,14).rotation.z=Math.PI/2;for(const e of [-1.6,1.6]){const c=S.cyl(.31,.31,.02,'#b8946a',e,0,0,l,14);c.rotation.z=Math.PI/2;}L.push([l,(i-(n-1)/2)*1.1,i*.12]);}
      return {group:g,update(t,k){for(const [l,x,d] of L){const p=clamp((k-d)/.8);l.position.set(x,.32+Math.abs(Math.sin(p*14))*.25,-8+p*11);l.rotation.x=p*24;}}};},
    shields(o,S){const g=new S.THREE.Group(),n=o.n||4,P=[];
      for(let i=0;i<n;i++){const sh=new S.THREE.Group();sh.position.set((i-(n-1)/2)*1.05,0,0);g.add(sh);const pl=[];
        for(let j=0;j<4;j++){const b=S.box(.22,1.6,.07,'#8b6a45',-.33+j*.22,.8,0,sh);pl.push([b,(j-1.5)]);}
        S.box(.9,.08,.09,'#4a3526',0,1.3,.05,sh);S.box(.9,.08,.09,'#4a3526',0,.35,.05,sh);const c=S.mesh(new S.THREE.CircleGeometry(.2,20),S.mat('#e9e2d0'),0,1.0,.045,sh);c.castShadow=false;
        const st=S.box(.06,1.4,.06,'#4a3526',0,.65,-.4,sh);st.rotation.x=-.5;P.push([sh,pl,i]);}
      return {group:g,update(t,k){for(const [sh,pl,i] of P){const p=o.smash!=null?clamp((k-o.smash-i*.05)/.3):0;pl.forEach(([b,j])=>{b.position.x=-.33+(j+1.5)*.22+j*p*.5;b.position.y=.8+p*(.6-Math.abs(j)*.3)-p*p*.9;b.rotation.z=j*p*1.1;b.rotation.x=-p*.8;});sh.rotation.x=-p*.4;}}};},
    bridge(o,S){const g=new S.THREE.Group(),len=o.len||6.6,n=Math.round(len/.32);const deck=new S.THREE.Group();g.add(deck);
      for(let i=0;i<n;i++)S.box(.28,.08,1.5,i%2?'#7a5638':'#6b4a30',-len/2+(i+.5)*len/n,0,0,deck);
      for(const s of [-1,1]){S.box(len,.16,.16,'#4a3526',0,-.12,s*.68,deck);S.box(len,.08,.08,'#5a4130',0,.9,s*.7,deck);for(let i=0;i<=8;i++)S.box(.08,.9,.08,'#4a3526',-len/2+i*len/8,.45,s*.7,deck);}
      for(const s of [-1,1]){const b=S.box(.25,3,.25,'#4a3526',s*(len/2-.6),-1.6,0,g);b.rotation.z=s*.5;}
      const f=flames(deck,S,o.burn?40:0,len,9,1.3);const l=new S.THREE.PointLight('#ff8a3a',0,12,1.4);l.position.set(0,1.6,1.2);g.add(l);
      const oil=S.mesh(new S.THREE.PlaneGeometry(len*.9,1.3),new S.THREE.MeshPhongMaterial({color:'#1a1410',specular:'#8a7a60',shininess:90,transparent:true,opacity:0}),0,.045,0,deck);oil.rotation.x=-Math.PI/2;
      return {group:g,update(t,k){const amt=o.burn?clamp((k-(o.burnAt||0))*2+.15):0;f.step(t,amt);l.intensity=amt*(12+3*Math.sin(t*13));oil.material.opacity=o.oil?Math.min(.75,k*1.4):(o.burn?.5:0);
        if(o.collapse){const p=clamp((k-o.collapse)/.35);deck.rotation.z=0;deck.position.y=-p*p*6;deck.rotation.x=p*.3;}}};},
    jar(o,S){const g=new S.THREE.Group();const tilt=new S.THREE.Group();tilt.position.set(0,1.2,0);g.add(tilt);
      const b=S.ball(.32,'#6e4a32',0,0,0,tilt,3);b.scale.y=1.15;S.cyl(.12,.16,.22,'#5a3a26',0,.38,0,tilt,14);S.mesh(new S.THREE.TorusGeometry(.13,.025,6,18),'#4a2e1e',0,.49,0,tilt).rotation.x=Math.PI/2;
      const stream=S.cyl(.035,.05,1.0,new S.THREE.MeshPhongMaterial({color:'#1d1610',specular:'#c8b890',shininess:100}),0,0,0,g,10);
      return {group:g,update(t,k){const a=Math.min(1,k*3)*1.9;tilt.rotation.z=-a;const sx=Math.sin(a)*.52,sy=1.2+Math.cos(a)*.52;stream.visible=a>1.3;stream.position.set(sx+.05,sy/2,0);stream.scale.y=sy;stream.scale.x=1+.15*Math.sin(t*20);}};},
    army(o,S){const g=new S.THREE.Group(),r=S.rng(o.seed||21),n=o.n||400,w=o.w||30,d=o.d||30;const body=new S.THREE.Group();g.add(body);
      const P=[];for(let i=0;i<n;i++)P.push([(r()-.5)*w,-r()*d]);
      const B=S.many(body,n,new S.THREE.CylinderGeometry(.17,.26,1.1,7),['#2f3640','#3a3f48','#4a3a32'],i=>[P[i][0],.55,P[i][1],1,0,0,0],r,false);
      const H=S.many(body,n,new S.THREE.ConeGeometry(.28,.14,8),['#2a2824','#3a342c'],i=>[P[i][0],1.25,P[i][1],1,0,0,0],r,false);
      const K=S.many(body,n,new S.THREE.IcosahedronGeometry(.15,1),['#c69570','#b88560'],i=>[P[i][0],1.14,P[i][1],1,0,0,0],r,false);
      const F=S.many(body,Math.floor(n/2),new S.THREE.BoxGeometry(.02,.6,.3),['#e9e2d0','#7c2023','#e9e2d0'],i=>[P[i*2][0]-.12,1.85,P[i*2][1],1,0,0,0],r,false);
      const Q=S.many(body,Math.floor(n/2),new S.THREE.CylinderGeometry(.012,.012,1.3,4),['#3a2a20'],i=>[P[i*2][0]-.12,1.5,P[i*2][1]-.14,1,0,0,0],r,false);
      return {group:g,update(t,k){const keep=o.leave?Math.max(.06,1-k*1.15):1;for(const m of [B,H,K])m.count=Math.floor(n*keep);for(const m of [F,Q])m.count=Math.floor(n/2*keep);body.position.y=Math.abs(Math.sin(t*6))*.03;body.position.z=(o.march||0)*k;}};},
    banner(o,S){const g=new S.THREE.Group();const pole=new S.THREE.Group();g.add(pole);S.cyl(.04,.04,3.6,'#3a2a20',0,1.8,0,pole,8);const cl=S.box(.04,2.2,.85,o.color||'#e9e2d0',0,2.3,.45,pole);
      const crest=S.mesh(new S.THREE.CircleGeometry(.26,24),S.mat(o.crest||'#1d1719'),0.03,2.6,.45,pole);crest.rotation.y=Math.PI/2;crest.castShadow=false;
      return {group:g,update(t,k){const f=o.fall?Math.min(1,k*1.6):0;if(o.side)pole.rotation.z=-f*f*1.45;else pole.rotation.x=f*f*1.45;cl.rotation.x=Math.sin(t*3)*.04;}};},
  },
  cast:{
    kusunoki:{ skin:'#d2a27b', kimono:'#2f4a3a', trim:'#c9a34a', hakama:'#1f2a22', sash:'#c9a34a', hair:'#15100e', hat:null, hairstyle:'topknot', beard:'mustache', swords:true, armor:true, guard:'#1f2a22', age:1 },
    defender:{ skin:'#c99a72', kimono:'#3a4a3a', trim:'#7a8a5a', hakama:'#2a2a26', sash:'#5a6a40', hair:'#17120f', hat:'band', hairstyle:'topknot', beard:'stubble', swords:true, guard:'#2a2a26', age:0 },
  }
};
