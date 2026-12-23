import json, numpy as np, soundfile as sf, scipy.signal as ss
L=json.load(open("build/lines.json"))
LEAD,GAP,TAIL,END=0.3,0.15,0.3,3.0
t=LEAD; scenes=[]; voice=[]
for i,l in enumerate(L):
    a,_=sf.read(f"build/line{i}.wav"); st=t; en=st+l["dur"]
    words=l["text"].split(); w=np.array([{'fifty-six,':9}.get(x,len(x)+2) for x in words],float) ; cum=np.concatenate([[0],np.cumsum(w)])/w.sum()
    wt=[[x, st+l["dur"]*cum[j]*0.97, st+l["dur"]*cum[j+1]*0.97] for j,x in enumerate(words)]
    for j in range(len(wt)-1):
        if wt[j][0]=="sixteen" and wt[j+1][0].startswith("fifty-six"): wt[j:j+2]=[["1656,",wt[j][1],wt[j+1][2]]]; break
    voice.append((st,a)); t=en+GAP
    scenes.append({"start":st if i else 0.0,"vstart":st,"vend":en,"words":wt})
for i in range(len(scenes)-1): scenes[i]["end"]=scenes[i+1]["vstart"]
scenes[-1]["end"]=scenes[-1]["vend"]+TAIL
total=scenes[-1]["end"]+END
json.dump({"scenes":scenes,"total":total,"endStart":scenes[-1]["end"]},open("build/timing.json","w"),indent=1)
n=int(total*48000)+48000; out=np.zeros(n)
for st,a in voice:
    a=ss.resample_poly(a,2,1); i=int(st*48000); out[i:i+len(a)]+=a
wa=lambda i,j: scenes[i]["words"][j][1]
cut1=wa(1,8); cut2=wa(2,12); cut3=wa(3,5); cut4=wa(4,6); cut5=wa(5,5)
cuts=[s["start"] for s in scenes[1:]]+[cut1,cut2,cut3,cut4,cut5,scenes[-1]["end"]]
json.dump({"cuts":cuts,"cut1":cut1,"cut2":cut2,"cut3":cut3,"cut4":cut4,"cut5":cut5},open("build/cuts.json","w"))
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
