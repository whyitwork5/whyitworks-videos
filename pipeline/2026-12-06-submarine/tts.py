import json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro("models/kokoro-v1.0.onnx","models/voices-v1.0.bin")
lines = [
 "How does a steel submarine sink on purpose, then float back up?",
 "It's all about weight. If it's lighter than the water it pushes aside, it floats.",
 "Between its hulls sit ballast tanks. To dive, vents on top open, and seawater floods in from below.",
 "Now heavier than the water around it, the sub sinks. Small trim tanks fine-tune the balance so it can hover.",
 "Short wings called diving planes tilt the boat, steering it up or down as it moves.",
 "To surface, high-pressure air blasts the water back out. The sub turns light again and rises. That's why it works.",
]
out=[]
for i,l in enumerate(lines):
    s,sr = k.create(l, voice="am_michael", speed=1.05, lang="en-us")
    # trim silence
    a=np.abs(s); idx=np.where(a>0.01)[0]; s=s[max(0,idx[0]-800):idx[-1]+2400]
    sf.write(f"line{i}.wav", s, sr); out.append({"text":l,"dur":len(s)/sr,"sr":sr})
json.dump(out, open("lines.json","w"), indent=1)
print(out, sum(o["dur"] for o in out))
