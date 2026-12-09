import json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro("models/kokoro-v1.0.onnx","models/voices-v1.0.bin")
lines = [
 "How did a computer program break real machines inside a sealed nuclear plant?",
 "The plant was offline. So the code likely rode in on a removable drive, like a USB stick.",
 "Inside, it hunted for one thing: the controllers that set each centrifuge's motor speed.",
 "Normally they spin near ten sixty-four hertz. It pushed them to fourteen ten, then dragged them toward a stop.",
 "Meanwhile, the screens said all was fine. About a thousand centrifuges had to be replaced.",
 "Hidden entry, one target, a calm disguise. That's why it works.",
]
out=[]
for i,l in enumerate(lines):
    s,sr = k.create(l, voice="am_michael", speed=1.05, lang="en-us")
    a=np.abs(s); idx=np.where(a>0.01)[0]; s=s[max(0,idx[0]-800):idx[-1]+2400]
    sf.write(f"build/line{i}.wav", s, sr); out.append({"text":l,"dur":len(s)/sr,"sr":sr})
json.dump(out, open("build/lines.json","w"), indent=1)
print([round(o["dur"],2) for o in out], sum(o["dur"] for o in out))
