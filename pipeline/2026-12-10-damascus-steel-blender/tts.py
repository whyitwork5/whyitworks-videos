import json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro("models/kokoro-v1.0.onnx","models/voices-v1.0.bin")
lines = [
 "Legend says Damascus blades could cut a falling hair. So what made them special?",
 "It began in India as wootz: steel cakes melted in a sealed crucible, about one and a half percent carbon.",
 "That much carbon forms tiny, very hard particles called iron carbide.",
 "Traces of vanadium lined those particles up into bands, as the smith heated and hammered again and again.",
 "Polished and etched, the bands show a wavy pattern. By about 1750, the craft was lost.",
 "Rare ore, hard carbide bands, patient forging. That's why it works.",
]
out=[]
for i,l in enumerate(lines):
    s,sr = k.create(l, voice="am_michael", speed=1.05, lang="en-us")
    a=np.abs(s); idx=np.where(a>0.01)[0]; s=s[max(0,idx[0]-800):idx[-1]+2400]
    sf.write(f"build/line{i}.wav", s, sr); out.append({"text":l,"dur":len(s)/sr,"sr":sr})
json.dump(out, open("build/lines.json","w"), indent=1)
print([round(o["dur"],2) for o in out], sum(o["dur"] for o in out))
