import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { standingNote, candidateDetail, blockDetail, cellText, cellFill, laneLabel } from '../web/wording.mjs';

const voice = { name: 'voice', probability: 0.713, threshold: 0.45, above_threshold: true };
const bass = { name: 'bass', probability: 0.213, threshold: 0.3, above_threshold: false };

test('voice is a weak hint and never shows a number', () => {
  assert.equal(standingNote('voice'), 'weak hint on full songs');
  for (const text of [candidateDetail(voice), blockDetail('voice', 0.713, 0.45), cellText('voice', 0.713, true), laneLabel('voice', 0.45)]) {
    assert.doesNotMatch(text, /\d/);
  }
  assert.equal(candidateDetail(voice), 'above · uncertain · weak hint on full songs');
  assert.equal(cellText('voice', 0.1, false), 'below · uncertain');
  assert.equal(cellText('voice', null, false), 'not scored');
  assert.equal(cellFill('voice', 0.713, true), 1);
  assert.equal(cellFill('voice', 0.4, false), 0);
});

test('the other instruments keep their score and say accuracy is not established', () => {
  for (const name of ['guitar', 'bass', 'drums']) assert.equal(standingNote(name), 'accuracy on full songs not established');
  assert.equal(candidateDetail(bass), 'score 0.213 · below tuned threshold 0.3 · accuracy on full songs not established');
  assert.equal(cellText('bass', 0.213, false), '0.21 (below)');
  assert.equal(cellText('bass', null, false), 'n/a (below)');
  assert.equal(cellFill('bass', 0.213, false), 0.213);
  assert.equal(laneLabel('bass', 0.3), 'bass · threshold 0.30');
});

test('a block with no score says so', () => {
  assert.equal(blockDetail('bass', undefined, 0.3), 'bass · model score n/a');
  assert.equal(blockDetail('voice', undefined, 0.45), 'voice · not scored');
  assert.equal(blockDetail('voice', 0.2, 0.45), 'voice · below · uncertain');
});

test('no tracked screen text claims the model was never measured on full mixes', () => {
  for (const file of ['web/lanes/instruments.js', 'ohrin/instrument_inference.py', 'README.md', 'docs/model-card.md', 'docs/releases/v0.1.1.md']) {
    assert.doesNotMatch(readFileSync(new URL(`../${file}`, import.meta.url), 'utf8'), /full (commercial )?mixes[^.\n]*not been measured|not on full mixes|no transfer check/i, file);
  }
});
