import json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro("models/kokoro-v1.0.onnx","models/voices-v1.0.bin")
lines = [
 "Thick clouds. Pitch-black night. So how does radar still spot a plane?",
 "It makes its own light: short pulses of microwaves, sent out by a spinning antenna.",
 "Those waves are about ten centimeters long, far bigger than cloud droplets, so they slip right through.",
 "Each pulse lasts under two millionths of a second. Then the antenna listens for the echo.",
 "The echo returns at the speed of light, so its round-trip time gives the distance: 150 meters per millionth of a second.",
 "Its own light, waves too big for clouds, and a perfect stopwatch. That's why it works.",
]
out=[]
for i,l in enumerate(lines):
    s,sr = k.create(l, voice="am_michael", speed=1.05, lang="en-us")
    a=np.abs(s); idx=np.where(a>0.01)[0]; s=s[max(0,idx[0]-800):idx[-1]+2400]
    sf.write(f"build/line{i}.wav", s, sr); out.append({"text":l,"dur":len(s)/sr,"sr":sr})
json.dump(out, open("build/lines.json","w"), indent=1)
print([round(o["dur"],2) for o in out], sum(o["dur"] for o in out))
