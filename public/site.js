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

// The ad at the top: tries to play with sound; where the browser blocks that,
// it plays muted with a small "Sound on" button in the corner that restarts it with sound.
document.addEventListener('DOMContentLoaded', () => {
  const v = document.getElementById('ad');
  const b = document.getElementById('ad-sound');
  if (!v || !b) return;
  const withSound = () => {
    v.muted = false; v.loop = false; v.controls = true; b.hidden = true;
  };
  const muted = () => {
    v.muted = true; v.loop = true; v.controls = false; b.hidden = false;
    v.play().catch(() => {});
  };
  v.muted = false;
  v.play().then(withSound).catch(muted);
  b.addEventListener('click', () => { withSound(); v.currentTime = 0; v.play(); });
  v.addEventListener('ended', () => { if (!v.muted) { b.querySelector('span').textContent = 'Replay'; b.hidden = false; } });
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
    const track = document.getElementById('w-track');
    const card = (w) => `<div class="w-card"><img loading="lazy" src="worlds/s${w.i}.svg" alt="${w.world}: ${w.stage}"><b>${w.world}</b><small>World ${w.worldNo}</small></div>`;
    track.innerHTML = tour.map(card).join('') + tour.map(card).join('');

    box.innerHTML = demo.map((d) => `<img src="worlds/s${d.i}.svg" alt="">`).join('');
    const imgs = box.querySelectorAll('img');
    const comb = document.getElementById('w-comb');
    const place = document.getElementById('w-place');
    const week = document.getElementById('w-week');
    const msg = document.getElementById('w-msg');
    const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

    // Steps: for each of the meadow's 4 stages, days 0..7, then the next world.
    let st = 0, day = 0;
    const show = () => {
      const d = demo[st];
      imgs.forEach((im, i) => im.classList.toggle('on', i === st));
      place.textContent = `${d.world} · ${d.stage}`;
      week.textContent = st < 4 ? `Week ${st + 1} of 4` : 'World 2';
      comb.innerHTML = d.combs[day];
      msg.classList.remove('big');
      if (st === 4) { msg.textContent = 'Welcome to the Pond!'; msg.classList.add('big'); }
      else if (day === 7) { msg.textContent = st === 3 ? 'World complete! Fly to the Pond' : 'A full comb! Something new grew'; msg.classList.add('big'); comb.classList.remove('pop'); void comb.offsetWidth; comb.classList.add('pop'); }
      else if (day === 0) msg.textContent = 'Do your tasks to fill a cell';
      else msg.textContent = `${day} honey day${day > 1 ? 's' : ''} this week`;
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
