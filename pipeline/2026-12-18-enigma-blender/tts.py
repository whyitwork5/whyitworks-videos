import json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro("models/kokoro-v1.0.onnx","models/voices-v1.0.bin")
lines = [
 "How did a box the size of a typewriter turn every message into gibberish?",
 "Press a key, and current starts a journey. A plugboard swaps pairs of letters.",
 "Next, three rotors. Each one is wired inside to jumble all 26 letters.",
 "A reflector sends the current back through the rotors, and a lamp lights up the secret letter.",
 "Every key press turns a rotor, so the same letter changes each time. And there were about 159 million million million daily settings.",
 "One flaw: a letter could never become itself, and codebreakers used it. But the scramble? That's why it works.",
]
out=[]
for i,l in enumerate(lines):
    s,sr = k.create(l, voice="am_michael", speed=1.1, lang="en-us")
    a=np.abs(s); idx=np.where(a>0.01)[0]; s=s[max(0,idx[0]-800):idx[-1]+2400]
    sf.write(f"build/line{i}.wav", s, sr); out.append({"text":l,"dur":len(s)/sr,"sr":sr})
json.dump(out, open("build/lines.json","w"), indent=1)
print([round(o["dur"],2) for o in out], sum(o["dur"] for o in out))
