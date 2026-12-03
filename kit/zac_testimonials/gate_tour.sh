#!/bin/bash
f=$1
echo "== $f"
ffprobe -v error -show_entries stream=width,height,color_space -of csv=p=0 $f | head -2 | tr '\n' ' '; echo
d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $f); echo dur $d
ffmpeg -i $f -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1
e=$(python3 -c "print($d-2.9)")
ffmpeg -t $e -i $f -af silencedetect=n=-45dB:d=0.9 -f null - 2>&1 | grep -c silence_start | sed 's/^/gaps>0.9s: /'
s=$(python3 -c "print($d-2.8-5)")
ffmpeg -v error -y -ss $s -t 5 -i $f -ac 1 -ar 16000 /tmp/last5.wav
cd /home/claude/reels/tools && python3 -c "import asr;print('LAST5:',asr.whisper_text('/tmp/last5.wav',chunk=5.0))" 2>/dev/null | tail -1
