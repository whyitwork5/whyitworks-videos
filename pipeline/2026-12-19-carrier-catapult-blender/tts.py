import json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro("models/kokoro-v1.0.onnx","models/voices-v1.0.bin")
lines = [
 "How does a ship throw a fighter jet from zero to about 165 miles per hour in two seconds?",
 "Below the deck lie two long cylinders. A shuttle pokes up through a slot and hooks the jet's nose gear.",
 "The pilot goes to full power, but a holdback bar keeps the jet pinned in place.",
 "Then high-pressure steam from the ship floods the cylinders and drives the pistons forward.",
 "The holdback lets go, the jet rockets down the deck, and sailing into the wind adds extra lift.",
 "Newer carriers use electromagnets instead, for a smoother push. That's why it works.",
]
out=[]
for i,l in enumerate(lines):
    s,sr = k.create(l, voice="am_michael", speed=1.07, lang="en-us")
    a=np.abs(s); idx=np.where(a>0.01)[0]; s=s[max(0,idx[0]-800):idx[-1]+2400]
    sf.write(f"build/line{i}.wav", s, sr); out.append({"text":l,"dur":len(s)/sr,"sr":sr})
json.dump(out, open("build/lines.json","w"), indent=1)
print([round(o["dur"],2) for o in out], sum(o["dur"] for o in out))
