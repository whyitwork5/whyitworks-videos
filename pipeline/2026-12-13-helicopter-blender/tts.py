import json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro("models/kokoro-v1.0.onnx","models/voices-v1.0.bin")
lines = [
 "No wings, no runway. So how does a helicopter just hang in the air?",
 "Its rotor blades are spinning wings. Each one slices the air and makes lift.",
 "Raise the collective, and every blade twists steeper at once. More lift. It climbs.",
 "The cyclic tilts a swashplate, so each blade's pitch changes as it goes around. The rotor disc tilts, and its lift pulls the helicopter forward.",
 "But spin a rotor one way, and the body wants to spin the other. The tail rotor pushes back.",
 "Pedals change that push to steer the nose. That's why it works.",
]
out=[]
for i,l in enumerate(lines):
    s,sr = k.create(l, voice="am_michael", speed=1.05, lang="en-us")
    a=np.abs(s); idx=np.where(a>0.01)[0]; s=s[max(0,idx[0]-800):idx[-1]+2400]
    sf.write(f"build/line{i}.wav", s, sr); out.append({"text":l,"dur":len(s)/sr,"sr":sr})
json.dump(out, open("build/lines.json","w"), indent=1)
print([round(o["dur"],2) for o in out], sum(o["dur"] for o in out))
