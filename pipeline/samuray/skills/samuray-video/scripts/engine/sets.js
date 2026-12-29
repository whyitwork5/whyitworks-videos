import * as THREE from 'three';
export const rng=s=>()=>{s=(s*16807)%2147483647;return (s-1)/2147483646;};
const cache={};
const NOISE=`varying vec3 vWP;varying vec3 vOP;
float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float ns(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
`;
export const mat=(c,o={},ax='')=>{const k=c+JSON.stringify(o)+ax;if(cache[k])return cache[k];const m=new THREE.MeshLambertMaterial({color:c,...o});
  m.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vWP;varying vec3 vOP;').replace('#include <begin_vertex>','#include <begin_vertex>\nvOP=position;vWP=(modelMatrix*vec4(position,1.)).xyz;');
    s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\n'+NOISE).replace('#include <color_fragment>','#include <color_fragment>\n'+(ax?`vec3 q=vOP*vec3(${ax==='x'?'1.3,24.,24.':ax==='y'?'24.,1.3,24.':'24.,24.,1.3'})+vWP*.4;float w=ns(q)*.6+ns(q*2.7)*.4;diffuseColor.rgb*=.55+.75*w;diffuseColor.rgb*=.8+.35*ns(vWP*1.7);`:`float a=ns(vWP*1.1)*.5+ns(vWP*3.7)*.3+ns(vWP*11.)*.2;diffuseColor.rgb*=.56+.72*a+.24*(ns(vWP*46.)-.5);`));};
  m.customProgramCacheKey=()=>'n'+ax;return cache[k]=m;};
const isWood=c=>{const n=parseInt(c.slice(1),16),r=n>>16,g=n>>8&255,b=n&255;return r>g*1.1&&g>b*1.05&&r<150;};
export const glow=c=>cache['g'+c]??=new THREE.MeshBasicMaterial({color:c});
export const mesh=(geo,m,x=0,y=0,z=0,par)=>{const o=new THREE.Mesh(geo,typeof m==='string'?mat(m):m);o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;par?.add(o);return o;};
export const box=(w,h,d,m,x,y,z,par)=>mesh(new THREE.BoxGeometry(w,h,d),typeof m==='string'&&isWood(m)?mat(m,{},w>=h&&w>=d?'x':h>=d?'y':'z'):m,x,y,z,par);
export const cyl=(a,b,h,m,x,y,z,par,n=20)=>mesh(new THREE.CylinderGeometry(a,b,h,n),typeof m==='string'&&isWood(m)?mat(m,{},'y'):m,x,y,z,par);
export const ball=(r,m,x,y,z,par,d=3)=>{const ge=new THREE.IcosahedronGeometry(r,d),a=ge.attributes.position,v=new THREE.Vector3(),n=x*3.1+z*5.7;for(let i=0;i<a.count;i++){v.fromBufferAttribute(a,i);const u=v.clone().multiplyScalar(2.2/r),k=1+.13*Math.sin(u.x*1.7+n)*Math.cos(u.y*2.1+n)+.08*Math.sin(u.z*3.3+u.x*2.4+n);a.setXYZ(i,v.x*k,v.y*k,v.z*k);}ge.computeVertexNormals();return mesh(ge,m,x,y,z,par);};
// many small leaves, petals or grass blades in one draw call; f(i,r) returns [x,y,z,scale,rx,ry,rz]
export function many(par,n,geo,cols,f,r=rng(5),cast=true){const o=new THREE.InstancedMesh(geo,new THREE.MeshLambertMaterial({side:THREE.DoubleSide}),n),d=new THREE.Object3D(),c=new THREE.Color();for(let i=0;i<n;i++){const [x,y,z,s,a,b,e]=f(i,r);d.position.set(x,y,z);d.rotation.set(a,b,e);d.scale.setScalar(s);d.updateMatrix();o.setMatrixAt(i,d.matrix);o.setColorAt(i,c.set(cols[Math.floor(r()*cols.length)]).multiplyScalar(.7+r()*.5));}o.castShadow=cast;o.receiveShadow=true;o.frustumCulled=false;par?.add(o);return o;}
const LEAF=(()=>{const s=new THREE.Shape();s.moveTo(0,0);s.quadraticCurveTo(.05,.12,0,.3);s.quadraticCurveTo(-.05,.12,0,0);return new THREE.ShapeGeometry(s,3);})(), PETAL=new THREE.CircleGeometry(.055,5), BLADE=(()=>{const g=new THREE.PlaneGeometry(.028,.5,1,3);g.translate(0,.25,0);const a=g.attributes.position;for(let i=0;i<a.count;i++){const y=a.getY(i)/.5;a.setX(i,a.getX(i)*(1-y*.95));a.setZ(i,y*y*.13);}g.computeVertexNormals();return g;})();
export const grass=(par,n,cols,skip,h=1,r=rng(8))=>many(par,n,BLADE,cols,()=>{let x,z;do{x=(r()-.5)*19;z=5.2-r()*16;}while(skip?.(x,z));return [x,0,z,(.45+r()*.8)*h,0,r()*6.3,(r()-.5)*.5];},r,false);
export const TIMES={
  day:  {sky:['#5f93bd','#dfe0d2'],cloud:'255,252,244',sun:'#ffedcc',si:3.4,sp:[-6,9,6],hemi:['#c4d8ee','#8d7a5e',1.7],fog:'#cfd3c8',tint:'#ffffff',rim:'255,240,214',back:'#dfeaff'},
  dusk: {sky:['#39406b','#e59a62'],cloud:'255,176,126',sun:'#ffb878',si:3.5,sp:[-7,5,5],hemi:['#8b8cba','#8a5b40',1.5],fog:'#c08a6c',tint:'#fff1e2',rim:'255,196,128',back:'#ffb27a'},
  storm:{sky:['#1b2128','#56636a'],cloud:'120,130,140',sun:'#cfd8e0',si:1.7,sp:[-4,9,5],hemi:['#7a8898','#45463e',1.45],fog:'#4c575e',tint:'#d3dae0',rim:'190,206,222',back:'#a4b6c8'},
  night:{sky:['#0d1430','#3b4a78'],cloud:'120,140,190',sun:'#a8bcec',si:2.3,sp:[-5,9,5],hemi:['#6f83c0','#4b4a60',1.7],fog:'#34416a',tint:'#c3cdea',rim:'176,204,255',back:'#8fb0ff'},
  fire: {sky:['#2a1a22','#d2743c'],cloud:'90,40,36',sun:'#ff9a50',si:3.4,sp:[-5,4,5],hemi:['#a07a70','#7d4326',1.5],fog:'#9a5636',tint:'#ffe3c8',rim:'255,160,84',back:'#ff8a40'},
};
function roof(w,d,x,y,z,par,c='#39404d'){const g=new THREE.Group();g.position.set(x,y,z);par.add(g);
  for(const s of [1,-1]){const p=box(w,.12,d*.62,c,0,d*.17,s*d*.27,g);p.rotation.x=s*.62;const n=Math.round(w/.32);for(let i=0;i<=n;i++){const r=cyl(.05,.05,d*.62,c==='#39404d'?'#4a5261':c,-w/2+i*w/n,d*.17+.07,s*d*.27,g,5);r.rotation.x=Math.PI/2+s*.62;}}
  box(w+.2,.2,.26,'#2a303b',0,d*.36,0,g);return g;}
export function hall(par,x,z,w=9){const g=new THREE.Group();g.position.set(x,0,z);par.add(g);
  box(w,.4,3,'#735b44',0,.2,0,g);box(w,2.5,.1,'#d9c8a4',0,1.65,-1.2,g);
  for(let i=0;i<=6;i++)box(.18,2.6,.18,'#5a4535',-w/2+.1+i*(w-.2)/6,1.7,1.25,g);
  for(let i=0;i<6;i++){const cx=-w/2+(i+.5)*w/6,sh=mesh(new THREE.BoxGeometry(w/6-.3,1.9,.06),i%3===1?mat('#4a3426'):glow('#f3d49a'),cx,1.45,-1.1,g);sh.castShadow=false;for(let j=1;j<4;j++)box(.035,1.9,.08,'#6b3f25',cx-(w/6-.3)/2+j*(w/6-.3)/4,1.45,-1.07,g);for(let j=0;j<4;j++)box(w/6-.3,.035,.08,'#6b3f25',cx,.7+j*.5,-1.07,g);}
  box(w,.24,.24,'#5a4535',0,2.95,1.25,g);roof(w+1.4,4.6,0,3.0,0,g);return g;}
export function lantern(par,x,z,s=1,light=false,lift=0){const g=new THREE.Group();g.position.set(x,lift,z);g.scale.setScalar(s);par.add(g);mesh(new THREE.BoxGeometry(.42,.75,.42),glow('#ffd99a'),0,.5,0,g).castShadow=false;
  for(const a of [-1,1])for(const b of [-1,1])box(.06,.95,.06,'#8a3d1c',a*.23,.48,b*.23,g);box(.6,.08,.6,'#6b2c14',0,.95,0,g);box(.54,.08,.54,'#6b2c14',0,.08,0,g);
  if(light){const l=new THREE.PointLight('#ffa64d',7,7,1.6);l.position.set(0,.7,.4);g.add(l);}return g;}
export function tree(par,x,z,s=1,c='#4f7a3c',r=rng(7)){const g=new THREE.Group();g.position.set(x,0,z);g.scale.setScalar(s);par.add(g);cyl(.1,.21,1.7,'#4a3226',0,.85,0,g,12).rotation.z=.1;const cl=[];for(let i=0;i<9;i++){const a=i*.9+r(),l=.5+r()*.7,p=[Math.cos(a)*l-.1,1.9+r()*1.0,Math.sin(a)*l*.7];cl.push(p);const b=new THREE.Vector3(...p),o=new THREE.Vector3(-.08,1.5,0),d=b.clone().sub(o),m=cyl(.022,.06,d.length(),'#4a3226',0,0,0,g,7);m.position.copy(o).addScaledVector(d,.5);m.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),d.normalize());}
  const pink=c==='#e98aa4';many(g,1500,pink?PETAL:LEAF,pink?['#f0b6c4','#e592a9','#f7d5dc','#d77c98']:[c,'#3f6630','#6a8f45'],()=>{const p=cl[Math.floor(r()*cl.length)],a=r()*6.3,b=Math.acos(2*r()-1),q=.62*Math.cbrt(r());return [p[0]+Math.sin(b)*Math.cos(a)*q,p[1]+Math.cos(b)*q*.72,p[2]+Math.sin(b)*Math.sin(a)*q,pink?.8+r()*.7:.7,r()*3,r()*3,r()*3];},r);return g;}
export function bamboo(par,x,z,h=6,r=rng(3)){const g=new THREE.Group();g.position.set(x,0,z);g.rotation.z=(r()-.5)*.1;par.add(g);const n=Math.floor(h/.7),c=['#6d8f3e','#7d9c48','#5c7f38','#8c9a4c'][Math.floor(r()*4)];for(let i=0;i<n;i++){cyl(.068,.072,.69,c,0,.35+i*.7,0,g,12);cyl(.082,.082,.028,'#c9c98f',0,.7+i*.7,0,g,12);}
  many(g,70,LEAF,['#5d8a38','#77a048','#4a7430','#93ad55'],()=>{const y=h*.42+r()*h*.6,a=r()*6.3,q=r()*.42;return [Math.cos(a)*q,y,Math.sin(a)*q*.8,1+r()*.8,2.2+r()*.9,a,(r()-.5)*1.4];},r);return g;}
function ground(g,c,size=60){const m=mesh(new THREE.PlaneGeometry(size,size),c,0,0,0,g);m.rotation.x=-Math.PI/2;m.castShadow=false;return m;}
export function ridge(g,z,h,c,seed){const s=new THREE.Shape(),f=x=>{let y=0,a=1,q=.055;for(let i=0;i<7;i++){y+=a*(1-Math.abs(Math.sin(x*q+seed*(i+1.3))));a*=.5;q*=2.03;}return y/2*h;};s.moveTo(-45,-1);for(let x=-45;x<=45;x+=.22)s.lineTo(x,f(x));s.lineTo(45,-1);const m=mesh(new THREE.ShapeGeometry(s),new THREE.MeshBasicMaterial({color:c}),0,0,z,g);m.castShadow=m.receiveShadow=false;return m;}
function scatter(g,r,n,f,clear=1.6){for(let i=0;i<n;i++){const x=(r()-.5)*14,z=(r()-.5)*11+1;if(Math.abs(x)<clear&&z>-1&&z<5)continue;f(x,z);}}
const stone=(g,r,x,z,c)=>{const s=ball(.2+r()*.35,c||['#75736f','#8c8780','#656b52'][Math.floor(r()*3)],x,.03,z,g);s.scale.y=.35;};
export const SETS={
  dojo(g){const r=rng(11);ground(g,'#a88560');for(let i=1;i<5;i++){const m=mesh(new THREE.TorusGeometry(i*.55,.035,4,40),'#8f7050',-3,.01,1.4,g);m.rotation.x=Math.PI/2;}scatter(g,r,46,(x,z)=>stone(g,r,x,z));
    hall(g,0,-4.2,10);tree(g,-5.6,-1.2,1.3,'#e98aa4',r);tree(g,5.8,-1.6,1.2,'#e98aa4',r);lantern(g,2.3,.4,1.1,true);lantern(g,-2.7,-1.7,1,true);for(let i=0;i<7;i++)bamboo(g,-6+i*2,-8,7,r);cyl(.4,.35,.7,'#6b4327',-3.9,.35,-1,g);cyl(.4,.35,.7,'#6b4327',3.8,.35,-1.3,g);},
  forge(g){const r=rng(5);ground(g,'#4a3a34');box(12,6,.2,'#6d5a48',0,3,-3.4,g);for(let i=0;i<9;i++)box(.18,6,.2,'#3d3028',-5.6+i*1.4,3,-3.25,g);box(12,.25,.25,'#3d3028',0,3.7,-3.1,g);box(2.6,1.3,1.5,'#6d6670',-1.9,.65,-2.2,g);const f=mesh(new THREE.BoxGeometry(1.5,.75,.1),glow('#ff7a1f'),-1.9,.75,-1.42,g);f.castShadow=false;mesh(new THREE.BoxGeometry(1,.4,.1),glow('#ffd35a'),-1.9,.62,-1.38,g).castShadow=false;box(1.3,2.8,1,'#5a535c',-1.9,2.7,-2.4,g);
    const l=new THREE.PointLight('#ff9a50',9,9,1.6);l.position.set(-1.8,1.2,-.5);g.add(l);cyl(.33,.4,.6,'#6b4327',1.5,.3,-.9,g);box(.9,.28,.4,'#4a525c',1.5,.74,-.9,g);
    for(let i=0;i<6;i++){const s=box(.07,1.3,.03,'#c9d2d9',2.4+i*.32,2.2,-3.1,g);s.rotation.z=.08;}box(2.4,.08,.2,'#3d3028',3.2,1.5,-3.05,g);scatter(g,r,14,(x,z)=>stone(g,r,x,z,'#4a3a38'),2);lantern(g,3.6,-1.8,.9,true);},
  bamboo(g){const r=rng(23);ground(g,'#66723f');for(let i=0;i<70;i++){const x=(r()-.5)*18,z=-2-r()*10;bamboo(g,x,z,6+r()*3,r);}for(const x of [-3.4,3.5,-4.4,4.3])bamboo(g,x,.6+r(),7,r);scatter(g,r,30,(x,z)=>stone(g,r,x,z));const p=mesh(new THREE.PlaneGeometry(2.3,22),'#9c7f55',0,.012,0,g);p.rotation.x=-Math.PI/2;grass(g,4500,['#6d8440','#56703a','#87914c'],x=>Math.abs(x)<1.05,.6,r);lantern(g,-2.1,-.9,1,true);},
  study(g){ground(g,'#6e5842');for(let i=-8;i<9;i++)box(.03,.02,20,'#6b3f22',i*.7,.01,0,g);box(14,6,.2,'#4a5066',0,3,-3,g);box(14,.5,.24,'#5a4535',0,.25,-2.95,g);
    for(const [x,k] of [[-1.7,0],[1.7,1]]){box(1.15,2.5,.05,'#e8dcbc',x,2.5,-2.86,g);box(1.3,.12,.12,'#5a4535',x,3.78,-2.85,g);box(1.3,.12,.12,'#5a4535',x,1.22,-2.85,g);if(k){const d=mesh(new THREE.CircleGeometry(.26,24),glow('#d0312d'),x+.2,3.2,-2.82,g);d.castShadow=false;for(let i=0;i<3;i++){const m=mesh(new THREE.ConeGeometry(.35,.7,3),'#4a4a5c',x-.25+i*.26,1.95,-2.84,g);m.scale.z=.05;}}else for(let i=0;i<4;i++){box(.5-i*.06,.07,.02,'#201a1c',x,3.3-i*.45,-2.82,g);box(.07,.3,.02,'#201a1c',x-.08+i*.05,3.2-i*.45,-2.82,g);}}
    lantern(g,-2.7,-1.7,1.5,true);lantern(g,2.7,-1.7,1.5,true);},
  castle(g){const r=rng(31);ground(g,'#8d7156');for(const s of [-1,1])for(let i=0;i<4;i++){const h=hall(g,s*5.6,-2-i*4.4,4.4);h.rotation.y=-s*Math.PI/2;}
    const c=new THREE.Group();c.position.set(0,0,-24);g.add(c);mesh(new THREE.CylinderGeometry(6,9,5,8),'#4a5f40',0,2.5,0,c);cyl(3.4,4.4,2,'#8d8a99',0,6,0,c,4).rotation.y=Math.PI/4;for(let i=0;i<4;i++){const w=5-i*1.05;box(w,1.5,w*.8,'#ddd3c0',0,7.6+i*2,0,c);roof(w+1.1,w*.8+.9,0,8.3+i*2,0,c);for(let j=-1;j<2;j++)mesh(new THREE.BoxGeometry(.3,.5,.05),glow('#ffd98a'),j*w*.28,7.6+i*2,w*.4+.03,c);}
    for(const s of [-1,1])for(let i=0;i<3;i++)lantern(g,s*2.5,.2-i*4,1,i===0);},
  field(g){const r=rng(41);ground(g,'#7a7044',90);ridge(g,-40,9.5,'#7d8bb0',3);ridge(g,-32,6.2,'#5d6c93',8);ridge(g,-25,3.6,'#435271',15);
    grass(g,9000,['#a3924a','#8b8440','#b9a75c','#6f7038'],(x,z)=>Math.abs(x+Math.sin(z*.5)*.4)<.75&&z>-7,1.05,r);for(const x of [-4.6,-3,3.2,4.7]){const z=-3-r()*3;cyl(.04,.04,4.2,'#4a3324',x,2.1,z,g,6);box(.75,2.4,.04,Math.abs(x)>4?'#7c2023':'#33405f',x+.4,2.9,z,g);mesh(new THREE.CircleGeometry(.24,16),glow('#efe6d2'),x+.4,3.2,z+.03,g);}scatter(g,r,16,(x,z)=>stone(g,r,x,z));},
};
// ready-made props; topic-specific ones go in the project's custom.js
const GOLD=new THREE.MeshPhongMaterial({color:'#c8932a',specular:'#fff0b0',shininess:60,emissive:'#3a2400'});
export const PROPS={
  lantern:(o)=>{const g=new THREE.Group();lantern(g,0,0,1,o.light!==false);return g;},
  plinth:()=>{const g=new THREE.Group();cyl(.62,.7,.7,'#5a4535',0,.35,0,g,40);cyl(.7,.7,.06,'#7d6243',0,.72,0,g,40);return g;},
  katana:(o)=>{const g=new THREE.Group();const s=new THREE.Shape();s.moveTo(0,0);s.quadraticCurveTo(1.1,.04,2.2,.3);s.lineTo(2.24,.2);s.quadraticCurveTo(1.1,-.1,0,-.12);const b=mesh(new THREE.ExtrudeGeometry(s,{depth:.02,bevelEnabled:true,bevelSize:.02,bevelThickness:.02,bevelSegments:1}),new THREE.MeshPhongMaterial({color:'#c4ced6',specular:'#ffffff',shininess:90,emissive:'#2a3038'}),0,0,0,g);b.position.z=-.01;cyl(.14,.14,.04,'#e8b93c',-.03,-.06,0,g,14).rotation.z=Math.PI/2;cyl(.06,.06,.62,'#26305c',-.36,-.08,0,g,8).rotation.z=Math.PI/2+.05;return g;},
  gold:()=>{const g=new THREE.Group(),r=rng(9);for(let i=0;i<90;i++){const h=r()*r()*.9,a=r()*7,d=(1-h)*.7*Math.sqrt(r());const c=cyl(.09,.09,.03,GOLD,Math.cos(a)*d,h,Math.sin(a)*d,g,10);c.rotation.set(r()*2,r()*3,r()*2);}return g;},
  post:()=>{const g=new THREE.Group();cyl(.16,.16,1.8,'#a7b45a',0,.9,0,g);for(const y of [.4,.95,1.5])cyl(.18,.18,.05,'#7d8a3a',0,y,0,g);return g;},
  rock:()=>{const g=new THREE.Group();ball(.7,'#8d8a99',0,.4,0,g);return g;},
  anvil:()=>{const g=new THREE.Group();cyl(.36,.42,.6,'#6b4327',0,.3,0,g);box(1,.28,.42,'#4a525c',0,.74,0,g);return g;},
  target:()=>{const g=new THREE.Group();['#efe6d2','#d0312d','#efe6d2','#d0312d'].forEach((c,i)=>{cyl(.7-i*.18,.7-i*.18,.08+i*.03,c,0,1.2,0,g,24).rotation.x=Math.PI/2;});for(const s of [-1,1])box(.08,1.7,.08,'#5a4535',s*.45,.8,-.12,g);return g;},
};
