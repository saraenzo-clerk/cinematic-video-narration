#!/bin/bash
# audio mix for Road to Kapit v3
A=/mnt/project-files/personal-trailer/v2_footage_only/audio
OUT=$1
ins=(-i $A/holding_the_redline.mp3)
fc="[0:a]atrim=0:70,asetpts=PTS-STARTPTS,afade=t=out:st=68.5:d=1.5,volume=1.0[m];"
labels="[m]"; n=1
add(){ # file time vol
  ins+=(-i "$1"); ms=$(python3 -c "print(int($2*1000))")
  fc+="[$n:a]aformat=sample_rates=44100:channel_layouts=stereo,volume=$3,adelay=${ms}|${ms}[s$n];"; labels+="[s$n]"; n=$((n+1)); }
for t in 1.8 57.8; do add $A/sfx-bass-slam.mp3 $(python3 -c "print($t-0.05)") 0.6; done
for t in 5.8 25.8 49.8 50.8 51.8 63.8; do add $A/bass_hit.mp3 $(python3 -c "print($t-0.11)") 0.8; done
for t in 2.7 17.8 19.8 21.8 23.3 29.8 39.8 56.0; do add $A/whoosh_fast.mp3 $(python3 -c "print(max(0,$t-0.5))") 0.6; done
# start-light beeps
for t in 0.3 0.6 0.9 1.2 1.5; do
  ins+=(-f lavfi -i "sine=frequency=880:duration=0.12:sample_rate=44100"); ms=$(python3 -c "print(int($t*1000))")
  fc+="[$n:a]aformat=sample_rates=44100:channel_layouts=stereo,afade=t=out:st=0.08:d=0.04,volume=0.25,adelay=${ms}|${ms}[s$n];"; labels+="[s$n]"; n=$((n+1)); done
fc+="${labels}amix=inputs=$n:normalize=0:duration=first,atrim=0:70,loudnorm=I=-14:TP=-1.5:LRA=11[out]"
ffmpeg -v error -y "${ins[@]}" -filter_complex "$fc" -map "[out]" -ar 44100 -c:a pcm_s16le "$OUT"
