// Tomoe Gozen at Awazu (1184): winter rice paddies by Lake Biwa with the mountains behind, pines,
// a retreat road with fallen white banners, a lakeshore with reeds, horses with riders, a band of enemy riders,
// an army that thins out, and the helmet and armour she leaves on the ground
const LAKE='#5a6f86';
const ground=(g,S,c,size=110)=>{const m=S.mesh(new S.THREE.PlaneGeometry(size,size),c,0,0,0,g);m.rotation.x=-Math.PI/2;m.castShadow=false;return m;};
const lake=(g,S,z0,c=LAKE)=>{const m=new S.THREE.Mesh(new S.THREE.PlaneGeometry(220,120),new S.THREE.MeshPhongMaterial({color:c,specular:'#ffd9b0',shininess:70}));m.rotation.x=-Math.PI/2;m.position.set(0,.02,z0-60);m.receiveShadow=true;g.add(m);
  const r=S.rng(41);S.many(g,500,new S.THREE.PlaneGeometry(1.1,.05),['#9fb3c4','#c8d2d8','#7f97ab'],()=>[(r()-.5)*70,.04,z0-r()*45,.6+r()*1.4,-Math.PI/2,0,(r()-.5)*.2],r,false);};
// Japanese black pine: crooked trunk, flat layered foliage pads
function pine(par,S,x,z,s=1,seed=1){const r=S.rng(seed);const g=new S.THREE.Group();g.position.set(x,0,z);g.scale.setScalar(s);par.add(g);
  const t1=S.cyl(.16,.26,2.6,'#4a3628',0,1.3,0,g,10);t1.rotation.z=(r()-.5)*.25;const t2=S.cyl(.11,.16,2.0,'#4a3628',.25,3.2,0,g,10);t2.rotation.z=-.3+(r()-.5)*.3;
  for(let i=0;i<6;i++){const p=S.ball(.9+r()*.45,['#2f4a34','#38563a','#2a4230'][i%3],(r()-.5)*2.2,2.6+i*.42+r()*.3,(r()-.5)*1.2,g,2);p.scale.set(1.2,.38,1);}return g;}
// dry winter paddies: earth fields split by low raised bunds, a little frost
function paddies(g,S,z0,z1,w=40){const r=S.rng(17);for(let x=-w/2;x<w/2;x+=5)for(let z=z0;z>z1;z-=4){const f=S.mesh(new S.THREE.PlaneGeometry(4.7,3.7),['#6d6248','#75684b','#665c44'][Math.floor(r()*3)],x+2.5,.02,z-2,g);f.rotation.x=-Math.PI/2;f.castShadow=false;
    S.box(5,.14,.22,'#5a4f3a',x+2.5,.07,z,g).castShadow=false;S.box(.22,.14,4,'#5a4f3a',x,.07,z-2,g).castShadow=false;}
  S.many(g,900,new S.THREE.PlaneGeometry(.05,.32),['#a69a74','#8f855f','#b8ad88'],()=>[(r()-.5)*w,.12,z0-r()*(z0-z1),.8+r(),0,r()*3,(r()-.5)*.4],r,false);}
function banner(par,S,x,z,h=3.4,lean=0,fallen=false){const b=new S.THREE.Group();b.position.set(x,fallen?.08:0,z);par.add(b);if(fallen){b.rotation.z=Math.PI/2-.05;b.rotation.y=lean;}else b.rotation.z=lean;
  S.cyl(.035,.04,h,'#6b5238',0,h/2,0,b,8);S.cyl(.02,.02,.72,'#6b5238',.36,h-.05,0,b,6).rotation.z=Math.PI/2;S.box(.68,1.7,.02,'#ece6d6',.37,h-.95,0,b);S.box(.68,.16,.03,'#24222a',.37,h-.24,0,b);return b;}
// a small mounted warrior for crowds: horse body, neck, legs, rider with helmet
function minirider(par,S,x,z,s,col,r,flag){const g=new S.THREE.Group();g.position.set(x,0,z);g.scale.setScalar(s);par.add(g);const H=['#5a3a26','#3a2a20','#7a5232'][Math.floor(r()*3)];
  const b=S.ball(.5,H,0,1.15,0,g,2);b.scale.set(1.5,.8,.7);const n=S.cyl(.16,.24,.8,H,.72,1.55,0,g,8);n.rotation.z=-.7;const hd=S.cyl(.09,.14,.45,H,1.0,1.75,0,g,8);hd.rotation.z=-1.9;
  const legs=[];for(const [lx,lz] of [[.5,.18],[.5,-.18],[-.5,.18],[-.5,-.18]]){const l=new S.THREE.Group();l.position.set(lx,.95,lz);g.add(l);S.cyl(.07,.09,.95,H,0,-.47,0,l,6);legs.push(l);}
  S.cyl(.2,.26,.8,col,0,1.85,0,g,10);S.ball(.13,'#c99870',.02,2.35,0,g,2);S.cyl(.05,.3,.18,'#2a2624',0,2.5,0,g,12);
  if(flag)banner(g,S,-.25,-.1,1.8,0).position.y=1.6;return {g,legs};}
// discarded helmet (kabuto) and cuirass (do) lying on the frozen field
function kabuto(par,S,x,y,z,s=1){const g=new S.THREE.Group();g.position.set(x,y,z);g.scale.setScalar(s);par.add(g);const K='#2a2426',L='#8e2324',G='#c9a34a';
  const bowl=S.mesh(new S.THREE.SphereGeometry(.42,32,16,0,Math.PI*2,0,Math.PI/2),K,0,.18,0,g);S.mesh(new S.THREE.TorusGeometry(.4,.025,8,40),G,0,.24,0,g).rotation.x=Math.PI/2;S.ball(.06,G,0,.6,0,g,2);
  for(let j=0;j<4;j++){const sk=S.mesh(new S.THREE.CylinderGeometry(.46+j*.07,.5+j*.07,.11,32,1,true,Math.PI*.15,Math.PI*1.7),j%2?L:K,0,.13-j*.1,0,g);}
  const brim=S.mesh(new S.THREE.CylinderGeometry(.5,.52,.04,32,1,false,-Math.PI*.35,Math.PI*.7),K,0,.18,0,g);
  for(const sx of [-1,1]){const h=S.box(.04,.5,.12,G,sx*.17,.62,.34,g);h.rotation.z=-sx*.45;}return g;}
function dou(par,S,x,y,z,s=1){const g=new S.THREE.Group();g.position.set(x,y,z);g.scale.setScalar(s);par.add(g);const K='#2a2426',L='#8e2324',C='#e9e2d0';
  // the cuirass lying on its back: a curved shell of black lacquer bands laced with red cord
  for(let i=0;i<6;i++){const m=S.mesh(new S.THREE.CylinderGeometry(.44,.46,.15,32,1,true,Math.PI*.5,Math.PI),i%2?K:'#3a3134',0,.0,0,g);m.material.side=S.THREE.DoubleSide;m.rotation.x=0;m.position.set(0,.0,-.38+i*.155);m.rotation.set(Math.PI/2,0,0);
    const lc=S.mesh(new S.THREE.CylinderGeometry(.47,.47,.025,32,1,true,Math.PI*.5,Math.PI),L,0,0,-.38+i*.155+.06,g);lc.material.side=S.THREE.DoubleSide;lc.rotation.set(Math.PI/2,0,0);}
  for(let j=0;j<4;j++){const k=S.box(.26,.03,.4,j%2?L:K,-.42+j*.28,.02,.72,g);k.rotation.y=(j-1.5)*.1;for(let q=0;q<3;q++)S.box(.27,.012,.02,C,-.42+j*.28,.04,.58+q*.12,g);}
  S.box(.9,.05,.06,L,0,.47,-.45,g);return g;}
export default {
  sets:{
    // Awazu: dry winter paddies, pines, the lake and blue mountains behind
    awazu(g,S){ground(g,S,'#6b6147');paddies(g,S,6,-18);lake(g,S,-19);S.ridge(g,-70,9,'#7d8aa8',3);S.ridge(g,-58,5,'#5f6c8c',7);
      const r=S.rng(5);for(let i=0;i<9;i++){const sx=i%2?1:-1;pine(g,S,sx*(5+r()*7),-3-r()*13,.9+r()*.5,i+3);}
      for(let i=0;i<5;i++)banner(g,S,-6+i*3,-12-r()*3,3.2,(r()-.5)*.3,true);},
    // the retreat road: a muddy track through pines, white banners trampled on it
    road(g,S){ground(g,S,'#5c5544');const t=S.mesh(new S.THREE.PlaneGeometry(4,60),'#7a6c52',0,.015,-15,g);t.rotation.x=-Math.PI/2;t.castShadow=false;
      S.ridge(g,-60,8,'#6d7690',4);S.ridge(g,-45,4.5,'#4e5872',9);const r=S.rng(9);
      for(let i=0;i<16;i++){const sx=i%2?1:-1;pine(g,S,sx*(3.2+r()*6),2-i*2.4-r(),1+r()*.4,i+20);}
      for(let i=0;i<4;i++)banner(g,S,(r()-.5)*3,-2-i*4,3.2,r()*3,true);
      const rr=S.rng(4);S.many(g,40,new S.THREE.IcosahedronGeometry(.25,1),['#5a5248','#6a6054'],()=>[(rr()-.5)*14,.05,-rr()*20,.5+rr(),rr(),rr(),0],rr);
      S.grass(g,1400,['#6f6a48','#7d7652','#5e5a3e'],(x,z)=>Math.abs(x)<2.2,1,S.rng(10));},
    // lakeshore at dusk: reeds, sand, the long lake to the east
    shore(g,S){ground(g,S,'#8c7f60');lake(g,S,-3,'#64788f');S.ridge(g,-72,8,'#8b84a6',5);S.ridge(g,-60,4,'#6a6a8e',11);
      const r=S.rng(33);S.many(g,700,new S.THREE.CylinderGeometry(.012,.02,1.4,4),['#a8935e','#8f7c4e','#c1aa70'],()=>{const x=(r()-.5)*24,side=Math.abs(x)>2.6;return [x,.6,-1.5-r()*3,side?1:.0001,(r()-.5)*.2,0,(r()-.5)*.25];},r);
      for(const sx of [-1,1])pine(g,S,sx*7,-5,1.3,sx+50);},
  },
  props:{
    // a horse on land, facing +x; o.gallop leg speed (0 stands), o.color coat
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
      const cl=S.mesh(new S.THREE.CylinderGeometry(.62,.62,.04,32),o.cloth||'#8e2324',-.05,1.6,0,body);cl.scale.set(1,1,.78);
      sph(.36,'#2a1c18',-.05,1.6,0,body,1.1,.3,.8);for(const sz of [-1,1])tube(.015,.015,.5,'#3a2a20',-.05,1.3,sz*.42,body,0);
      const G=o.gallop??0;return {group:g,update(t){body.position.y=Math.abs(Math.sin(t*G*2))*.08*Math.min(1,G);body.rotation.z=Math.sin(t*G*2)*.04*Math.min(1,G)+Math.sin(t*1.3)*.01;tl.rotation.z=Math.sin(t*2.5)*.15+G*.1;
        legs.forEach((l,i)=>l.rotation.z=Math.sin(t*G*4+(i<2?0:1.6)+(i%2)*.5)*.55*Math.min(1,G));}};},
    // dust kicked up behind a galloping horse
    dust(o,S){const g=new S.THREE.Group();const r=S.rng(6);const P=[];for(let i=0;i<26;i++){const b=S.ball(.18+r()*.2,'#a89a7c',0,0,0,g,1);b.castShadow=false;b.material.transparent=true;b.material.opacity=.45;P.push([b,r()*1,(r()-.5)*.8]);}
      return {group:g,update(t){P.forEach(([b,ph,z],i)=>{const a=(t*1.2+ph)%1;b.position.set(-a*2.2,.15+a*.7,z);b.scale.setScalar(.5+a*1.6);b.material.opacity=.5*(1-a);});}};},
    // an army that thins out: o.n riders/foot soldiers; from o.from to o.to of them stay as k goes 0->1
    thinning(o,S){const g=new S.THREE.Group(),r=S.rng(o.seed||7),n=o.n||60,w=o.w||10,d=o.d||5,U=[];
      for(let i=0;i<n;i++){const u=minirider(g,S,(r()-.5)*w,-r()*d,.75+r()*.15,['#3a4a5e','#2f3640','#454a52'][i%3],r,i%6===0);U.push([u,r()]);}
      U.sort((a,b)=>a[1]-b[1]);return {group:g,update(t,k){const keep=(o.from??1)-((o.from??1)-(o.to??.1))*Math.min(1,k*1.4);U.forEach(([u,v],i)=>{u.g.visible=i<Math.max(o.min||0,Math.round(n*keep));u.legs.forEach((l,j)=>l.rotation.z=Math.sin(t*6+j*1.6+i)*.25*(o.walk??.5));});}};},
    // a band of enemy riders charging toward +x (or flipped by rot)
    riders(o,S){const g=new S.THREE.Group(),r=S.rng(o.seed||12),U=[];for(let i=0;i<(o.n||12);i++){const u=minirider(g,S,-(i%4)*1.6-r()*.6,-Math.floor(i/4)*1.3+(r()-.5)*.5,.85+r()*.1,['#5a5a36','#4a4a2e','#62603c'][i%3],r,i%4===1);U.push(u);}
      return {group:g,update(t){U.forEach((u,i)=>{u.g.position.y=Math.abs(Math.sin(t*7+i))*.06;u.legs.forEach((l,j)=>l.rotation.z=Math.sin(t*12+j*1.6+i)*.55);});}};},
    // white Minamoto banners in a row, waving
    whitebanners(o,S){const g=new S.THREE.Group(),r=S.rng(o.seed||2),B=[];for(let i=0;i<(o.n||5);i++)B.push(banner(g,S,-(o.w||6)/2+i*(o.w||6)/Math.max(1,(o.n||5)-1),(r()-.5)*.6,3.6,(r()-.5)*.06));
      return {group:g,update(t){B.forEach((b,i)=>b.children[2].rotation.y=Math.sin(t*2+i)*.25);}};},
    // the helmet and armour left lying on the field
    armor(o,S){const g=new S.THREE.Group();dou(g,S,0,0,0,1);kabuto(g,S,.95,0,.35,1);S.mesh(new S.THREE.CylinderGeometry(.015,.015,1.6,6),'#d9cfb8',-.2,.05,.55,g).rotation.z=Math.PI/2;
      return {group:g,update(t,k){const d=o.drop?Math.max(0,1-k*3):0;g.position.y=d*d*1.4;g.rotation.z=d*.5;}};},
    // a straight bow on the ground or rack: just for the archer close-up
    pines(o,S){const g=new S.THREE.Group();pine(g,S,0,0,o.s||1,o.seed||3);return {group:g};},
  },
  cast:{
    tomoe:{ skin:'#e9c6a2', kimono:'#7a1f24', trim:'#ece6d6', hakama:'#2a1d1f', sash:'#ece6d6', hair:'#120d0c', hat:'band', hairstyle:'ronin', beard:null, armor:true, swords:true, guard:'#2a1d1f', age:0 },
    yoshinaka:{ skin:'#d2a27b', kimono:'#33475e', trim:'#c9a34a', hakama:'#1f2430', sash:'#c9a34a', hair:'#14100f', hat:null, hairstyle:'topknot', beard:'mustache', armor:true, swords:true, guard:'#1f2430', age:1 },
    onda:{ skin:'#c48f68', kimono:'#55532f', trim:'#b9ab90', hakama:'#2b2a1c', sash:'#b9ab90', hair:'#17120f', hat:'jingasa', hairstyle:'topknot', beard:'stubble', armor:true, swords:true, guard:'#2b2a1c', age:2 },
  }
};
