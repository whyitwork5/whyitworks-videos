# Blender / Cycles pipeline (from 2026-12-10) — the channel's look

The user asked for much higher-end graphics. Videos are now path-traced in Blender Cycles (bpy, CPU) and the text
layer is composited on top in Chromium. Template: `pipeline/2026-12-09-stuxnet-blender/` (copy it for a new video).

## Setup (once per session)
    pip install bpy kokoro-onnx soundfile scipy --break-system-packages
    # in the video folder: npm i three@0.150.1 @fontsource/montserrat@5.0.8   (fonts for overlay.html; three not needed)
Kokoro voice + timing: tts.py and timeline.py (same as before) → build/line*.wav, build/audio.wav, build/timing.json, build/cuts.json (copy those two json files next to scene.py). Edit the cut words in timeline.py for your script.

## Files in a video folder
- `scene.py` — the 3D shots (imports `../blender/wiw.py`). One `Shot` per voice line; `update(t, d, s=s)` animates objects
  and calls `look(s.cam, pos, target)`. ALWAYS give update functions the `s=s` default arg (otherwise every shot moves the
  last shot's camera and frames come out black). Labels: dicts with `word,text,p,dx,dy,from,until`; `p` returns a world Vector.
- `titles.json` — big title word per scene. `overlay_shots.js` — optional per-scene 2D overlays (gauges etc.).
- `overlay.html` + `compose.js` — copied from `pipeline/blender/`.

## Look (wiw.setup gives it): violet sky with amber / cyan / magenta horizon glows, glossy reflective floor with glowing hex
lines, amber + blue neon strips, area lights (white key, cyan + amber rims, magenta back), AgX Punchy, depth of field.
Build objects from bevelled primitives (box, cyl, torus, tube, extrude, plane) with metal()/paint()/glass()/glow() materials:
real metal, clear-coated paint, glass, emissive neon. Generic shapes only: no brands, logos or markings.

## Render (≈16–22 s per frame at 540x960, 6 samples + denoise, 15 fps → ~540 frames ≈ 2.5–3 h)
Background processes are stopped between tool calls, so render in the FOREGROUND in calls under 10 minutes; it is resumable:
    timeout 570 python3 scene.py 0 9999        # repeat until "frames/" has all frames (prints progress)
QC first: `FRAMES=47,139,... python3 scene.py` renders only those frames (one per scene) — look at them before the full render.
Then:
    ffmpeg -framerate 15 -i frames/%05d.png -vf "minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=fdiff:scd_threshold=8,scale=1080:1920:flags=lanczos,unsharp=5:5:0.6" -q:v 2 bg/%05d.jpg
    node compose.js 0 99999                    # titles, labels, captions, end card → out/%05d.jpg (30 fps)
    ffmpeg -framerate 30 -i out/%05d.jpg -i build/audio.wav -map 0:v -map 1:a -c:v libx264 -crf 18 -maxrate 9M -bufsize 18M -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart video.mp4
Do not commit frames/, bg/, out/, anchors/, build/, node_modules.
