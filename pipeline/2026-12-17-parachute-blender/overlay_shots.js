// Speedometer plate: scenes 0 (120), 1 (rises to 120), 3 (120 → 32) and 4 (32 → 12). Curves match sp3/sp4/v1 in scene.py.
const _eo=x=>{x=Math.max(0,Math.min(1,x));return 1-Math.pow(1-x,3)},_ss=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x)};
function speed(ctx,v,a,rr,hot,x=80,y=1130){if(a<=0)return;ctx.save();ctx.globalAlpha=a;ctx.fillStyle='rgba(12,15,20,0.88)';rr(x,y,260,132,24);ctx.fill();ctx.strokeStyle='rgba(242,169,59,0.85)';ctx.lineWidth=3;ctx.stroke();
 ctx.textBaseline='middle';ctx.font='900 70px MS';ctx.letterSpacing='1px';ctx.textAlign='right';ctx.fillStyle=hot?'#F2A93B':'#fff';ctx.fillText(Math.round(v),x+150,y+58);
 ctx.font='800 32px MS';ctx.textAlign='left';ctx.fillStyle='#fff';ctx.fillText('MPH',x+163,y+66);
 ctx.fillStyle='rgba(255,255,255,0.2)';ctx.fillRect(x+25,y+106,210,7);ctx.fillStyle='#F2A93B';ctx.fillRect(x+25,y+106,210*v/120,7);ctx.restore();}
const _w=(sc,i)=>sc.words[i][1]-sc.start;
window.SHOT_OVERLAY={
 0:(ctx,lt,d,{sc,clamp,rr})=>{const c=_w(sc,9),w=_w(sc,5);speed(ctx,120*_eo((lt-w+.35)/.6),clamp((lt-w+.35)/.25,0,1)*clamp((c-lt)/.2,0,1),rr,lt>w+.2);},
 1:(ctx,lt,d,{sc,clamp,rr})=>{const v=.38+.62*_ss(lt/(_w(sc,9)+.35));speed(ctx,120*v,clamp(lt/.3,0,1)*clamp((d-lt)/.25,0,1),rr,v>.995);},
 3:(ctx,lt,d,{sc,clamp,rr})=>{const c=_w(sc,8),v=120-88*_eo((lt-c+.6)/(d-c+.6));speed(ctx,v,clamp(lt/.3,0,1)*clamp((d-lt)/.1,0,1),rr,false);},
 4:(ctx,lt,d,{sc,clamp,rr})=>{const v=32-20*_eo(lt/_w(sc,12));speed(ctx,v,clamp(lt/.1,0,1)*clamp((d-lt)/.25,0,1),rr,v<12.5);}};
