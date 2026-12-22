import json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro("models/kokoro-v1.0.onnx","models/voices-v1.0.bin")
lines = [
 "How can a submarine hiding underwater see the ships on the surface?",
 "A periscope. A long tube pokes above the waves. At the top, a prism tilted forty-five degrees bends the light straight down.",
 "Inside the tube, a row of lenses carries that image all the way down, and can magnify it.",
 "At the bottom, a second prism turns the light again, right into the eyepiece.",
 "The whole tube can rotate, so the crew can scan all around. Some are up to eighteen meters long.",
 "Two bends of light let a hidden crew see the surface. That's why it works.",
]
out=[]
for i,l in enumerate(lines):
    s,sr = k.create(l, voice="am_michael", speed=1.05, lang="en-us")
    a=np.abs(s); idx=np.where(a>0.01)[0]; s=s[max(0,idx[0]-800):idx[-1]+2400]
    sf.write(f"build/line{i}.wav", s, sr); out.append({"text":l,"dur":len(s)/sr,"sr":sr})
json.dump(out, open("build/lines.json","w"), indent=1)
print([round(o["dur"],2) for o in out], sum(o["dur"] for o in out))
