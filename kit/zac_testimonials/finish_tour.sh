#!/bin/bash
# usage: finish_arc.sh KEY LASTSRC_SECONDS
set -e
cd /home/claude/reels/work
k=$1; o=$(python3 -c "import sys;sys.path.insert(0,'../tools');import reel_$k as c;print(c.OUT[:-4])")
src=$(python3 -c "import sys;sys.path.insert(0,'../tools');import reel_$k as c;print(c.SRC)")
ffmpeg -v error -y -sseof -0.6 -i ${o}_CAP1080.mp4 -frames:v 1 ${k}_cap_last.png; python3 ../tools/cleanlast.py $k $2
CLEANLAST=${k}_clean.png python3 ../tools/endcard_tour.py $k $(python3 -c "import sys;sys.path.insert(0,'../tools');import reel_$k as c,tour8;print(tour8.CFG['day'])") ${o}_CAP1080.mp4 ${k}_withend.mp4 >/dev/null
d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 ${k}_withend.mp4)
ffmpeg -v error -y -i ${k}_withend.mp4 -f lavfi -t $d -i "anoisesrc=color=pink:amplitude=0.0016,lowpass=f=3000" -filter_complex "[0:a][1:a]amix=inputs=2:normalize=0[a]" -map 0:v -map "[a]" -c:v copy -c:a pcm_s16le ${k}_rt.mkv
J=$(ffmpeg -i ${k}_rt.mkv -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/{/,/}/p')
mi=$(echo "$J"|python3 -c "import json,sys;d=json.load(sys.stdin);print(d['input_i'],d['input_tp'],d['input_lra'],d['input_thresh'],d['target_offset'])")
set -- $mi
mkdir -p tour
ffmpeg -v error -y -i ${k}_rt.mkv -vf scale=720:1280:flags=lanczos -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -colorspace bt470bg -color_primaries bt709 -color_trc bt709 -color_range tv -af loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$1:measured_TP=$2:measured_LRA=$3:measured_thresh=$4:offset=$5:linear=true -c:a aac -b:a 192k -ar 48000 -movflags +faststart tour/${o}.mp4
echo "OUT tour/${o}.mp4 dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 tour/${o}.mp4)"
