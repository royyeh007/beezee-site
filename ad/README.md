# The 30-second ad

- `vo.py` makes the voiceover with Kokoro TTS (voice `af_heart`).
- `ad.html` draws every frame; `frames.js` renders it at 1080x1920, 30 fps
  (copy `../content/sprite.svg` into it first, see the build notes in the thread).
- `mix.py` makes the music, sound effects and the final mix.
- Join: `ffmpeg -framerate 30 -i frames/f%04d.jpg -i audio.wav -c:v libx264 -crf 20 -pix_fmt yuv420p -af loudnorm=I=-15:TP=-1.5 -c:a aac -shortest beezee-ad.mp4`
