import json, numpy as np, soundfile as sf, scipy.signal as ss
L=json.load(open("build/lines.json"))
LEAD,GAP,TAIL,END=0.3,0.15,0.3,3.0
t=LEAD; scenes=[]; voice=[]
for i,l in enumerate(L):
    a,_=sf.read(f"build/line{i}.wav"); st=t; en=st+l["dur"]
    words=l["text"].split(); w=np.array([len(x)+2 for x in words],float); cum=np.concatenate([[0],np.cumsum(w)])/w.sum()
    wt=[[x, st+l["dur"]*cum[j]*0.97, st+l["dur"]*cum[j+1]*0.97] for j,x in enumerate(words)]
    voice.append((st,a)); t=en+GAP
    scenes.append({"start":st if i else 0.0,"vstart":st,"vend":en,"words":wt})
for i in range(len(scenes)-1): scenes[i]["end"]=scenes[i+1]["vstart"]
scenes[-1]["end"]=scenes[-1]["vend"]+TAIL
total=scenes[-1]["end"]+END
json.dump({"scenes":scenes,"total":total,"endStart":scenes[-1]["end"]},open("build/timing.json","w"),indent=1)
n=int(total*48000)+48000; out=np.zeros(n)
for st,a in voice:
    a=ss.resample_poly(a,2,1); i=int(st*48000); out[i:i+len(a)]+=a
wa=lambda s,word:[w[1] for w in s["words"] if w[0]==word][0]
cut3=wa(scenes[3],"The"); cut3=[w[1] for w in scenes[3]["words"] if w[0]=="The"][1]; cut5=wa(scenes[4],"The"); cut6=wa(scenes[5],"That's")
cuts=[s["start"] for s in scenes[1:]]+[cut3,cut5,cut6,scenes[-1]["end"]]
json.dump({"cuts":cuts,"cut6":cut6,"cut5":cut5,"cut3":cut3},open("build/cuts.json","w"))
tt=np.arange(int(0.9*48000))/48000
f=55*np.exp(-tt*3)+38; ph=2*np.pi*np.cumsum(f)/48000
drum=np.sin(ph)*np.exp(-tt*5.5)+0.15*np.random.RandomState(1).randn(len(tt))*np.exp(-tt*60)
drum*=0.22
for c in [0.0]+cuts:
    i=int(c*48000); out[i:i+len(drum)]+=drum[:max(0,min(len(drum),n-i))]
out/=max(1.0,np.abs(out).max()/0.95)
sf.write("build/audio.wav",out.astype(np.float32),48000)
print(total, cuts)
for i,s in enumerate(scenes): print(i, round(s["end"]-s["start"],2), [(j,w[0]) for j,w in enumerate(s["words"])])
