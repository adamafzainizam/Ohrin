// How each instrument's model output may be described. Voice is a weak hint, so it shows above or below and no
// number anywhere on screen; for the others, accuracy on full songs is not established. Exported notes keep numbers.
const WEAK_HINT = new Set(['voice']);

export const standingNote = name => (WEAK_HINT.has(name) ? 'weak hint on full songs' : 'accuracy on full songs not established');

const side = above => (above ? 'above' : 'below');
const known = value => typeof value === 'number' && Number.isFinite(value);

export function candidateDetail(c) {
  if (WEAK_HINT.has(c.name)) return `${side(c.above_threshold)} · uncertain · ${standingNote(c.name)}`;
  return `score ${c.probability} · ${side(c.above_threshold)} tuned threshold ${c.threshold} · ${standingNote(c.name)}`;
}

export function blockDetail(name, probability, threshold) {
  if (!WEAK_HINT.has(name)) return `${name} · model score ${known(probability) ? probability.toFixed(2) : 'n/a'}`;
  return `${name} · ${known(probability) ? `${side(probability >= threshold)} · uncertain` : 'not scored'}`;
}

export function cellText(name, probability, above) {
  if (WEAK_HINT.has(name)) return known(probability) ? `${side(above)} · uncertain` : 'not scored';
  return `${known(probability) ? probability.toFixed(2) : 'n/a'} (${side(above)})`;
}

// Bar height, 0 to 1. A height drawn from the score would show the number that the text leaves out.
export function cellFill(name, probability, above) {
  if (WEAK_HINT.has(name)) return above ? 1 : 0;
  return Math.max(0, Math.min(1, probability || 0));
}

export function laneLabel(name, threshold) {
  if (WEAK_HINT.has(name)) return `${name} · weak hint`;
  return threshold === undefined ? name : `${name} · threshold ${Number(threshold).toFixed(2)}`;
}
