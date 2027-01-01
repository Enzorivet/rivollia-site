import test from 'node:test';
import assert from 'node:assert/strict';
import { rentabilite } from '../src/lib/rentabilite.mjs';
test('6 000 € de loyers pour 120 000 € investis = 5 %', () => {
  const r = rentabilite(100000, 12000, 8, 500);
  assert.equal(Math.round(r.cout), 120000);
  assert.equal(Math.round(r.taux * 1000), 5000);
});
test('sans prix ou sans loyer, pas de résultat', () => {
  assert.equal(rentabilite(0, 0, 8, 500), null);
  assert.equal(rentabilite(100000, 0, 8, 0), null);
});
