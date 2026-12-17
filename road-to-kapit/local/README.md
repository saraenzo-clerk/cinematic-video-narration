# Road to Kapit: local render kit

Renders the 70-second 1080x1920 trailer on your own PC, so you can bring in the clips that were
too big to open online. Same graphics, music, hits and plate blur as road_to_kapit_v3.mp4.

## 1. Set up (once)
1. Put this folder at `C:\Users\aguel\Desktop\Cinematic Video\road-to-kapit`.
2. Double-click `setup.bat`. If it installs Python or FFmpeg, it asks you to close the window
   and double-click it once more. The second run installs the Python packages.

## 2. Add your footage
1. In Google Drive, open your footage folder, select all the clips and choose Download.
   Drive gives you a zip.
2. Unzip it and copy every `.mp4` into the `footage` folder here. Keep the phone file names
   (`20261217_091942.mp4` and so on). The edit refers to a clip by its time part, like `091942`.
3. Open a terminal in this folder (in File Explorer, right-click the folder > Open in Terminal) and run:

       py clips.py --sheets

   It lists every clip with its length, where the edit uses it, and whether its plates are checked.
   `out\sheets\<clip>.jpg` shows a frame every half second with its time, to help you choose shots.

## 3. Change the edit: `segments.csv`
Open it in Excel or Notepad. Each row is one shot:

| column | meaning |
|---|---|
| start, end | seconds in the trailer. **Keep these as they are**: they sit on the music hits. |
| clip | clip id from `clips.py`, or `BLACK` for a black card under the graphics |
| src_start | where in the clip the shot starts, in seconds |
| speed | 1 = normal, 0.5 = slow motion, 1.5 = faster |
| note | what happens on screen there (lights, title, sector cards) |

- To use a new clip, change `clip` and `src_start` on a row.
- To add a cut, split one row into two: `25.8,31.8` becomes `25.8,28.8` and `28.8,31.8`.
  Rows must run from 0 to 70 with no gaps.
- The clip needs enough length: src_start + (end - start) x speed must fit inside it.
  A clip that runs short holds its last frame.

## 4. Blur plates in every new clip (before you render)
For each new clip:

    py plate_pick.py 091942

A window opens on the clip. Use `,` and `.` to step (or `<` `>` for ten frames, or drag the slider).
Press `b`, drag a box around a plate, press Enter. The box follows the plate through the clip on its own.
Scrub through and check the red box stays on the plate. If it slips, press `u` and box it again
on the frame where it slipped. Do this for every plate, then press `q` to save.
A clip with no plates: open it and press `q`, so it shows as checked.
Also keep out client logos, gates, security points, tunnel portal close-ups and name tags.

`build.py` warns you about any clip in the edit whose plates aren't checked yet.

## 5. Render
| command | result |
|---|---|
| `py build.py --stills 12 26 48` | single frames in `out\stills` (seconds), quickest check |
| `py build.py --preview` | half-size whole video, `out\preview.mp4` |
| `py build.py --from 20 --to 32` | just that part, with music, `out\part_20-32.mp4` |
| `py build.py` (or double-click `render.bat`) | the full video, `out\road_to_kapit.mp4` |

The full render takes a few minutes, depending on your PC. A clip missing from `footage` shows as a grey card with its name.

## Other files
- `mix.py`: the music and hits. Hit times are in lists at the top.
- `build.py`: graphics and the lap clock. The clock's times are in `lap()` (S1 17:42, S2 29:22, finish 1:49:24).
- `plates.json`: plate boxes for each clip. `plate_pick.py` writes it; keep a copy before big changes.
- `graphics`, `fonts` (Inter, SIL Open Font License), `audio` (your music and SFX from Drive).
