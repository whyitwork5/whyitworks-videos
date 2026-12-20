// Scene 1 (after the cut on "Nearly"): counter 0 → 97 % "OF THE LIGHT LOST" (NPS: an open flame loses nearly 97% of its light).
const _eo=x=>{x=Math.max(0,Math.min(1,x));return 1-Math.pow(1-x,3)};
const _w=(sc,i)=>sc.words[i][1]-sc.start;
window.SHOT_OVERLAY={
 1:(ctx,lt,d,{sc,clamp,rr})=>{const c=_w(sc,8)-.05;if(lt<c)return;const a=clamp((lt-c)/.3,0,1)*clamp((d-lt)/.25,0,1);
  const v=97*_eo((lt-_w(sc,9))/(_w(sc,11)-_w(sc,9)));const x=190,y=1040,w=700,h=290;
  ctx.save();ctx.globalAlpha=a;ctx.fillStyle='rgba(12,15,20,0.86)';rr(x,y,w,h,30);ctx.fill();ctx.strokeStyle='rgba(242,169,59,0.9)';ctx.lineWidth=3;ctx.stroke();
  ctx.textAlign='center';ctx.textBaseline='middle';ctx.font='800 36px MS';ctx.fillStyle='rgba(255,255,255,0.8)';ctx.letterSpacing='3px';ctx.fillText('NEARLY',x+w/2,y+52);
  ctx.letterSpacing='0px';ctx.font='900 124px MS';ctx.fillStyle='#F2A93B';ctx.fillText(Math.max(0,Math.round(v))+'%',x+w/2,y+150);
  ctx.font='800 40px MS';ctx.fillStyle='#fff';ctx.letterSpacing='2px';ctx.fillText('OF THE LIGHT LOST',x+w/2,y+243);
  ctx.restore();}};
