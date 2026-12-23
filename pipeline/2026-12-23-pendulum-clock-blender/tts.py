import json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro("models/kokoro-v1.0.onnx","models/voices-v1.0.bin")
lines = [
 "How did a swinging weight make clocks about sixty times more accurate?",
 "Early clocks drifted about fifteen minutes a day. Then, in sixteen fifty-six, Huygens added a pendulum.",
 "Its swing time depends on its length, not how wide it swings. About one meter long means one second per swing.",
 "But friction would stop it. So a falling weight turns a toothed escape wheel.",
 "An anchor rocks with the pendulum. Each swing, it lets one tooth escape and gives a tiny push. That's the tick.",
 "The pendulum keeps the beat. The gears count it. That's why it works.",
]
out=[]
for i,l in enumerate(lines):
    s,sr = k.create(l, voice="am_michael", speed=1.05, lang="en-us")
    a=np.abs(s); idx=np.where(a>0.01)[0]; s=s[max(0,idx[0]-800):idx[-1]+2400]
    sf.write(f"build/line{i}.wav", s, sr); out.append({"text":l,"dur":len(s)/sr,"sr":sr})
json.dump(out, open("build/lines.json","w"), indent=1)
print([round(o["dur"],2) for o in out], sum(o["dur"] for o in out))
