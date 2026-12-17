# Track plate boxes at 60 fps between measured keyframes (re-seeded at each key) -> plates.json
import cv2, json, subprocess, numpy as np, importlib.util
spec=importlib.util.spec_from_file_location('b','/home/claude/v3/build_lib.py'); b=importlib.util.module_from_spec(spec); spec.loader.exec_module(b)
W,H=1080,1920; S=0.5
def frames(clip):
    raw=subprocess.run(['ffmpeg','-v','error','-i',b.CL+clip+'.mp4','-vf',f'scale={int(W*S)}:{int(H*S)},format=bgr24','-f','rawvideo','-'],capture_output=True).stdout
    n=len(raw)//(int(W*S)*int(H*S)*3); return np.frombuffer(raw,np.uint8).reshape(n,int(H*S),int(W*S),3)
SEEDS={'091559':[(1.65,560,944,90,45,1.45,1.9)],'092613_1':[(3.3,270,1363,130,60,2.4,4.3),(3.3,445,1375,130,60,2.4,4.3),(3.3,912,1415,130,60,2.4,4.3),(4.0,422,1587,150,60,3.7,4.3),(4.0,842,1587,150,60,3.7,4.3),(4.0,102,1497,90,60,3.2,4.3)]}
out={}
for clip,tracks in b.P.items():
    F=frames(clip); nf=len(F); res=[]
    for bw,bh,keys in tracks:
        pos={}
        for (ta,xa,ya),(tb,xb,yb) in zip(keys,keys[1:]):
            ia,ib=round(ta*60),min(round(tb*60),nf-1)
            inside = 0<=xa<W and 0<=ya<H
            tr=None
            if inside:
                tw,th=bw*S,bh*S; box=(int(xa*S-tw/2),int(ya*S-th/2),int(tw),int(th))
                box=(max(0,box[0]),max(0,box[1]),min(box[2],int(W*S)-max(0,box[0])),min(box[3],int(H*S)-max(0,box[1])))
                tr=cv2.legacy.TrackerCSRT_create(); tr.init(F[ia],box)
            for i in range(ia,ib+1):
                T=i/60; L=b.lerp(keys,T)
                c=None
                if tr is not None and i>ia:
                    ok,bb=tr.update(F[i])
                    if ok:
                        c=((bb[0]+bb[2]/2)/S,(bb[1]+bb[3]/2)/S)
                        if L and (abs(c[0]-L[0])>320 or abs(c[1]-L[1])>320): c=None; tr=None
                    else: tr=None
                elif i==ia: c=(xa,ya)
                if c is None: c=L
                if c: pos[i]=[round(c[0],1),round(c[1],1)]
        res.append([bw,bh,pos])
    for Ts,cx,cy,bw,bh,ta,tb in SEEDS.get(clip,[]):
        pos={}; i0=round(Ts*60)
        for rng in (range(i0,min(round(tb*60),nf-1)+1), range(i0,max(round(ta*60),0)-1,-1)):
            tr=cv2.legacy.TrackerCSRT_create(); tw,th=bw*S,bh*S
            tr.init(F[i0],(int(cx*S-tw/2),int(cy*S-th/2),int(tw),int(th)))
            for i in rng:
                if i==i0: pos[i]=[cx,cy]; continue
                ok,bb=tr.update(F[i])
                if not ok: break
                c=((bb[0]+bb[2]/2)/S,(bb[1]+bb[3]/2)/S)
                if not (-100<c[0]<W+100 and -100<c[1]<H+100): break
                pos[i]=[round(c[0],1),round(c[1],1)]
        res.append([bw,bh,pos])
    out[clip]=res; print(clip,[len(r[2]) for r in res],flush=True)
json.dump(out,open('/home/claude/v3/plates.json','w'))
