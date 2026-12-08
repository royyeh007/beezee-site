import json, sys, re
sys.path.insert(0, '/home/claude/beezee-site'); import i18n
ES = {'combFull': '¡Panal lleno!', 'newThing': 'Algo nuevo en tu mundo', 'worldComplete': '¡Mundo completo!', 'chip_one': '{{count}} día de miel',
      'chip_other': '{{count}} días de miel', 'weekOf': 'Semana {{n}} de 4', 'todayEmptyLittle': 'Haz tus tareas para llenar una celda'}
names = json.load(open('/home/claude/beezee-site/content/i18n/worldnames.json'))
src = open('ad.html').read()
spr = open('sprite.html').read()
for code in sys.argv[1:]:
    tab = json.load(open(f'/home/claude/i18n-out/ad-{code}.json'))['on_screen']
    miss = set()
    h = i18n.translate(src, tab, miss)
    h = h.replace('+10 min<', '+10 ' + tab.get('min', 'min') + '<')
    if code == 'es':
        at = ES
    else:
        hz = json.load(open(f'/mnt/user-data/uploads/beezee/src/i18n/locales/{code}.json'))['honey']
        at = {k: hz[k] for k in ['combFull', 'newThing', 'worldComplete', 'chip_one', 'chip_other', 'chip_few', 'chip_many', 'weekOf', 'todayEmptyLittle'] if hz.get(k)}
    at['lang'] = code
    inj = f'<script>window.AD_T={json.dumps(at, ensure_ascii=False)};window.AD_NAMES={json.dumps(names[code], ensure_ascii=False)};</script>\n'
    h = h.replace('<script src="assets/worlds/worlds.js"></script>', inj + '<script src="assets/worlds/worlds.js"></script>')
    h = h.replace('<html>', f'<html lang="{code}">', 1)
    open(f'ad_{code}.html', 'w').write(h.replace('<!--SPRITE-->', spr))
    print(code, 'missing', miss)
