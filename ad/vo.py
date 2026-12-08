import sys, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro('/home/claude/tts/kokoro-v1.0.onnx', '/home/claude/tts/voices-v1.0.bin')
voice = sys.argv[1] if len(sys.argv) > 1 else 'af_heart'
L = [
 "Screen time fights. Every. Single. Night.",
 "Meet BeeZee, the screen time app kids earn.",
 "Your kids finish their chores, and tap, I did it!",
 "You approve with one tap, from anywhere.",
 "And the minutes go straight into their honey bank.",
 "When time's up, the apps lock again. No nagging needed.",
 "Every good day grows their own little world. A hundred and twenty-eight to explore!",
 "BeeZee. Chores first, screen time after. Try it free.",
]
for i, t in enumerate(L):
    s, sr = k.create(t, voice=voice, speed=1.0, lang='en-us')
    sf.write(f'vo/v{i}.wav', s, sr)
    print(i, round(len(s) / sr, 2))
