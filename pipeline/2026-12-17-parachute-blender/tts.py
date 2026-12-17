import json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro("models/kokoro-v1.0.onnx","models/voices-v1.0.bin")
lines = [
 "A skydiver falls at about 120 miles per hour. How does a sheet of fabric tame that?",
 "As you fall, air pushes back. Soon, that drag balances your weight, and you stop speeding up.",
 "Now a small pilot chute catches the wind, and pulls the big canopy out.",
 "The canopy fills, and grabs far more air. Now drag beats gravity, and you slow down hard.",
 "But drag fades as you slow. The forces balance again, at about 12 miles per hour.",
 "A hole at the top lets air escape, so the canopy doesn't rock wildly. More area, less speed. That's why it works.",
]
out=[]
for i,l in enumerate(lines):
    s,sr = k.create(l, voice="am_michael", speed=1.08, lang="en-us")
    a=np.abs(s); idx=np.where(a>0.01)[0]; s=s[max(0,idx[0]-800):idx[-1]+2400]
    sf.write(f"build/line{i}.wav", s, sr); out.append({"text":l,"dur":len(s)/sr,"sr":sr})
json.dump(out, open("build/lines.json","w"), indent=1)
print([round(o["dur"],2) for o in out], sum(o["dur"] for o in out))
