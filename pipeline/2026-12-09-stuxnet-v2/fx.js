// Why It Works — "v2" visual upgrade layer.
// Load after three.min.js and after the scene code has defined: renderer, W, H, AMBER, BLUE, floorMat, makeWorld.
// Adds: colorful reflections (PMREM env map), gradient sky with colored horizon glows, animated hex floor,
// volumetric light beams, drifting colored dust, soft shadows, and a 2D post stack (bloom, teal/orange grade, grain).
window.FX=(function(){
 const MAG=0xff3fa4, CYAN=0x2ee6ff, VIOLET=0x7a4dff;
 const HORIZON=0x120b26;
 const F={MAG,CYAN,VIOLET,time:0};

 // ---------- renderer ----------
 F.setupRenderer=function(r){
  r.toneMappingExposure=0.9;
  r.shadowMap.enabled=true; r.shadowMap.type=THREE.PCFSoftShadowMap;
  // colorful studio environment for metal reflections
  const es=new THREE.Scene();
  const room=new THREE.Mesh(new THREE.BoxGeometry(30,14,30),new THREE.MeshBasicMaterial({color:0x07050f,side:THREE.BackSide}));room.position.y=5;es.add(room);
  const panel=(col,inten,w,h,pos,look)=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),new THREE.MeshBasicMaterial({color:new THREE.Color(col).multiplyScalar(inten),side:THREE.DoubleSide}));m.position.copy(pos);m.lookAt(look);es.add(m);};
  const O=new THREE.Vector3(0,1,0);
  panel(0xffffff,1.3,10,3,new THREE.Vector3(0,11,2),O);          // top softbox
  panel(AMBER,1.8,2,10,new THREE.Vector3(13,4,-4),O);             // warm side strip
  panel(CYAN,1.8,2,10,new THREE.Vector3(-13,4,-4),O);             // cool side strip
  panel(MAG,1.6,10,1.5,new THREE.Vector3(0,3,-14),O);              // magenta back strip
  panel(VIOLET,1.0,10,1.5,new THREE.Vector3(0,2,14),O);
  const pm=new THREE.PMREMGenerator(r);F.env=pm.fromScene(es,0.035).texture;pm.dispose();
 };

 // ---------- sky ----------
 const skyMat=new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,fog:false,
  vertexShader:`varying vec3 d;void main(){d=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
  fragmentShader:`varying vec3 d;
   void main(){float y=d.y; float az=atan(d.x,-d.z);
    vec3 zen=vec3(0.020,0.012,0.050), hor=vec3(0.075,0.045,0.150);
    vec3 c=mix(hor,zen,smoothstep(0.0,0.55,y));
    float band=exp(-abs(y-0.02)*9.0);
    c+=vec3(0.95,0.55,0.15)*0.35*band*exp(-pow((az-0.9)*1.4,2.0));
    c+=vec3(0.15,0.75,1.0)*0.30*band*exp(-pow((az+1.0)*1.3,2.0));
    c+=vec3(1.0,0.20,0.6)*0.16*band*exp(-pow((abs(az)-3.0)*1.2,2.0));
    c=mix(c,vec3(0.01,0.008,0.02),smoothstep(0.0,-0.25,y));
    gl_FragColor=vec4(c,1.);}`});

 // ---------- floor (replaces the flat hex shader) ----------
 F.floorMat=new THREE.ShaderMaterial({transparent:true,depthWrite:false,
  uniforms:{uT:{value:0}},
  vertexShader:`varying vec3 wp;void main(){vec4 w=modelMatrix*vec4(position,1.);wp=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
  fragmentShader:`varying vec3 wp;uniform float uT;
  float hexd(vec2 p){p=abs(p);return max(dot(p,normalize(vec2(1.,1.732))),p.x);}
  void main(){vec2 p=wp.xz*0.9; vec2 r=vec2(1.,1.732); vec2 h=r*.5;
   vec2 a=mod(p,r)-h; vec2 b=mod(p-h,r)-h; vec2 g=dot(a,a)<dot(b,b)?a:b;
   float d=0.5-hexd(g); float line=1.-smoothstep(0.0,0.04,d);
   float dist=length(wp.xz-vec2(0.,-2.));
   float fade=1.-smoothstep(7.,30.,dist);
   vec3 base=vec3(0.018,0.016,0.035);
   vec3 lc=mix(vec3(0.10,0.30,0.85),vec3(0.55,0.20,0.85),0.5+0.5*sin(wp.x*0.15+wp.z*0.1));
   float ring=exp(-pow(dist-mod(uT*5.0,34.0),2.0)*0.6);
   lc+=vec3(1.0,0.62,0.20)*ring*1.4;
   float pool=exp(-dist*dist*0.025);
   vec3 col=base+lc*line*(0.35+0.9*ring)*fade+vec3(0.10,0.06,0.18)*pool;
   gl_FragColor=vec4(col,0.78*fade+0.15);}`});

 // ---------- dust ----------
 function dotTex(){const c=document.createElement('canvas');c.width=c.height=64;const g=c.getContext('2d');const gr=g.createRadialGradient(32,32,0,32,32,32);
  gr.addColorStop(0,'rgba(255,255,255,1)');gr.addColorStop(0.35,'rgba(255,255,255,0.45)');gr.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=gr;g.fillRect(0,0,64,64);return new THREE.CanvasTexture(c);}
 const DOT=dotTex();
 function dust(n=420){const pos=new Float32Array(n*3),col=new Float32Array(n*3),seed=[];
  const pal=[AMBER,CYAN,MAG,0xffffff,VIOLET].map(c=>new THREE.Color(c));
  for(let i=0;i<n;i++){const s=[Math.random(),Math.random(),Math.random(),Math.random()];seed.push(s);const c=pal[i%pal.length];col.set([c.r,c.g,c.b],i*3);}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(pos,3));g.setAttribute('color',new THREE.BufferAttribute(col,3));
  const p=new THREE.Points(g,new THREE.PointsMaterial({size:0.07,map:DOT,vertexColors:true,transparent:true,opacity:0.85,depthWrite:false,blending:THREE.AdditiveBlending,sizeAttenuation:true}));
  p.userData.update=t=>{for(let i=0;i<n;i++){const s=seed[i];pos[i*3]=(s[0]-0.5)*22+Math.sin(t*0.3+s[3]*9)*0.4;pos[i*3+1]=0.2+((s[1]*7+t*0.12*(0.5+s[2]))%7);pos[i*3+2]=(s[2]-0.5)*24-3+Math.cos(t*0.25+s[0]*7)*0.4;}g.attributes.position.needsUpdate=true;};
  p.frustumCulled=false;return p;}

 // ---------- volumetric beams ----------
 const beamMat=col=>new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,side:THREE.DoubleSide,fog:false,
  uniforms:{c:{value:new THREE.Color(col)},o:{value:0.22}},
  vertexShader:`varying vec3 n;varying vec3 v;varying float hy;void main(){vec4 mv=modelViewMatrix*vec4(position,1.);n=normalize(normalMatrix*normal);v=normalize(-mv.xyz);hy=uv.y;gl_Position=projectionMatrix*mv;}`,
  fragmentShader:`uniform vec3 c;uniform float o;varying vec3 n;varying vec3 v;varying float hy;void main(){float f=pow(abs(dot(n,v)),2.5);float a=f*o*smoothstep(0.0,0.35,hy)*(1.0-smoothstep(0.75,1.0,hy));gl_FragColor=vec4(c*a,a);}`});
 function beam(col,x,z,tilt){const g=new THREE.ConeGeometry(3.2,16,40,1,true);g.translate(0,-8,0);const m=new THREE.Mesh(g,beamMat(col));m.position.set(x,15,z);m.rotation.z=tilt;m.renderOrder=5;return m;}

 // ---------- per-world decoration ----------
 F.decorate=function(w){
  const s=w.scene;s.environment=F.env;s.fog=new THREE.Fog(HORIZON,16,46);
  const sky=new THREE.Mesh(new THREE.SphereGeometry(90,32,16),skyMat);sky.renderOrder=-2;s.add(sky);w.sky=sky;
  w.floor.material=F.floorMat;
  // shadows onto floor
  const sp=new THREE.Mesh(new THREE.PlaneGeometry(60,60),new THREE.ShadowMaterial({opacity:0.55}));sp.rotation.x=-Math.PI/2;sp.position.y=0.004;sp.receiveShadow=true;s.add(sp);w.shadowPlane=sp;
  // brighter, colorful lights + shadow-casting key
  w.world.traverse(o=>{if(o.isDirectionalLight&&o.color.getHex()===0xffffff){o.intensity=0.9;o.castShadow=true;o.shadow.mapSize.set(2048,2048);const c=o.shadow.camera;c.left=c.bottom=-14;c.right=c.top=14;c.near=1;c.far=40;o.shadow.bias=-0.0006;o.shadow.radius=4;}
   if(o.isHemisphereLight)o.intensity=0.35;});
  const pm=new THREE.PointLight(MAG,1.6,22,2);pm.position.set(-5,3,-6);w.world.add(pm);
  const pc=new THREE.PointLight(CYAN,1.4,22,2);pc.position.set(6,2.5,3);w.world.add(pc);
  const bm=new THREE.Group();bm.add(beam(CYAN,-5,-9,0.25),beam(MAG,0,-12,0.0),beam(AMBER,5,-9,-0.25));s.add(bm);w.beams=bm;
  const du=dust();s.add(du);w.dust=du;
 };
 // after a shot's objects exist: shadows + richer metal
 F.finish=function(w){w.world.traverse(o=>{if(o.isMesh&&o.material&&o.material.isMeshStandardMaterial){o.castShadow=true;o.material.envMapIntensity=0.85;
   if(o.material.metalness>0.5&&o.material.roughness>0.4)o.material.roughness=0.38;}});};
 F.pass=function(w,mirror){if(w.sky)w.sky.visible=mirror;[w.beams,w.dust,w.shadowPlane].forEach(o=>{if(o)o.visible=!mirror;});};
 F.update=function(w,t){F.floorMat.uniforms.uT.value=t;if(w.dust)w.dust.userData.update(t);
  if(w.beams)w.beams.children.forEach((b,i)=>{b.material.uniforms.o.value=0.16+0.05*Math.sin(t*0.9+i*2.1);b.rotation.z=[0.25,0,-0.25][i]+0.05*Math.sin(t*0.35+i);});};

 // ---------- 2D post ----------
 const small=document.createElement('canvas');small.width=270;small.height=480;const sx=small.getContext('2d');
 const wide=document.createElement('canvas');wide.width=135;wide.height=240;const wx=wide.getContext('2d');
 const grain=document.createElement('canvas');grain.width=grain.height=256;{const g=grain.getContext('2d');const id=g.createImageData(256,256);let s=12345;for(let i=0;i<id.data.length;i+=4){s=(s*1103515245+12345)&0x7fffffff;const v=(s>>16)&255;id.data[i]=id.data[i+1]=id.data[i+2]=v;id.data[i+3]=255;}g.putImageData(id,0,0);}
 F.post=function(ctx,frame){const Wc=ctx.canvas.width,Hc=ctx.canvas.height;
  // bloom: threshold-ish bright pass on a small copy, blurred twice, added back
  sx.filter='brightness(0.8) contrast(4.5) saturate(1.7)';sx.clearRect(0,0,270,480);sx.drawImage(ctx.canvas,0,0,270,480);sx.filter='none';
  wx.filter='blur(6px)';wx.clearRect(0,0,135,240);wx.drawImage(small,0,0,135,240);wx.filter='none';
  ctx.save();ctx.globalCompositeOperation='lighter';
  ctx.filter='blur(10px)';ctx.globalAlpha=0.32;ctx.drawImage(small,0,0,Wc,Hc);
  ctx.filter='none';ctx.globalAlpha=0.3;ctx.drawImage(wide,0,0,Wc,Hc);ctx.restore();
  // teal/orange + violet grade
  ctx.save();ctx.globalCompositeOperation='soft-light';const g=ctx.createLinearGradient(0,0,Wc*0.4,Hc);
  g.addColorStop(0,'rgba(40,120,255,0.55)');g.addColorStop(0.55,'rgba(120,60,200,0.25)');g.addColorStop(1,'rgba(255,140,40,0.5)');ctx.fillStyle=g;ctx.fillRect(0,0,Wc,Hc);ctx.restore();
  // grain
  ctx.save();ctx.globalCompositeOperation='overlay';ctx.globalAlpha=0.07;const ox=(frame*73)%256,oy=(frame*151)%256;ctx.translate(-ox,-oy);ctx.fillStyle=ctx.createPattern(grain,'repeat');ctx.fillRect(0,0,Wc+256,Hc+256);ctx.restore();
 };
 return F;})();
