import assert from 'node:assert/strict';
import { test } from 'node:test';
import { correspond } from '../src/lib/recherche.mjs';
const b = { lieu: 'Vals-les-Bains 07600', type: 'Appartement', montant: '62000', surface: '97.5', pieces: '3' };
test('ville : sans accents, tirets ni majuscules, ou code postal', () => {
  for (const ville of ['vals les bains', 'VALS', '07600']) assert.ok(correspond(b, { ville }));
  assert.ok(!correspond(b, { ville: 'Aubenas' }));
});
test('prix, surface et pièces', () => {
  assert.ok(correspond(b, { min: '50000', max: '62000', surface: '90', pieces: '3' }));
  for (const c of [{ max: '61999' }, { min: '62001' }, { surface: '98' }, { pieces: '4' }, { type: 'Maison' }]) assert.ok(!correspond(b, c));
});
test('un bien sans prix est écarté si un budget est demandé', () => {
  assert.ok(correspond({ ...b, montant: '' }, {}));
  assert.ok(!correspond({ ...b, montant: '' }, { max: '100000' }));
  assert.ok(!correspond({ ...b, montant: '' }, { min: '1' }));
});
test('avec ou sans travaux', () => {
  assert.ok(correspond({ ...b, travaux: 'avec' }, { travaux: 'avec' }));
  assert.ok(!correspond({ ...b, travaux: 'avec' }, { travaux: 'sans' }));
  assert.ok(!correspond({ ...b, travaux: '' }, { travaux: 'sans' }));
  assert.ok(correspond({ ...b, travaux: '' }, {}));
});
test('meublé ou non', () => {
  assert.ok(correspond({ ...b, meuble: 'oui' }, { meuble: 'oui' }));
  assert.ok(!correspond({ ...b, meuble: 'non' }, { meuble: 'oui' }));
  assert.ok(!correspond({ ...b, meuble: '' }, { meuble: 'non' }));
});
