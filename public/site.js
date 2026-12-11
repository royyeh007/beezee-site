// The awake / asleep switch on the ticket demo.
document.addEventListener('DOMContentLoaded', () => {
  const t = document.getElementById('demo-ticket');
  const buttons = document.querySelectorAll('.switch button');
  if (!t) return;
  const set = (state) => {
    t.classList.toggle('asleep', state === 'asleep');
    buttons.forEach((b) => b.classList.toggle('on', b.dataset.state === state));
  };
  buttons.forEach((b) => b.addEventListener('click', () => { set(b.dataset.state); clearInterval(auto); }));
  let state = 'awake';
  const auto = setInterval(() => { state = state === 'awake' ? 'asleep' : 'awake'; set(state); }, 3500);
});

// The ad at the top. Phones only autoplay muted video, so it starts muted
// (muted + playsinline are in the HTML). "Sound on" (or a tap on the video)
// plays it from the start with sound. If autoplay is blocked (Low Power Mode),
// the same button starts it.
document.addEventListener('DOMContentLoaded', () => {
  const v = document.getElementById('ad');
  const b = document.getElementById('ad-sound');
  if (!v || !b) return;
  let withSound = false;
  const start = () => {
    withSound = true; v.muted = false; v.loop = false; v.controls = true; v.currentTime = 0;
    b.hidden = true;
    v.play().catch(() => { v.muted = true; v.play().catch(() => {}); });
  };
  b.addEventListener('click', (e) => { e.stopPropagation(); start(); });
  v.addEventListener('click', () => { if (!withSound) start(); });
  v.addEventListener('ended', () => { b.querySelector('span').textContent = (window.BZ_T || {})['Replay'] || 'Replay'; b.hidden = false; withSound = false; });
  v.muted = true;
  const p = v.play();
  if (p) p.catch(() => {});
});

// The world demo: cells fill day by day, each full comb grows the world, then Zee flies on.
document.addEventListener('DOMContentLoaded', () => {
  const box = document.getElementById('w-scenes');
  if (!box) return;
  const s = document.createElement('script');
  s.src = 'worlds/worlds.js';
  s.onload = () => start(window.BZ_WORLDS);
  document.body.appendChild(s);

  function start({ demo, tour }) {
    const T = window.BZ_T || {};
    const N = window.BZ_NAMES || { world: {}, stage: {} };
    const t = (k, v = {}) => (T[k] || k).replace(/{{(\w+)}}/g, (_, x) => v[x]);
    const wName = (w) => N.world[w.wk] || w.world;
    const sName = (w) => N.stage[`${w.wk}.${w.sk}`] || w.stage;
    const track = document.getElementById('w-track');
    const card = (w) => `<div class="w-card"><img loading="lazy" src="worlds/s${w.i}.svg" alt="${wName(w)}"><b>${wName(w)}</b><small>${t('World {{n}}', { n: w.worldNo })}</small></div>`;
    track.innerHTML = tour.map(card).join('') + tour.map(card).join('');

    box.innerHTML = demo.map((d) => `<img src="worlds/s${d.i}.svg" alt="">`).join('');
    const imgs = box.querySelectorAll('img');
    const comb = document.getElementById('w-comb');
    const place = document.getElementById('w-place');
    const week = document.getElementById('w-week');
    const msg = document.getElementById('w-msg');
    const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const next = wName(demo[4]);

    // Steps: for each of the meadow's 4 stages, days 0..7, then the next world.
    let st = 0, day = 0;
    const show = () => {
      const d = demo[st];
      imgs.forEach((im, i) => im.classList.toggle('on', i === st));
      place.textContent = `${wName(d)} · ${sName(d)}`;
      week.textContent = st < 4 ? t('Week {{n}} of 4', { n: st + 1 }) : t('World {{n}}', { n: 2 });
      comb.innerHTML = d.combs[day];
      msg.classList.remove('big');
      if (st === 4) { msg.textContent = t('Welcome to the {{world}}!', { world: next }); msg.classList.add('big'); }
      else if (day === 7) { msg.textContent = st === 3 ? t('World complete! Fly to the {{world}}', { world: next }) : t('A full comb! Something new grew'); msg.classList.add('big'); comb.classList.remove('pop'); void comb.offsetWidth; comb.classList.add('pop'); }
      else if (day === 0) msg.textContent = t('Do your tasks to fill a cell');
      else msg.textContent = day === 1 ? t('1 honey day this week') : t('{{n}} honey days this week', { n: day });
    };
    const tick = () => {
      if (st === 4) { st = 0; day = 0; }
      else if (day < 7) day++;
      else { st++; day = 0; }
      show();
      setTimeout(tick, day === 7 || st === 4 ? 2200 : 700);
    };
    show();
    if (!reduce) {
      const io = new IntersectionObserver((e) => { if (e[0].isIntersecting) { io.disconnect(); setTimeout(tick, 600); } });
      io.observe(box);
    } else { st = 3; day = 7; show(); }
  }
});

// Remember a language picked by hand, so the browser language no longer redirects.
document.addEventListener('click', (e) => {
  const a = e.target.closest && e.target.closest('.lang-menu a');
  if (a) try { localStorage.setItem('bz-lang', a.dataset.lang); } catch (_) {}
});

// Tutorial links open the video in the page's language.
document.addEventListener('DOMContentLoaded', () => {
  const lang = document.documentElement.lang || 'en';
  document.querySelectorAll('a[data-tut]').forEach((a) => { a.href = 'tutorial.html?for=' + a.dataset.tut + '&lang=' + encodeURIComponent(lang); });
});
