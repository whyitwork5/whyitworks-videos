// Ganryujima (around 1612): island beach, sea crossing, strait map, boat, oar, bokken, camp curtain, stone, scabbard
const water=(g,S,c='#2f5f78')=>{const m=new S.THREE.Mesh(new S.THREE.PlaneGeometry(140,140,1,1),new S.THREE.MeshPhongMaterial({color:c,specular:'#cfe6f0',shininess:70}));m.rotation.x=-Math.PI/2;m.position.y=-.04;m.receiveShadow=true;g.add(m);
  const r=S.rng(91);S.many(g,900,new S.THREE.PlaneGeometry(.9,.05),['#8fb7c8','#bcd7e0','#6e9bb0'],()=>[(r()-.5)*40,-.02,-r()*40+6,.6+r()*1.4,-Math.PI/2,0,(r()-.5)*.2],r,false);};
const sand=(g,S,rad=7.5,z=-1)=>{const ge=new S.THREE.CircleGeometry(rad,64),a=ge.attributes.position;for(let i=0;i<a.count;i++){const x=a.getX(i),y=a.getY(i),k=Math.hypot(x,y)/rad;a.setXY(i,x*(1+.12*Math.sin(Math.atan2(y,x)*5)),y);a.setZ(i,0);}const m=S.mesh(ge,'#cdb88c',0,.0,z,g);m.rotation.x=-Math.PI/2;m.castShadow=false;
  const r=S.rng(13);for(let i=0;i<22;i++){const a2=r()*6.3,d=rad*(.75+r()*.3);const s=S.ball(.25+r()*.45,['#6f6c66','#85807a','#5c5a55'][i%3],Math.cos(a2)*d,.05,z+Math.sin(a2)*d*.9,g);s.scale.y=.45;}};
const pine=(g,S,x,z,s=1,r)=>{const t=new S.THREE.Group();t.position.set(x,0,z);t.scale.setScalar(s);g.add(t);const tr=S.cyl(.09,.17,2.6,'#4a3528',0,1.3,0,t,10);tr.rotation.z=.18;for(let i=0;i<4;i++){const c=S.ball(.75-i*.1,'#34502f',.25+(r()-.5)*.6,2.2+i*.45,(r()-.5)*.4,t);c.scale.set(1.5,.45,1.1);}return t;};
export default {
  sets:{
    island(g,S){const r=S.rng(21);water(g,S);sand(g,S);S.ridge(g,-38,5.5,'#7c8aa6',4);S.ridge(g,-30,3.2,'#5b6a87',9);
      pine(g,S,-4.6,-4.5,1.2,r);pine(g,S,4.4,-5.2,1.05,r);pine(g,S,-6,-2,.9,r);S.grass(g,1600,['#8d8a4a','#a19a58','#6f7038'],(x,z)=>z>-3.5||Math.abs(x)<3,.6,r);},
    sea(g,S){const r=S.rng(33);water(g,S,'#2b5670');S.ridge(g,-40,6,'#7c8aa6',2);S.ridge(g,-30,3,'#5b6a87',6);
      const isl=new S.THREE.Group();isl.position.set(5,0,-18);g.add(isl);const b=S.ball(2.2,'#8d7a55',0,-.4,0,isl);b.scale.set(1.6,.35,1);pine(isl,S,-.6,0,1.1,r);pine(isl,S,.9,.2,.9,r);},
    strait(g,S){water(g,S,'#2d6a85');const land=(x,z,w,d,c)=>{const b=S.ball(1,c,x,-.2,z,g,4);b.scale.set(w,.6,d);};land(-7,-6,7,5,'#6c7a4a');land(7.5,5,7,5,'#71804d');land(-6.5,6,3,2.5,'#6c7a4a');
      const i=S.ball(.32,'#c9b07a',.6,.0,.3,g);i.scale.y=.35;S.many(g,40,new S.THREE.ConeGeometry(.06,.18,6),['#33502e','#3f5c35'],(n,r)=>{const a=r()*6.3,d=r()*.22;return [.6+Math.cos(a)*d,.12,.3+Math.sin(a)*d,1,0,0,0];});}
  },
  props:{
    boat(o,S){const g=new S.THREE.Group(),W='#6b4a30',L=4.2;S.box(L,.08,1.0,W,0,.12,0,g);
      for(const s of [-1,1]){const p=S.box(L,.5,.07,'#5e4029',0,.36,s*.53,g);p.rotation.x=s*.22;S.box(L+.05,.07,.12,'#47301f',0,.62,s*.59,g);}
      const bow=S.box(.08,.62,1.18,'#5e4029',L/2,.38,0,g);bow.rotation.z=-.35;S.box(.08,.5,1.1,'#5e4029',-L/2,.33,0,g);for(const x of [-1.1,.2,1.3])S.box(.12,.06,1.1,'#7a5638',x,.42,0,g);
      const oar=new S.THREE.Group();g.add(oar);oar.position.set(-2.05,.7,.2);oar.rotation.set(0,.25,-.9);S.cyl(.035,.035,2.4,'#8b6a45',0,0,0,oar,10);const bl=S.box(.16,.6,.03,'#8b6a45',0,-1.4,0,oar);
      return {group:g,update(t){g.position.y=Math.sin(t*1.6)*.05;g.rotation.z=Math.sin(t*1.2)*.025;oar.rotation.z=-.9+Math.sin(t*1.9)*.15;}};},
    oar(o,S){const g=new S.THREE.Group();S.cyl(.045,.05,2.3,'#8b6a45',0,1.15,0,g,12);const b=S.box(.2,.75,.04,'#7d5d3c',0,-.3,0,g);b.geometry=new S.THREE.CylinderGeometry(.1,.13,.75,12);b.scale.z=.25;S.cyl(.055,.055,.18,'#3a2a20',0,2.2,0,g,12);return g;},
    bokken(o,S){const g=new S.THREE.Group();const s=new S.THREE.Shape();s.moveTo(0,-.05);s.quadraticCurveTo(1.4,-.03,2.7,.2);s.quadraticCurveTo(2.78,.25,2.72,.3);s.quadraticCurveTo(1.4,.12,0,.07);s.closePath();
      S.mesh(new S.THREE.ExtrudeGeometry(s,{depth:.05,bevelEnabled:true,bevelSize:.025,bevelThickness:.025,bevelSegments:3}),S.mat('#9a6c42',{},'x'),0,0,-.025,g);const h=S.cyl(.055,.055,.7,'#5a3a22',-.36,0,0,g,12);h.rotation.z=Math.PI/2;
      const r=S.rng(4);S.many(g,10,new S.THREE.TorusGeometry(.035,.01,6,12,4),['#c9a06e','#b88a58'],()=>[r()*2.4,-.25-r()*.6,(r()-.5)*.5,.8+r(),r()*3,r()*3,r()*3],r);return g;},
    carving(o,S){const g=new S.THREE.Group(),oar=new S.THREE.Group(),bk=new S.THREE.Group();g.add(oar,bk);
      const sh=S.cyl(.05,.05,2.6,'#8b6a45',0,0,0,oar,12);sh.rotation.z=Math.PI/2;const bl=S.mesh(new S.THREE.CylinderGeometry(.13,.16,.8,14),'#7d5d3c',1.6,0,0,oar);bl.rotation.z=Math.PI/2;bl.scale.z=.25;
      const s=new S.THREE.Shape();s.moveTo(-1.3,-.05);s.quadraticCurveTo(.1,-.03,1.4,.2);s.quadraticCurveTo(1.48,.25,1.42,.3);s.quadraticCurveTo(.1,.12,-1.3,.07);s.closePath();S.mesh(new S.THREE.ExtrudeGeometry(s,{depth:.05,bevelEnabled:true,bevelSize:.025,bevelThickness:.025,bevelSegments:3}),S.mat('#a8784a',{},'x'),0,0,-.025,bk);
      const knife=new S.THREE.Group();g.add(knife);S.box(.4,.06,.02,'#c9d2da',0,0,0,knife);S.box(.3,.09,.07,'#3a2a20',-.33,0,0,knife);
      const r=S.rng(6);const fl=S.many(g,22,new S.THREE.TorusGeometry(.035,.01,6,12,4),['#d4ad78','#c29660'],()=>[(r()-.5)*2.4,-.3-r()*.5,(r()-.5)*.5,.7+r()*.8,r()*3,r()*3,r()*3],r);
      return {group:g,update(t,k){const m=Math.min(1,Math.max(0,(k-.15)/.6));oar.scale.set(1,1-m*.7,1-m*.7);bl.visible=m<.6;bk.scale.setScalar(.2+m*.8);bk.visible=m>.05;knife.position.set(-1+k*2.2,.18+Math.abs(Math.sin(t*9))*.08,.1);fl.visible=k>.2;}};},
    maku(o,S){const g=new S.THREE.Group();for(let i=0;i<4;i++)S.cyl(.04,.05,2.2,'#3a2a20',-2.4+i*1.6,1.1,0,g,8);for(let i=0;i<3;i++){const x=-1.6+i*1.6;for(let j=0;j<5;j++)S.box(1.55,.34,.03,j%2?'#e9e2d0':'#2a2730',x,.45+j*.36+Math.sin(j+i)*.01,0,g);}S.box(5,.05,.05,'#3a2a20',0,2.15,0,g);return g;},
    stele(o,S){const g=new S.THREE.Group();const b=S.box(1.6,.3,.9,'#6f6b64',0,.15,0,g);const st=S.box(1.05,2.3,.28,'#8a8680',0,1.45,0,g);const top=S.ball(.6,'#8a8680',0,2.6,0,g);top.scale.set(.95,.35,.25);
      for(let c=0;c<4;c++)for(let i=0;i<9;i++)if((c*7+i)%5)S.box(.11,.12,.02,'#3e3a36',.33-c*.22,2.35-i*.22,.15,g);return g;},
    scabbard(o,S){const g=new S.THREE.Group();const c=S.cyl(.06,.07,2.5,'#1b1618',0,0,0,g,14);c.material=new S.THREE.MeshPhongMaterial({color:'#1d1719',specular:'#8a7a70',shininess:80});c.rotation.z=Math.PI/2;S.cyl(.075,.075,.08,'#b8913d',1.25,0,0,g,14).rotation.z=Math.PI/2;S.cyl(.08,.08,.06,'#b8913d',-1.2,0,0,g,14).rotation.z=Math.PI/2;
      return {group:g,update(t){g.rotation.z=t*5;g.rotation.y=t*1.5;}};},
    rack(o,S){const g=new S.THREE.Group();S.box(3.6,.12,.6,'#4a3226',0,.06,0,g);for(const x of [-1.5,1.5]){S.box(.12,1.2,.3,'#4a3226',x,.66,0,g);S.box(.3,.1,.32,'#4a3226',x,1.0,0,g);S.box(.3,.1,.32,'#4a3226',x,.6,0,g);}return g;},
    splash(o,S){const g=new S.THREE.Group();const r=S.rng(8);const p=S.many(g,60,new S.THREE.IcosahedronGeometry(.05,1),['#e8f4f8','#bcd7e0'],()=>[(r()-.5)*.8,r()*.2,(r()-.5)*.5,.6+r(),0,0,0],r);return {group:g,update(t,k){g.scale.set(1+k*2,.2+Math.sin(Math.min(1,k*1.5)*Math.PI)*3,1+k*2);g.visible=k>.35;}};},
  },
  cast:{
    musashi:{ skin:'#c08e66', kimono:'#5a4636', trim:'#a89676', hakama:'#3a332d', sash:'#2a2320', hair:'#1a1310', hat:null, hairstyle:'wild', beard:null, swords:true, guard:'#2a2320', age:1 },
    kojiro:{ skin:'#e0b591', kimono:'#7a2433', trim:'#e0c38a', hakama:'#2b2a3c', sash:'#e0c38a', hair:'#120d0c', hat:null, hairstyle:'topknot', beard:null, swords:true, guard:'#2b2a3c', age:0 },
  }
};
