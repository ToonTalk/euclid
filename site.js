// The two parts of a film under its picture, and the way from a trailer to the whole film.
const play = v => v.play().catch(() => {});          // a play that is stopped again at once is no error
for (const bar of document.querySelectorAll('.parts')) {
  const film = document.getElementById(bar.dataset.for), parts = [...bar.querySelectorAll('button')];
  const show = () => parts.forEach(b => { const a = +b.dataset.from, z = +b.dataset.to; b.style.setProperty('--at', 100 * Math.min(1, Math.max(0, (film.currentTime - a) / (z - a))) + '%'); });
  film.addEventListener('timeupdate', show); film.addEventListener('seeking', show);
  parts.forEach(b => b.addEventListener('click', () => { film.currentTime = +b.dataset.from + (+b.dataset.from ? 0.02 : 0); play(film); }));
}
// only one video plays at a time
const videos = [...document.querySelectorAll('video')];
videos.forEach(v => v.addEventListener('play', () => videos.forEach(o => { if (o !== v) o.pause(); })));
for (const over of document.querySelectorAll('.over')) {
  const v = document.getElementById(over.dataset.for);
  v.addEventListener('ended', () => { if (document.fullscreenElement) document.exitFullscreen(); over.hidden = false; const go = over.querySelector('.go'); go.focus({ preventScroll: true }); });
  v.addEventListener('play', () => { over.hidden = true; });
  over.querySelector('.again').addEventListener('click', () => { v.currentTime = 0; play(v); });
}
for (const a of document.querySelectorAll('a.go[href="#film"]')) a.addEventListener('click', e => {
  e.preventDefault(); const film = document.getElementById('film');
  document.querySelectorAll('.over').forEach(o => { o.hidden = true; });
  film.scrollIntoView({ block: 'center' }); film.focus({ preventScroll: true }); play(film);
});
// …/pebble/?t=214#film opens the film at that second, ready to be played
const from = +new URLSearchParams(location.search).get('t'), whole = document.getElementById('film');
if (whole && from > 0) {
  const there = () => { if (from < whole.duration) whole.currentTime = from; whole.scrollIntoView({ block: 'center' }); };
  if (whole.readyState > 0) there(); else whole.addEventListener('loadedmetadata', there, { once: true });
}
