// Scene 5: stopwatch that runs 0 → 2.5 s while the narrator says the time.
window.SHOT_OVERLAY={5:(ctx,lt,d,{T,sc,clamp,rr})=>{
 const a0=sc.words[10][1]-sc.start, a1=sc.words[20][1]-sc.start; const a=clamp((lt-a0)/0.25,0,1)*clamp((d-lt)/0.25,0,1); if(a<=0)return;
 const v=2.5*clamp((lt-a0)/(a1-a0),0,1);
 ctx.save();ctx.globalAlpha=a;ctx.fillStyle='rgba(12,15,20,0.88)';rr(660,1060,250,120,24);ctx.fill();ctx.strokeStyle='rgba(242,169,59,0.85)';ctx.lineWidth=3;ctx.stroke();
 ctx.font='900 66px MS';ctx.letterSpacing='2px';ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillStyle=v>=2.5?'#F2A93B':'#fff';ctx.fillText(v.toFixed(1)+' s',785,1110);
 ctx.fillStyle='rgba(255,255,255,0.2)';ctx.fillRect(685,1156,200,6);ctx.fillStyle='#F2A93B';ctx.fillRect(685,1156,200*v/2.5,6);ctx.restore();}};
