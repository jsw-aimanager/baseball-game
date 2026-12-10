const pitchReadouts = document.getElementById('pitch-readouts');
const pitchRows = new Map(
  Array.from(pitchReadouts.querySelectorAll('[data-pitch-side]'), row => [
    row.dataset.pitchSide,
    { row, speed: row.querySelector('[data-pitch-speed]'), spin: row.querySelector('[data-pitch-spin]') }
  ])
);
function clearReleaseReadouts() {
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
  for (const [key, { row }] of pitchRows) {
    if (key === side) row.setAttribute('aria-current', 'true');
    else row.removeAttribute('aria-current');
  }
}
