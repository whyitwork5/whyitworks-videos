import json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro("models/kokoro-v1.0.onnx","models/voices-v1.0.bin")
lines = [
 "Your phone has no map of the sky. So how does GPS find you to within meters?",
 "Over thirty satellites orbit about twenty thousand kilometers up, carrying atomic clocks.",
 "Each one keeps broadcasting where it is, and the exact time it sent the signal.",
 "Your phone times each signal's trip. At the speed of light, that delay becomes a distance.",
 "Three distances cross at one point. A fourth satellite corrects your phone's cheap clock.",
 "Even relativity is fixed: orbiting clocks gain about 38 microseconds a day. That's why it works.",
]
out=[]
for i,l in enumerate(lines):
    s,sr = k.create(l, voice="am_michael", speed=1.08, lang="en-us")
    a=np.abs(s); idx=np.where(a>0.01)[0]; s=s[max(0,idx[0]-800):idx[-1]+2400]
    sf.write(f"build/line{i}.wav", s, sr); out.append({"text":l,"dur":len(s)/sr,"sr":sr})
json.dump(out, open("build/lines.json","w"), indent=1)
print([round(o["dur"],2) for o in out], sum(o["dur"] for o in out))
