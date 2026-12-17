# Road to Kapit v3: build 70 s 1080x1920 24 fps video from own clips + Redline telemetry graphics
import subprocess, numpy as np, sys, os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
CL='/mnt/project-files/personal-trailer/own_review/clips/'
G='/mnt/project-files/personal-trailer/v2_footage_only/graphics/'
OUT=sys.argv[1]; ONLY=[float(x) for x in sys.argv[2:]]  # optional: list of times to dump as stills
W,H,FPS=1080,1920,24; N=70*FPS
SEG=[(0,1.8,None,0,1),(1.8,3.3,'083951',.5,1),(3.3,5.8,'083931',.8,.5),(5.8,9.8,'083909',0,1),
(9.8,11.8,'085219',.5,1),(11.8,13.8,'085547',.2,1),(13.8,15.8,'085736',.2,1),(15.8,17.8,'083909',2.6,.5),
(17.8,18.8,'083931',2.5,1),(18.8,19.8,'083951',2.0,1),(19.8,20.8,'085219',1.4,1.5),(20.8,21.8,'085547',0,1),
(21.8,22.55,'085736',1.0,1.5),(22.55,23.3,'083909',1.0,1.5),(23.3,23.8,'085219',0,2),(23.8,24.4,'083951',.8,2),
(24.4,25.8,None,0,1),(25.8,31.8,'085651_1',0,.64),(31.8,33.8,'091150_1',.1,1),(33.8,35.8,'091444',1.5,1),
(35.8,37.8,'091559',1.0,1),(37.8,39.8,'091614',1.2,1),(39.8,40.25,'085651_1',2.5,1),(40.25,40.7,'083909',2.0,1),
(40.7,41.15,'091614_1',.2,1),(41.15,41.6,'083931',3.0,1),(41.6,45.8,'091614_1',0,.85),(45.8,49.8,'092613_1',.2,1),
(49.8,50.8,'092613_2',.3,1),(50.8,53.3,'101100',0,1),(53.3,53.8,'085651_1',1.0,1),(53.8,56.0,'083931',1.8,.5),
(56.0,57.8,None,0,1),(57.8,58.4,'083909',1.2,1.5),(58.4,59.0,'085651_1',2.0,1.5),(59.0,59.6,'083951',1.5,1.5),
(59.6,60.2,'091444',3.0,1.5),(60.2,60.8,'085219',1.0,1.5),(60.8,61.4,'092613_1',2.5,1.5),(61.4,62.0,'101100',2.6,1.5),
(62.0,62.6,'083931',3.4,1),(62.6,63.2,'091614_1',2.8,1.5),(63.2,63.8,'085651_1',3.2,1),(63.8,65.8,'101100',3.5,.25),
(65.8,70.0,None,0,1)]
# plate tracks: clip -> list of (box w,h, [(T,cx,cy),...])
P={'083909':[(150,115,[(0,688,1220),(.5,610,1240),(1,502,1250),(1.5,257,1315),(1.7,50,1355),(1.85,-150,1380)]),
            (185,135,[(0,852,1232),(.5,805,1250),(1,730,1267),(1.5,537,1352),(1.7,395,1385),(1.9,112,1465),(2.05,-150,1500)]),
            (210,100,[(2.4,345,1318),(2.5,330,1320),(3,245,1333),(3.5,150,1340),(3.8,-100,1340)])],
'091444':[(220,85,[(0,555,990),(1.5,610,1064),(2.5,662,988),(3.5,632,753),(4.5,522,834),(4.7,522,834)]),
          (130,65,[(0,553,869),(1.5,540,883),(2.5,555,780),(3.5,621,527),(4.5,513,578),(4.7,513,578)])],
'101100':[(240,105,[(0,370,1107),(1,680,1277),(2,675,1277),(2.2,938,1307),(2.35,1150,1320)]),
          (150,70,[(2.7,0,895),(2.8,20,900),(3,205,918),(3.5,270,945),(4.1,230,972),(4.2,230,972)])],
'085219':[(150,105,[(0,462,873),(.5,478,977),(1,360,1010),(1.3,646,1064),(1.45,850,1080),(1.6,1150,1080)])],
'091614':[(175,80,[(1.97,-40,1062),(2.0,25,1062),(2.05,110,1064),(2.1,210,1060),(2.15,310,1054),(2.2,404,1050),(2.7,460,1035),(3.2,535,995),(3.45,560,980)])],
'092613_1':[(280,100,[(1.28,-80,1320),(1.30,-60,1330),(1.35,140,1380),(1.40,425,1447),(1.45,832,1538),(1.48,1180,1590)])],
'091614_1':[(120,65,[(2.35,180,1185),(2.4,235,1188),(3.0,757,1222),(3.1,840,1226)])],
'091559':[(150,80,[(0.95,1000,1220),(1.0,1040,1225),(1.03,1100,1230)]),
          (170,70,[(1.65,-20,1000),(1.75,296,980),(1.85,636,960),(1.95,866,950),(2.05,974,940),(2.15,1120,935)])],
'091150_1':[(150,70,[(0,520,937),(.1,478,937),(.4,300,937),(.7,112,937),(1,-150,937)]),
            (240,105,[(.65,930,914),(.7,885,918),(1,575,965),(1.3,420,943),(1.6,500,1025),(1.9,810,1015),(2.05,990,1030),(2.2,1250,1050)]),
            (240,120,[(.65,1010,950),(.7,965,955),(1,670,1005),(1.3,540,990),(1.5,580,1071),(1.55,607,1077),(1.6,665,1080),(1.9,1035,1075),(2.05,1200,1090)])]}
def lerp(keys,T):
    if T<keys[0][0] or T>keys[-1][0]: return None
    for a,b in zip(keys,keys[1:]):
        if a[0]<=T<=b[0]:
            u=(T-a[0])/(b[0]-a[0]) if b[0]>a[0] else 0
            return a[1]+(b[1]-a[1])*u, a[2]+(b[2]-a[2])*u
    return keys[-1][1],keys[-1][2]
import json
PJ=json.load(open('/home/claude/v3/plates.json'))
PAD=1.25
def plate_boxes(clip,T):
    bx=[]
    for bw,bh,pos in PJ.get(clip,[]):
        c=pos.get(str(round(T*60)))
        if c is None: continue
        w,h=bw*PAD,bh*PAD; bx.append((int(c[0]-w/2),int(c[1]-h/2),int(c[0]+w/2),int(c[1]+h/2)))
    return bx
def blur_plates(im,clip,T):
    for x0,y0,x1,y1 in plate_boxes(clip,T):
        x0=max(0,x0); y0=max(0,y0); x1=min(W,x1); y1=min(H,y1)
        if x1-x0<4 or y1-y0<4: continue
        r=im.crop((x0,y0,x1,y1)); w,h=r.size
        r=r.resize((max(1,w//14),max(1,h//14)),Image.BILINEAR).resize((w,h),Image.BILINEAR).filter(ImageFilter.GaussianBlur(6))
        im.paste(r,(x0,y0))
    return im
def seg_frames(s):
    t0,t1,clip,si,sp=s; n=round(t1*FPS)-round(t0*FPS)
    if clip is None:
        for i in range(n): yield Image.new('RGB',(W,H)),None,0
        return
    dur=n/FPS*sp+0.25
    cmd=['ffmpeg','-v','error','-ss',str(si),'-t',str(dur),'-i',CL+clip+'.mp4','-an','-vf',
         f'setpts=(PTS-STARTPTS)/{sp},fps={FPS},scale={W}:{H},format=rgb24','-frames:v',str(n),'-f','rawvideo','-']
    p=subprocess.Popen(cmd,stdout=subprocess.PIPE); last=None
    for i in range(n):
        b=p.stdout.read(W*H*3)
        if len(b)<W*H*3: b=last  # pad with last frame if source runs short
        last=b; yield Image.frombytes('RGB',(W,H),b),clip,si+i*sp/FPS
    p.stdout.close(); p.wait()
# graphics
L={k:Image.open(G+k+'.png').convert('RGBA') for k in ['lights_0','lights_1','lights_2','lights_3','lights_4','lights_5','lights_out_slam','bar','sector_1','sector_2','sector_3','card_s1','card_s2','title_over','end_card','finish','final_sector']}
a=np.array(L['card_s2']); a[(a[...,0]<8)&(a[...,1]<8)&(a[...,2]<8)]=0; sp=Image.fromarray(a); bg=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(bg).rectangle([0,640,W,1180],fill=(0,0,0,150)); bg=bg.filter(ImageFilter.GaussianBlur(50)); bg.alpha_composite(sp); L['split2']=bg
FB=ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-BlackItalic.otf',56)
def lap(t):
    if t<2.7: L_=0
    elif t<24.4: L_=(t-2.7)/(24.4-2.7)*1062
    elif t<48.0: L_=1062+(t-24.4)/(48.0-24.4)*(2824-1062)
    elif t<49.8: L_=2824
    elif t<63.8: L_=2824+(t-49.8)/(63.8-49.8)*(6564-2824)
    else: L_=6564
    s=int(L_); return f'{s//3600}:{s%3600//60:02d}:{s%60:02d}'
def ease_out_back(u,k=1.7): u=min(max(u,0),1)-1; return 1+(k+1)*u**3+k*u**2
def slam(base,ov,t,t0,dur=0.17,s0=1.45):
    u=(t-t0)/dur
    if u>=1: base.alpha_composite(ov); return
    s=s0+(1-s0)*ease_out_back(u,1.2); a=min(1,u*2.5)
    w,h=int(W*s),int(H*s); o=ov.resize((w,h),Image.BILINEAR)
    o=o.crop(((w-W)//2,(h-H)//2,(w-W)//2+W,(h-H)//2+H))
    if a<1: o.putalpha(o.getchannel('A').point(lambda v:int(v*a)))
    base.alpha_composite(o)
def slide(base,ov,t,t0,t1,dist=-1100):
    if t<t0 or t>=t1: return
    u_in=(t-t0)/0.3; u_out=(t1-t)/0.25
    dx = dist*(1-ease_out_back(u_in)) if u_in<1 else 0
    if u_out<1: dx = dist*(1-u_out)
    base.alpha_composite(ov,(int(dx),0)) if dx>=0 else base.alpha_composite(ov.crop((int(-dx),0,W,H)),(0,0))
HITS=[1.8,5.8,25.8,49.8,57.8,63.8]; FLASH=[(1.8,2),(25.8,2),(57.8,2),(5.8,1),(49.8,1),(63.8,1),(17.8,1)]
def frame_gfx(t,im):
    im=im.convert('RGBA')
    # shake
    for h in HITS:
        if 0<=t-h<0.4:
            d=t-h; amp=22*math.exp(-d*9)
            dx=int(amp*math.sin(d*70)); dy=int(amp*math.cos(d*55))
            big=im.resize((int(W*1.05),int(H*1.05)),Image.BILINEAR); ox=(big.width-W)//2+dx; oy=(big.height-H)//2+dy
            im=big.crop((ox,oy,ox+W,oy+H))
    if t<1.8:
        n=sum(1 for x in (0.3,0.6,0.9,1.2,1.5) if t>=x); im.alpha_composite(L[f'lights_{n}'])
    if 1.8<=t<2.7: slam(im,L['lights_out_slam'],t,1.8)
    bar_on = t>=2.7 and not (24.4<=t<29.3) and t<65.8
    if bar_on:
        b=L['bar'].copy(); ImageDraw.Draw(b).text((770,170),lap(t),font=FB,fill=(255,255,255,255))
        u=(t-2.7)/0.35
        if 2.7<=t<3.05 or 29.3<=t<29.65:
            u=(t-(2.7 if t<5 else 29.3))/0.35; dx=-1100*(1-ease_out_back(u))
            if dx<0: b=b.crop((int(-dx),0,W,H)); im.alpha_composite(b,(0,0))
            else: im.alpha_composite(b,(int(dx),0))
        else: im.alpha_composite(b)
    slide(im,L['sector_1'],t,5.8,7.2); slide(im,L['sector_2'],t,29.8,31.2); slide(im,L['sector_3'],t,49.8,51.2)
    if 24.4<=t<25.8: slam(im,L['card_s1'],t,24.4,0.12,1.2)
    if 25.8<=t<29.3: slam(im,L['title_over'],t,25.8,0.2,1.6)
    if 48.0<=t<49.8: slam(im,L['split2'],t,48.0,0.15,1.3)
    if 56.0<=t<57.8:
        slam(im,L['final_sector'],t,56.0,0.15,1.3)
        if bar_on: b=L['bar'].copy(); ImageDraw.Draw(b).text((770,170),lap(t),font=FB,fill=(255,255,255,255)); im.alpha_composite(b)
    if 63.8<=t<65.8: slam(im,L['finish'],t,63.8,0.18,1.5)
    if t>=65.8:
        im.alpha_composite(L['end_card'])
        if t>=69.0: im=Image.blend(im,Image.new('RGBA',(W,H),(0,0,0,255)),min(1,(t-69.0)/1.0))
    for ft,nf in FLASH:
        if 0<=t-ft<nf/FPS: im=Image.blend(im,Image.new('RGBA',(W,H),(255,255,255,255)),0.85)
    return im.convert('RGB')
if ONLY:
    os.makedirs(OUT,exist_ok=True)
    want={round(x*FPS):x for x in ONLY}
k=0
enc=None if ONLY else subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
     '-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
for s in SEG:
    n=round(s[1]*FPS)-round(s[0]*FPS)
    if ONLY and not any(round(s[0]*FPS)<=f<round(s[1]*FPS) for f in want): k+=n; continue
    for im,clip,T in seg_frames(s):
        t=k/FPS
        if ONLY and k not in want: k+=1; continue
        if clip: im=blur_plates(im,clip,T)
        im=frame_gfx(t,im)
        if ONLY: im.save(f'{OUT}/f_{t:05.2f}.jpg',quality=85)
        else: enc.stdin.write(im.tobytes())
        k+=1
        if k%240==0: print('frame',k,file=sys.stderr,flush=True)
if enc: enc.stdin.close(); enc.wait()
print('frames',k)
