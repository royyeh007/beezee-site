"""Fill the sprite and scene lengths into tut.html -> tut_built_<which>.html.
Scene length = voice + a short pause, never shorter than the animation needs."""
import json, re, sys
which = sys.argv[1]
MIN = {'kids': [3.6, 3.6, 3.6, 4.0, 4.4, 5.6, 3.6], 'parents': [3.6, 4.4, 4.6, 4.6, 4.4, 7.0, 3.8]}[which]
L = json.load(open(f'vo/{which}_len.json'))
D = [round(max(m, l + 0.35 + (1.2 if i == len(L) - 1 else 0.7)), 2) for i, (m, l) in enumerate(zip(MIN, L))]
spr = re.search(r'<svg[^>]*style="display:\s*none"[^>]*>.*?</svg>', open('../public/index.html').read(), re.S).group(0)
h = open('tut.html').read().replace('<!--SPRITE-->', spr)
h = h.replace('<script src="assets/worlds/worlds.js"></script>', f'<script>window.VIDEO={json.dumps(which)};window.D={json.dumps(D)};</script>\n<script src="assets/worlds/worlds.js"></script>')
open(f'tut_built_{which}.html', 'w').write(h)
json.dump(D, open(f'vo/{which}_D.json', 'w'))
print(which, D, round(sum(D), 1))
