# List every clip in footage/: its length, where the edit uses it, and whether plates are checked.
#   python clips.py            the list
#   python clips.py --sheets   also saves a picture strip per clip in out/sheets/ (a frame every half second,
#                              with its time) to help you pick src_start for segments.csv
import sys, os, subprocess
from PIL import Image, ImageDraw, ImageFont
import kit
segs = kit.load_segments(); plates = kit.load_plates()
used = {}
for t0, t1, c, si, sp in segs:
    if c: used.setdefault(c, []).append(f'{t0:g}-{t1:g}s')
clips = kit.all_clips()
if not clips: sys.exit('footage/ is empty. Copy your clips from Drive into it (see README).')
print(f'{"clip":<12}{"length":>8}  {"plates":<12}used at')
for c in clips:
    d = kit.duration(kit.clip_path(c))
    pl = 'not checked' if c not in plates else (f'{len(plates[c])} box' if plates[c] else 'none')
    print(f'{c:<12}{d:7.1f}s  {pl:<12}{", ".join(used.get(c, [])) or "-"}')
miss = sorted(set(used) - set(clips))
if miss: print('\nused in segments.csv but not in footage/: ' + ', '.join(miss))
if '--sheets' in sys.argv:
    sd = os.path.join(kit.OUTD, 'sheets'); os.makedirs(sd, exist_ok=True)
    font = ImageFont.truetype(os.path.join(kit.FONTS, 'InterDisplay-BoldItalic.otf'), 22)
    tw, th = 180, 320
    for c in clips:
        p = kit.clip_path(c); d = kit.duration(p)
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-an', '-vf', f'fps=2,scale={tw}:{th}:force_original_aspect_ratio=increase,crop={tw}:{th},format=rgb24',
                              '-f', 'rawvideo', '-'], capture_output=True).stdout
        n = len(raw) // (tw * th * 3)
        if not n: continue
        cols = min(n, 10); rows = (n + cols - 1) // cols
        sheet = Image.new('RGB', (cols * tw, rows * th), 'black'); dr = ImageDraw.Draw(sheet)
        for i in range(n):
            im = Image.frombytes('RGB', (tw, th), raw[i * tw * th * 3:(i + 1) * tw * th * 3])
            x, y = (i % cols) * tw, (i // cols) * th; sheet.paste(im, (x, y))
            dr.rectangle([x, y, x + 64, y + 28], fill='black'); dr.text((x + 4, y + 2), f'{i / 2:.1f}', font=font, fill='yellow')
        sheet.save(os.path.join(sd, c + '.jpg'), quality=82)
    print('picture strips saved in ' + sd)
