"""Make the BeeZee ad voiceover with ElevenLabs (eleven_v3, emotion tags, stability 0.0 = most expressive).
Usage: ELEVENLABS_API_KEY=... python3 gen.py OUTDIR [VOICE_ID]
Never prints the key. Standard library only."""
import json, os, sys, urllib.request
key = os.environ['ELEVENLABS_API_KEY']
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
voice = sys.argv[2] if len(sys.argv) > 2 else 'cgSgspJ2msm6clMCkdW9'  # Jessica (premade)
d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lines.json')))
LC = {'en': 'en', 'es': 'es', 'fr': 'fr', 'hi': 'hi', 'ja': 'ja', 'ko': 'ko', 'ru': 'ru', 'zh-Hans': 'zh', 'zh-Hant': 'zh'}
for code, lines in d['lines'].items():
    for i, t in enumerate(lines):
        fn = os.path.join(out, f'{code}_{i}.mp3')
        if os.path.exists(fn): continue
        body = {'text': f"{d['tags'][i]} {t}", 'model_id': 'eleven_v3', 'language_code': LC[code],
                'voice_settings': {'stability': 0.0, 'similarity_boost': 0.75}}
        req = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{voice}?output_format=mp3_44100_128',
              data=json.dumps(body).encode(), headers={'xi-api-key': key, 'Content-Type': 'application/json'})
        try:
            open(fn, 'wb').write(urllib.request.urlopen(req, timeout=120).read()); print('ok', code, i)
        except urllib.error.HTTPError as e:
            print('FAIL', code, i, e.code, e.read()[:300].decode(errors='replace'))
