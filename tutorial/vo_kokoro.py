"""Fallback voice with Kokoro (af_heart, the first ads' voice) when no ElevenLabs key is around.
python3 vo_kokoro.py kids|parents -> same files as vo.py."""
import json, os, subprocess, sys, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro(os.environ.get('TTS_DIR', '/home/user/tts') + ('/kokoro-v1.0.onnx'), os.environ.get('TTS_DIR', '/home/user/tts') + ('/voices-v1.0.bin'))
which = sys.argv[1]
L = json.load(open('lines.json'))[which]
os.makedirs('vo', exist_ok=True)
D = []
for i, t in enumerate(L):
    s, sr = k.create(t, voice='af_heart', speed=1.0, lang='en-us')
    sf.write(f'vo/{which}_{i}_raw.wav', s, sr)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'vo/{which}_{i}_raw.wav', '-af', 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse', '-ar', '44100', '-ac', '1', f'vo/{which}_{i}.wav'], check=True)
    os.remove(f'vo/{which}_{i}_raw.wav')
    d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'vo/{which}_{i}.wav'], capture_output=True, text=True).stdout)
    D.append(d); print(i, round(d, 2), t)
json.dump([round(d, 3) for d in D], open(f'vo/{which}_len.json', 'w'))
