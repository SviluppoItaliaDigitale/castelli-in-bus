// Prove di www/stati.js e dei testi: node --test prove/stati.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import vm from 'node:vm';
const W = new URL('../www/', import.meta.url), S = vm.runInNewContext(fs.readFileSync(new URL('stati.js', W), 'utf8') + ';STATI');
const L = [['Uno', 'Cotral', 41.7, 12.6], ['Due', 'Cotral', 41.8, 12.6], ['Tre', 'Astral', 41.9, 12.6], ['Roma', 'Centri', 41.9, 12.5], ['Quattro', 'Cotral', 41.6, 12.6]];
const cal = (x = {}) => ({ giorni: ['2027-01-01', '2027-01-04'], fonti: [['Cotral', '2026-12-01', '2027-01-31', '2027-01-01', ['2027-01-04']], ['Astral UdR 4', '2026-12-01', '2026-12-31', '2026-12-30', []], ['Laziomar', '', '', '', []]],
  tipi: [[0, 1], [0, 0], [1, 3], [0, 0, 1, 0]], voci: [0, 1, 1, 1, 2, 1, -1, 1, 3, 1], n: 5, firma: S.firma(L), centri: {}, ...x });
const st = (i, g) => { const c = S.apri(cal(), L); return S.stato(c, c.di[i], g); };
test('corse previste, nessuna corsa, orari non garantiti', () => {
  assert.equal(st(0, '2027-01-01').s, 'previsto'); assert.equal(st(1, '2027-01-01').s, 'nessuna');
  assert.equal(st(2, '2027-01-01').s, 'ignoto');                                  // corse con l'ultimo orario noto: mai «previste»
  assert.equal(st(2, '2027-01-01').fonti[0][3], '2026-12-30'); assert.equal(st(3, '2027-01-01'), null);
});
test('cambiando giorno cambia lo stato', () => {
  assert.equal(st(1, '2027-01-04').s, 'ignoto');                                  // giorno con l'orario incompleto
  assert.equal(st(0, '2027-01-25').s, 'ignoto'); assert.equal(st(1, '2027-01-25').s, 'ignoto');   // giorno non preparato
});
test('due fonti alla stessa fermata: se una non si sa, non si sa', () => assert.equal(st(4, '2027-01-01').s, 'ignoto'));
test('piu\' fermate insieme', () => {
  const p = { s: 'previsto', fonti: [] }, n = { s: 'nessuna', fonti: [] }, i = { s: 'ignoto', fonti: [['X', '', '', '']] };
  assert.equal(S.insieme([n, i, p]).s, 'previsto'); assert.equal(S.insieme([n, i]).s, 'ignoto'); assert.equal(S.insieme([n, null]).s, 'nessuna'); assert.equal(S.insieme([null]), null);
});
test('piu\' fermate insieme: «non si sa» vale anche quando la fonte non e\' nota', () => {
  const p = { s: 'previsto', fonti: [] }, n = { s: 'nessuna', fonti: [] }, i = { s: 'ignoto', fonti: [] }, c = { s: 'ignoto', fonti: [['Cotral', '', '', '']] }, s = (...v) => S.insieme(v).s;
  assert.equal(s(i), 'ignoto'); assert.equal(s(n, i), 'ignoto'); assert.equal(s(i, n, null), 'ignoto'); assert.equal(s(n, n), 'nessuna'); assert.equal(s(p, i), 'previsto'); assert.equal(s(i, p, n), 'previsto');
  assert.equal(S.insieme([i, c, n]).fonti.length, 1); assert.equal(S.insieme([i]).fonti.length, 0);
});
test('sulla mappa si toglie solo una stazione con lo stesso nome', () => {
  assert.ok(S.doppia('roma termini', ['stazione roma termini'])); assert.ok(!S.doppia('reggio emilia av', ['stazione reggio emilia'])); assert.ok(!S.doppia('roma tiburtina', ['stazione roma termini', 'stazione tibur'])); assert.ok(!S.doppia('', ['stazione '])); assert.ok(!S.doppia('orte', []));
});
test('un calendario che non corrisponde o e\' fatto male si rifiuta', () => {
  assert.ok(S.apri(cal(), L));
  for (const x of [{ firma: 1 }, { n: 4 }, { voci: [0, 4] }, { voci: [9, 5] }, { voci: [0, 1.5, 0, 3.5] }, { tipi: [[7, 1], [0, 0], [1, 3], [0, 0]] }, { giorni: ['<b>'] }, { fonti: [['a', 1, 2, 3]] }, { giorni: null }]) assert.equal(S.apri(cal(x), L), null, JSON.stringify(x));
  assert.equal(S.apri(null, L), null); assert.equal(S.apri(cal(), [...L.slice(0, 4), ['Altro', 'Cotral', 41.6, 12.6]]), null);
});
test('le fermate entro un raggio si trovano tutte, anche a due quadratini di distanza', () => {
  for (const la of [36.7, 41.80249, 46.9]) for (const m of [450, 1000 / 1.3]) for (let g = 0; g < 360; g += 5) for (const s of [0, .0013, .0024, .0031]) {
    const y = la + s, x = 12.6 + s, r = g * Math.PI / 180, d = m * .999, q = S.quadri(y + d * Math.cos(r) / 111200, x + d * Math.sin(r) / (111200 * Math.cos(y * Math.PI / 180)), 0)[0];
    assert.ok(S.quadri(y, x, m).includes(q), [la, m, g, s].join());
  }
  assert.ok(S.quadri(41.80249, 12.6, 1000 / 1.3).includes(S.quadri(41.808, 12.6, 0)[0]));
});
test('le sigle di Roma si scrivono come nel file dei luoghi', () => {
  for (const [a, b] of [['POLICLINICO (H)', 'POLICLINICO, ospedale'], ['STAZ.NE MONTE MARIO (FS-FL3)', 'STAZ.NE MONTE MARIO (FS)'], ['CIPRO (MA)', 'CIPRO (metro)'], ['VIA ROMA (HOTEL)', 'VIA ROMA (HOTEL)'], ['PIAZZA VENEZIA', 'PIAZZA VENEZIA']]) assert.equal(S.estesa(a), b);
});
test('i testi degli stati ci sono in tutte le lingue, con gli stessi spazi da riempire', () => {
  const { CHIAVI, TESTI } = vm.runInNewContext(fs.readFileSync(new URL('lingue.js', W), 'utf8') + ';({CHIAVI, TESTI})', { navigator: { languages: ['it'] }, localStorage: { getItem: () => null }, document: { documentElement: {} } });
  const mie = ['Corse previste per {d}', 'Nessuna corsa prevista per {d}', 'Orari non garantiti per {d} – verifica con il gestore', 'Corse previste', 'Nessuna corsa prevista', 'Orari non garantiti'], buchi = s => (s.match(/\{\w\}/g) || []).sort().join();
  for (const m of mie) assert.ok(CHIAVI.includes(m), m);
  for (const [k, v] of Object.entries(TESTI)) { assert.equal(v.length, CHIAVI.length, k); for (const m of mie) { const t = v[CHIAVI.indexOf(m)]; assert.ok(t && t !== m, k + ': ' + m); assert.equal(buchi(t), buchi(m), k); } }
});
