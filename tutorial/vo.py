"""ElevenLabs voice for the tutorials (voice Jessica, same as the ads).
python3 vo.py kids|parents   -> vo/<which>_<i>.wav and D_<which>.json (scene lengths).
Key: network secret on api.elevenlabs.io or env ELEVENLABS_API_KEY."""
import base64, json, os, subprocess, sys, urllib.request
VOICE = 'cgSgspJ2msm6clMCkdW9'
SET = {'stability': 0.45, 'similarity_boost': 0.8, 'style': 0.35, 'speed': 1.0, 'use_speaker_boost': True}
which = sys.argv[1]
L = json.load(open('lines.json'))[which]
os.makedirs('vo', exist_ok=True)
D = []
for i, t in enumerate(L):
    body = {'text': t, 'model_id': 'eleven_multilingual_v2', 'voice_settings': SET,
            'previous_text': L[i - 1] if i else None, 'next_text': L[i + 1] if i + 1 < len(L) else None}
    h = {'Content-Type': 'application/json'}
    if os.environ.get('ELEVENLABS_API_KEY'): h['xi-api-key'] = os.environ['ELEVENLABS_API_KEY']
    r = urllib.request.urlopen(urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{VOICE}?output_format=mp3_44100_128', json.dumps(body).encode(), h), timeout=120).read()
    open(f'vo/{which}_{i}.mp3', 'wb').write(r)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'vo/{which}_{i}.mp3', '-af', 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse', '-ar', '44100', '-ac', '1', f'vo/{which}_{i}.wav'], check=True)
    d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'vo/{which}_{i}.wav'], capture_output=True, text=True).stdout)
    D.append(d); print(i, round(d, 2), t)
json.dump([round(d, 3) for d in D], open(f'vo/{which}_len.json', 'w'))
