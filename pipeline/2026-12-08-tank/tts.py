import json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro("models/kokoro-v1.0.onnx","models/voices-v1.0.bin")
lines = [
 "How does a tank heavier than sixty tonnes cross soft mud without sinking?",
 "The engine spins a toothed sprocket. It pulls a loop of steel plates around the road wheels.",
 "That long track spreads the weight over a huge area, so ground pressure stays low, like a snowshoe.",
 "The armor is tilted. At sixty degrees, a shell must cross about twice as much steel, and it can glance off.",
 "A turret turns the gun. Gyroscopes sense every bump, and motors keep the barrel on target.",
 "Tracks to float, slopes to protect, a steady gun to aim. That's why it works.",
]
out=[]
for i,l in enumerate(lines):
    s,sr = k.create(l, voice="am_michael", speed=1.05, lang="en-us")
    a=np.abs(s); idx=np.where(a>0.01)[0]; s=s[max(0,idx[0]-800):idx[-1]+2400]
    sf.write(f"build/line{i}.wav", s, sr); out.append({"text":l,"dur":len(s)/sr,"sr":sr})
json.dump(out, open("build/lines.json","w"), indent=1)
print([round(o["dur"],2) for o in out], sum(o["dur"] for o in out))
