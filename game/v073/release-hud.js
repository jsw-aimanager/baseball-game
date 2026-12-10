const pitchReadouts = document.getElementById('pitch-readouts');
const pitchRows = new Map(
  Array.from(pitchReadouts.querySelectorAll('[data-pitch-side]'), row => [
    row.dataset.pitchSide,
    { row, speed: row.querySelector('[data-pitch-speed]'), spin: row.querySelector('[data-pitch-spin]') }
  ])
);
const releaseCallout = document.getElementById('release-callout');
const releaseSide = document.getElementById('release-side');
const releaseSpeed = document.getElementById('release-speed');
const releaseSpin = document.getElementById('release-spin');
let releaseTimer;
function clearReleaseReadouts() {
  clearTimeout(releaseTimer);
  releaseCallout.hidden = true;
  for (const { row, speed, spin } of pitchRows.values()) {
    speed.textContent = '—';
    spin.textContent = '—';
    row.removeAttribute('aria-current');
  }
}
function showReleaseReadout({ side, v, w }) {
  const entry = pitchRows.get(side);
  if (!entry) return;
  entry.speed.textContent = (Math.hypot(...v) * 3.6).toFixed(1);
  entry.spin.textContent = Math.round(Math.hypot(...w) * 60 / (2 * Math.PI)).toString();
  releaseSide.textContent = side === 'player' ? '내 송구' : '상대 송구';
  releaseSpeed.textContent = entry.speed.textContent;
  releaseSpin.textContent = entry.spin.textContent;
  releaseCallout.hidden = false;
  clearTimeout(releaseTimer);
  releaseTimer = setTimeout(() => { releaseCallout.hidden = true; }, 1600);
  for (const [key, { row }] of pitchRows) {
    if (key === side) row.setAttribute('aria-current', 'true');
    else row.removeAttribute('aria-current');
  }
}
