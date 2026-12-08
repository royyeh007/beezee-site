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
