/* Stato di una fermata in un giorno. Tre casi, mai confusi fra loro:
   - 'previsto': l'orario della fonte copre quel giorno e alla fermata passa almeno una corsa;
   - 'nessuna': l'orario della fonte copre quel giorno e alla fermata non passa niente;
   - 'ignoto': l'orario per quel giorno manca, e' finito o non e' ancora partito. Non si sa: non vuol dire che non passa niente.
   I dati li scrive strumenti/fermate.py (dati/calendari.json e dati/ZONA-calendari.json), una voce per ogni riga del file dei luoghi, nello stesso ordine.
   Qui ci sono solo conti, senza pagina e senza rete: si provano da soli (prove/stati.test.mjs). */
const STATI = (() => {
  const eG = x => typeof x === 'string' && (x === '' || /^\d{4}-\d\d-\d\d$/.test(x)), intero = Number.isInteger;
  // impronta dell'elenco dei luoghi, uguale a firma() di fermate.py
  const firma = l => { let h = 7; for (const x of l) h = (h * 31 + String(x?.[0] ?? '').length + Math.floor(Math.abs(+x?.[2] || 0) * 1000)) % 1000003; return h; };
  /* Calendario pronto per l'uso, o null se il file e' fatto male o non corrisponde all'elenco dei luoghi (pubblicazioni di notti diverse):
     senza calendario l'app non dice nessuno stato, invece di dire quello di un'altra fermata */
  function apri(c, luoghi) {
    if (!c || !Array.isArray(luoghi) || ![c.giorni, c.fonti, c.tipi, c.voci].every(Array.isArray) || c.n !== luoghi.length || c.firma !== firma(luoghi)) return null;
    if (!c.giorni.every(g => g && eG(g)) || !c.fonti.every(f => Array.isArray(f) && typeof f[0] === 'string' && f.length > 3 && f.slice(1, 4).every(eG) && (f[4] === undefined || Array.isArray(f[4]) && f[4].every(eG)))) return null;
    if (!c.tipi.every(t => Array.isArray(t) && t.length > 1 && t.length % 2 === 0 && t.every((x, i) => intero(x) && x >= 0 && (i % 2 || x < c.fonti.length)))) return null;
    const di = new Int32Array(c.n).fill(-1); let i = 0;
    for (let k = 0; k < c.voci.length; k += 2) { const t = c.voci[k], n = c.voci[k + 1]; if (!intero(t) || t >= c.tipi.length || !(intero(n) && n > 0) || i + n > c.n) return null; di.fill(t, i, i += n); }
    return i === c.n ? { giorni: c.giorni, fonti: c.fonti, tipi: c.tipi, di, centri: c.centri && typeof c.centri === 'object' ? c.centri : {} } : null;
  }
  const copre = (f, g) => !!f[1] && !!f[2] && f[1] <= g && g <= f[2];
  // f[4]: i giorni in cui l'orario c'e' ma e' quasi vuoto. Una corsa che c'e' vale; se non ce n'e' nessuna, non si sa
  /* Stato di una voce nel giorno g: { s, fonti } con le fonti che non coprono il giorno (solo per 'ignoto').
     Un giorno che l'app non ha preparato e' sempre 'ignoto', anche se la fonte lo coprirebbe: quegli orari qui non ci sono */
  function stato(cal, tipo, g) {
    const t = cal?.tipi[tipo]; if (!t) return null;
    const b = cal.giorni.indexOf(g), fuori = []; let si = false;
    for (let k = 0; k < t.length; k += 2) { const f = cal.fonti[t[k]]; if (b < 0 || !copre(f, g)) fuori.push(f); else if (t[k + 1] >> b & 1) si = true; else if (f[4]?.includes(g)) fuori.push(f); }
    return si ? { s: 'previsto', fonti: [] } : fuori.length ? { s: 'ignoto', fonti: fuori } : { s: 'nessuna', fonti: [] };
  }
  /* Piu' fermate insieme (il centro di un paese): basta una corsa certa; se non c'e' e di qualcuna non si sa, non si sa */
  function insieme(v) {
    v = v.filter(Boolean); if (!v.length) return null;
    if (v.some(x => x.s === 'previsto')) return { s: 'previsto', fonti: [] };
    const fonti = [...new Map(v.flatMap(x => x.fonti).map(f => [f[0], f])).values()];
    return v.some(x => x.s === 'ignoto') ? { s: 'ignoto', fonti } : { s: 'nessuna', fonti: [] };   // conta lo stato, non le fonti: possono non essere note
  }
  /* I quadratini (circa mezzo chilometro) che coprono tutto il cerchio di m metri attorno a un punto: quanti guardarne dipende dal raggio */
  function quadri(la, lo, m) {
    const y = Math.round(la * 200), x = Math.round(lo * 150), a = Math.ceil(m / 111200 * 200), b = Math.ceil(m / (111200 * Math.cos(la * Math.PI / 180)) * 150), v = [];
    for (let i = -a; i <= a; i++) for (let j = -b; j <= b; j++) v.push((y + i) + ',' + (x + j));
    return v;
  }
  /* Una stazione e' il doppione di una di quelle vicine solo se ha lo stesso nome, tolta la parola «stazione» davanti (nomi gia' in minuscolo e senza accenti) */
  const senzaStaz = n => n.replace(/^stazione (di )?/, ''), doppia = (n, vicine) => !!n && vicine.some(x => senzaStaz(x) === senzaStaz(n));
  /* Le sigle in fondo ai nomi di Roma, scritte per esteso come nel file dei luoghi (bello, in luoghi.py) */
  const estesa = n => n.replace(/\s*\((H|FS|M[A-C])[^)]*\)$/, (m, a) => a === 'H' ? (/\(H\)$/.test(m) ? ', ospedale' : m) : a === 'FS' ? ' (FS)' : ' (metro)');
  return { firma, apri, stato, insieme, quadri, doppia, estesa };
})();
