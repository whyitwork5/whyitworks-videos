// Per-video extra overlays, keyed by scene index. Called after labels, before captions.
// Scene 3: the commanded-speed gauge (must match hz3() in scene.py).
window.SHOT_OVERLAY={3:function(ctx,lt,d,U){const {clamp,ease,lerp,rr}=U;const cut=2.7696,w11=3.9193,w14=5.0690;
 let f;if(lt<cut)f=1064+2*Math.sin(lt*3);else{const up=ease((lt-cut+0.1)/(w11-cut+0.2)),dn=ease((lt-w14+0.1)/0.9);f=lerp(lerp(1064,1410,up),2,dn);}
 const a=clamp(lt/0.3,0,1)*clamp((d-lt)/0.25,0,1);ctx.save();ctx.globalAlpha=a;const x=190,y=470,w=700,h=150;
 ctx.fillStyle='rgba(12,15,20,0.85)';rr(x,y,w,h,22);ctx.fill();ctx.strokeStyle='rgba(242,169,59,0.85)';ctx.lineWidth=2;ctx.stroke();
 ctx.fillStyle='rgba(255,255,255,0.75)';ctx.font='800 28px MS';ctx.letterSpacing='4px';ctx.textAlign='left';ctx.textBaseline='middle';ctx.fillText('COMMANDED SPEED',x+32,y+38);
 ctx.fillStyle=lt>cut?'#F2A93B':'#fff';ctx.font='900 64px MS';ctx.letterSpacing='2px';ctx.textAlign='right';ctx.fillText(Math.round(f).toLocaleString('en-US')+' Hz',x+w-32,y+98);
 ctx.fillStyle='rgba(255,255,255,0.15)';rr(x+32,y+112,330,14,7);ctx.fill();ctx.fillStyle=f>1100?'#F2A93B':'#3FA9FF';rr(x+32,y+112,Math.max(14,330*f/1500),14,7);ctx.fill();
 ctx.fillStyle='#fff';ctx.fillRect(x+32+330*1064/1500-1,y+104,3,30);ctx.restore();}};
