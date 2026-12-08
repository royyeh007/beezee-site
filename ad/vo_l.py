import json, sys, soundfile as sf, numpy as np
from kokoro_onnx import Kokoro
k = Kokoro('/home/claude/tts/kokoro-v1.0.onnx', '/home/claude/tts/voices-v1.0.bin')
D = [3.6, 3.8, 4.4, 3.6, 3.6, 4.8, 5.4, 5.2]
CFG = {'es': ('ef_dora', 'es'), 'fr': ('ff_siwis', 'fr-fr'), 'hi': ('hf_alpha', 'hi'), 'ja': ('jf_alpha', 'ja'),
       'zh-Hans': ('zf_xiaobei', 'zh'), 'zh-Hant': ('zf_xiaobei', 'zh')}
g = {}
def phon(lang, text):
    if lang == 'ja':
        from misaki import ja
        g.setdefault('ja', ja.JAG2P()); r = g['ja'](text.replace('BeeZee', 'ビージー')); return r if isinstance(r, str) else r[0]
    if lang == 'zh':
        from misaki import zh
        g.setdefault('zh', zh.ZHG2P()); r = g['zh'](text.replace('BeeZee', '比兹')); return r if isinstance(r, str) else r[0]
for code in sys.argv[1:]:
    voice, lang = CFG[code]
    lines = json.load(open(f'/home/claude/i18n-out/ad-{code}.json'))['voiceover']
    for i, t in enumerate(lines):
        slot = D[i] - (0.6 if i == 7 else 0.25)
        speed = 1.0
        for _ in range(3):
            if lang in ('ja', 'zh'):
                s, sr = k.create(phon(lang, t), voice=voice, speed=speed, is_phonemes=True)
            else:
                s, sr = k.create(t, voice=voice, speed=speed, lang=lang)
            dur = len(s) / sr
            if dur <= slot or speed >= 1.3: break
            speed = min(1.3, speed * dur / slot * 1.02)
        sf.write(f'/home/claude/ad/vo_l/{code}_{i}.wav', s, sr)
        print(code, i, round(dur, 2), 'slot', round(slot, 2), 'speed', round(speed, 2), 'OVER' if dur > slot else '')
