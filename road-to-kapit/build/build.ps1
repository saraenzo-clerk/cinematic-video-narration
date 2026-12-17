<#
  Road to Kapit: build script for Windows PowerShell + ffmpeg (gyan build on PATH).

  Run from this folder:
    powershell -ExecutionPolicy Bypass -File .\build.ps1            # check only: lists what's in and what's missing, renders nothing
    powershell -ExecutionPolicy Bypass -File .\build.ps1 -Test      # 8 s test clip (0:14 to 0:22, the drop) -> out\test_14-22.mp4
    powershell -ExecutionPolicy Bypass -File .\build.ps1 -Test -From 56 -To 66   # test another window
    powershell -ExecutionPolicy Bypass -File .\build.ps1 -Full      # the whole 70 s -> out\road_to_kapit_9x16.mp4

  Missing shots are replaced by a grey card that names the file, so you can test before everything is in.
  The shot list lives in edit.csv and the sound/titles in audio.csv: change times and levels there, not here.
#>
param([switch]$Test, [switch]$Full, [double]$From = 14, [double]$To = 22)

$ErrorActionPreference = 'Stop'
$inv  = [Globalization.CultureInfo]::InvariantCulture
function N([double]$x) { $x.ToString('0.###', $inv) }
$root = $PSScriptRoot
$work = Join-Path $root 'work'; $out = Join-Path $root 'out'
New-Item -ItemType Directory -Force -Path $work, $out | Out-Null
$TOTAL = 70

function Run-FF([string[]]$a) {
  & ffmpeg -y -hide_banner -loglevel error @a
  if ($LASTEXITCODE -ne 0) { throw "ffmpeg failed: $($a -join ' ')" }
}
function Has-Audio([string]$p) {
  $r = & ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 $p
  return [bool]$r
}

$shots = Import-Csv (Join-Path $root 'edit.csv')
$snd   = Import-Csv (Join-Path $root 'audio.csv')

# ---------- 1. Check ----------
Write-Host "`nSHOTS" -ForegroundColor Cyan
$missing = 0
foreach ($s in $shots) {
  if ($s.file -eq 'BLACK') { $st = 'black' }
  elseif (Test-Path (Join-Path $root $s.file)) { $st = 'ok' }
  else { $st = 'MISSING'; $missing++ }
  '{0}  {1,5}s  {2,-8} {3}  ({4})' -f $s.order, $s.start, $st, $s.file, $s.label | Write-Host
}
Write-Host "`nSOUND AND TITLES" -ForegroundColor Cyan
foreach ($a in $snd) {
  $st = if (Test-Path (Join-Path $root $a.file)) { 'ok' } else { 'MISSING' }
  '{0,-6} {1,5}s  {2,-8} {3}' -f $a.kind, $a.at, $st, $a.file | Write-Host
}
Write-Host "`n$missing shot(s) missing; they will show as grey cards."
if (-not $Test -and -not $Full) { Write-Host "Check only. Add -Test or -Full to render."; return }

# ---------- 2. Cut each shot to 1080x1920, 24 fps, PCM audio ----------
$list = @()
foreach ($s in $shots) {
  $dur = [double]$s.dur; $seg = Join-Path $work ("seg_{0}.mov" -f $s.order)
  $p = Join-Path $root $s.file
  $vchain = 'scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,fps=24,setsar=1,format=yuv420p'
  if ($s.file -ne 'BLACK' -and (Test-Path $p)) {
    $a = @('-ss', (N $s.in), '-t', (N $dur), '-i', $p)
    if (Has-Audio $p) { $ain = '[0:a]' } else { $a += @('-f','lavfi','-t',(N $dur),'-i','anullsrc=r=48000:cl=stereo'); $ain = '[1:a]' }
    $fc = "[0:v]$vchain[v];${ain}aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,volume=$(N $s.amb),apad[a]"
  } elseif ($s.file -eq 'BLACK') {
    $a = @('-f','lavfi','-i',"color=c=black:s=1080x1920:r=24:d=$(N $dur)",'-f','lavfi','-t',(N $dur),'-i','anullsrc=r=48000:cl=stereo')
    $fc = "[0:v]format=yuv420p,setsar=1[v];[1:a]anull[a]"
  } else {
    $ph = Join-Path $root ("placeholders\{0}.png" -f $s.order)
    $a = @('-loop','1','-framerate','24','-t',(N $dur),'-i',$ph,'-f','lavfi','-t',(N $dur),'-i','anullsrc=r=48000:cl=stereo')
    $fc = "[0:v]$vchain[v];[1:a]anull[a]"
  }
  $a += @('-filter_complex',$fc,'-map','[v]','-map','[a]','-t',(N $dur),'-r','24',
          '-c:v','libx264','-preset','medium','-crf','16','-c:a','pcm_s16le','-ar','48000',$seg)
  Write-Host ("cut {0}  {1}" -f $s.order, $s.label)
  Run-FF $a
  $list += ("file 'seg_{0}.mov'" -f $s.order)
}
$listFile = Join-Path $work 'list.txt'
[IO.File]::WriteAllLines($listFile, $list, (New-Object Text.UTF8Encoding($false)))
$video = Join-Path $work 'video.mov'
Run-FF @('-f','concat','-safe','0','-i',$listFile,'-c','copy',$video)

# ---------- 3. Titles, music, voice, sound effects ----------
$in = @('-i', $video); $idx = 1
$fc = @(); $v = '[0:v]'; $tn = 0
$voL = @(); $sfxL = @(); $mus = $null
foreach ($a in $snd) {
  $p = Join-Path $root $a.file
  if (-not (Test-Path $p)) { continue }
  $at = [double]$a.at; $ms = [int]($at * 1000)
  switch ($a.kind) {
    'title' {
      $end = [double]$a.gain_or_end
      $in += @('-loop','1','-framerate','24','-t',"$TOTAL",'-i',$p)
      $fc += "[${idx}:v]format=rgba,fade=t=in:st=$(N $at):d=0.25:alpha=1,fade=t=out:st=$(N ($end-0.3)):d=0.3:alpha=1[t$tn]"
      $fc += "$v[t$tn]overlay=0:0:enable='between(t,$(N $at),$(N $end))'[v$tn]"
      $v = "[v$tn]"; $tn++
    }
    'music' {
      $in += @('-i',$p)
      $fc += "[${idx}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,atrim=0:$TOTAL,adelay=${ms}:all=1,volume=$(N $a.gain_or_end)[mus0]"
      $mus = '[mus0]'
    }
    'vo' {
      $in += @('-i',$p); $k = $voL.Count
      $fc += "[${idx}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,adelay=${ms}:all=1,volume=$(N $a.gain_or_end)[vo$k]"
      $voL += "[vo$k]"
    }
    'sfx' {
      $in += @('-i',$p); $k = $sfxL.Count
      $fc += "[${idx}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,adelay=${ms}:all=1,volume=$(N $a.gain_or_end)[sx$k]"
      $sfxL += "[sx$k]"
    }
  }
  $idx++
}
$fc += "[0:a]volume=1.0[bed]"
$mix = @('[bed]')
if ($voL.Count -gt 0) {
  if ($voL.Count -gt 1) { $fc += ($voL -join '') + "amix=inputs=$($voL.Count):normalize=0:duration=longest[voall]" } else { $fc += "$($voL[0])anull[voall]" }
  $fc += "[voall]apad,asplit=2[vomix][vokey]"
  if ($mus) { $fc += "[mus0][vokey]sidechaincompress=threshold=0.04:ratio=6:attack=15:release=350[mus]"; $mix += '[mus]' }
  else { $fc += "[vokey]anullsink" }
  $mix += '[vomix]'
} elseif ($mus) { $mix += '[mus0]' }
if ($sfxL.Count -gt 0) {
  if ($sfxL.Count -gt 1) { $fc += ($sfxL -join '') + "amix=inputs=$($sfxL.Count):normalize=0:duration=longest[sfx]" } else { $fc += "$($sfxL[0])anull[sfx]" }
  $mix += '[sfx]'
}
# 1:03 stays truly silent, then loudness for social (-14 LUFS)
$fc += ($mix -join '') + "amix=inputs=$($mix.Count):normalize=0:duration=first,volume=0:enable='between(t,63,63.99)',loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[aout]"
$fc += "${v}null[vout]"

if ($Full) { $dst = Join-Path $out 'road_to_kapit_9x16.mp4'; $win = @('-t',"$TOTAL") }
else { $dst = Join-Path $out ("test_{0}-{1}.mp4" -f (N $From),(N $To)); $win = @('-ss',(N $From),'-t',(N ($To-$From))) }

$args2 = $in + @('-filter_complex', ($fc -join ';'), '-map','[vout]','-map','[aout]') + $win +
         @('-r','24','-c:v','libx264','-preset','slow','-crf','18','-pix_fmt','yuv420p',
           '-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',$dst)
Write-Host "`nrendering $dst"
Run-FF $args2

# ---------- 4. Check the result ----------
& ffmpeg -v error -i $dst -f null -
$info = & ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -show_entries format=duration -of default=nw=1 $dst
Write-Host "`n$($info -join '  ')"
$want = if ($Full) { $TOTAL * 24 } else { [int](($To - $From) * 24) }
Write-Host "expected about $want frames. Watch it before you post anything." -ForegroundColor Yellow
