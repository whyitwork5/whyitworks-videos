import json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro("models/kokoro-v1.0.onnx","models/voices-v1.0.bin")
lines = [
 "How did ancient Rome move whole rivers of water for miles, without a single pump?",
 "Gravity. One aqueduct in France dropped only about seventeen meters over fifty kilometers.",
 "So every stretch sloped down just slightly, and the water flowed the whole way on its own.",
 "To cross valleys, they built arched bridges, like the Pont du Gard, about forty-nine meters tall.",
 "In deeper valleys, sealed pipes dipped down and back up. The pressure pushed water up the far side.",
 "In the city, a round basin split the flow into ten big pipes. A slope did all the work. That's why it works.",
]
out=[]
for i,l in enumerate(lines):
    s,sr = k.create(l, voice="am_michael", speed=1.05, lang="en-us")
    a=np.abs(s); idx=np.where(a>0.01)[0]; s=s[max(0,idx[0]-800):idx[-1]+2400]
    sf.write(f"build/line{i}.wav", s, sr); out.append({"text":l,"dur":len(s)/sr,"sr":sr})
json.dump(out, open("build/lines.json","w"), indent=1)
print([round(o["dur"],2) for o in out], sum(o["dur"] for o in out))
