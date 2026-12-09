#!/bin/bash
set -e
cd /home/claude/ad
mkdir -p out_el
for c in "$@"; do
  OMP_NUM_THREADS=1 LANG_AD=$c python3 mix_el.py
  rm -rf /tmp/fr_$c
  AD=ad_el_$c.html OUT=/tmp/fr_$c node frames.js full
  ffmpeg -y -loglevel error -framerate 30 -i /tmp/fr_$c/f%04d.jpg -i audio_el_$c.wav -c:v libx264 -profile:v main -level 4.0 -preset medium -crf 21 -pix_fmt yuv420p -movflags +faststart -c:a aac -b:a 160k -af loudnorm=I=-15:TP=-1.5:LRA=11 -ar 48000 -ac 2 -shortest out_el/beezee-ad-$c.mp4
  ffmpeg -y -loglevel error -i /tmp/fr_$c/f0105.jpg -vf scale=540:-1 -q:v 4 out_el/beezee-ad-$c-poster.jpg
  rm -rf /tmp/fr_$c
  echo "done $c"
done
