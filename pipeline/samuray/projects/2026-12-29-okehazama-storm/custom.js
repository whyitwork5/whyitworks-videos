// Okehazama, 1560: Atsuta shrine (plain wooden torii), Zenshoji temple fort on a hill with Oda banners,
// burning border fort, wooded hills, the narrow valley with the Imagawa camp curtains, storm and lightning, campaign map
const clamp=x=>Math.max(0,Math.min(1,x));
const ground=(g,S,c,size=90)=>{const m=S.mesh(new S.THREE.PlaneGeometry(size,size),c,0,0,0,g);m.rotation.x=-Math.PI/2;m.castShadow=false;return m;};
function cedar(par,S,x,z,s=1,y=0){const g=new S.THREE.Group();g.position.set(x,y,z);g.scale.setScalar(s);par.add(g);S.cyl(.16,.28,5.4,'#4f3627',0,2.7,0,g,10);
  for(let i=0;i<5;i++)S.mesh(new S.THREE.ConeGeometry(1.35-i*.22,1.5,10),i%2?'#2c4530':'#33503a',0,2.4+i*.92,0,g);return g;}
function broadleaf(par,S,x,z,s=1,seed=3,y=0){const r=S.rng(seed);const g=new S.THREE.Group();g.position.set(x,y,z);g.scale.setScalar(s);par.add(g);S.cyl(.12,.2,2.4,'#4a3528',0,1.2,0,g,9);
  for(let i=0;i<6;i++){const b=S.ball(.75+r()*.35,['#3e5a34','#4a663a','#35502f'][i%3],(r()-.5)*1.2,2.5+r()*1.1,(r()-.5)*1.0,g,2);b.scale.y=.8;}return g;}
// a slope of wooded hill: big rounded mound with trees on it
function hill(par,S,x,z,w,h,seed,c='#4e5b36'){const r=S.rng(seed);const g=new S.THREE.Group();g.position.set(x,0,z);par.add(g);
  const m=S.ball(1,c,0,-h*.15,0,g,4);m.scale.set(w,h,w*.7);m.castShadow=false;
  for(let i=0;i<Math.round(w*2.2);i++){const a=r()*Math.PI-Math.PI/2,d=r()*.85;const tx=Math.sin(a)*d*w,tz=Math.cos(a)*d*w*.7,ty=Math.sqrt(Math.max(0,1-d*d))*h-h*.15-.3;
    if(r()>.45)cedar(g,S,tx,tz,.55+r()*.4,ty);else broadleaf(g,S,tx,tz,.6+r()*.4,i+seed,ty);}return g;}
// crest discs: Oda (five-petal flower) or Imagawa (two bars in a circle)
function crest(par,S,kind,x,y,z,s=1,ry=0){const g=new S.THREE.Group();g.position.set(x,y,z);g.scale.setScalar(s);g.rotation.y=ry;par.add(g);const K='#1d1719';
  if(kind==='oda'){for(let i=0;i<5;i++){const a=i/5*Math.PI*2;const p=S.mesh(new S.THREE.CircleGeometry(.11,18),S.mat(K),Math.sin(a)*.12,Math.cos(a)*.12,0,g);p.castShadow=false;}const c=S.mesh(new S.THREE.CircleGeometry(.07,16),S.mat('#e9e2d0'),0,0,.002,g);c.castShadow=false;}
  else{const ring=S.mesh(new S.THREE.RingGeometry(.2,.25,32),S.mat(K),0,0,0,g);ring.castShadow=false;for(const yy of [.07,-.07]){const b=S.mesh(new S.THREE.PlaneGeometry(.36,.07),S.mat(K),0,yy,0,g);b.castShadow=false;}}
  return g;}
function torii(par,S,x,z,s=1){const g=new S.THREE.Group();g.position.set(x,0,z);g.scale.setScalar(s);par.add(g);const W='#8a6a48',D='#6e5338';
  for(const sx of [-1.5,1.5]){S.cyl(.18,.21,4.2,W,sx,2.1,0,g,20);S.cyl(.25,.25,.3,'#3a2e24',sx,.15,0,g,20);}
  const kasagi=S.box(4.8,.28,.44,D,0,4.35,0,g);for(const sx of [-1,1]){const tip=S.box(.5,.26,.44,D,sx*2.55,4.4,0,g);tip.rotation.z=sx*.1;}
  S.box(4.3,.2,.34,W,0,3.5,0,g);S.box(.28,.6,.3,W,0,3.95,0,g);return g;}
function lanternStone(par,S,x,z,s=1){const g=new S.THREE.Group();g.position.set(x,0,z);g.scale.setScalar(s);par.add(g);const C='#8b867c';
  S.cyl(.32,.4,.18,C,0,.09,0,g,8);S.cyl(.09,.11,.9,C,0,.6,0,g,10);S.box(.5,.12,.5,C,0,1.1,0,g);S.box(.36,.36,.36,'#77726a',0,1.33,0,g);S.mesh(new S.THREE.BoxGeometry(.2,.2,.38),S.glow('#ffd590'),0,1.33,0,g);
  const roof=S.mesh(new S.THREE.ConeGeometry(.5,.3,4),C,0,1.66,0,g);roof.rotation.y=Math.PI/4;S.ball(.07,C,0,1.85,0,g,2);return g;}
function hall(par,S,x,y,z,s=1,ry=0){const g=new S.THREE.Group();g.position.set(x,y,z);g.scale.setScalar(s);g.rotation.y=ry;par.add(g);
  S.box(7.4,.5,4.6,'#7d7468',0,.25,0,g);S.box(6.4,2.4,3.6,'#6f4a32',0,1.7,0,g);for(let i=-3;i<=3;i++)S.cyl(.11,.11,2.4,'#3e2a1e',i*1.05,1.7,1.82,g,10);
  for(let i=-2;i<=2;i++)S.box(.9,1.6,.04,'#e6dcc4',i*1.05+.52,1.6,1.83,g);
  const rf=S.mesh(new S.THREE.ConeGeometry(5.6,2.2,4),'#3a3532',0,4.0,0,g);rf.rotation.y=Math.PI/4;rf.scale.set(1.05,1,.72);S.box(5.2,.22,.3,'#2e2a28',0,5.05,0,g);return g;}
const palisade=(par,S,x,y,z,w,h=2.4,ry=0)=>{const g=new S.THREE.Group();g.position.set(x,y,z);g.rotation.y=ry;par.add(g);const n=Math.round(w/.3);
  for(let i=0;i<n;i++){const lx=-w/2+(i+.5)*w/n,lh=h*(.92+((i*37)%7)/60);S.cyl(.14,.15,lh,'#5e4430',lx,lh/2,0,g,9);const tip=new S.THREE.Mesh(new S.THREE.ConeGeometry(.14,.32,9),S.mat('#6b4e36'));tip.position.set(lx,lh+.16,0);tip.castShadow=true;g.add(tip);}
  for(const ry2 of [.55,h-.5])S.box(w,.12,.12,'#4a3526',0,ry2,.17,g);return g;};
const tower=(par,S,x,y,z,s=1)=>{const g=new S.THREE.Group();g.position.set(x,y,z);g.scale.setScalar(s);par.add(g);
  for(const a of [-1,1])for(const b of [-1,1]){const l=S.cyl(.11,.13,4.2,'#4e3a2c',a*.8,2.1,b*.8,g,8);l.rotation.z=-a*.05;}
  S.box(2.1,.14,2.1,'#5a4535',0,3.3,0,g);for(const a of [-1,1]){S.box(2.1,.7,.08,'#6b4e36',0,3.7,a*1.0,g);S.box(.08,.7,2.1,'#6b4e36',a*1.0,3.7,0,g);}
  const rf=new S.THREE.Mesh(new S.THREE.ConeGeometry(1.75,1.0,4),S.mat('#3d3a34'));rf.position.set(0,4.6,0);rf.rotation.y=Math.PI/4;rf.castShadow=true;g.add(rf);return g;};
const flames=(par,S,n,spread,seed,depth=1.2)=>{const r=S.rng(seed);const g=new S.THREE.Group();par.add(g);const L=[];
  for(let i=0;i<n;i++){const c=new S.THREE.Mesh(new S.THREE.ConeGeometry(.25+r()*.3,1.0+r()*1.4,10),S.glow(['#ff8a2a','#ffb347','#ff5a1f','#ffd27a'][i%4]));c.position.set((r()-.5)*spread,.5+r()*.4,(r()-.5)*depth);c.castShadow=false;g.add(c);L.push([c,r()*6,c.position.y]);}
  return {g,step(t){for(const [c,ph,y] of L){const s=1+.25*Math.sin(t*9+ph);c.scale.set(1.1/s,s,1.1/s);c.position.y=y+.15*Math.sin(t*7+ph);}}};};
// curtain panel (maku) on poles: white cloth with black bands and the Imagawa crest; along x
function maku(par,S,x,z,w,ry=0,crestOn=true){const g=new S.THREE.Group();g.position.set(x,0,z);g.rotation.y=ry;par.add(g);const n=Math.max(2,Math.round(w/2.2));
  for(let i=0;i<=n;i++)S.cyl(.05,.055,2.3,'#3a2a20',-w/2+i*w/n,1.15,0,g,8);
  const cl=[];for(let i=0;i<n;i++){const cx=-w/2+(i+.5)*w/n,pw=w/n-.06;const c=new S.THREE.Group();c.position.set(cx,1.3,.03);g.add(c);
    S.box(pw,1.6,.03,'#ece6d6',0,0,0,c);for(const yy of [.42,-.42])S.box(pw,.22,.035,'#1d1a1c',0,yy,0,c);if(crestOn&&i%2===0)crest(c,S,'imagawa',0,0,.03,1.15);cl.push(c);}
  S.box(w,.05,.05,'#3a2a20',0,2.12,.03,g);return {g,cl};}
export default {
  sets:{
    // Atsuta: gravel, plain wooden torii, dense cedars, stone lanterns, a hall far back
    atsuta(g,S){ground(g,S,'#8f866f',80);const r=S.rng(23);S.many(g,700,new S.THREE.IcosahedronGeometry(.04,0),['#8a8170','#a09682','#776f60'],()=>[(r()-.5)*16,.01,4-r()*16,.8+r(),r()*3,r()*3,0],r,false);
      const path=S.mesh(new S.THREE.PlaneGeometry(2.6,40),'#a89e88',0,.01,-10,g);path.rotation.x=-Math.PI/2;path.castShadow=false;
      torii(g,S,0,-5,1.1);torii(g,S,0,-15,.9);for(const z of [-2,-8,-12])for(const sx of [-1,1])lanternStone(g,S,sx*2.3,z,1);
      for(let i=0;i<16;i++){const sx=i%2?1:-1;cedar(g,S,sx*(4.2+r()*4),-1-i*2-r()*2,1.1+r()*.5);}hall(g,S,0,0,-24,1.1);S.ridge(g,-50,6,'#7f8ea6',4);},
    // Zenshoji: a temple fort on a hilltop: earth rampart, palisade, the hall, trees; banners are props
    zenshoji(g,S){ground(g,S,'#6e6a46',90);S.ridge(g,-55,7,'#8b98b4',6);S.ridge(g,-42,4,'#6b7a94',10);
      const mound=S.ball(1,'#6a6442',0,-2.2,-8,g,4);mound.scale.set(14,3.2,9);mound.castShadow=false;
      hall(g,S,0,.95,-9,.9);palisade(g,S,0,.6,-4.6,13,2.2);palisade(g,S,-6.6,.6,-8.5,8,2.2,Math.PI/2);palisade(g,S,6.6,.6,-8.5,8,2.2,Math.PI/2);
      const r=S.rng(31);for(let i=0;i<10;i++){const sx=i%2?1:-1;broadleaf(g,S,sx*(8+r()*5),-3-r()*12,1+r()*.4,i+40);}
      S.grass(g,1600,['#6f7a44','#7d8a4c','#5e6a3a'],(x,z)=>z<-4,1,S.rng(9));},
    // border fort on fire at night: palisade, watchtower, rocks
    fortfire(g,S){ground(g,S,'#4a4232',90);S.ridge(g,-48,6,'#3b3040',5);S.ridge(g,-36,3.5,'#2a2230',11);
      palisade(g,S,0,0,-4,12,2.6);tower(g,S,-3.2,0,-6.2,1);tower(g,S,3.6,0,-6.6,.9);
      const r=S.rng(4);S.many(g,30,new S.THREE.IcosahedronGeometry(.4,1),['#5a5248','#6a6054'],()=>[(r()-.5)*14,.1,-1-r()*3,.5+r(),r(),r(),0],r);},
    // wooded hills above the valley; trees in front, the valley floor falling away
    hills(g,S){ground(g,S,'#4d5734',90);S.ridge(g,-50,8,'#6b7884',4);S.ridge(g,-38,5,'#56636c',9);S.ridge(g,-28,2.6,'#46524f',14);
      hill(g,S,-8,-14,9,4,3);hill(g,S,9,-16,10,5,7);hill(g,S,0,-26,12,3.5,11);
      const r=S.rng(51);for(let i=0;i<14;i++){const sx=i%2?1:-1;const x=sx*(2.3+r()*6),z=-1-r()*9;r()>.5?cedar(g,S,x,z,.9+r()*.4):broadleaf(g,S,x,z,1+r()*.3,i+60);}
      S.grass(g,2200,['#55603a','#66703f','#4a5433'],null,1.2,S.rng(12));},
    // Dengakuhazama: a narrow valley; steep wooded slopes both sides, the Imagawa camp curtains on the floor
    valley(g,S){ground(g,S,'#6a6c44',90);S.ridge(g,-55,9,'#6b7884',2);
      hill(g,S,-9.5,-6,7,6,21,'#4b5734');hill(g,S,9.5,-8,7,6.5,23,'#4b5734');hill(g,S,-8,-20,8,5,25,'#465232');hill(g,S,8,-22,8,5.5,27,'#465232');
      maku(g,S,0,-9,10);maku(g,S,-5,-6.5,5,Math.PI/2);maku(g,S,5,-6.5,5,-Math.PI/2);
      const r=S.rng(61);S.many(g,40,new S.THREE.IcosahedronGeometry(.3,1),['#6a6458','#7a7266'],()=>[(r()-.5)*10,.05,-2-r()*12,.5+r()*.8,r(),r(),0],r);
      S.grass(g,1600,['#6f7a44','#7d8a4c','#5e6a3a'],(x,z)=>Math.abs(x)<1.5&&z>-9,1,S.rng(14));},
  },
  props:{
    // a row of tall nobori banners with the Oda crest; o.n count, o.w width, o.wave stronger in storm
    banners(o,S){const g=new S.THREE.Group(),n=o.n||5,w=o.w||6,r=S.rng(o.seed||3),F=[];
      for(let i=0;i<n;i++){const p=new S.THREE.Group();p.position.set(-w/2+(n>1?i*w/(n-1):w/2),0,(r()-.5)*.6);g.add(p);S.cyl(.045,.05,4.4,'#3a2a20',0,2.2,0,p,8);S.box(.9,.05,.05,'#3a2a20',.45,4.2,0,p);
        const cl=new S.THREE.Group();cl.position.set(.45,3.1,0);p.add(cl);S.box(.86,2.2,.03,o.color||'#e9e2d0',0,0,0,cl);S.box(.86,.3,.035,'#c9a34a',0,.95,0,cl);crest(cl,S,'oda',0,.35,.03,1.3);
        F.push([cl,r()*6,p]);}
      return {group:g,update(t,k){for(const [cl,ph,p] of F){cl.rotation.y=Math.sin(t*(o.wave?4:2)+ph)*(o.wave?.35:.15);if(o.rise){const u=clamp(k*2.2-ph/12);p.position.y=-4.4*(1-u*u*(3-2*u));}}}};},
    // the Imagawa camp: curtain, lord's stool, sake cask, cups, a spear rack; o.wind sways curtains
    camp(o,S){const g=new S.THREE.Group();const m=maku(g,S,0,-1.6,6.6);
      const st=new S.THREE.Group();st.position.set(.6,0,-.2);g.add(st);for(const s of [-1,1]){const a=S.box(.05,.7,.05,'#3a2a20',0,.35,s*.2,st);a.rotation.z=s*.5;const b=S.box(.05,.7,.05,'#3a2a20',0,.35,s*.2,st);b.rotation.z=-s*.5;}S.box(.55,.04,.5,'#5a2a22',0,.62,0,st);
      const ck=new S.THREE.Group();ck.position.set(-1.9,0,.3);g.add(ck);S.cyl(.38,.34,.7,'#8a6a45',0,.35,0,ck,18);for(const y of [.12,.58])S.mesh(new S.THREE.TorusGeometry(.37,.025,6,24),'#3a2a20',0,y,0,ck).rotation.x=Math.PI/2;
      S.box(.5,.05,.5,'#1d1719',0,.73,0,ck);S.cyl(.08,.05,.06,'#b3262b',-.2,.03,.5,ck,14);S.cyl(.08,.05,.06,'#b3262b',.15,.03,.6,ck,14);
      const rack=new S.THREE.Group();rack.position.set(2.5,0,-.9);g.add(rack);S.box(1.6,.08,.08,'#3a2a20',0,1.2,0,rack);for(const s of [-1,1])S.box(.08,1.3,.08,'#3a2a20',s*.75,.65,0,rack);
      for(let i=0;i<4;i++){const sp=S.cyl(.02,.02,2.7,'#3a2a20',-.55+i*.36,1.35,.07,rack,6);sp.rotation.z=.06;const tip=new S.THREE.Mesh(new S.THREE.ConeGeometry(.035,.25,6),S.mat('#b8bec4'));tip.position.set(-.55+i*.36+.08,2.8,.07);rack.add(tip);}
      return {group:g,update(t){m.cl.forEach((c,i)=>{c.rotation.x=Math.sin(t*(o.wind?5:1.5)+i)*(o.wind?.12:.03);});}};},
    // lightning bolt in the sky plus a white flash; flashes at o.at (fraction of the shot)
    lightning(o,S){const g=new S.THREE.Group(),r=S.rng(o.seed||7);const pts=[];let x=0,y=0;for(let i=0;i<9;i++){pts.push([x,y]);x+=(r()-.5)*1.4;y-=1.1+r()*.6;}
      const bolt=new S.THREE.Group();g.add(bolt);for(let i=0;i<pts.length-1;i++){const [x1,y1]=pts[i],[x2,y2]=pts[i+1];const len=Math.hypot(x2-x1,y2-y1);const m=S.mesh(new S.THREE.BoxGeometry(.12,len,.12),S.glow('#eef4ff'),(x1+x2)/2,(y1+y2)/2,0,bolt);m.rotation.z=Math.atan2(x2-x1,y1-y2)*-1;m.castShadow=false;}
      const L=new S.THREE.PointLight('#dfe8ff',0,80,1);L.position.set(0,-4,4);g.add(L);
      return {group:g,update(t,k){const a=o.at??.3;const d=k-a;const on=(d>0&&d<.06)||(d>.1&&d<.14);bolt.visible=on;L.intensity=on?60:0;}};},
    // campaign map on a low table: land, coast, a big red Imagawa block pushing west, a small dark Oda block
    map(o,S){const g=new S.THREE.Group();S.box(3.4,.06,2.2,'#6b4a30',0,0,0,g);S.box(3.2,.02,2.0,'#d9c9a0',0,.04,0,g);
      const sea=S.box(3.2,.022,.7,'#7f9aa0',0,.045,.65,g);const r=S.rng(5);S.many(g,60,new S.THREE.BoxGeometry(.05,.01,.05),['#6f7a54','#8a8a5a'],()=>[(r()-.5)*3,.06,-.9+r()*1.2,1,0,0,0],r,false);
      S.box(.02,.03,1.4,'#7a2b25',0,.05,-.3,g);
      const red=new S.THREE.Group();g.add(red);S.many(red,48,new S.THREE.BoxGeometry(.07,.12,.07),['#a8322b','#8f2a24'],(i)=>[.6+(i%8)*.1,.11,-.5+Math.floor(i/8)*.1,1,0,0,0],r);
      const blk=new S.THREE.Group();g.add(blk);S.many(blk,5,new S.THREE.BoxGeometry(.07,.12,.07),['#1d1719'],(i)=>[-.9+(i%3)*.1,.11,-.35+Math.floor(i/3)*.1,1,0,0,0],r);
      return {group:g,update(t,k){red.position.x=-o.push*clamp(k*1.2);}};},
    // burning border fort front: flames along the palisade
    blaze(o,S){const g=new S.THREE.Group();const f=flames(g,S,o.n||30,o.w||10,9,1.4);const l=new S.THREE.PointLight('#ff8a3a',14,16,1.4);l.position.set(0,2,2);g.add(l);
      return {group:g,update(t){f.step(t);l.intensity=12+4*Math.sin(t*13);}};},
    // the army block reused from the channel's earlier videos; o.colors body colours, o.flag flag colour
    army(o,S){const g=new S.THREE.Group(),r=S.rng(o.seed||21),n=o.n||400,w=o.w||30,d=o.d||30;const body=new S.THREE.Group();g.add(body);
      const P=[];for(let i=0;i<n;i++)P.push([(r()-.5)*w,-r()*d]);
      S.many(body,n,new S.THREE.CylinderGeometry(.17,.26,1.1,7),o.colors||['#2f3640','#3a3f48','#4a3a32'],i=>[P[i][0],.55,P[i][1],1,0,0,0],r,false);
      S.many(body,n,new S.THREE.ConeGeometry(.28,.14,8),['#2a2824','#3a342c'],i=>[P[i][0],1.25,P[i][1],1,0,0,0],r,false);
      S.many(body,n,new S.THREE.IcosahedronGeometry(.15,1),['#c69570','#b88560'],i=>[P[i][0],1.14,P[i][1],1,0,0,0],r,false);
      S.many(body,Math.floor(n/2),new S.THREE.BoxGeometry(.02,.6,.3),[o.flag||'#e9e2d0'],i=>[P[i*2][0]-.12,1.85,P[i*2][1],1,0,0,0],r,false);
      S.many(body,Math.floor(n/2),new S.THREE.CylinderGeometry(.012,.012,1.3,4),['#3a2a20'],i=>[P[i*2][0]-.12,1.5,P[i*2][1]-.14,1,0,0,0],r,false);
      return {group:g,update(t,k){body.position.y=Math.abs(Math.sin(t*6))*.03;body.position.z=(o.march||0)*k;body.position.x=(o.side||0)*k;}};},
  },
  cast:{
    nobunaga:{ skin:'#d8ae88', kimono:'#1d1719', trim:'#b8913d', hakama:'#5a1a1e', sash:'#b8913d', hair:'#14100f', hat:null, hairstyle:'topknot', beard:'mustache', swords:true, armor:true, guard:'#1d1719', age:1 },
    yoshimoto:{ skin:'#e2bc98', kimono:'#e6dcc4', trim:'#b8913d', hakama:'#5e2a48', sash:'#b8913d', hair:'#14100f', hat:null, hairstyle:'topknot', beard:'mustache', swords:true, armor:true, guard:'#5e2a48', age:2 },
    odaman:{ skin:'#c69570', kimono:'#26231f', trim:'#c9a34a', hakama:'#1b1a18', sash:'#c9a34a', hair:'#17120f', hat:'jingasa', hairstyle:'bald', beard:'stubble', swords:true, armor:true, guard:'#1b1a18', age:1 },
    motoyasu:{ skin:'#d4a47c', kimono:'#2f3d5c', trim:'#d9c58a', hakama:'#1f2638', sash:'#d9c58a', hair:'#15100e', hat:null, hairstyle:'topknot', beard:null, swords:true, armor:true, guard:'#1f2638', age:0 },
  }
};
