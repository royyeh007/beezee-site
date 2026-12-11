# The tutorial videos

Two short videos in the style of the ad (`../ad/`), one for kids and one for
parents. The app's "Watch the tutorial" card opens `public/tutorial.html?for=kids|parents&lang=…`,
which plays `beezee-tutorial-<for>[-<lang>].mp4` (English when a language has no video yet;
list the languages that have one in `VIDEOS` in that page). The page must stay free of links.

- `lines.json`: what the voice says, one line per scene.
- `vo.py kids|parents`: ElevenLabs voice (Jessica, the ads' voice). Needs the key as a
  network secret on api.elevenlabs.io (header `xi-api-key`) or `ELEVENLABS_API_KEY`.
- `vo_kokoro.py kids|parents`: the built-in fallback voice (Kokoro `af_heart`), needs the
  model files in `$TTS_DIR` (default `/home/user/tts`) from the kokoro-onnx releases.
- `tut.html`: every frame of both videos (`?v=kids|parents` to preview in a browser).
- `build.py`: sets each scene's length from the voice and fills in the icons.
- `mix.py`: music and effects from the ad, ducked under the voice.
- `./render.sh kids parents`: all of the above to `out/`, then copy the mp4s and posters to `../public/`.
