// Scene 2 (from "sloped" until the cut): card "ABOUT 1 : 3000 — AVERAGE SLOPE" (Nîmes aqueduct, avg. gradient about 1 in 3,000).
const _w=(sc,i)=>sc.words[i][1]-sc.start;
window.SHOT_OVERLAY={
 2:(ctx,lt,d,{sc,clamp,rr})=>{const a0=_w(sc,3)-.05,a1=_w(sc,7)-.05;if(lt<a0||lt>a1)return;const a=clamp((lt-a0)/.3,0,1)*clamp((a1-lt)/.25,0,1);
  const x=190,y=1040,w=700,h=290;
  ctx.save();ctx.globalAlpha=a;ctx.fillStyle='rgba(12,15,20,0.86)';rr(x,y,w,h,30);ctx.fill();ctx.strokeStyle='rgba(242,169,59,0.9)';ctx.lineWidth=3;ctx.stroke();
  ctx.textAlign='center';ctx.textBaseline='middle';ctx.font='800 36px MS';ctx.fillStyle='rgba(255,255,255,0.8)';ctx.letterSpacing='3px';ctx.fillText('ABOUT',x+w/2,y+52);
  ctx.letterSpacing='0px';ctx.font='900 118px MS';ctx.fillStyle='#F2A93B';ctx.fillText('1 : 3000',x+w/2,y+150);
  ctx.font='800 40px MS';ctx.fillStyle='#fff';ctx.letterSpacing='2px';ctx.fillText('AVERAGE SLOPE',x+w/2,y+243);
  ctx.restore();}};
