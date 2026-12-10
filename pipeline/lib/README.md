# fx.js — "v2" look (from 2026-12-10)

Colorful upgrade layer on top of the scene template (see the latest `pipeline/<date>-<slug>/index.html`).
Adds: violet gradient sky with amber / cyan / magenta horizon glows, colored studio env-map reflections on metal,
animated hex floor with a traveling amber pulse, volumetric light beams, drifting colored dust, soft shadows,
and a 2D post stack (bloom, teal/violet/orange grade, film grain). Title words get a gradient fill and a cyan glow.

Hook it into a scene file in 6 places (all already done in `pipeline/2026-12-09-stuxnet-v2/index.html`):
1. `<script src="fx.js"></script>` right after three.min.js (copy fx.js next to index.html).
2. After `makeWorld` is defined: `FX.setupRenderer(renderer); {const _mw=makeWorld;makeWorld=function(){const w=_mw();FX.decorate(w);return w;};}`
3. After all shots are pushed: `shots.forEach(s=>FX.finish(s.w));`
4. In renderFrame after `sh.update(lt,d)`: `FX.update(sh.w,t);`
5. Mirror pass: `FX.pass(sh.w,true)` before it, `FX.pass(sh.w,false)` before the normal pass.
6. Right after `ctx.drawImage(glc,0,0,W,H)`: `FX.post(ctx,f);` (before vignette, titles, labels, captions).

Render with GL scale 1.0 (`node render.js video A B out.mp4 1.0`). Check frames for blown-out white metal; if it happens,
lower env panel intensities / envMapIntensity in fx.js rather than removing the effect.

Rendering on the ~2-core cloud box: background processes are stopped between tool calls, so render in the foreground with the
resumable mode, in calls under 10 minutes, then encode the JPG sequence:
`timeout 570 node render.js jpgs 0 581 jp 1.0 & timeout 570 node render.js jpgs 581 1162 jp 1.0 & wait` (repeat until all frames exist),
then `ffmpeg -framerate 30 -i jp/%05d.jpg -i build/audio.wav ... -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart out.mp4`.
