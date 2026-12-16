import json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro("models/kokoro-v1.0.onnx","models/voices-v1.0.bin")
lines = [
 "This concrete dome has no steel inside. How has it stood for nineteen centuries?",
 "Romans mixed volcanic ash, lime, and rock. And new research says they mixed it hot.",
 "That left small white lumps of lime. For years, they looked like sloppy mixing.",
 "But when a crack opens, it can run through those lumps. Water gets in, and dissolves the lime.",
 "The lime then hardens, and fills the crack. In lab tests, cracks healed within two weeks.",
 "In Roman harbors, seawater even grew new crystals that lock it all together. It heals itself. That's why it works.",
]
out=[]
for i,l in enumerate(lines):
    s,sr = k.create(l, voice="am_michael", speed=1.08, lang="en-us")
    a=np.abs(s); idx=np.where(a>0.01)[0]; s=s[max(0,idx[0]-800):idx[-1]+2400]
    sf.write(f"build/line{i}.wav", s, sr); out.append({"text":l,"dur":len(s)/sr,"sr":sr})
json.dump(out, open("build/lines.json","w"), indent=1)
print([round(o["dur"],2) for o in out], sum(o["dur"] for o in out))
