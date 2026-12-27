// Nasu no Yoichi and the fan at Yashima (1185): sunset bay, Taira ships with red banners, Minamoto beach with white banners,
// a horse in the surf, the small boat with the red fan and gold sun on a pole, the arrow, the falling fan
const SEA='#3a5a70';
const water=(g,S,c=SEA,rough=1)=>{const m=new S.THREE.Mesh(new S.THREE.PlaneGeometry(200,200),new S.THREE.MeshPhongMaterial({color:c,specular:'#ffd2a0',shininess:60}));m.rotation.x=-Math.PI/2;m.position.y=-.04;m.receiveShadow=true;g.add(m);
  const r=S.rng(91);S.many(g,1100,new S.THREE.PlaneGeometry(.9,.05),['#e9b98a','#9fbfcc','#6e93a8','#f3cf9e'],()=>[(r()-.5)*50,-.02,-r()*50+8,(.6+r()*1.6)*rough,-Math.PI/2,0,(r()-.5)*.2],r,false);};
const sun=(g,S,x=-6,y=2.2,z=-60)=>{const s=new S.THREE.Mesh(new S.THREE.CircleGeometry(3.2,48),S.glow('#ffcf7a'));s.position.set(x,y,z);g.add(s);const h=new S.THREE.Mesh(new S.THREE.CircleGeometry(5.2,48),new S.THREE.MeshBasicMaterial({color:'#ff9a4a',transparent:true,opacity:.35,fog:false}));h.position.set(x,y,z-.1);g.add(h);
  const p=new S.THREE.Mesh(new S.THREE.PlaneGeometry(2.2,40),new S.THREE.MeshBasicMaterial({color:'#ffc27a',transparent:true,opacity:.35}));p.rotation.x=-Math.PI/2;p.position.set(x*.5,0,z/2+6);g.add(p);};
const banner=(par,S,x,z,col,h=3.2,lean=0)=>{const b=new S.THREE.Group();b.position.set(x,0,z);b.rotation.z=lean;par.add(b);S.cyl(.035,.04,h,'#6b5238',0,h/2,0,b,8);S.cyl(.02,.02,.7,'#6b5238',.35,h-.05,0,b,6).rotation.z=Math.PI/2;
  const f=S.box(.66,1.6,.02,col,.36,h-.9,0,b);f.castShadow=true;S.box(.66,.14,.03,col==='#efe9dc'?'#20202a':'#f1e6c8',.36,h-.22,0,b);return b;};
const sand=(g,S,z0=2)=>{const m=S.mesh(new S.THREE.PlaneGeometry(80,30),'#c9b28a',0,0,z0+15,g);m.rotation.x=-Math.PI/2;m.rotation.z=.0;m.castShadow=false;
  const r=S.rng(13);for(let i=0;i<26;i++){const s=S.ball(.18+r()*.35,['#6f6c66','#85807a','#5c5a55'][i%3],(r()-.5)*24,.03,z0+r()*14,g);s.scale.y=.45;}
  const f=S.mesh(new S.THREE.PlaneGeometry(80,.5),'#f2eee2',0,.01,z0,g);f.rotation.x=-Math.PI/2;f.castShadow=false;};
// a Taira war ship: planked hull, deck house, red banners
function warship(par,S,x,z,s=1,rot=0,seed=3){const g=new S.THREE.Group();g.position.set(x,0,z);g.scale.setScalar(s);g.rotation.y=rot;par.add(g);const H='#4e3424';
  const hull=S.box(7,1.2,2.2,H,0,.4,0,g);const bow=S.box(1.8,1.1,2.0,H,4.0,.55,0,g);bow.rotation.z=.35;const st=S.box(1.2,1.1,2.0,H,-3.8,.55,0,g);st.rotation.z=-.3;
  for(const sz of [-1,1])for(let i=0;i<4;i++)S.box(7.2,.06,.04,'#3a2619',0,.15+i*.25,sz*1.11,g);
  S.box(7.4,.12,2.4,'#6e4b31',0,1.05,0,g);const hs=S.box(2.6,1.1,1.7,'#8a6a48',-.6,1.65,0,g);const rf=S.box(3.0,.12,2.1,'#3a3430',-.6,2.28,0,g);
  for(const sz of [-1,1])for(let i=0;i<6;i++)S.box(.09,.5,.09,'#3a2619',-3+i*1.2,1.35,sz*1.15,g);
  for(const bx of [1.4,2.6,-2.8])banner(g,S,bx,.3,'#b3262b',2.8+(bx>2?.4:0),0).position.y=1.1;
  const mast=S.cyl(.07,.09,4.2,'#5a4030',.6,3.1,0,g,10);return g;}
const crowd=(par,S,n,x0,x1,z0,z1,c,seed,banners)=>{const r=S.rng(seed);for(let i=0;i<n;i++){const p=new S.THREE.Group();p.position.set(x0+r()*(x1-x0),0,z0+r()*(z1-z0));p.scale.setScalar(.9+r()*.2);par.add(p);
  S.cyl(.2,.32,1.2,c,0,.6,0,p,10);S.cyl(.16,.2,.32,c,0,1.32,0,p,10);S.ball(.15,'#c99870',0,1.6,0,p,2);const k=S.cyl(.02,.28,.16,'#3a342c',0,1.74,0,p,12);}
  if(banners)for(let i=0;i<banners;i++)banner(par,S,x0+(i+.5)*(x1-x0)/banners,z0+r()*(z1-z0),c==='#b3262b'?'#b3262b':'#efe9dc',3+r()*.6,(r()-.5)*.08);};
export default {
  sets:{
    // the bay at sunset: Taira ships offshore, a small boat between, the beach in front
    bay(g,S){water(g,S);sun(g,S);S.ridge(g,-62,7,'#6e6290',3);S.ridge(g,-48,4,'#4f4a72',8);
      warship(g,S,-9,-22,1,.15,1);warship(g,S,1,-27,1.1,-.1,2);warship(g,S,10,-21,.95,.2,3);warship(g,S,18,-30,1,0,4);warship(g,S,-18,-30,1,.1,5);},
    // the Minamoto beach: sand, curtains, white banners, the sea and ships behind
    shore(g,S){water(g,S);sun(g,S,-4,2.4,-62);S.ridge(g,-62,7,'#6e6290',3);sand(g,S,-1.5);
      warship(g,S,-7,-24,1,.1,1);warship(g,S,6,-28,1.1,-.1,2);
      for(let i=0;i<6;i++)banner(g,S,-4.2+i*1.7,-3.5-(i%2)*.8,'#efe9dc',3.4,(i%3-1)*.04);
      const mk=new S.THREE.Group();mk.position.set(0,0,-6.5);g.add(mk);for(let i=0;i<7;i++){S.cyl(.04,.05,2.2,'#3a2a20',-6+i*2,1.1,0,mk,8);if(i<6)for(let j=0;j<5;j++)S.box(1.95,.34,.03,j%2?'#e9e2d0':'#2a2730',-5+i*2,.45+j*.36,0,mk);}
      crowd(g,S,16,-7,7,-5.6,-4.6,'#3b4048',7,0);},
    // Taira ship deck: rail, planks, the open sea
    deck(g,S){water(g,S);sun(g,S,5,2.6,-60);const d=S.box(14,.2,7,'#6e4b31',0,-.1,-1,g);for(let i=0;i<14;i++)S.box(14,.012,.03,'#4a3222',0,.005,-4.4+i*.5,g);
      for(let i=0;i<12;i++)S.box(.1,.8,.1,'#3a2619',-6.5+i*1.2,.4,-4.3,g);S.box(14,.1,.12,'#4a3222',0,.82,-4.3,g);
      for(const bx of [-4,-1.2,3.8])banner(g,S,bx,-4,'#b3262b',3.6,0);warship(g,S,-8,-20,1,.3,1);warship(g,S,7,-24,1,-.2,2);},
    // open water at sunset, nothing near: for the ride, the fan and the arrow
    open(g,S){water(g,S,'#34546c',1.3);sun(g,S,-3,2.0,-58);S.ridge(g,-62,6,'#6e6290',3);warship(g,S,-14,-30,1,.2,1);warship(g,S,12,-34,1,-.1,2);},
  },
  props:{
    // bay horse in the surf: rounded body, neck, head, legs going into the water, mane, tail, red saddle cloth, foam ring
    horse(o,S){const g=new S.THREE.Group(),C='#6a3f26',D='#22150f';const body=new S.THREE.Group();g.add(body);
      const sph=(r,c,x,y,z,par,sx=1,sy=1,sz=1)=>{const m=S.mesh(new S.THREE.SphereGeometry(r,36,24),c,x,y,z,par);m.scale.set(sx,sy,sz);return m;};
      const tube=(r0,r1,h,c,x,y,z,par,rz)=>{const m=S.mesh(new S.THREE.CylinderGeometry(r0,r1,h,24),c,x,y,z,par);m.rotation.z=rz||0;return m;};
      sph(.5,C,0,1.2,0,body,1.55,.85,.72);sph(.42,C,.55,1.24,0,body,1.05,1,.82);sph(.44,C,-.6,1.27,0,body,1,1,.86);
      tube(.19,.3,.95,C,.95,1.64,0,body,-.62);sph(.2,C,1.12,1.92,0,body,1.1,1,.8);const hd=new S.THREE.Group();hd.position.set(1.3,1.98,0);hd.rotation.z=-.5;body.add(hd);
      sph(.17,C,0,0,0,hd,1,1,.85);tube(.11,.15,.42,C,0,-.25,0,hd,0);sph(.12,'#3c241a',0,-.46,0,hd,1,1,1);
      for(const sz of [-1,1]){tube(.0,.05,.18,C,-.06,.2,sz*.07,hd,0);sph(.03,'#0c0806',.08,-.05,sz*.14,hd);}
      for(let i=0;i<10;i++){const m=sph(.07,D,.72+i*.055,1.92-i*.045,0,body,1.2,1.6,.5);m.rotation.z=-.6;}
      const tl=new S.THREE.Group();tl.position.set(-1.12,1.35,0);body.add(tl);tube(.05,.12,.9,D,-.12,-.42,0,tl,-.3);sph(.1,D,-.28,-.86,0,tl,1,1.5,1);
      const legs=[];for(const [x,z] of [[.6,.2],[.6,-.2],[-.6,.2],[-.6,-.2]]){const l=new S.THREE.Group();l.position.set(x,1.0,z);body.add(l);tube(.09,.12,.6,C,0,-.3,0,l,0);tube(.06,.075,.55,C,0,-.82,0,l,0);legs.push(l);}
      const cl=S.mesh(new S.THREE.CylinderGeometry(.62,.62,.04,32),'#8e2324',-.05,1.6,0,body);cl.scale.set(1,1,.78);
      const sd=sph(.36,'#2a1c18',-.05,1.6,0,body,1.1,.3,.8);
      
      if(o.water!==false){const wl=o.wl??.5;const f=new S.THREE.Mesh(new S.THREE.CircleGeometry(2.4,48),new S.THREE.MeshPhongMaterial({color:SEA,specular:'#ffd2a0',shininess:60}));f.rotation.x=-Math.PI/2;f.position.y=wl;g.add(f);
        const fr=S.rng(3);S.many(g,90,new S.THREE.IcosahedronGeometry(.05,2),['#f1ece0','#d6e2e6'],()=>{const a=fr()*6.3,d=.75+fr()*.45;return [Math.cos(a)*d*1.3,wl+.01,Math.sin(a)*d*.7,.6+fr(),0,0,0];},fr);}
      return {group:g,update(t){body.position.y=Math.sin(t*2.2)*.05;body.rotation.z=Math.sin(t*1.6)*.025;tl.rotation.z=Math.sin(t*2.5)*.15;legs.forEach((l,i)=>l.rotation.z=Math.sin(t*4+i*1.7)*.35*(o.walk??1));}};},
    // the small Taira boat with the lady's fan on its pole; rocks by o.rock
    fanboat(o,S){const g=new S.THREE.Group(),W='#5e4029',L=3.8;const hull=new S.THREE.Group();g.add(hull);
      S.box(L,.1,1.0,W,0,.12,0,hull);for(const s of [-1,1]){const p=S.box(L,.5,.07,'#5e4029',0,.36,s*.53,hull);p.rotation.x=s*.22;S.box(L+.05,.07,.12,'#47301f',0,.62,s*.59,hull);}
      const bw=S.box(.08,.62,1.18,W,L/2,.38,0,hull);bw.rotation.z=-.35;S.box(.08,.5,1.1,W,-L/2,.33,0,hull);for(const x of [-1,.2,1.2])S.box(.12,.06,1.1,'#7a5638',x,.42,0,hull);
      const pole=new S.THREE.Group();pole.position.set(1.55,.4,0);hull.add(pole);S.cyl(.03,.04,2.6,'#b99a5a',0,1.3,0,pole,8);for(let i=1;i<6;i++)S.cyl(.042,.042,.03,'#8f7440',0,i*.45,0,pole,8);
      const fan=mkFan(S);fan.position.set(0,2.65,0);fan.scale.setScalar(.6);pole.add(fan);
      const wv=new S.THREE.Mesh(new S.THREE.CircleGeometry(3,40),new S.THREE.MeshPhongMaterial({color:SEA,specular:'#ffd2a0',shininess:60}));wv.rotation.x=-Math.PI/2;wv.position.y=.02;if(o.water)g.add(wv);
      const R=o.rock??1;return {group:g,update(t){hull.position.y=Math.sin(t*1.7)*.08*R;hull.rotation.z=Math.sin(t*1.3)*.05*R;hull.rotation.x=Math.sin(t*1.9)*.04*R;pole.rotation.z=Math.sin(t*2.3)*.1*R;}};},
    // just the fan on its pole tip, big, for close shots; o.hit makes it leap off and tumble
    fan(o,S){const g=new S.THREE.Group();const pole=S.cyl(.05,.06,3,'#b99a5a',0,-1.5,0,g,10);const f=mkFan(S);g.add(f);
      const ar=mkArrow(S);ar.visible=false;g.add(ar);
      return {group:g,update(t,k){const R=o.rock??1;g.rotation.z=Math.sin(t*2.1)*.12*R;
        if(o.hit){const h=Math.max(0,t-(o.hitAt??.5));ar.visible=t>(o.hitAt??.5)-.25&&h<.4;ar.position.set(-4+Math.min(1,(t-(o.hitAt??.5)+.25)/.25)*4.6+h*8,.05,.1);
          if(h>0){f.position.set(h*.8,h*2.4-h*h*.6,0);f.rotation.set(h*3,h*5,h*7);}else f.position.set(0,0,0);}}};},
    // the fan tumbling through the sky and down to the sea
    fanfall(o,S){const g=new S.THREE.Group();const f=mkFan(S);g.add(f);return {group:g,update(t,k){const y=o.fall?2.6-k*k*3.2:Math.sin(k*Math.PI)*.9;f.position.set(Math.sin(t*1.3)*.5+(o.fall?k*.6:0),y,0);f.rotation.set(Math.sin(t*2)*1.2,t*2.2,t*3.1);}};},
    // the arrow in flight, travelling along +x over o.len
    arrow(o,S){const g=new S.THREE.Group();const a=mkArrow(S);a.scale.setScalar(o.big||1);g.add(a);const tr=S.box(1.6,.015,.015,'#fff2d8',-1.1,0,0,a);tr.material=new S.THREE.MeshBasicMaterial({color:'#fff2d8',transparent:true,opacity:.5});
      return {group:g,update(t,k){a.position.x=-(o.len||6)/2+k*(o.len||6);a.position.y=Math.sin(k*Math.PI)*(o.arc||.3);a.rotation.z=(.5-k)*.25*(o.arc?1:0);}};},
    splash(o,S){const g=new S.THREE.Group();const r=S.rng(8);S.many(g,70,new S.THREE.IcosahedronGeometry(.05,1),['#f1ece0','#bcd7e0'],()=>[(r()-.5)*.8,r()*.2,(r()-.5)*.5,.6+r(),0,0,0],r);
      return {group:g,update(t,k){const s=Math.max(0,(k-(o.at??.6))/(1-(o.at??.6)));g.scale.set(1+s*2,.2+Math.sin(Math.min(1,s*1.5)*Math.PI)*3,1+s*2);g.visible=s>0;}};},
    redbanner(o,S){const g=new S.THREE.Group();banner(g,S,0,0,o.white?'#efe9dc':'#b3262b',3.2,0);return {group:g,update(t){g.rotation.z=Math.sin(t*1.5)*.03;}};},
    // a floating, fallen red banner on the water
    driftflag(o,S){const g=new S.THREE.Group();const f=S.box(.7,.02,1.7,'#9e2228',0,0,0,g);S.cyl(.035,.04,2.6,'#6b5238',-.4,0,0,g,8).rotation.x=Math.PI/2;return {group:g,update(t){g.rotation.y=t*.08;g.position.y=Math.sin(t*1.4)*.03;}};},
    quivers(o,S){const g=new S.THREE.Group();const r=S.rng(4);for(let i=0;i<(o.n||5);i++){const q=new S.THREE.Group();q.position.set(-1.4+i*.7,0,(r()-.5)*.3);g.add(q);S.cyl(.09,.12,.8,'#4a2e1c',0,1.0,0,q,10);for(let j=0;j<5;j++){S.cyl(.01,.01,.4,'#c8a46c',(j-2)*.03,1.55,(j%2)*.03,q,5);S.box(.04,.1,.01,'#eae3d2',(j-2)*.03,1.72,(j%2)*.03,q);}}
      return {group:g,update(t){g.children.forEach((q,i)=>{q.rotation.z=Math.sin(t*14+i)*.12;q.position.y=Math.abs(Math.sin(t*9+i))*.06;});}};},
  },
  cast:{
    yoichi:{ skin:'#d6a67e', kimono:'#2e4a3a', trim:'#d9cfb8', hakama:'#23302a', sash:'#d9cfb8', hair:'#15100e', hat:null, hairstyle:'topknot', beard:null, armor:true, swords:true, guard:'#23302a', age:0 },
    yoshitsune:{ skin:'#dcae88', kimono:'#5a2f5e', trim:'#c9a34a', hakama:'#2a1f30', sash:'#c9a34a', hair:'#14100f', hat:null, hairstyle:'topknot', beard:null, armor:true, swords:true, guard:'#2a1f30', age:0 },
    lady:{ skin:'#efd0b0', kimono:'#b3262b', trim:'#f1ebe0', hakama:'#b3262b', sash:'#f1ebe0', hair:'#120d0c', hat:null, hairstyle:'ronin', beard:null, age:0 },
    taira:{ skin:'#c69570', kimono:'#5a2226', trim:'#c9a34a', hakama:'#2a1a1c', sash:'#b3262b', hair:'#17120f', hat:'band', hairstyle:'topknot', beard:'stubble', swords:true, armor:true, guard:'#2a1a1c', age:1 },
    genji:{ skin:'#c99a72', kimono:'#3a4048', trim:'#efe9dc', hakama:'#24272c', sash:'#efe9dc', hair:'#17120f', hat:'band', hairstyle:'topknot', beard:'mustache', swords:true, armor:true, guard:'#24272c', age:1 },
  }
};
function mkFan(S){const g=new S.THREE.Group();const sh=new S.THREE.Shape();const R=1,r=.32,a0=Math.PI*.15,a1=Math.PI*.85;sh.moveTo(Math.cos(a0)*r,Math.sin(a0)*r);sh.absarc(0,0,R,a0,a1,false);sh.absarc(0,0,r,a1,a0,true);
  const geo=new S.THREE.ExtrudeGeometry(sh,{depth:.02,bevelEnabled:true,bevelSize:.012,bevelThickness:.012,bevelSegments:2,curveSegments:32});const m=new S.THREE.Mesh(geo,new S.THREE.MeshPhongMaterial({color:'#c8262c',side:S.THREE.DoubleSide,shininess:30}));m.castShadow=true;g.add(m);
  const sd=new S.THREE.Mesh(new S.THREE.CircleGeometry(.25,32),new S.THREE.MeshPhongMaterial({color:'#f0c040',specular:'#fff3c0',shininess:90,side:S.THREE.DoubleSide}));sd.position.set(0,.64,.045);g.add(sd);const sd2=sd.clone();sd2.position.z=-.025;g.add(sd2);
  for(let i=0;i<=12;i++){const a=a0+(a1-a0)*i/12;const rb=S.box(.025,R-.05,.03,'#3a2418',Math.cos(a)*(R/2+.02),Math.sin(a)*(R/2+.02),-.005,g);rb.rotation.z=a-Math.PI/2;}
  S.cyl(.05,.05,.08,'#c9a34a',0,0,0,g,12).rotation.x=Math.PI/2;g.position.y=0;return g;}
function mkArrow(S){const g=new S.THREE.Group();const sh=S.cyl(.022,.022,1.6,'#c8a46c',0,0,0,g,8);sh.rotation.z=Math.PI/2;const kb=S.ball(.07,'#5a3a22',.72,0,0,g,2);kb.scale.set(1.5,1,1);
  const hd=S.cyl(0,.05,.18,'#9aa3ab',.88,0,0,g,8);hd.rotation.z=-Math.PI/2;for(const s of [-1,1]){const f=S.box(.28,.09,.01,'#eae3d2',-.68,s*.05,0,g);}return g;}
