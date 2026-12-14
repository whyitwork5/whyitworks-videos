import json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro("models/kokoro-v1.0.onnx","models/voices-v1.0.bin")
lines = [
 "Light and radar fade fast underwater. So how do you find a hidden submarine?",
 "With sound. In water it travels far, about fifteen hundred meters a second.",
 "Active sonar sends a ping. The echo bounces off the hull. Half the round-trip time gives the distance.",
 "But a ping gives you away. So submarines mostly listen, for propellers, pumps and motors.",
 "A long towed line of hydrophones hears each sound at slightly different moments. That delay points to the source.",
 "Every machine has its own sound signature. That's why it works.",
]
out=[]
for i,l in enumerate(lines):
    s,sr = k.create(l, voice="am_michael", speed=1.08, lang="en-us")
    a=np.abs(s); idx=np.where(a>0.01)[0]; s=s[max(0,idx[0]-800):idx[-1]+2400]
    sf.write(f"build/line{i}.wav", s, sr); out.append({"text":l,"dur":len(s)/sr,"sr":sr})
json.dump(out, open("build/lines.json","w"), indent=1)
print([round(o["dur"],2) for o in out], sum(o["dur"] for o in out))
