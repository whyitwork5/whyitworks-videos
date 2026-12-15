import json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro("models/kokoro-v1.0.onnx","models/voices-v1.0.bin")
lines = [
 "A jet is going down, and the pilot has only seconds. How can a seat save a life?",
 "It starts with one pull on a handle. The canopy blasts away, and straps pull the legs in tight.",
 "Then an ejection gun fires the seat up its rails. The pilot feels about eighteen g.",
 "Now a rocket takes over. It pushes so high that it even works from a parked jet.",
 "A small drogue parachute pops out, to steady the seat and slow it down.",
 "Then the seat falls away, and the main parachute opens. In one test, that all took two and a half seconds. That's why it works.",
]
out=[]
for i,l in enumerate(lines):
    s,sr = k.create(l, voice="am_michael", speed=1.08, lang="en-us")
    a=np.abs(s); idx=np.where(a>0.01)[0]; s=s[max(0,idx[0]-800):idx[-1]+2400]
    sf.write(f"build/line{i}.wav", s, sr); out.append({"text":l,"dur":len(s)/sr,"sr":sr})
json.dump(out, open("build/lines.json","w"), indent=1)
print([round(o["dur"],2) for o in out], sum(o["dur"] for o in out))
