#!/bin/bash
# ./render.sh kids parents   -> out/beezee-tutorial-<which>.mp4 and a poster
set -e
cd "$(dirname "$0")"
ln -sfn ../public assets
mkdir -p out
for w in "$@"; do
  python3 build.py $w
  OMP_NUM_THREADS=1 python3 mix.py $w
  rm -rf /tmp/tf_$w
  OUT=/tmp/tf_$w node frames.js tut_built_$w.html full
  ffmpeg -y -loglevel error -framerate 30 -i /tmp/tf_$w/f%04d.jpg -i audio_$w.wav -c:v libx264 -profile:v main -level 4.0 -preset medium -crf 21 -pix_fmt yuv420p -movflags +faststart -c:a aac -b:a 160k -af loudnorm=I=-15:TP=-1.5:LRA=11 -ar 48000 -ac 2 -shortest out/beezee-tutorial-$w.mp4
  ffmpeg -y -loglevel error -i /tmp/tf_$w/f0060.jpg -vf scale=540:-1 -q:v 4 out/beezee-tutorial-$w-poster.jpg
  rm -rf /tmp/tf_$w
  echo "done $w"
done
