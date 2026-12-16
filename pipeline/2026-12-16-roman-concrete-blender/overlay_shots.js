// Scene 4 (lab test): day counter that runs 0 → 14 while the crack in the right sample heals (two weeks).
window.SHOT_OVERLAY={4:(ctx,lt,d,{T,sc,clamp,rr})=>{
 const c=sc.words[8][1]-sc.start, a0=c+0.5, a1=sc.words[15][1]-sc.start+0.1; const a=clamp((lt-c-0.1)/0.25,0,1)*clamp((d-lt)/0.25,0,1); if(a<=0)return;
 const k=clamp((lt-a0)/(a1-a0),0,1), v=Math.round(14*k);
 ctx.save();ctx.globalAlpha=a;ctx.fillStyle='rgba(12,15,20,0.88)';rr(395,425,270,112,24);ctx.fill();ctx.strokeStyle='rgba(242,169,59,0.85)';ctx.lineWidth=3;ctx.stroke();
 ctx.font='900 58px MS';ctx.letterSpacing='2px';ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillStyle=v>=14?'#F2A93B':'#fff';ctx.fillText('DAY '+v,531,474);
 ctx.fillStyle='rgba(255,255,255,0.2)';ctx.fillRect(425,514,210,6);ctx.fillStyle='#F2A93B';ctx.fillRect(425,514,210*k,6);ctx.restore();}};
