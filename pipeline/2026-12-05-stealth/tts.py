import json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro("models/kokoro-v1.0.onnx","models/voices-v1.0.bin")
lines = [
 "How can a fighter jet show up on radar like a bumblebee?",
 "Radar works like an echo. It sends out radio waves and listens for what bounces back.",
 "So stealth jets avoid right angles. Tilted panels bounce the waves off to the side.",
 "Special coatings soak up what's left, turning radio energy into a little heat.",
 "Engine fans hide deep inside. Bombs ride in closed bays. Even panel seams zigzag.",
 "A B-2 bomber is about as big as a B-52, yet its echo is about a thousand times smaller. That's why it works.",
]
out=[]
for i,l in enumerate(lines):
    s,sr = k.create(l, voice="am_michael", speed=1.05, lang="en-us")
    # trim silence
    a=np.abs(s); idx=np.where(a>0.01)[0]; s=s[max(0,idx[0]-800):idx[-1]+2400]
    sf.write(f"line{i}.wav", s, sr); out.append({"text":l,"dur":len(s)/sr,"sr":sr})
json.dump(out, open("lines.json","w"), indent=1)
print(out, sum(o["dur"] for o in out))
