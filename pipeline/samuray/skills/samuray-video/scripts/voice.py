"""python3 voice.py <project>: narration, word times, mouth movement and music -> timing.json + mix.wav"""
import sys, json, re, os, hashlib, numpy as np, soundfile as sf
HERE=os.path.dirname(os.path.abspath(__file__)); P=sys.argv[1]; V=json.load(open(f"{P}/video.json")); SR=24000
voice=V.get("voice","am_onyx"); speed=V.get("speed",1.08); os.makedirs(f"{P}/audio",exist_ok=True); K=None
def say(text):
    global K
    f=f"{P}/audio/{hashlib.md5(f'{voice}|{speed}|{text}'.encode()).hexdigest()[:12]}.wav"
    if not os.path.exists(f):
        if K is None:
            from kokoro_onnx import Kokoro; K=Kokoro(f"{HERE}/models/kokoro-v1.0.onnx",f"{HERE}/models/voices-v1.0.bin")
        s,_=K.create(text,voice=voice,speed=speed,lang="en-gb" if voice[0]=="b" else "en-us"); s=np.asarray(s,dtype=np.float32)
        on=np.where(np.abs(s)>.01)[0]; s=s[max(0,on[0]-240):on[-1]+900]; sf.write(f,s,SR)
    return sf.read(f,dtype="float32")[0]
out=[np.zeros(int(.12*SR),np.float32)]; pos=len(out[0]); lines=[]; words=[]
def add(x):
    global pos; out.append(x); pos+=len(x)
for i,L in enumerate(V["lines"]):
    st=0 if i==0 else pos/SR; lw=[]
    for sent in [x for x in re.split(r"(?<=[.!?…])\s+",L["text"].strip()) if x]:
        a=say(sent); t0=pos/SR; ws=sent.split(); say_len=[len(re.sub(r"\W","",w))+1.6+(3.2 if w[-1] in ",;:—" else 0)+(4*len(re.findall(r"\d",w))) for w in ws]
        T=len(a)/SR-.03; c=0; tot=sum(say_len)
        for w,n in zip(ws,say_len): lw.append(dict(w=w,s=round(t0+T*c/tot,3),e=round(t0+T*(c+n)/tot,3))); c+=n
        add(a); add(np.zeros(int(.13*SR),np.float32))
    add(np.zeros(int(L.get("pause",.12)*SR),np.float32)); lines.append(dict(start=round(st,3),end=round(pos/SR,3),words=lw)); words+=lw
add(np.zeros(int(V.get("tail",.7)*SR),np.float32)); lines[-1]["end"]=round(pos/SR,3)
v=np.concatenate(out); N=len(v); dur=N/SR
# captions: 1-3 words, never across a sentence end
caps=[]; i=0
while i<len(words):
    j=i; n=0
    while j<len(words) and j-i<3 and (j==i or n+len(words[j]["w"])<=15):
        n+=len(words[j]["w"])+1; j+=1
        if words[j-1]["w"][-1] in ".!?…,;:": break
    caps.append(dict(i=i,j=j,s=words[i]["s"],e=words[j-1]["e"])); i=j
for a,b in zip(caps,caps[1:]):
    a["e"]=b["s"] if b["s"]-a["e"]<.35 else a["e"]+.1
RATE=30; hop=SR//RATE; e=np.array([np.sqrt(np.mean(v[k:k+hop]**2)) for k in range(0,N,hop)]); e=np.clip(e/(np.percentile(e,92)+1e-6),0,1); e=np.where(e<.14,0,e)
json.dump(dict(dur=dur,lines=lines,words=words,caps=caps,env=[round(float(x),2) for x in e],envRate=RATE),open(f"{P}/timing.json","w"))
# original score, synthesised here so nothing needs a licence: drone, koto plucks in the in scale, taiko
rs=np.random.RandomState(4); t=np.arange(N)/SR; m=.05*np.sin(2*np.pi*73.4*t)*(1+.3*np.sin(2*np.pi*.15*t))+.025*np.sin(2*np.pi*110*t)
def put(at,s):
    a=int(at*SR)
    if 0<=a<N: b=min(N,a+len(s)); m[a:b]+=s[:b-a]
def taiko(amp,f=62):
    q=np.arange(int(SR*.8))/SR; return amp*(np.sin(2*np.pi*(f*q+9*(1-np.exp(-q*22))))*np.exp(-q*5.5)+.12*rs.randn(len(q))*np.exp(-q*60))
def koto(fr,amp):
    n=int(SR*1.6); d=int(SR/fr); b=rs.uniform(-1,1,d); o=np.empty(n)
    for k in range(0,n,d): o[k:k+d]=b[:max(0,min(d,n-k))]; b=.498*(b+np.roll(b,1))
    return amp*o*np.exp(-np.arange(n)/SR*1.8)
beat=60/V.get("bpm",92); sc=[146.8,155.6,196,220,233.1,293.7,311.1]; k=0
for b in np.arange(0,dur-1.2,beat):
    if k%4==0: put(b,taiko(.34))
    elif k%4 in (2,3): put(b,taiko(.15,84))
    if k%8 in (0,3,6): put(b,koto(sc[rs.randint(len(sc))],.11))
    k+=1
for L in lines: put(L["start"],taiko(.45,55))
duck=np.convolve(np.repeat(e,hop)[:N] if len(e)*hop>=N else np.pad(np.repeat(e,hop),(0,N-len(e)*hop)),np.ones(2400)/2400,"same")
fade=np.minimum(1,(dur-t)/.8); mix=v/np.abs(v).max()*.86+m*V.get("music",.8)*(1-.55*duck)*fade; mix/=max(1,np.abs(mix).max()/.96); sf.write(f"{P}/mix.wav",mix,SR)
print(f"{dur:.1f} s, {len(words)} words"); [print(f"{i:2d} {l['start']:6.2f}-{l['end']:6.2f}") for i,l in enumerate(lines)]
