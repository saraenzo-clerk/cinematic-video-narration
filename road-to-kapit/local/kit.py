# Shared helpers for the Road to Kapit local kit (paths, clip lookup, segments, plates).
import os, glob, csv, json, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__))
FOOT = os.path.join(ROOT, 'footage')
GFX = os.path.join(ROOT, 'graphics')
AUD = os.path.join(ROOT, 'audio')
FONTS = os.path.join(ROOT, 'fonts')
OUTD = os.path.join(ROOT, 'out')
PLATES = os.path.join(ROOT, 'plates.json')
SEGS = os.path.join(ROOT, 'segments.csv')
W, H, FPS, TOTAL = 1080, 1920, 24, 70.0
VIDEO_EXT = ('.mp4', '.mov', '.m4v', '.mkv')

def clip_path(cid):
    """Clip ids are the time part of the phone file name: 083909 finds 20261217_083909.mp4."""
    if not os.path.isdir(FOOT): return None
    for f in sorted(os.listdir(FOOT)):
        stem, ext = os.path.splitext(f)
        if ext.lower() in VIDEO_EXT and (stem == cid or stem.endswith('_' + cid)):
            return os.path.join(FOOT, f)
    return None

def clip_id(fname):
    stem = os.path.splitext(os.path.basename(fname))[0]
    parts = stem.split('_')
    # 20261217_085651_1 -> 085651_1 ; 20261217_091942 -> 091942 ; anything else -> whole stem
    if len(parts) >= 2 and parts[0].isdigit() and len(parts[0]) == 8: return '_'.join(parts[1:])
    return stem

def all_clips():
    if not os.path.isdir(FOOT): return []
    return sorted(clip_id(f) for f in os.listdir(FOOT) if os.path.splitext(f)[1].lower() in VIDEO_EXT)

def load_segments():
    segs = []
    with open(SEGS, newline='', encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            if not r.get('start', '').strip(): continue
            c = r['clip'].strip()
            segs.append((float(r['start']), float(r['end']), None if c.upper() in ('', 'BLACK') else c,
                         float(r.get('src_start') or 0), float(r.get('speed') or 1)))
    return segs

def check_segments(segs):
    errs = []
    for i, (t0, t1, c, si, sp) in enumerate(segs):
        row = i + 2
        if t1 <= t0: errs.append(f'row {row}: end must be after start')
        if i and abs(segs[i-1][1] - t0) > 1e-6: errs.append(f'row {row}: starts at {t0} but the row above ends at {segs[i-1][1]} (no gaps or overlaps)')
        if sp <= 0: errs.append(f'row {row}: speed must be above 0')
    if segs and (segs[0][0] != 0 or abs(segs[-1][1] - TOTAL) > 1e-6):
        errs.append(f'the rows must run from 0 to {TOTAL} seconds')
    return errs

def load_plates():
    return json.load(open(PLATES)) if os.path.exists(PLATES) else {}

def save_plates(d):
    tmp = PLATES + '.tmp'
    json.dump(d, open(tmp, 'w')); os.replace(tmp, PLATES)

def duration(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path], capture_output=True, text=True)
    try: return float(r.stdout.strip())
    except ValueError: return 0.0
