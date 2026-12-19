// Scene 0 (after the cut on "from"): speed counter 0 → about 165 mph, then "IN 2 SECONDS" (HowStuffWorks: 0 to 165 mph in two seconds).
const _eo=x=>{x=Math.max(0,Math.min(1,x));return 1-Math.pow(1-x,3)};
const _w=(sc,i)=>sc.words[i][1]-sc.start;
window.SHOT_OVERLAY={
 0:(ctx,lt,d,{sc,clamp,rr})=>{const c=_w(sc,8)-.05;if(lt<c)return;const a=clamp((lt-c)/.3,0,1)*clamp((d-lt)/.25,0,1);
  const v=165*_eo((lt-_w(sc,9))/(_w(sc,15)-_w(sc,9)));const x=190,y=1020,w=700,h=300;
  ctx.save();ctx.globalAlpha=a;ctx.fillStyle='rgba(12,15,20,0.86)';rr(x,y,w,h,30);ctx.fill();ctx.strokeStyle='rgba(242,169,59,0.9)';ctx.lineWidth=3;ctx.stroke();
  ctx.textAlign='center';ctx.textBaseline='middle';ctx.font='900 132px MS';ctx.fillStyle='#F2A93B';ctx.fillText(Math.max(0,Math.round(v)),x+w/2,y+100);
  ctx.font='800 46px MS';ctx.fillStyle='#fff';ctx.fillText('MPH',x+w/2,y+195);
  if(lt>_w(sc,17)-.05){ctx.font='800 38px MS';ctx.fillStyle='rgba(255,255,255,0.8)';ctx.letterSpacing='3px';ctx.fillText('IN ABOUT 2 SECONDS',x+w/2,y+254);}
  ctx.restore();}};
