# Mark number plates in a clip so build.py blurs them. Opens a window on your PC.
#   python plate_pick.py 091942        (the time part of the file name in footage/)
# Keys (click the video window first):
#   , and .   one frame back / forward          < and >   ten frames back / forward
#   (or drag the slider at the top)
#   b         draw a box around a plate, then press Enter (Esc cancels). It follows the plate
#             through the clip on its own. Scrub to check the red box stays on the plate.
#   u         undo the last box            c   clear every box in this clip
#   s         save                          q   save and quit          x   quit without saving
# A clip with no plates: just press q. It is then marked as checked.
import sys, os, subprocess
import numpy as np, cv2
import kit
W, H = kit.W, kit.H
S = 0.5           # work at half size to save memory
STEP = 30         # frames per second read from the clip (plates.json uses 60 per second)

def load_frames(path):
    w, h = int(W * S), int(H * S)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-an', '-vf',
                          f'fps={STEP},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},scale={w}:{h},format=bgr24',
                          '-f', 'rawvideo', '-'], capture_output=True).stdout
    n = len(raw) // (w * h * 3)
    return np.frombuffer(raw[:n * w * h * 3], np.uint8).reshape(n, h, w, 3)

def make_tracker():
    if hasattr(cv2, 'legacy') and hasattr(cv2.legacy, 'TrackerCSRT_create'): return cv2.legacy.TrackerCSRT_create()
    if hasattr(cv2, 'TrackerCSRT_create'): return cv2.TrackerCSRT_create()
    sys.exit('This needs opencv-contrib-python: pip install opencv-contrib-python')

def track(F, k0, box):
    """box = (x, y, w, h) in half-size pixels on frame k0. Returns {frame_index_at_30fps: (cx, cy) full size}."""
    out = {k0: ((box[0] + box[2] / 2) / S, (box[1] + box[3] / 2) / S)}
    for rng in (range(k0 + 1, len(F)), range(k0 - 1, -1, -1)):
        tr = make_tracker(); tr.init(F[k0], tuple(int(v) for v in box))
        for k in rng:
            ok, bb = tr.update(F[k])
            if not ok: break
            cx, cy = bb[0] + bb[2] / 2, bb[1] + bb[3] / 2
            if not (0 <= cx < W * S and 0 <= cy < H * S): break
            out[k] = (cx / S, cy / S)
    return out

def to_json(pos30, bw, bh):
    """30 fps positions -> plates.json entry keyed at 60 fps (every frame filled)."""
    ks = sorted(pos30); pos = {}
    for a, b in zip(ks, ks[1:] + [None]):
        pa = pos30[a]; pos[str(2 * a)] = [round(pa[0], 1), round(pa[1], 1)]
        pb = pos30[b] if b == a + 1 else pa
        pos[str(2 * a + 1)] = [round((pa[0] + pb[0]) / 2, 1), round((pa[1] + pb[1]) / 2, 1)]
    return [round(bw), round(bh), pos]

def main():
    if len(sys.argv) < 2: sys.exit('usage: python plate_pick.py <clip id>, for example 091942')
    cid = sys.argv[1]; path = kit.clip_path(cid)
    if not path: sys.exit(f'no clip in footage/ matching {cid}')
    print('reading ' + os.path.basename(path) + ' ...')
    F = load_frames(path)
    if not len(F): sys.exit('could not read the clip')
    plates = kit.load_plates(); tracks = list(plates.get(cid, []))
    win = 'plates: ' + cid
    cv2.namedWindow(win, cv2.WINDOW_NORMAL); cv2.resizeWindow(win, int(W * 0.4), int(H * 0.4))
    state = {'k': 0}
    cv2.createTrackbar('frame', win, 0, len(F) - 1, lambda v: state.update(k=v))
    def save():
        plates[cid] = tracks; kit.save_plates(plates); print(f'saved {len(tracks)} box track(s) for {cid}')
    while True:
        k = state['k']; img = F[k].copy()
        for bw, bh, pos in tracks:
            c = pos.get(str(2 * k))
            if c:
                x0, y0 = int((c[0] - bw * 1.25 / 2) * S), int((c[1] - bh * 1.25 / 2) * S)
                cv2.rectangle(img, (x0, y0), (x0 + int(bw * 1.25 * S), y0 + int(bh * 1.25 * S)), (0, 0, 255), 2)
        cv2.putText(img, f'{k / STEP:5.2f}s  boxes:{len(tracks)}  b=box u=undo s=save q=quit', (8, 22),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
        cv2.imshow(win, img)
        key = cv2.waitKey(30) & 0xFF
        if key == 255: continue
        ch = chr(key)
        nk = {',': k - 1, '.': k + 1, '<': k - 10, '>': k + 10}.get(ch)
        if nk is not None:
            nk = max(0, min(len(F) - 1, nk)); state['k'] = nk; cv2.setTrackbarPos('frame', win, nk)
        elif ch == 'b':
            box = cv2.selectROI(win, F[k], showCrosshair=True, fromCenter=False)
            if box[2] > 3 and box[3] > 3:
                print('following the plate ...'); p30 = track(F, k, box)
                tracks.append(to_json(p30, box[2] / S, box[3] / S))
                print(f'box follows the plate from {min(p30) / STEP:.2f} s to {max(p30) / STEP:.2f} s')
        elif ch == 'u' and tracks: tracks.pop(); print('removed the last box')
        elif ch == 'c': tracks.clear(); print('cleared all boxes')
        elif ch == 's': save()
        elif ch == 'q': save(); break
        elif ch == 'x': break
        if cv2.getWindowProperty(win, cv2.WND_PROP_VISIBLE) < 1: break
    cv2.destroyAllWindows()

if __name__ == '__main__':
    main()
