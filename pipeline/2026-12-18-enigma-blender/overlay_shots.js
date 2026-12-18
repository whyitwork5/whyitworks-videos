// Scene 4 (after the cut on "And"): counter for the number of daily settings, about 159 million million million (≈1.59 × 10^20).
const _eo=x=>{x=Math.max(0,Math.min(1,x));return 1-Math.pow(1-x,3)};
const _w=(sc,i)=>sc.words[i][1]-sc.start;
window.SHOT_OVERLAY={
 4:(ctx,lt,d,{sc,clamp,rr})=>{const c=_w(sc,13);if(lt<c)return;const a=clamp((lt-c)/.3,0,1)*clamp((d-lt)/.25,0,1);
  const v=159*_eo((lt-_w(sc,16)+.2)/(_w(sc,18)-_w(sc,16)+.4));const x=140,y=1020,w=800,h=300;
  ctx.save();ctx.globalAlpha=a;ctx.fillStyle='rgba(12,15,20,0.86)';rr(x,y,w,h,30);ctx.fill();ctx.strokeStyle='rgba(242,169,59,0.9)';ctx.lineWidth=3;ctx.stroke();
  ctx.textAlign='center';ctx.textBaseline='middle';ctx.font='900 132px MS';ctx.fillStyle='#F2A93B';ctx.fillText(Math.round(v),x+w/2,y+95);
  const m=['MILLION','MILLION','MILLION'];let s='';for(let i=0;i<3;i++)if(lt>_w(sc,18+i)-.05)s+=(s?' ':'')+m[i];
  ctx.font='800 46px MS';ctx.fillStyle='#fff';ctx.fillText(s,x+w/2,y+192);
  if(lt>_w(sc,21)-.05){ctx.font='800 36px MS';ctx.fillStyle='rgba(255,255,255,0.75)';ctx.letterSpacing='3px';ctx.fillText('DAILY SETTINGS',x+w/2,y+254);}
  ctx.restore();}};
