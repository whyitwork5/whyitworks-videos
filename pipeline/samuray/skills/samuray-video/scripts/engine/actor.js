// Semi-realistic illustrated figures (about 6.5 heads tall) with light from the upper left, drawn on a canvas and stood up in the 3D set.
// Figure space: 900 wide, feet at y 1174, centre x 450, eyes near y 165. 1 px = 0.002 world units.
export const INK='#120c0e';
export const CAST = {
  // Kaze: the channel's own narrator. Keep this look the same in every video.
  kaze:   { skin:'#c99870', kimono:'#2b3350', trim:'#c9bda3', hakama:'#2b282d', sash:'#6e1f22', scarf:'#8e2324', hair:'#17120f', hat:'kasa', hairstyle:'ronin', beard:'stubble', scar:true, swords:true, guard:'#1d1b20', age:1 },
  smith:  { skin:'#b88560', kimono:'#5b4231', trim:'#b9ab90', hakama:'#3b3029', sash:'#241e1c', hair:'#c9c4ba', hat:'band', hairstyle:'bald', beard:'long', age:3 },
  lord:   { skin:'#d8ae88', kimono:'#43204a', trim:'#b8913d', hakama:'#221c30', sash:'#b8913d', hair:'#14100f', hat:null, hairstyle:'topknot', beard:'mustache', age:2 },
  rival:  { skin:'#d2a27b', kimono:'#6d1c20', trim:'#1a1618', hakama:'#1d191c', sash:'#b9ab90', hair:'#1a1210', hat:null, hairstyle:'wild', beard:null, swords:true, guard:'#1a1618', age:0 },
  monk:   { skin:'#c4946b', kimono:'#a9672a', trim:'#5c3018', hakama:'#7d481d', sash:'#5c3018', hair:'#17120f', hat:null, hairstyle:'bald', beard:null, age:2 },
  villager:{ skin:'#c79468', kimono:'#4c5f45', trim:'#b9ab90', hakama:'#453a30', sash:'#2e2621', hair:'#17120f', hat:'band', hairstyle:'topknot', beard:null, age:1 },
  soldier:{ skin:'#c69570', kimono:'#2f3640', trim:'#7c2023', hakama:'#1f2227', sash:'#7c2023', hair:'#17120f', hat:'jingasa', hairstyle:'bald', beard:'stubble', swords:true, armor:true, guard:'#23272d', age:1 },
};
// hand targets [x,y]; `h` is the hand shape on the right side
export const POSES = {
  idle:    { R:[592,628], L:[308,628] },
  point:   { R:[738,446], L:[310,626], h:'point' },
  present: { R:[716,452], L:[184,452], h:'open', hl:'open' },
  think:   { R:[496,262], L:[540,486], front:true },
  fist:    { R:[655,120], L:[310,626] },
  shrug:   { R:[700,420], L:[200,420], h:'open', hl:'open' },
  cross:   { R:[368,452], L:[532,470], front:true },
  guard:   { R:[540,500], L:[505,552], sword:-1.02, front:true },
  raise:   { R:[610,66],  L:[312,626], sword:-1.35 },
  slash:   { R:[715,540], L:[320,600], sword:.42 },
  inspect: { R:[600,430], L:[318,600], sword:-1.72 },
  hammer:  { R:[655,300], L:[330,520], hammer:true },
  bow:     { R:[520,600], L:[380,600], lean:.15 },
  scroll:  { R:[566,452], L:[334,452], scroll:true, front:true },
  // archery: `nock` bow held out with an arrow on the string, `draw` full draw, `loose` just after the release
  nock:    { R:[780,420], L:[600,430], yumi:1, front:true, hl:'fist' },
  draw:    { R:[836,300], L:[548,292], yumi:2, front:true, hl:'fist' },
  loose:   { R:[836,300], L:[420,250], yumi:3, hl:'open' },
};
const lerp=(a,b,k)=>a+(b-a)*k, mixp=(p,q,k)=>[lerp(p[0],q[0],k),lerp(p[1],q[1],k)];
const hash=i=>{const x=Math.sin(i*127.1+3.7)*43758.5453;return x-Math.floor(x);};
let grain; function grainPat(g){ if(!grain){const c=document.createElement('canvas');c.width=c.height=256;const x=c.getContext('2d'),d=x.createImageData(256,256);for(let i=0;i<65536;i++){const v=hash(i)*255,q=i*4;d.data[q]=d.data[q+1]=d.data[q+2]=v>128?255:0;d.data[q+3]=Math.abs(v-128)*.16;}x.putImageData(d,0,0);grain=c;} return g.createPattern(grain,'repeat'); }
export function drawActor(g,o){
  const c=typeof o.cast==='string'?CAST[o.cast]:o.cast, t=o.t+(o.seed||0)*1.7, r=o.reg||{x:-300,y:-420,w:1500,h:1620,d:1};
  const p0=POSES[o.pose]||POSES.idle,p1=POSES[o.poseTo]||p0,k=o.k||0,hold=k>.5?p1:p0,lean=lerp(p0.lean||0,p1.lean||0,k),mo=o.mouth||0,m=o.mood||'calm';
  const rim=o.rim||'255,214,160', br=Math.sin(t*1.7)*3, sway=Math.sin(t*1.1)*4;
  g.setTransform(1,0,0,1,0,0); g.clearRect(0,0,r.w*r.d,r.h*r.d); g.setTransform(r.d,0,0,r.d,-r.x*r.d,-r.y*r.d); g.lineJoin=g.lineCap='round';
  const P=f=>{const p=new Path2D();f(p);return p;};
  const poly=pts=>P(p=>{pts.forEach((q,i)=>i?p.lineTo(...q):p.moveTo(...q));p.closePath();});
  const soft=pts=>P(p=>{const n=pts.length,q=i=>pts[(i+n)%n],h=i=>mixp(q(i),q(i+1),.5);p.moveTo(...h(-1));for(let i=0;i<n;i++)p.quadraticCurveTo(...q(i),...h(i));p.closePath();});
  const minus=(path,dx,dy,col)=>{const q=new Path2D();q.rect(-4000,-4000,9000,9000);q.addPath(path,new DOMMatrix([1,0,0,1,dx,dy]));g.fillStyle=col;g.fill(q,'evenodd');};
  // a lit form: base colour, soft core shadow on the right and below, warm rim on the left, inner details, fine ink line
  const part=(path,col,{s=1,ink=3,inner,rimA=.34,dark=1}={})=>{g.fillStyle=col;g.fill(path);g.save();g.clip(path);for(const [d,a] of [[34,.13],[24,.13],[15,.14],[7,.16]])minus(path,-d*s,-d*.5*s,`rgba(14,8,26,${a*dark})`);inner?.();minus(path,5*s,3*s,`rgba(${rim},${rimA})`);g.restore();if(ink){g.strokeStyle=INK;g.lineWidth=ink;g.stroke(path);}};
  const ln=(pts,w,col)=>{g.beginPath();g.moveTo(...pts[0]);if(pts.length===2)g.lineTo(...pts[1]);else if(pts.length===3)g.quadraticCurveTo(...pts[1],...pts[2]);else g.bezierCurveTo(...pts[1],...pts[2],...pts[3]);g.lineWidth=w;g.strokeStyle=col;g.stroke();};
  // a cloth fold: a dark crease with a lighter lip beside it
  const fold=(pts,w=7,a=.3)=>{ln(pts,w*1.9,`rgba(8,4,18,${a*.42})`);ln(pts,w*.7,`rgba(8,4,18,${a})`);ln(pts.map(q=>[q[0]-w*.95,q[1]-w*.3]),w*.45,`rgba(255,236,210,${a*.34})`);};
  const D=(p,q)=>{const x=q[0]-p[0],y=q[1]-p[1],n=Math.hypot(x,y)||1;return [x/n,y/n];};

  // ---- legs: feet in split-toe socks and straw sandals, pleated hakama
  for(const [x,q] of [[372,-1],[528,1]]){ part(soft([[x-34,1174],[x-38,1150],[x-20,1112],[x+20,1112],[x+38,1150],[x+34,1174]]),'#8e8473',{s:.5}); ln([[x-37,1172],[x,1180],[x+37,1172]],8,'#6b5231'); ln([[x-28,1140],[x-q*8,1158],[x+28,1140]],5,'#5a4327'); ln([[x-q*8,1150],[x-q*8,1172]],2.5,INK); }
  const hw=sway*1.4;
  part(P(p=>{p.moveTo(366,560);p.lineTo(534,560);p.bezierCurveTo(566,690,590,900,612+hw,1128);p.quadraticCurveTo(545,1146,474,1132);p.quadraticCurveTo(462,1010,452,860);p.quadraticCurveTo(440,1010,428,1132);p.quadraticCurveTo(352,1146,288+hw,1128);p.bezierCurveTo(312,900,334,690,366,560);}),c.hakama,{inner:()=>{
    for(const [a,b,w] of [[384,322,9],[402,352,8],[420,386,9],[436,414,6],[468,492,8],[486,520,9],[504,552,8],[520,584,9]]) fold([[a,590],[lerp(a,b,.35),760],[b+hw*.8,1140]],w,.42);
    ln([[452,640],[450,760],[452,870]],10,'rgba(6,3,14,.5)'); const q=g.createLinearGradient(0,560,0,1140);q.addColorStop(0,'rgba(6,3,14,.38)');q.addColorStop(.25,'rgba(6,3,14,0)');q.addColorStop(.8,'rgba(6,3,14,0)');q.addColorStop(1,'rgba(120,84,50,.28)');g.fillStyle=q;g.fillRect(200,540,520,620); }});
  // ---- upper body
  g.save(); g.translate(450,580); g.rotate(lean+Math.sin(t*.9)*.006); g.translate(-450,-580+br*.6);
  if(c.swords) for(const [y,L,w] of [[570,0,17],[592,70,14]]){ const a=[520,y-8],b=[668-L*.4,y+92-L*.3],e=[800-L,y+206-L*.7]; if(!(hold.sword!==undefined&&!L)){} ln([a,b,e],w+5,INK); ln([a,b,e],w,'#1f1718'); ln([[a[0]-2,a[1]-4],[b[0]-2,b[1]-5],[e[0]-2,e[1]-4]],3,'rgba(255,225,200,.34)'); ln([mixp(a,b,.30),mixp(a,b,.42)],w+4,c.sash); }
  // long hair falls behind the shoulders
  if(c.hairstyle==='ronin'||c.hairstyle==='wild'){ const sw=i=>Math.sin(t*2+i)*5; part(P(p=>{p.moveTo(386,130);p.bezierCurveTo(366,210,374,270,352+sw(0),330);p.lineTo(384,308);p.lineTo(388+sw(1),344);p.lineTo(420,300);p.lineTo(480,300);p.lineTo(512+sw(2),346);p.lineTo(518,306);p.lineTo(548+sw(3),328);p.bezierCurveTo(526,270,534,210,514,130);p.closePath();}),c.hair,{s:.5,inner:()=>{for(let i=0;i<16;i++)ln([[390+i*8,150],[382+i*9,240],[368+i*11.5+sw(i),330]],1.6,`rgba(190,160,140,${.10+hash(i)*.14})`);}}); }
  if(c.scarf){ const w=i=>Math.sin(t*3.2-i*.85)*(4+i*3.6), T=[],B=[];for(let i=0;i<=6;i++){T.push([392-i*44,296+i*13+w(i)]);B.unshift([396-i*43,334+i*17+w(i+.35)]);} part(soft([...T,[108,404+w(6)],...B]),c.scarf,{s:.7,inner:()=>{for(const q of [12,24])fold([[388,298+q],[290,330+q+w(2)],[130,376+q+w(6)]],5,.4);}}); }
  const armOf=(s,h)=>{ const out=s==='R'?1:-1, sh=[450+out*98,316], L=164, dx=h[0]-sh[0],dy=h[1]-sh[1],d=Math.min(Math.hypot(dx,dy),L*1.985),a=Math.atan2(dy,dx),b=Math.acos(d/2/L);
    const E=[1,-1].map(q=>[sh[0]+Math.cos(a+q*b)*L,sh[1]+Math.sin(a+q*b)*L]), sc=e=>e[1]+(e[0]-450)*out*.75, e=sc(E[0])>sc(E[1])?E[0]:E[1], w=[sh[0]+Math.cos(a)*d,sh[1]+Math.sin(a)*d]; return {out,sh,e,w}; };
  const up=(d,out)=>{const n=[-d[1],d[0]];return n[0]*out*.7-n[1]>0?n:[-n[0],-n[1]];};
  const arm=(A)=>{ const {out,sh,e,w}=A,d1=D(sh,e),d2=D(e,w),n1=up(d1,out),n2=up(d2,out),cu=mixp(e,w,.60),at=(p,n,q,gx=0,gy=0)=>[p[0]+n[0]*q+gx,p[1]+n[1]*q+gy];
    // forearm
    part(poly([at(e,n2,20),at(w,n2,13),at(w,n2,-13),at(e,n2,-20)]),c.skin,{s:.4});
    if(c.guard){const q=mixp(e,w,.55),z=mixp(e,w,.97);part(poly([at(q,n2,20),at(z,n2,16),at(z,n2,-16),at(q,n2,-20)]),c.guard,{s:.4,inner:()=>{for(let i=0;i<6;i++){const f=mixp(q,z,i/6+.08);ln([at(f,n2,22),at(mixp(q,z,i/6+.16),n2,-22)],2,'rgba(230,205,175,.28)');}}});}
    // upper sleeve, then the wide lower sleeve that hangs with gravity
    const us=soft([at(sh,n1,20,-d1[0]*20,-d1[1]*20),at(sh,n1,34),at(mixp(sh,e,.6),n1,40),at(e,n1,36,d1[0]*24,d1[1]*24),at(e,n1,-34,d1[0]*24,d1[1]*24),at(mixp(sh,e,.5),n1,-44),at(sh,n1,-36),at(sh,n1,-20,-d1[0]*20,-d1[1]*20)]); part(us,c.kimono,{ink:0,rimA:.2,inner:()=>{fold([at(sh,n1,20),at(mixp(sh,e,.5),n1,4),at(e,n1,22)],7);fold([at(sh,n1,-12),at(mixp(sh,e,.6),n1,-18),at(e,n1,-10)],6);}});
    { const z=new Path2D(),v=[sh[0]-out*20,sh[1]+8]; z.rect(-3000,-3000,7000,7000); z.arc(v[0],v[1],50,0,7); g.save();g.clip(z,'evenodd');g.strokeStyle=INK;g.lineWidth=3;g.stroke(us);g.restore(); } // no outline where the sleeve grows out of the shoulder

    const hang=lerp(34,64,Math.abs(d2[0])), lag=Math.sin(t*2.1+out)*5, lip=[at(cu,n2,27),at(cu,n2,-22,-d2[0]*4+lag,hang)];
    const sl=P(p=>{const a1=at(e,n2,36,-d2[0]*22,-d2[1]*22),b1=at(e,n2,-34,-d2[0]*26,-d2[1]*26+8);p.moveTo(...a1);p.quadraticCurveTo(...at(mixp(e,cu,.5),n2,38),...lip[0]);p.quadraticCurveTo(...at(mixp(lip[0],lip[1],.5),d2,9),...lip[1]);p.quadraticCurveTo(...at(mixp(e,cu,.3),n2,-46,0,hang*.75),...b1);p.closePath();});
    part(sl,c.kimono,{inner:()=>{fold([at(e,n2,20),at(mixp(e,cu,.5),n2,10,0,6),at(cu,n2,-2,0,hang*.4)],7,.36);fold([at(e,n2,0),at(mixp(e,cu,.5),n2,-14,0,14),at(cu,n2,-16,0,hang*.8)],7,.36);fold([at(e,n2,30),at(e,n2,0,d2[0]*18,d2[1]*18),at(e,n2,-34)],6,.3);ln(lip,13,c.trim);ln(lip,2.5,'rgba(10,6,14,.6)');}});
    A.d=d2; };
  const hand=(A,kind)=>{ const [x,y]=A.w,a=Math.atan2(A.d[1],A.d[0]); g.save();g.translate(x,y);g.rotate(a);if(Math.cos(a)*A.out<0||(Math.abs(Math.cos(a))<.35&&A.out<0))g.scale(1,-1);g.scale(.94,.94); const K=c.skin,S={s:.32,ink:2.6};
    const fing=(x0,y0,l,ang,w=11)=>{g.save();g.translate(x0,y0);g.rotate(ang);part(P(p=>p.roundRect(-6,-w/2,l+6,w,w/2)),K,S);ln([[l*.5,-w*.3],[l*.5+1,w*.3]],1.4,'rgba(60,24,14,.45)');g.restore();};
    if(kind==='open'){ fing(38,17,30,.24,10);fing(43,7,38,.10,11);fing(44,-5,40,-.04,11);fing(40,-16,34,-.2,11); part(soft([[-8,-15],[24,-25],[48,-20],[50,14],[30,24],[-8,15]]),K,S); fing(10,-19,32,-.95,12); }
    else { if(kind==='point')fing(38,-13,46,-.03,12); part(soft([[-10,-14],[10,-26],[42,-27],[52,-10],[50,14],[36,27],[8,24],[-10,14]]),K,{...S,inner:()=>{for(const q of [-12,1,13])ln([[26,q],[38,q-1],[50,q+1]],2,'rgba(50,20,12,.6)');}}); part(soft([[0,-22],[18,-30],[36,-20],[34,-9],[14,-11]]),K,S); }
    g.restore(); };
  const wob=s=>[Math.sin(t*1.3+(s==='R'?0:2))*4,Math.cos(t*1.6)*3-mo*5], tgt=s=>{const w=wob(s),q=mixp(p0[s],p1[s],k);return [q[0]+w[0],q[1]+w[1]];};
  const AR=armOf('R',tgt('R')),AL=armOf('L',tgt('L')), hl=hold.hl||(hold.sword!==undefined&&hold.front?'fist':'rest'), hr=hold.h||'fist';
  if(!hold.front){arm(AL);hand(AL,hl==='open'?'open':'fist');}
  // neck and torso
  part(poly([[414,200],[486,200],[496,292],[404,292]]),c.skin,{s:.5,inner:()=>{g.fillStyle='rgba(30,10,14,.42)';g.fillRect(390,190,130,62);ln([[424,250],[436,280],[446,296]],3,'rgba(50,20,14,.4)');ln([[478,250],[466,280],[456,296]],3,'rgba(50,20,14,.45)');}});
  part(P(p=>{p.moveTo(410,268);p.quadraticCurveTo(372,284,336,298);p.quadraticCurveTo(326,360,346,440);p.quadraticCurveTo(358,520,360,590);p.lineTo(540,590);p.quadraticCurveTo(542,520,554,440);p.quadraticCurveTo(574,360,564,298);p.quadraticCurveTo(528,284,490,268);p.lineTo(450,350);p.closePath();}),c.kimono,{inner:()=>{
    fold([[352,310],[380,400],[372,560]],8);fold([[376,330],[404,430],[398,570]],7);fold([[546,310],[524,410],[532,560]],8);fold([[520,340],[498,440],[500,570]],7);fold([[362,540],[420,520],[470,556]],7,.26);fold([[540,530],[500,500],[450,520]],6,.24);
    if(c.armor){ for(let i=0;i<6;i++){const y=352+i*36;const q=P(p=>{p.moveTo(346,y);p.quadraticCurveTo(450,y+16,554,y);p.lineTo(552,y+33);p.quadraticCurveTo(450,y+49,348,y+33);p.closePath();});part(q,'#1d2025',{s:.4,ink:2,rimA:.2,inner:()=>{ln([[348,y+5],[450,y+21],[552,y+5]],3,'rgba(210,220,235,.30)');for(let j=0;j<11;j++)ln([[362+j*17.6,y+12],[362+j*17.6,y+34]],4.5,'#7c2023');}});} } }});
  g.save();g.globalAlpha=1; part(poly([[420,266],[480,266],[458,392],[440,372]]),c.skin,{s:.5,ink:0,inner:()=>{g.fillStyle='rgba(30,10,14,.30)';g.fillRect(400,260,100,40);ln([[450,300],[452,340],[448,384]],3,'rgba(60,24,14,.4)');}}); g.restore();
  const band=(a,b,q,w,col)=>part(P(p=>{p.moveTo(a[0]-w,a[1]);p.quadraticCurveTo(q[0]-w,q[1],b[0]-w,b[1]);p.lineTo(b[0]+w,b[1]);p.quadraticCurveTo(q[0]+w,q[1],a[0]+w,a[1]);p.closePath();}),col,{s:.35,ink:2.5});
  if(!c.armor){ band([416,262],[500,476],[436,362],7,'#cfc4b0');band([406,264],[498,496],[424,370],11,c.trim);band([484,262],[396,560],[468,380],7,'#cfc4b0');band([494,264],[402,574],[482,392],12,c.trim); }
  if(!c.armor||1) part(P(p=>{p.moveTo(356,548);p.quadraticCurveTo(450,566,544,548);p.lineTo(546,604);p.quadraticCurveTo(450,622,354,604);p.closePath();}),c.sash,{s:.5,inner:()=>{fold([[354,564],[450,582],[546,564]],5,.4);fold([[354,582],[450,602],[546,584]],5,.4);}}), part(soft([[430,566],[470,562],[478,596],[440,602]]),c.sash,{s:.4}), part(poly([[442,598],[458,598],[452+sway,690],[430+sway,686]]),c.sash,{s:.4});
  // ---- head, 246 units from crown to chin at scale .72
  const head=()=>{ g.save();g.translate(450,168-mo*2);g.rotate(Math.sin(t*.8)*.018+(m==='smug'?.05:m==='doubt'?-.05:0)+lean*.35);g.scale(.72,.72); const J=mo*11, age=c.age||0, sk='80,34,22', H=(q,w)=>ln(q,w,INK);
    const eyeH={calm:10,fierce:8.5,shocked:17,smug:6.5,laugh:4,sad:9,doubt:8.5}[m]||10, bl=((t*.8)%3.7)<.12, eh=bl?1:eyeH, [bi,bo]={calm:[0,0],fierce:[13,-7],shocked:[-14,-15],smug:[2,-6],laugh:[-6,-8],sad:[-13,5],doubt:[5,-6]}[m]||[0,0];
    for(const s of [-1,1]) part(soft([[s*76,-22],[s*92,-26],[s*95,4],[s*84,36],[s*74,28]]),c.skin,{s:.35,ink:2.8,inner:()=>ln([[s*82,-14],[s*90,2],[s*80,22]],3,`rgba(${sk},.5)`)});
    const topknot=c.hairstyle==='topknot'; if(topknot) part(soft([[-14,-126],[-20,-168],[0,-184],[26,-170],[16,-126]]),c.hair,{s:.4}), ln([[-15,-134],[15,-134]],6,'#b9ab90');
    const face=P(p=>{p.moveTo(-80,-40);p.bezierCurveTo(-86,-150,86,-150,80,-40);p.bezierCurveTo(80,0,78,28,68,58+J*.5);p.bezierCurveTo(60,84+J,34,112+J,14,118+J);p.quadraticCurveTo(0,121+J,-14,118+J);p.bezierCurveTo(-34,112+J,-60,84+J,-68,58+J*.5);p.bezierCurveTo(-78,28,-80,0,-80,-40);});
    part(face,c.skin,{s:.62,ink:3.4,dark:.85,inner:()=>{
      const sh=(pts,a)=>{g.fillStyle=`rgba(${sk},${a})`;g.fill(soft(pts));};
      sh([[22,-140],[50,-60],[58,-20],[40,10],[60,40],[34,70],[44,130+J],[120,130+J],[120,-140]],.20);
      for(const s of [-1,1]){ sh([[s*10,-22],[s*36,-28],[s*66,-16],[s*62,12],[s*34,18],[s*12,8]],.26); sh([[s*82,22],[s*52,40],[s*36,66],[s*42,104],[s*70,86]],.22); g.fillStyle='rgba(190,70,50,.10)';g.beginPath();g.ellipse(s*46,36,24,15,0,0,7);g.fill(); }
      g.fillStyle=`rgba(255,232,205,.20)`;g.fill(soft([[-34,-104],[8,-110],[6,-60],[-36,-62]]));g.fill(soft([[-60,16],[-36,24],[-40,38],[-60,32]]));
      // nose: lit bridge, shadow plane, wings and nostrils
      sh([[5,-14],[11,14],[25,42],[17,52],[2,48],[4,20]],.36); g.fillStyle='rgba(255,236,212,.34)';g.fill(soft([[-6,-8],[0,-8],[3,34],[-4,42],[-8,30]]));
      sh([[-17,48],[0,52],[19,47],[14,62],[-12,62]],.26); ln([[-19,36],[-24,48],[-12,50]],2.6,`rgba(${sk},.8)`);ln([[19,36],[25,48],[12,50]],3,`rgba(${sk},.9)`);ln([[-9,49],[0,54],[9,49]],2.8,`rgba(40,14,10,.85)`);
      ln([[-26,46],[-42,60],[-40,80]],2.4+age*.5,`rgba(${sk},${.26+age*.12})`);ln([[26,46],[43,60],[41,80]],2.4+age*.5,`rgba(${sk},${.32+age*.12})`);
      if(m==='fierce'){ln([[-6,-28],[-4,-18],[-7,-10]],2.8,`rgba(${sk},.8)`);ln([[7,-28],[4,-18],[7,-10]],2.8,`rgba(${sk},.8)`);}
      const fl=m==='shocked'||m==='sad'?3:age; for(let i=0;i<fl;i++)ln([[-44,-62-i*14],[0,-68-i*14],[42,-62-i*14]],2,`rgba(${sk},.34)`);
      if(age>1)for(const s of [-1,1])for(let i=0;i<3;i++)ln([[s*60,-2+i*4],[s*68,-4+i*7],[s*76,-6+i*12]],1.8,`rgba(${sk},.42)`);
      if(c.beard==='stubble'||c.beard==='mustache'){ if(c.beard==='stubble'){g.fillStyle='rgba(28,20,24,.24)';g.fill(soft([[-74,32],[-52,62],[-26,58],[0,57],[26,58],[52,62],[74,32],[70,90+J],[30,130+J],[-30,130+J],[-70,90+J]]));
        for(let i=0;i<340;i++){const a=hash(i)*Math.PI,q=.72+hash(i+900)*.42,x=Math.cos(a)*76*q*(.95),y=52+Math.sin(a)*66*q+J*Math.sin(a);if(Math.abs(x)<24&&y>66&&y<90+J)continue;ln([[x,y],[x+x*.03,y+4.5]],1.3,'rgba(18,12,12,.6)');} for(let i=0;i<70;i++){const x=(hash(i+50)-.5)*54;ln([[x,60+hash(i)*8],[x*1.1,65+hash(i)*8]],1.4,'rgba(18,12,12,.6)');}} } }});
    // eyes
    const look=Math.sin(t*.55)*3; for(const s of [-1,1]){ const X=s*36,q=x=>X+s*x; // q>0 is toward the temple
      if(m==='laugh'&&!bl){ln([[q(-19),4],[X,-9],[q(20),3]],5,INK);ln([[q(-14),10],[X,3],[q(16),9]],2,`rgba(${sk},.7)`);}
      else { const e=P(p=>{p.moveTo(q(-20),4);p.bezierCurveTo(q(-10),-eh*1.05,q(8),-eh*1.2,q(21),-1);p.bezierCurveTo(q(10),eh*.72,q(-8),eh*.85,q(-20),4);}); g.fillStyle='#ddd3c6';g.fill(e);g.save();g.clip(e); const ir=m==='shocked'?8:9.4; g.fillStyle='#22130c';g.beginPath();g.arc(X+look,-1,ir,0,7);g.fill();g.fillStyle='#5a3219';g.beginPath();g.arc(X+look,1,ir*.74,0,7);g.fill();g.fillStyle='#080404';g.beginPath();g.arc(X+look,-1,ir*.45,0,7);g.fill();g.fillStyle='rgba(20,8,14,.42)';g.fillRect(X-26,-22,52,22-eh*.42);g.fillStyle='rgba(255,250,240,.95)';g.beginPath();g.arc(X+look-3.4,-4,2.3,0,7);g.fill();g.restore();
        ln([[q(-21),5],[q(-9),-eh*1.12],[q(8),-eh*1.28],[q(23),-1]],4.4,INK);ln([[q(-14),eh*.62+3],[X,eh*.86+2],[q(18),3]],1.8,`rgba(${sk},.8)`);ln([[q(-17),-eh*.8-4],[X,-eh*1.5-6],[q(23),-eh*.5-5]],2,`rgba(${sk},.75)`);ln([[q(-15),eh+7],[X+s*2,eh+13],[q(17),eh+6]],2,`rgba(${sk},${.25+age*.14})`); }
      const y0=-25+bi,y1=-27+bo,dl=(m==='doubt'&&s>0)?-11:0,bw=c.beard==='long'?'#a9a39a':INK; g.fillStyle=bw;g.fill(P(p=>{p.moveTo(s*13,y0+4+dl);p.quadraticCurveTo(s*38,(y0+y1)/2-9+dl,s*66,y1+4+dl);p.quadraticCurveTo(s*42,(y0+y1)/2+2+dl,s*15,y0+13+dl);p.closePath();})); for(let i=0;i<9;i++){const u=i/9,x=s*(15+u*44),y=lerp(y0,y1,u)+4+dl;ln([[x,y+5],[x+s*7,y-5]],1.7,bw);} }
    if(c.scar){ ln([[50,-46],[43,-16],[40,46]],5.5,'rgba(110,40,32,.55)');ln([[49,-44],[42,-16],[39,44]],2.2,'#e0b090'); }
    // mouth
    const my=78; if(mo>.08||m==='laugh'){ const op=m==='laugh'&&mo<.3?.55:mo, w=25+(m==='laugh'?9:0)-op*3,h=5+op*19; const q=P(p=>{p.moveTo(-w,my);p.quadraticCurveTo(-9,my-6,0,my-4);p.quadraticCurveTo(9,my-6,w,my);p.quadraticCurveTo(w*.55,my+h,0,my+h);p.quadraticCurveTo(-w*.55,my+h,-w,my);}); g.fillStyle='#2b0b0c';g.fill(q);g.save();g.clip(q);g.fillStyle='#d9cfbf';g.beginPath();g.roundRect(-w*.72,my-7,w*1.44,9+op*2,4);g.fill();g.fillStyle='#8a3a38';g.beginPath();g.ellipse(0,my+h,w*.5,h*.42,0,0,7);g.fill();g.restore(); g.strokeStyle='rgba(70,22,18,.95)';g.lineWidth=3;g.stroke(q); ln([[-13,my+h+6],[0,my+h+10],[13,my+h+6]],2.6,`rgba(${sk},.5)`); }
    else { const u={calm:0,fierce:5,shocked:0,smug:-6,sad:7,doubt:3}[m]||0, sm=m==='smug'; if(m==='shocked'){g.fillStyle='#2b0b0c';g.beginPath();g.ellipse(0,my+5,11,13,0,0,7);g.fill();ln([[-11,my+4],[0,my-10],[11,my+4]],2.6,`rgba(${sk},.8)`);} else { g.fillStyle='rgba(120,46,38,.42)';g.fill(P(p=>{p.moveTo(-25,my+u);p.quadraticCurveTo(-9,my-9,0,my-5);p.quadraticCurveTo(9,my-9,25,my+u-(sm?6:0));p.quadraticCurveTo(0,my+17,-25,my+u);})); ln([[-27,my+u],[-8,my-1],[8,my-1],[28,my+u-(sm?7:0)]],3.4,'rgba(48,14,12,.95)'); ln([[-13,my+15],[0,my+20],[13,my+15]],3,`rgba(${sk},.42)`); } }
    if(c.beard==='mustache'){ for(const s of [-1,1]){g.fillStyle=c.hair;g.fill(P(p=>{p.moveTo(s*2,60);p.quadraticCurveTo(s*22,58,s*40,82);p.quadraticCurveTo(s*18,73,s*2,71);p.closePath();}));} part(soft([[-12,100+J],[12,100+J],[9,136+J],[0,146+J],[-9,136+J]]),c.hair,{s:.2,ink:1.5}); }
    if(c.beard==='long'){ const wv=Math.sin(t*1.6)*6; part(P(p=>{p.moveTo(-72,38);p.quadraticCurveTo(-50,66,-30,64);p.quadraticCurveTo(0,54,30,64);p.quadraticCurveTo(50,66,72,38);p.bezierCurveTo(78,110,44,190,wv,248);p.bezierCurveTo(-44,190,-78,110,-72,38);}),c.hair,{s:.7,inner:()=>{for(let i=0;i<30;i++){const x=(i-14.5)*4.8;ln([[x,58+Math.abs(x)*.05],[x*.95,140],[x*.3+wv,238]],1.8,i%3?'rgba(70,62,60,.32)':'rgba(255,255,250,.5)');}}}); g.fillStyle='#2b0b0c';g.beginPath();g.ellipse(0,80,17,3+mo*13,0,0,7);g.fill(); }
    // hair
    const strands=(n,f,a=.2)=>{for(let i=0;i<n;i++)ln(f(i/(n-1),i),1.7,`rgba(200,170,150,${a*(.4+hash(i)*.8)})`);};
    if(topknot||c.hairstyle==='wild'||c.hairstyle==='ronin'){ const wild=c.hairstyle!=='topknot', w=i=>Math.sin(t*2.2+i)*2.5; part(P(p=>{p.moveTo(-84,-8);p.bezierCurveTo(-104,-160,104,-160,84,-8);p.lineTo(74,-44);if(wild){p.quadraticCurveTo(70,-70,56,-84);p.quadraticCurveTo(58,-52,48+w(1),-34);p.quadraticCurveTo(44,-66,28,-88);p.quadraticCurveTo(24,-60,6+w(2),-40);p.quadraticCurveTo(6,-68,-8,-90);p.quadraticCurveTo(-22,-62,-36+w(3),-42);p.quadraticCurveTo(-36,-68,-46,-86);p.quadraticCurveTo(-68,-70,-74,-40);}else{p.bezierCurveTo(60,-92,30,-96,0,-90);p.bezierCurveTo(-30,-96,-60,-92,-74,-44);}p.closePath();}),c.hair,{s:.6,inner:()=>strands(26,u=>[[lerp(-20,20,u),-134],[lerp(-84,84,u),-118],[lerp(-88,88,u),-40]],.42)});
      if(wild)for(const s of [-1,1])part(P(p=>{p.moveTo(s*78,-50);p.bezierCurveTo(s*98,10,s*84,60,s*(92)+w(s+4)*2,118);p.bezierCurveTo(s*74,70,s*70,20,s*70,-40);p.closePath();}),c.hair,{s:.25,ink:2.4}); }
    else if(!c.hat||c.hat==='band'){ g.save();g.clip(face);g.fillStyle='rgba(50,44,52,.22)';g.fill(soft([[-90,-20],[-78,-70],[0,-92],[78,-70],[90,-20],[90,-170],[-90,-170]]));g.restore(); }
    // hats, with the shadow they throw on the face
    const shade=(y,a)=>{g.save();g.clip(face);for(const d of [0,8,16]){g.fillStyle=`rgba(16,6,20,${a})`;g.beginPath();g.moveTo(-120,-200);g.lineTo(-120,y+d-14);g.quadraticCurveTo(0,y+d+14,120,y+d-14);g.lineTo(120,-200);g.fill();}g.restore();};
    if(c.hat==='kasa'){ shade(-34,.2); const k1=P(p=>{p.moveTo(-196,-46);p.quadraticCurveTo(-96,-108,-14,-176);p.quadraticCurveTo(0,-186,14,-176);p.quadraticCurveTo(96,-108,196,-46);p.quadraticCurveTo(100,-24,0,-22);p.quadraticCurveTo(-100,-24,-196,-46);}); 
      ln([[-74,-34],[-72,50],[-10,126+J]],4,'#3a1416');ln([[74,-34],[72,50],[10,126+J]],4,'#3a1416');
      part(k1,'#a98650',{s:1.1,ink:3.6,inner:()=>{ for(let i=0;i<64;i++){const u=i/63,x=lerp(-200,200,u);ln([[lerp(-7,7,u),-182],[x*.5,-108-(1-Math.abs(u-.5)*2)*4],[x,-24]],2.2,i%2?'rgba(60,34,12,.42)':'rgba(255,226,160,.22)');} for(let j=1;j<9;j++){const y=-176+j*17,w=j*22+6;ln([[-w,y+8],[0,y+20+j],[w,y+8]],1.8,'rgba(50,28,10,.36)');} ln([[-196,-46],[0,-4],[196,-46]],9,'rgba(50,26,10,.55)'); g.fillStyle='rgba(20,8,20,.32)';g.fill(poly([[20,-190],[60,-110],[80,0],[260,0],[260,-190]])); }}); ln([[-188,-48],[-94,-26],[0,-25]],2.5,`rgba(${rim},.7)`); }
    if(c.hat==='jingasa'){ shade(-44,.2); ln([[-72,-40],[-70,60],[-8,124+J]],4.5,'#7c2023');ln([[72,-40],[70,60],[8,124+J]],4.5,'#7c2023'); part(P(p=>{p.moveTo(-140,-52);p.quadraticCurveTo(-60,-112,0,-168);p.quadraticCurveTo(60,-112,140,-52);p.quadraticCurveTo(0,-26,-140,-52);}),'#1f2329',{s:1,ink:3.4,inner:()=>{ln([[-40,-128],[-60,-90],[-90,-60]],9,'rgba(200,215,235,.28)');g.fillStyle='#a58136';g.beginPath();g.arc(0,-98,15,0,7);g.fill();g.fillStyle='#1f2329';g.beginPath();g.arc(0,-98,7,0,7);g.fill();}}); }
    if(c.hat==='band') part(P(p=>{p.moveTo(-83,-54);p.quadraticCurveTo(0,-82,83,-54);p.lineTo(82,-78);p.quadraticCurveTo(0,-108,-82,-78);p.closePath();}),'#b9ae9a',{s:.3,ink:2.6,inner:()=>{fold([[-80,-62],[0,-92],[80,-64]],3,.4);}});
    g.restore(); };
  head();
  if(c.scarf) part(P(p=>{p.moveTo(384,250);p.quadraticCurveTo(450,292,516,250);p.quadraticCurveTo(540,280,524,312);p.quadraticCurveTo(450,352,376,312);p.quadraticCurveTo(360,280,384,250);}),c.scarf,{s:.6,inner:()=>{fold([[374,274],[450,318],[526,272]],6,.45);fold([[372,296],[440,336],[522,300]],6,.45);fold([[400,256],[450,284],[512,262]],5,.4);}});
  // ---- arms in front, held things
  if(hold.front) arm(AL);
  arm(AR);
  const RH=AR.w;
  if(hold.sword!==undefined){ const a=lerp(p0.sword??p1.sword,p1.sword??p0.sword,k),q=D(AR.e,AR.w),x=RH[0]+q[0]*22,y=RH[1]+q[1]*22,L=o.swordLen||1; if(hold.front){AL.w=[x-Math.cos(a)*50,y-Math.sin(a)*50];} g.save();g.translate(x,y);g.rotate(a);
    part(P(p=>p.roundRect(-96,-9,130,18,6)),'#1c1a22',{s:.25,ink:2.6,inner:()=>{for(let i=0;i<9;i++){g.fillStyle='#b9ab90';g.fill(poly([[-90+i*14,0],[-84+i*14,-5],[-78+i*14,0],[-84+i*14,5]]));}}}); part(P(p=>p.ellipse(38,0,6,24,0,0,7)),'#4b3a20',{s:.2,ink:2.6});
    const E=44+410*L,B=P(p=>{p.moveTo(44,-9);p.quadraticCurveTo(44+220*L,-12,E-24,-37);p.lineTo(E,-49);p.quadraticCurveTo(E-4,-30,E-22,-22);p.quadraticCurveTo(44+220*L,7,44,9);p.closePath();}); const gr=g.createLinearGradient(0,-26,0,12);if(o.wood){gr.addColorStop(0,'#5a3a22');gr.addColorStop(.45,'#9a6c42');gr.addColorStop(.6,'#7a5232');gr.addColorStop(1,'#b8875a');}else{gr.addColorStop(0,'#7f8a96');gr.addColorStop(.45,'#c9d2da');gr.addColorStop(.6,'#8c97a3');gr.addColorStop(1,'#f2f6f8');}g.fillStyle=gr;g.fill(B);if(!o.wood){g.save();g.clip(B);g.beginPath();for(let i=0;i<=44;i++){const u=i/44,X=lerp(50,E-24,u),Y=4-u*u*31+Math.sin(i*1.1)*1.8;i?g.lineTo(X,Y):g.moveTo(X,Y);}g.lineWidth=2;g.strokeStyle='rgba(255,255,255,.8)';g.stroke();const gl=((t*.55)%1.6)*E;g.fillStyle='rgba(255,255,255,.75)';g.fill(poly([[gl,-60],[gl+26,-60],[gl+6,20],[gl-20,20]]));g.restore();}g.lineWidth=2.4;g.strokeStyle=INK;g.stroke(B); g.restore(); }
  if(hold.hammer){ const q=D(AR.e,AR.w);g.save();g.translate(RH[0]+q[0]*22,RH[1]+q[1]*22);g.rotate(-1+Math.sin(t*7)*.42);part(P(p=>p.roundRect(-50,-8,210,16,6)),'#5e412a',{s:.25});part(P(p=>p.roundRect(142,-38,46,78,7)),'#4a5058',{s:.5,inner:()=>ln([[148,-34],[148,34]],5,'rgba(230,240,250,.4)')});g.restore(); }
  if(hold.scroll){ part(poly([[340,406],[560,406],[560,520],[340,520]]),'#cdbb8e',{s:.6,inner:()=>{for(let i=0;i<9;i++)for(let j=0;j<5;j++)if(hash(i*7+j)>.16){const x=540-i*22,y=424+j*18;const u=n=>(hash(i*13+j*31+n)-.5);for(let n=0;n<4;n++)ln(n%2?[[x-6,y+u(n)*13],[x,y+u(n)*15],[x+6,y+u(n)*12]]:[[x+u(n)*9,y-7],[x+u(n)*12,y],[x+u(n)*13,y+7]],1.9,'rgba(24,16,14,.82)');}}}); for(const x of [336,564])part(P(p=>p.roundRect(x-9,392,18,142,6)),'#4b1a1c',{s:.3}); AL.w=[326,470];AL.d=[.2,-1];AR.w=[574,470];AR.d=[-.2,-1]; }
  if(hold.yumi){ const H=AR.w, N=hold.yumi===3?[H[0]-18,H[1]]:AL.w, top=[H[0]-56,H[1]-600], bot=[H[0]-34,H[1]+300], bend=hold.yumi===2?70:30;
    const curve=[top,[H[0]+bend,H[1]-420],[H[0]+bend*.7,H[1]+170],bot];
    if(hold.yumi===3){ln([top,bot],3,'rgba(240,232,210,.9)');} else {ln([top,N],3,'rgba(240,232,210,.9)');ln([N,bot],3,'rgba(240,232,210,.9)');}
    ln(curve,17,INK);ln(curve,11,'#4a1f1a');ln(curve.map(q=>[q[0]-3,q[1]]),3,'rgba(255,214,170,.55)');
    for(const y of [-560,-320,-80,150,260]){const q=[H[0]-56+(y+600)/900*22+ (Math.abs(y-(-150))<200?bend*.7:bend*.45),H[1]+y];ln([[q[0]-8,q[1]],[q[0]+8,q[1]]],5,'#d9c9a0');}
    if(hold.yumi!==3){ const q=D(N,H),T=[H[0]+q[0]*120,H[1]+q[1]*120]; ln([N,T],15,INK);ln([N,T],9,'#c8a46c');
      part(poly([[T[0],T[1]-11],[T[0]+30*q[0],T[1]+30*q[1]],[T[0],T[1]+11]]),'#9aa3ab',{s:.2,ink:2.5});
      for(const sg of [-1,1]) part(poly([[N[0]+q[0]*8,N[1]+q[1]*8],[N[0]+q[0]*70,N[1]+q[1]*70+sg*4],[N[0]+q[0]*62,N[1]+q[1]*62+sg*22],[N[0]+q[0]*12,N[1]+q[1]*12+sg*16]]),'#eae3d2',{s:.2,ink:2.2}); } }
  if(hold.front) hand(AL,hl==='open'?'open':'fist');
  hand(AR,hr==='open'?'open':hr==='point'?'point':'fist');
  g.restore();
  // scene light over the whole figure, plus paper grain so it sits in the set
  g.globalCompositeOperation='source-atop'; const q=g.createLinearGradient(180,60,720,1150);q.addColorStop(0,`rgba(${rim},.16)`);q.addColorStop(.45,'rgba(0,0,0,0)');q.addColorStop(1,'rgba(10,4,24,.34)');g.fillStyle=q;g.fillRect(r.x,r.y,r.w,r.h);g.fillStyle=grainPat(g);g.fillRect(r.x,r.y,r.w,r.h);g.globalCompositeOperation='source-over';
}
