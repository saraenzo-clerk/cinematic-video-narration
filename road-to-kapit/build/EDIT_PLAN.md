# Road to Kapit: edit plan and build kit (v1, 17 Dec 2026)

70 s, 9:16, 1080x1920, 24 fps. 25 cuts. The script renders on your PC; nothing is rendered until you run it.

## 1. Set up the folder on your PC
Unzip this kit, e.g. to `D:\RoadToKapit\`, then add your files with these exact names:

```
RoadToKapit\
  build.ps1  edit.csv  audio.csv  titles\  placeholders\    (from the kit)
  clips\    AI-1.mp4 ... AI-14.mp4        (your Veo files, renamed)
  own\      05_key.mp4  08_topdown.mp4  14_river_drone.mp4  15_dashcam.mp4
            18a_wheel.mp4  18b_mirror.mp4  18c_gear.mp4  18d_wipers.mp4
            20_kapit_town.mp4  21_waterfront.mp4
  audio\    music.mp3                      (your Lyria track, starts at 0:00)
  audio\vo\ vo01.wav ... vo08.wav          (one file per voice line, see below)
  audio\sfx\ jungle_dawn.wav river_boat.wav tick_suspense.wav engine_start.wav whoosh_fast.wav
            impact_deep.wav tyres_wind.wav whoosh_cinematic.wav paddles.wav gong.wav
            rain_thunder.wav sfx-riser.wav bass_hit.wav tyre_squeal.wav sfx-bass-slam.wav kapit_wharf.wav
```
Any file that's missing is skipped (sound) or shown as a grey card naming the file (picture), so you can test early.

## 2. Your own footage (film vertical, 6 to 10 s each, steady)
| File | Used | What |
|---|---|---|
| 05_key | 0:15.5, 0.5 s | key turns, dash lights up |
| 08_topdown | 0:21, 3 s | top-down drone, pickup alone on the road (existing clips 21/24-27 are fine) |
| 14_river_drone | 0:42, 4 s | slow river drone, room for the name at the bottom |
| 15_dashcam | 0:46, 4 s | fast bends, jungle flying past |
| 18a-d | 0:58-1:02, 1 s each | wheel, mirror, gear stick, wipers |
| 20_kapit_town | 1:04, 1 s | Kapit and the Rajang from above |
| 21_waterfront | 1:05, 5 s | pickup parked at the waterfront, sunset |
Your own drone can replace AI-1 at 0:00 or AI-13 at 0:54: change the file in edit.csv.
No number plates, client logos, gates or name tags in frame.

## 3. Voice lines (export one file per line, trimmed tight)
| File | Starts | Line |
|---|---|---|
| vo01 | 0:00.5 | Before the road, there was only the river. |
| vo02 | 0:08 | Not long ago, Kapit was an island... slept in Sibu. (fit in 8 s) |
| vo03 | 0:16 | Then came the road. |
| vo04 | 0:17 | And one rider. Baleh to Kapit. |
| vo05 | 0:24 | In 1915 ... made peace. (must fit in 16 s) |
| vo06 | 0:40 | One chief carried both worlds. (whisper) |
| vo07 | 0:42 | Temenggong Koh Jubang ... Same jungle. (fit in 16 s) |
| vo08 | 1:05.2 | Baka ni pengidup di Kapit? |

## 4. Run it (PowerShell in the folder)
1. `powershell -ExecutionPolicy Bypass -File .\build.ps1` checks files, renders nothing.
2. `... .\build.ps1 -Test` makes an 8 s test (0:14 to 0:22, the drop) in `out\`. Watch it.
3. `... .\build.ps1 -Test -From 56 -To 66` tests the countdown and the boom.
4. Only when the tests look right: `... .\build.ps1 -Full` gives `out\road_to_kapit_9x16.mp4`. It should report 1680 frames.

## 5. What the script does
- Cuts each shot from the in-point in edit.csv, scales to 1080x1920, 24 fps (no chained crossfades; hard cuts suit the F1 style).
- Keeps each clip's own ambience at the level in edit.csv (`amb`, 0 = off).
- Music at 0.9, pushed down automatically while the voice speaks.
- Sound effects at the times in audio.csv. 1:03 is forced to total silence, then the boom.
- Titles: white with a soft shadow, fading in and out: BALEH -> KAPIT (0:21), Koh Jubang lower-third (0:42), KAPIT (1:04), ROAD TO KAPIT and the caption "How's life in Kapit?" (1:05).
- Loudness set to -14 LUFS for TikTok, Reels and Shorts.

## 6. Change things in the CSV files, not the script
- edit.csv: `in` = where to start in the source clip, `dur` = shot length, `amb` = clip sound level.
- audio.csv: `at` = start time; `gain_or_end` = level for sound, end time for titles.

## Notes
- The Gemini mark stays on the AI clips; say the video uses AI footage when you post.
- 16:9 for YouTube comes later from the 16:9 Veo regenerations.
