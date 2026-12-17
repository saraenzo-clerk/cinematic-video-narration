# Road to Kapit: local render. Builds the 70 s 1080x1920 trailer from your clips in footage/.
#   python build.py                       full video with music -> out/road_to_kapit.mp4
#   python build.py --preview             half size, faster, for checking the edit -> out/preview.mp4
#   python build.py --from 20 --to 32     render only that part (with music) -> out/part_20-32.mp4
#   python build.py --stills 12.5 30 48   save single frames as JPGs -> out/stills/
# The edit lives in segments.csv. Plate blur boxes live in plates.json (add new ones with plate_pick.py).
import subprocess, sys, os, math, argparse, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import kit
from kit import W, H, FPS

ap = argparse.ArgumentParser()
ap.add_argument('--preview', action='store_true')
ap.add_argument('--from', dest='t_from', type=float, default=0.0)
ap.add_argument('--to', dest='t_to', type=float, default=kit.TOTAL)
ap.add_argument('--stills', type=float, nargs='+')
ap.add_argument('--out')
ap.add_argument('--no-audio', action='store_true')
A = ap.parse_args()

for tool in ('ffmpeg', 'ffprobe'):
    if not shutil.which(tool): sys.exit(f'{tool} was not found. Install FFmpeg and open a new terminal (see README).')

SEG = kit.load_segments()
errs = kit.check_segments(SEG)
if errs: sys.exit('segments.csv has problems:\n  ' + '\n  '.join(errs))
PJ = kit.load_plates()
missing = sorted({s[2] for s in SEG if s[2] and not kit.clip_path(s[2])})
if missing: print('Not in footage/ (shown as a grey card): ' + ', '.join(missing))
noplates = sorted({s[2] for s in SEG if s[2] and s[2] not in PJ and kit.clip_path(s[2])})
if noplates: print('No plate boxes yet (check these for number plates with plate_pick.py): ' + ', '.join(noplates))

G = kit.GFX + os.sep
PAD = 1.25
def plate_boxes(clip, T):
    bx = []
    for bw, bh, pos in PJ.get(clip, []):
        c = pos.get(str(round(T * 60)))
        if c is None: continue
        w, h = bw * PAD, bh * PAD
        bx.append((int(c[0] - w / 2), int(c[1] - h / 2), int(c[0] + w / 2), int(c[1] + h / 2)))
    return bx
def blur_plates(im, clip, T):
    for x0, y0, x1, y1 in plate_boxes(clip, T):
        x0 = max(0, x0); y0 = max(0, y0); x1 = min(W, x1); y1 = min(H, y1)
        if x1 - x0 < 4 or y1 - y0 < 4: continue
        r = im.crop((x0, y0, x1, y1)); w, h = r.size
        r = r.resize((max(1, w // 14), max(1, h // 14)), Image.BILINEAR).resize((w, h), Image.BILINEAR).filter(ImageFilter.GaussianBlur(6))
        im.paste(r, (x0, y0))
    return im

FB = ImageFont.truetype(os.path.join(kit.FONTS, 'InterDisplay-BlackItalic.otf'), 56)
FS = ImageFont.truetype(os.path.join(kit.FONTS, 'InterDisplay-BoldItalic.otf'), 60)
def grey_card(name):
    im = Image.new('RGB', (W, H), (60, 60, 60)); d = ImageDraw.Draw(im)
    d.text((80, 900), 'MISSING CLIP', font=FS, fill=(255, 255, 255)); d.text((80, 990), name, font=FS, fill=(255, 210, 0))
    return im

def seg_frames(s, skip_to=0):
    """Yield (image, clip, source_time) for each output frame of a segment, starting at frame skip_to."""
    t0, t1, clip, si, sp = s; n = round(t1 * FPS) - round(t0 * FPS)
    path = kit.clip_path(clip) if clip else None
    if clip is None or path is None:
        card = Image.new('RGB', (W, H)) if clip is None else grey_card(clip)
        for i in range(skip_to, n): yield card.copy(), None, 0
        return
    start = si + skip_to * sp / FPS; m = n - skip_to
    dur = m / FPS * sp + 0.25
    cmd = ['ffmpeg', '-v', 'error', '-ss', f'{start:.4f}', '-t', f'{dur:.4f}', '-i', path, '-an', '-vf',
           f'setpts=(PTS-STARTPTS)/{sp},fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},format=rgb24',
           '-frames:v', str(m), '-f', 'rawvideo', '-']
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL); last = None
    try:
        for i in range(m):
            b = p.stdout.read(W * H * 3)
            if len(b) < W * H * 3:
                if last is None: print(f'warning: could not read {os.path.basename(path)} from {start:.2f} s (clip too short?)')
                b = last if last is not None else bytes(W * H * 3)  # pad with last frame if the clip runs short
            last = b; yield Image.frombytes('RGB', (W, H), b), clip, start + i * sp / FPS
    finally:
        p.kill(); p.stdout.close(); p.wait()

# graphics
L = {k: Image.open(G + k + '.png').convert('RGBA') for k in ['lights_0', 'lights_1', 'lights_2', 'lights_3', 'lights_4', 'lights_5', 'lights_out_slam', 'bar', 'sector_1', 'sector_2', 'sector_3', 'card_s1', 'card_s2', 'title_over', 'end_card', 'finish', 'final_sector']}
a = np.array(L['card_s2']); a[(a[..., 0] < 8) & (a[..., 1] < 8) & (a[..., 2] < 8)] = 0; sp_ = Image.fromarray(a)
bg = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(bg).rectangle([0, 640, W, 1180], fill=(0, 0, 0, 150)); bg = bg.filter(ImageFilter.GaussianBlur(50)); bg.alpha_composite(sp_); L['split2'] = bg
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

os.makedirs(kit.OUTD, exist_ok=True)
f0, f1 = round(A.t_from * FPS), round(min(A.t_to, kit.TOTAL) * FPS)
if A.stills:
    sd = A.out or os.path.join(kit.OUTD, 'stills'); os.makedirs(sd, exist_ok=True)
    want = {round(x * FPS) for x in A.stills}
    f0, f1 = min(want), max(want) + 1
if f1 <= f0: sys.exit('--to must be after --from')
part = (f0, f1) != (0, round(kit.TOTAL * FPS))
out = A.out or os.path.join(kit.OUTD, 'preview.mp4' if A.preview else (f'part_{A.t_from:g}-{A.t_to:g}.mp4' if part else 'road_to_kapit.mp4'))
enc = None
if not A.stills:
    mix = os.path.join(kit.OUTD, 'mix.wav')
    if not A.no_audio:
        print('mixing audio...'); subprocess.run([sys.executable, os.path.join(kit.ROOT, 'mix.py'), mix], check=True)
    ow, oh = (540, 960) if A.preview else (W, H)
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
    if not A.no_audio: cmd += ['-ss', f'{f0 / FPS:.4f}', '-t', f'{(f1 - f0) / FPS:.4f}', '-i', mix]
    cmd += ['-vf', f'scale={ow}:{oh}', '-c:v', 'libx264', '-preset', 'veryfast' if A.preview else 'slow', '-crf', '23' if A.preview else '20', '-pix_fmt', 'yuv420p']
    if not A.no_audio: cmd += ['-c:a', 'aac', '-b:a', '256k', '-shortest']
    cmd += ['-movflags', '+faststart', out]
    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
k = 0; done = 0; total = f1 - f0
for s in SEG:
    a0, a1 = round(s[0] * FPS), round(s[1] * FPS)
    if a1 <= f0 or a0 >= f1:
        k = a1; continue
    if A.stills and not any(a0 <= f < a1 for f in want):
        k = a1; continue
    skip = max(0, f0 - a0); k = a0 + skip
    for im, clip, T in seg_frames(s, skip):
        if k >= f1: break
        t = k / FPS
        if A.stills and k not in want: k += 1; continue
        if clip: im = blur_plates(im, clip, T)
        im = frame_gfx(t, im)
        if A.stills: im.save(os.path.join(sd, f'f_{t:05.2f}.jpg'), quality=88)
        else: enc.stdin.write(im.tobytes())
        k += 1; done += 1
        if done % 120 == 0: print(f'frame {done}/{total}', flush=True)
if enc:
    enc.stdin.close(); enc.wait()
    print('saved ' + out)
else:
    print('stills saved in ' + sd)
