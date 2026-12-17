# Audio mix: Holding the Redline + hits on the cuts + start-light beeps -> out/mix.wav (or the path given).
# Times are seconds in the trailer. Change the lists below to move or add a sound.
import subprocess, sys, os
import kit
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(kit.OUTD, 'mix.wav')
MUSIC = os.path.join(kit.AUD, 'holding_the_redline.mp3')
# (file, list of hit times, volume, how early the file starts so its punch lands on the time)
SFX = [('sfx-bass-slam.mp3', [1.8, 57.8], 0.6, 0.05),
       ('bass_hit.mp3', [5.8, 25.8, 49.8, 50.8, 51.8, 63.8], 0.8, 0.11),
       ('whoosh_fast.mp3', [2.7, 17.8, 19.8, 21.8, 23.3, 29.8, 39.8, 56.0], 0.6, 0.5)]
BEEPS = [0.3, 0.6, 0.9, 1.2, 1.5]
for f in [MUSIC] + [os.path.join(kit.AUD, s[0]) for s in SFX]:
    if not os.path.exists(f): sys.exit('missing audio file: ' + f)
ins = ['-i', MUSIC]
fc = f'[0:a]atrim=0:{kit.TOTAL},asetpts=PTS-STARTPTS,afade=t=out:st={kit.TOTAL-1.5}:d=1.5[m];'
labels = '[m]'; n = 1
def add(src, t, vol, extra='', lavfi=False):
    global fc, labels, n, ins
    ins += (['-f', 'lavfi', '-i', src] if lavfi else ['-i', src])
    ms = int(max(0, t) * 1000)
    fc += f'[{n}:a]aformat=sample_rates=44100:channel_layouts=stereo,{extra}volume={vol},adelay={ms}|{ms}[s{n}];'
    labels += f'[s{n}]'; n += 1
for f, times, vol, early in SFX:
    for t in times: add(os.path.join(kit.AUD, f), t - early, vol)
for t in BEEPS:
    add('sine=frequency=880:duration=0.12:sample_rate=44100', t, 0.25, 'afade=t=out:st=0.08:d=0.04,', lavfi=True)
fc += f'{labels}amix=inputs={n}:normalize=0:duration=first,atrim=0:{kit.TOTAL},loudnorm=I=-14:TP=-1.5:LRA=11[out]'
os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', fc, '-map', '[out]', '-ar', '44100', '-c:a', 'pcm_s16le', OUT], check=True)
print('audio saved ' + OUT)
