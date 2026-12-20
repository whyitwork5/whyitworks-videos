import json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro("models/kokoro-v1.0.onnx","models/voices-v1.0.bin")
lines = [
 "How could one small lamp be seen more than twenty miles out at sea?",
 "A bare flame spills light in every direction. Nearly ninety-seven percent of it is wasted.",
 "In the 1820s, Augustin Fresnel split a thick lens into rings of glass prisms.",
 "Each prism bends the rays a little more toward the edge, so they all leave parallel.",
 "A clockwork turns the lens around the lamp, sweeping the beam into a flash every few seconds.",
 "Rings of glass turned a flicker into a beam to the horizon. That's why it works.",
]
out=[]
for i,l in enumerate(lines):
    s,sr = k.create(l, voice="am_michael", speed=1.05, lang="en-us")
    a=np.abs(s); idx=np.where(a>0.01)[0]; s=s[max(0,idx[0]-800):idx[-1]+2400]
    sf.write(f"build/line{i}.wav", s, sr); out.append({"text":l,"dur":len(s)/sr,"sr":sr})
json.dump(out, open("build/lines.json","w"), indent=1)
print([round(o["dur"],2) for o in out], sum(o["dur"] for o in out))
