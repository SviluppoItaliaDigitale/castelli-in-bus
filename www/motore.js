/* Calcolo dei percorsi fuori dallo schermo principale. Motore: minotor 13.0.5 (MIT, Aubry Cholleton e collaboratori). */
importScripts('vendor/minotor.umd.js');
const { Router, RangeQuery, Query, StopsIndex, Timetable } = minotor;
let giorno = null, orari = null, fermate = null, router = null, zona = '';

let base = '', remoto = '';
// quando e' stato pubblicato un file. Si guarda solo per i file che arrivano dal sito dell'app (GitHub Pages), dove i file di una stessa
// pubblicazione portano tutti la stessa ora; per i file dentro l'app o dentro Claude non c'e' un'ora da confrontare, e vale 0
let guardaEta = true;
const eta = r => guardaEta && Date.parse(r.headers.get('x-pubblicato') || '') || 0;
// una richiesta che non resta appesa: ms per cominciare a rispondere. Poi non c'e' un tempo massimo per finire (con poco campo un file
// grosso vuole minuti, e buttarlo via a meta' vorrebbe dire non riuscirci mai), ma se per 40 secondi non arriva piu' nulla si lascia perdere.
// Torna la risposta gia' scaricata tutta
const FERMO = 40000;
async function scarica(u, modo, ms) {
  const ctl = new AbortController(); let t = setTimeout(() => ctl.abort(), ms);
  try {
    const r = await fetch(u, { cache: modo, signal: ctl.signal }); if (!r.ok) throw new Error('dati');
    const h = {}, lm = r.headers.get('last-modified'); if (r.headers.get('content-type')) h['content-type'] = r.headers.get('content-type');
    if (lm && /(^|\.)github\.io$/.test(new URL(u, self.location.href).hostname)) h['x-pubblicato'] = lm;
    const fermo = () => { clearTimeout(t); t = setTimeout(() => ctl.abort(), FERMO); }; fermo();
    if (!r.body?.getReader) return new Response(await r.arrayBuffer(), { headers: h });
    const pezzi = [], lettore = r.body.getReader();
    for (;;) { const { done, value } = await lettore.read(); if (done) break; pezzi.push(value); fermo(); }
    return new Response(new Blob(pezzi), { headers: h });
  } finally { clearTimeout(t); }
}
// i file scaricati dalla rete restano sul telefono per l'uso senza connessione; quelli dei giorni passati si cancellano.
// Se sul telefono c'e' gia' una copia la rete ha pochi secondi per rispondere, poi vale la copia. fresco: si vuole per forza il file di adesso
async function rete(b, f, fresco) {
  const u = b + f; let c = null, v = null; try { c = await caches.open('orari'); if (!fresco) v = await c.match(u); } catch {}
  try {
    const r = await scarica(u, fresco ? 'reload' : 'no-cache', v ? 8000 : 25000);
    if (c) try { await c.put(u, r.clone()); const oggi = new Date().toISOString().slice(0, 10); for (const k of await c.keys()) { const d = /o-(\d{4}-\d\d-\d\d)\.bin/.exec(k.url)?.[1]; if (d && d < oggi) c.delete(k); } } catch {}
    return r;
  } catch (e) { if (v) return v; throw e; }
}
// dentro l'app c'e' solo il Lazio: gli orari delle altre zone d'Italia si scaricano la prima volta che servono
async function prendi(f, fresco) {
  if (base) return rete(base, f, fresco);
  const r = await scarica(f, fresco ? 'reload' : 'default', 25000).catch(() => null); if (r || !remoto) return r || Promise.reject(new Error('dati'));
  return rete(remoto, f, fresco);
}
const apri = async r => new Uint8Array(await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
// un pacchetto di orari per zona: '' e' il Lazio con treni, bus a lunga percorrenza e navi d'Italia; le altre zone aggiungono i loro mezzi locali
const PACCHI = new Map();
// in memoria restano il Lazio e l'ultima zona usata (due se il telefono ha abbastanza memoria)
const MAXZ = (self.navigator?.deviceMemory || 2) >= 4 ? 2 : 1;
// Fermate e orari devono venire dalla stessa pubblicazione: i numeri delle fermate cambiano da una notte all'altra, e con un file
// di ieri e uno di oggi i nomi delle fermate sarebbero sbagliati. Se le ore di pubblicazione non coincidono (un file rimasto sul telefono
// da una notte prima) si riscaricano tutti e due adesso, uno dopo l'altro: quelli vanno d'accordo. Se non si riesce (senza rete), errore:
// meglio dire «non riesco a leggere gli orari» che mostrare fermate sbagliate
const stessa = (a, b) => !a || !b || Math.abs(a - b) < 6e5;
async function carica(g, z = '') {
  // giorno e zona finiscono nel nome dei file: devono essere una data e una sigla, nient'altro
  if (!/^\d{4}-\d\d-\d\d$/.test(g) || !/^[a-z]{0,3}$/.test(z)) throw new Error('dati');
  let p = PACCHI.get(z);
  if (!p || p.giorno !== g) {
    const pre = z ? z + '-' : '', nf = 'dati/' + pre + 'fermate.bin', no = 'dati/' + pre + 'o-' + g + '.bin';
    let ro = await prendi(no), f = p?.fermate, ef = p?.eta || 0;
    if (!f || !stessa(ef, eta(ro))) {
      let rf = await prendi(nf);
      if (!stessa(eta(rf), eta(ro))) { rf = await prendi(nf, true); ro = await prendi(no, true); if (!stessa(eta(rf), eta(ro))) guardaEta = false; }   // ore diverse anche appena scaricati: quell'ora non dice piu' nulla, non la si guarda piu'
      f = StopsIndex.fromData(await apri(rf)); ef = eta(rf);
    }
    const o = Timetable.fromData(await apri(ro));
    p = { giorno: g, fermate: f, eta: ef, orari: o, router: new Router(o, f) };
  }
  PACCHI.delete(z); if (z) { const altre = [...PACCHI.keys()].filter(k => k); while (altre.length >= MAXZ) PACCHI.delete(altre.shift()); }
  // da qui in poi niente attese: chi ha chiesto il pacchetto lo usa subito, prima che un'altra richiesta ne carichi un altro
  PACCHI.set(z, p); ({ orari, fermate, router } = p); giorno = g + z; zona = z;
}
// se gli orari di una zona non si riescono a leggere restano treni, bus a lunga percorrenza e navi del pacchetto principale:
// chi chiama confronta la zona tornata con quella chiesta e lo dice a chi usa l'app
async function caricaZ(g, z) { try { await carica(g, z); return z; } catch (e) { if (!z) throw e; await carica(g, ''); return ''; } }
const metri = (a, b, c, d) => { const r = Math.PI / 180, x = (d - b) * r * Math.cos((a + c) / 2 * r), y = (c - a) * r; return Math.hypot(x, y) * 6371000; };
const passi = m => Math.max(1, Math.round(m * 1.3 / 75));
// a una fermata si puo' salire o scendere? (1 = no: fermate di sola discesa o di sola salita, tipiche dei treni a lunga percorrenza)
const sale = (r, i, t) => r.pickUpTypeFrom(i, t) !== 1, scende = (r, i, t) => r.dropOffTypeAt(i, t) !== 1;
// minuti liberi a ogni cambio, tolto il cammino fra le due fermate: [minuti, tipo del mezzo su cui si sale]
function margini(T) { const v = []; for (let k = 1; k < T.length; k++) if (T[k].bus) { let j = k - 1, piedi = 0; while (j >= 0 && !T[j].bus) { piedi += T[j].taxi ? 0 : T[j].min || 0; j--; } if (j >= 0) v.push([T[k].p - T[j].r - piedi, T[k].tipo]); } return v; }
// giro lungo: i mezzi fanno piu' di quattro volte la distanza in linea d'aria e almeno 25 km in piu' -> [km percorsi, km in linea d'aria]
function giro(T, da, a) { const d = metri(da[2], da[3], a[2], a[3]), p = T.reduce((n, t) => n + (t.bus ? t.m * 1.1 : 0), 0); return p > 4 * Math.max(d, 4000) && p - d > 25000 ? [Math.round(p / 1000), Math.max(1, Math.round(d / 1000))] : null; }

// fermate attraversate da una corsa tra salita e discesa, con gli orari
function intermedie(l) {
  for (const r of orari.routesPassingThrough(l.from.id)) {
    if (orari.getServiceRouteInfo(r).name !== l.route.name) continue;
    for (const i of r.stopRouteIndices(l.from.id)) for (let j = i + 1; j < r.getNbStops(); j++) if (r.stopId(j) === l.to.id)
      for (let t = 0; t < r.getNbTrips(); t++) if (r.departureFrom(i, t) === l.departureTime && r.arrivalAt(j, t) === l.arrivalTime)
      { const v = Array.from({ length: j - i - 1 }, (_, k) => { const s = fermate.findStopById(r.stopId(i + 1 + k)); return [s.name, r.departureFrom(i + 1 + k, t), s.lat, s.lon]; }); v.m = 0; for (let k = i; k < j; k++) { const x = fermate.findStopById(r.stopId(k)), y = fermate.findStopById(r.stopId(k + 1)); v.m += metri(x.lat, x.lon, y.lat, y.lon); } return v; }
  }
  return [];
}
const nomeF = id => fermate.findStopById(id).name;
let indice = null, indiceG = null;
function perLinea() {
  if (indiceG === giorno) return indice;
  indice = new Map(); indiceG = giorno;
  for (let i = 0, r; (r = orari.getRoute(i)); i++) { const x = orari.getServiceRouteInfo(r); let v = indice.get(x.name); if (!v) indice.set(x.name, v = { nome: x.name, tipo: x.type - 1, r: [], corse: 0 }); v.r.push(r); v.corse += r.getNbTrips(); }
  return indice;
}
const linee = () => [...perLinea().values()].filter(v => v.corse).map(v => ({ nome: v.nome, tipo: v.tipo, corse: v.corse }));
function linea(nome) {
  const m = new Map();
  for (const r of perLinea().get(nome)?.r || []) {
    const f = Array.from({ length: r.getNbStops() }, (_, i) => r.stopId(i)), k = f.join(); let v = m.get(k);
    if (!v) m.set(k, v = { fermate: f.map(nomeF), punti: f.map(x => { const y = fermate.findStopById(x); return [y.lat, y.lon]; }), corse: [] });
    // a ogni fermata l'ora in cui il mezzo riparte (un treno puo' restare fermo alcuni minuti), all'ultima quella in cui arriva
    for (let t = 0; t < r.getNbTrips(); t++) v.corse.push(f.map((_, i) => i < f.length - 1 ? r.departureFrom(i, t) : r.arrivalAt(i, t)));
  }
  return [...m.values()].map(v => ({ ...v, corse: v.corse.sort((a, b) => a[0] - b[0]) })).sort((a, b) => b.corse.length - a.corse.length);
}
// fermate piu' vicine a un punto: per ogni linea e direzione la fermata piu' comoda e le prossime tre partenze
function vicino({ da, min }) {
  const vis = new Map();
  for (const s of fermate.findStopsByLocation(da[2], da[3], 120, 1)) {
    const d = metri(s.lat, s.lon, da[2], da[3]);
    for (const r of orari.routesPassingThrough(s.id)) for (const i of r.stopRouteIndices(s.id)) {
      if (i === r.getNbStops() - 1) continue;
      const x = orari.getServiceRouteInfo(r), verso = nomeF(r.stopId(r.getNbStops() - 1)), k = x.name + '>' + verso, v = vis.get(k);
      if (v && v.id !== s.id && v.d <= d) continue;
      const w = v && v.id === s.id ? v : { id: s.id, nome: x.name, tipo: x.type - 1, verso, fermata: s.name, p: [s.lat, s.lon], d, ore: [] }; if (w !== v) vis.set(k, w);
      for (let t = 0; t < r.getNbTrips(); t++) { const o = r.departureFrom(i, t); if (o >= min + passi(d) - 1 && sale(r, i, t)) w.ore.push(o); }
    }
  }
  return [...vis.values()].map(v => ({ ...v, d: Math.round(v.d * 1.3), piedi: passi(v.d), ore: [...new Set(v.ore)].sort((a, b) => a - b).slice(0, 3) })).filter(v => v.ore.length).sort((a, b) => a.d - b.d || a.ore[0] - b.ore[0]).slice(0, 40);
}

// tabellone di una stazione: i treni che partono e che arrivano dalle fermate dei treni entro 400 metri, in ordine di orario
function stazione({ da, min }) {
  const P = new Map(), A = new Map();
  for (const s of fermate.findStopsByLocation(da[2], da[3], 30, .4)) for (const r of orari.routesPassingThrough(s.id)) {
    const x = orari.getServiceRouteInfo(r); if (x.type - 1 !== 2) continue;
    const n = r.getNbStops(), verso = nomeF(r.stopId(n - 1)), viene = nomeF(r.stopId(0));
    for (const i of r.stopRouteIndices(s.id)) for (let t = 0; t < r.getNbTrips(); t++) {
      if (i < n - 1 && sale(r, i, t)) { const o = r.departureFrom(i, t); if (o >= min) P.set(o + x.name + verso, { o, nome: x.name, tipo: 2, capo: verso, altra: r.arrivalAt(n - 1, t), fermata: s.name }); }
      if (i > 0 && scende(r, i, t)) { const o = r.arrivalAt(i, t); if (o >= min) A.set(o + x.name + viene, { o, nome: x.name, tipo: 2, capo: viene, altra: r.departureFrom(0, t), fermata: s.name }); }
    }
  }
  const ord = m => [...m.values()].sort((a, b) => a.o - b.o).slice(0, 40);
  return { partenze: ord(P), arrivi: ord(A) };
}
function pulisci(route) {
  const t = [];
  for (const l of route.legs) {
    const via = l.route ? intermedie(l) : null;
    if (l.route) {
      const [ente, n, area, udr] = l.route.name.split('|');
      t.push({ bus: 1, ente, n, area, udr, z: zona, tipo: l.route.type - 1, da: l.from.name, a: l.to.name, via, m: via.m ?? metri(l.from.lat, l.from.lon, l.to.lat, l.to.lon), p: l.departureTime, r: l.arrivalTime, fa: [l.from.lat, l.from.lon], fb: [l.to.lat, l.to.lon] });
    } else t.push({ min: l.duration ?? l.minTransferTime ?? 0, a: l.to.name });
  }
  return t;
}
// mezzo scelto per il primo tratto
const LUNGHI = ['FlixBus', 'BlaBlaCar Bus'];
const PRIMO = { treno: (e, t) => t === 2 || e === 'Trenitalia', metro: (e, t) => t === 1, tram: (e, t) => t === 0, cotral: (e, t) => e === 'Cotral' && t === 3, astral: e => e === 'Astral', pullman: e => LUNGHI.includes(e), nave: (e, t) => t === 4, atac: (e, t) => t === 3 && !['Cotral', 'Astral', 'Trenitalia', ...LUNGHI].includes(e) };
const TIPO = { treno: 2, metro: 1, tram: 0, nave: 4 };
function cercaIn({ da, a, min, verso, modi, primo }) {
  const giusto = primo && PRIMO[primo], corsa = r => { const x = orari.getServiceRouteInfo(r); return giusto(x.name.split('|')[0], x.type - 1) && r.getNbTrips() > 0; }, serve = s => orari.routesPassingThrough(s.id).some(r => corsa(r) && r.stopRouteIndices(s.id).some(i => i < r.getNbStops() - 1));
  modi = modi || [0, 1, 2, 3, 4]; if (giusto && !modi.includes(TIPO[primo] ?? 3)) modi = [...modi, TIPO[primo] ?? 3];
  // contano solo le fermate dove in questo giorno passa almeno una corsa (da cui partire, o a cui arrivare): le altre farebbero dire
  // «nessun collegamento» anche con un mezzo a cento metri. Senza fermate a portata di piedi si allarga la ricerca: quel tratto diventa in taxi
  const attiva = (s, parte) => orari.routesPassingThrough(s.id).some(r => r.getNbTrips() > 0 && r.stopRouteIndices(s.id).some(i => parte ? i < r.getNbStops() - 1 : i > 0));
  const cercaF = (p, n, r, parte) => { for (const k of [r, 1.5, 4, 10, 25, 60]) { const v = fermate.findStopsByLocation(p[2], p[3], n * 5, k).filter(s => attiva(s, parte)).slice(0, n); if (v.length) return v; } return []; };
  const A = giusto ? [1, 2.5, 6, 15, 30].reduce((v, k) => v.length ? v : fermate.findStopsByLocation(da[2], da[3], k < 3 ? 150 : 1500, k).filter(serve), []) : cercaF(da, 60, .6, true), B = cercaF(a, 150, .5, false), tratto = d => d < 40 ? { min: 0 } : d > 1800 ? { taxi: 1, km: d * 1.35 / 1000, min: 5 + Math.round(d * 1.35 / 1000 * 1.8) } : { min: passi(d) };
  if (!A.length || !B.length) return [];
  // al massimo tre punti di partenza distinti: il motore collega da solo le fermate vicine a ciascuno
  const S = []; for (const s of A) if (S.length < 3 && S.every(k => metri(k.lat, k.lon, s.lat, s.lon) > 180)) S.push(s);
  const arrivi = new Set(B.map(s => s.id));
  const inizio = verso === 'arrivo' ? Math.max(0, min - 300 - Math.min(900, metri(da[2], da[3], a[2], a[3]) / 900)) : min, tutti = new Map(); let fine = verso === 'arrivo' ? min : min + 200;
  // viaggi lunghi: meno ricerche, perché i bus di città contano poco e il telefono deve rispondere in fretta
  const lungo = metri(da[2], da[3], a[2], a[3]) > 6e4, CAMBI = lungo ? [1, 4] : [0, 1, 2, 4]; if (lungo && !giusto) S.length = Math.min(S.length, 2);
  const aggiungi = t => {
    const b = t.filter(x => x.bus); if (!b.length || (giusto && !giusto(b[0].ente, b[0].tipo))) return;
    const i = t.indexOf(b[0]), j = t.lastIndexOf(b[b.length - 1]);
    // i minuti a piedi iniziali e finali si contano dal luogo scelto, non dalla fermata usata per la ricerca
    const w0 = metri(b[0].fa[0], b[0].fa[1], da[2], da[3]), X0 = tratto(w0), prima = X0.min;
    const ult = b[b.length - 1]; const wf = metri(ult.fb[0], ult.fb[1], a[2], a[3]); const XF = tratto(wf), dopo = XF.min;
    const parte = b[0].p - prima, arriva = ult.r + dopo;
    if (parte < inizio || (verso === 'arrivo' && arriva > min)) return;
    const mezzo = t.slice(i, j + 1), km = (X0.km || 0) + (XF.km || 0), piedi = (X0.taxi ? 0 : prima) + (XF.taxi ? 0 : dopo) + mezzo.filter(x => !x.bus).reduce((n, x) => n + x.min, 0);
    const v = { parte, arriva, durata: arriva - parte, cambi: b.length - 1, piedi, tratti: [...(prima ? [{ ...X0, a: b[0].da, q0: [da[2], da[3]], q1: b[0].fa }] : []), ...mezzo, ...(dopo ? [{ ...XF, a: a[0], fine: 1, q0: ult.fb, q1: [a[2], a[3]] }] : [])] };
    v.costo = (verso === 'arrivo' ? (min - parte) : (arriva - min)) + v.durata * .35 + v.cambi * 9 + v.piedi * .8 + (km ? 15 + km * 4 : 0);
    // un cambio con tre minuti o meno si perde con poco ritardo: pesa, cosi' a parita' o quasi viene prima il percorso piu' tranquillo (la metro no: passa spesso)
    const M = margini(v.tratti); if (M.some(x => x[0] < 0)) return; for (const [n, tipo] of M) if (tipo !== 1 && n <= 3) v.costo += (4 - n) * 4;
    // un giro molto piu' lungo della distanza resta fra le scelte, ma dopo quelle dirette, e l'app lo segnala
    const G = giro(v.tratti, da, a); if (G) { v.giro = G; v.costo += 25; }
    const k = b.map(x => x.ente + x.n + x.p).join(); if (!(tutti.get(k)?.costo <= v.costo)) tutti.set(k, v);
  };
  const prova = (dalle = inizio, S1 = S) => { for (const s of S1) for (const cambi of CAMBI) for (const r of router.rangeRoute(new RangeQuery.Builder().from(s.id).to(arrivi).departureTime(dalle).lastDepartureTime(fine).maxTransfers(cambi).minTransferTime(3).transportModes(new Set(modi.map(x => x + 1))).build()).routes()) aggiungi(pulisci(r)); };
  // viaggi lunghi: una ricerca per orario di partenza invece di tutte le partenze della finestra, che sul telefono costano secondi
  const una = (s, t) => { try { const x = router.route(new Query.Builder().from(s.id).to(arrivi).departureTime(t).maxTransfers(5).minTransferTime(3).transportModes(new Set(modi.map(x => x + 1))).build()).bestRoute(); return x ? pulisci(x) : null; } catch { return null; } };
  const parteDa = t => t.find(x => x.bus)?.p, arrivaA = t => t.findLast(x => x.bus)?.r;
  if (lungo && !giusto) {
    const s = S[0], primo0 = una(s, inizio);
    if (primo0) {
      if (verso === 'arrivo') { const d = arrivaA(primo0) - parteDa(primo0); for (const k of [0, 20, 45, 80, 130, 200]) { const t = una(s, Math.max(0, min - d - 12 - k)); if (t) aggiungi(t); } }
      else { aggiungi(primo0); let t = primo0; for (let k = 0; k < 4 && t; k++) { const dopo = parteDa(t) + 1; if (dopo > min + 600) break; t = una(s, dopo); if (t) aggiungi(t); } }
    }
    // nessun viaggio fino a fine giornata nemmeno con cinque cambi: cercare ancora non serve
    else if (!S[1] || !una(S[1], inizio)) return [];
  }
  if (!tutti.size) prova();
  // il motore preferisce altri mezzi: si sale comunque su quello scelto e si continua da dove conviene scendere
  if (giusto && !tutti.size) {
    const cand = [];
    for (const s of S) { const x0 = tratto(metri(s.lat, s.lon, da[2], da[3])).min;
      for (const r of orari.routesPassingThrough(s.id)) if (corsa(r)) for (const i of r.stopRouteIndices(s.id)) {
        const f = Array.from({ length: r.getNbStops() - i - 1 }, (_, k) => fermate.findStopById(r.stopId(i + 1 + k))), T = [];
        for (let t = 0; t < r.getNbTrips(); t++) { const p = r.departureFrom(i, t); if (p >= inizio + x0 && p <= fine && sale(r, i, t)) T.push([p, t]); }
        T.sort((x, y) => x[0] - y[0]); const limite = min - metri(s.lat, s.lon, a[2], a[3]) / 400 - 20;
        for (const [p, t] of verso === 'arrivo' ? T.filter(x => x[0] <= limite).slice(-2) : T.slice(0, 2)) {
          const v = f.map((y, k) => ({ y, k })).filter(x => scende(r, i + 1 + x.k, t)).map(({ y, k }) => { const o = r.arrivalAt(i + 1 + k, t); return { y, o, voto: (verso === 'arrivo' ? o - p + (min - p) * .3 : o) + metri(y.lat, y.lon, a[2], a[3]) / 350 }; }).sort((x, y) => x.voto - y.voto);
          for (const c of v.slice(0, 2)) cand.push({ ...c, s, p, info: orari.getServiceRouteInfo(r) });
        } } }
    const visti = new Set(); cand.sort((x, y) => x.voto - y.voto);
    for (const c of cand) { const k = c.y.id + '-' + c.p; if (visti.has(k)) continue; visti.add(k); if (visti.size > 10) break;
      const [primaCorsa] = pulisci({ legs: [{ from: c.s, to: c.y, route: c.info, departureTime: c.p, arrivalTime: c.o }] });
      if (arrivi.has(c.y.id) || metri(c.y.lat, c.y.lon, a[2], a[3]) < 1500) aggiungi([primaCorsa]);
      if (!arrivi.has(c.y.id)) for (const cambi of [0, 2]) for (const r of router.rangeRoute(new RangeQuery.Builder().from(c.y.id).to(arrivi).departureTime(c.o + 2).lastDepartureTime(c.o + 75).maxTransfers(cambi).minTransferTime(3).transportModes(new Set(modi.map(x => x + 1))).build()).routes()) { const t = pulisci(r), b = t.find(x => x.bus); if (b && !(b.n === primaCorsa.n && b.ente === primaCorsa.ente && b.area === primaCorsa.area)) aggiungi([primaCorsa, ...t]); }
    }
  }
  // niente nelle prime ore, per esempio una nave che parte più tardi: si guarda avanti un pezzo alla volta fino a notte
  if (verso !== 'arrivo') while (!tutti.size && fine < Math.min(min + 960, 1560)) { const da0 = fine + 1; fine += 180; prova(da0, S.slice(0, 2)); }
  const l = [...tutti.values()].sort((x, y) => x.costo - y.costo), scelti = [];
  for (const v of l) if (scelti.length < 4 && !scelti.some(s => s.parte >= v.parte && s.arriva <= v.arriva && s.cambi <= v.cambi && s.piedi <= v.piedi)) scelti.push(v);
  return scelti;
}
// rete da disegnare: tratti fra fermate consecutive dei bus, tracciati di treni, metro e tram, fermate con nome
function mappa() {
  const vis = new Set(), bus = [], ferro = [], punti = new Map();
  for (const v of perLinea().values()) for (const r of v.r) {
    if (!r.getNbTrips()) continue; const f = Array.from({ length: r.getNbStops() }, (_, i) => fermate.findStopById(r.stopId(i)));
    for (const s of f) { const k = punti.get(s.id); if (!k || v.tipo < k[3]) punti.set(s.id, [s.name, s.lat, s.lon, v.tipo, v.nome.split('|')[0]]); }
    const chiave = v.nome + f.map(s => s.id).join(); if (v.tipo < 3 || v.tipo === 4) { if (!vis.has(chiave)) { vis.add(chiave); ferro.push([v.nome, v.tipo, f.flatMap(s => [s.lat, s.lon])]); } continue; }
    for (let i = 1; i < f.length; i++) { const a = f[i - 1], b = f[i], k = a.id < b.id ? a.id + '-' + b.id : b.id + '-' + a.id; if (vis.has(k)) continue; vis.add(k); if (metri(a.lat, a.lon, b.lat, b.lon) < 6000) bus.push(a.lat, a.lon, b.lat, b.lon); }
  }
  // i treni diretti saltano le stazioni: si toglie il tratto lungo quando esiste gia' un percorso fermata per fermata
  const vicini = new Map(), P = i => i.split(','), lung = (x, y) => { const p = P(x), q = P(y); return metri(+p[0], +p[1], +q[0], +q[1]); }, lega = (x, y, d) => { if (!vicini.has(x)) vicini.set(x, new Map()); vicini.get(x).set(y, d); };
  for (const [, t, p] of ferro) if (t === 2) for (let i = 2; i < p.length; i += 2) { const x = p[i - 2] + ',' + p[i - 1], y = p[i] + ',' + p[i + 1]; if (x !== y) { const d = lung(x, y); lega(x, y, d); lega(y, x, d); } }
  const archi = []; for (const [x, m] of vicini) for (const [y, d] of m) if (x < y) archi.push([d, x, y]); archi.sort((a, b) => b[0] - a[0]);
  const treni = [];
  for (const [d, x, y] of archi) {
    vicini.get(x).delete(y); vicini.get(y).delete(x); const max = d * 1.3 + 600, dist = new Map([[x, 0]]), coda = [x]; let ok = false;
    while (coda.length && !ok) { let k = 0; for (let i = 1; i < coda.length; i++) if (dist.get(coda[i]) < dist.get(coda[k])) k = i; const n = coda.splice(k, 1)[0]; if (n === y) { ok = true; break; } for (const [w, e] of vicini.get(n)) { const q = dist.get(n) + e; if (q <= max && !(dist.get(w) <= q)) { if (!dist.has(w)) coda.push(w); dist.set(w, q); } } }
    if (!ok) { vicini.get(x).set(y, d); vicini.get(y).set(x, d); treni.push(['Trenitalia|Treno|', 2, [...P(x), ...P(y)].map(Number)]); }
  }
  return { bus: new Float32Array(bus), ferro: [...treni, ...ferro.filter(x => x[1] !== 2)], punti: [...punti.values()] };
}
// arrivo in un'altra zona d'Italia: prima fino alla stazione o alla fermata dei bus a lunga percorrenza, poi con i mezzi locali di quella zona
// la fermata scelta ha corse in questo giorno? Si guarda entro 450 metri, perche' le fermate con lo stesso nome (i due sensi di marcia) stanno li' intorno.
// Se non ce n'e' nessuna servita l'app lo dice: sono le fermate di linee scolastiche o stagionali, che restano nella ricerca anche quando non hanno corse
const servita = (p, parte) => fermate.findStopsByLocation(p[2], p[3], 40, .45).some(s => orari.routesPassingThrough(s.id).some(r => r.getNbTrips() > 0 && r.stopRouteIndices(s.id).some(i => parte ? i < r.getNbStops() - 1 : i > 0)));
let SENZA = {};
async function cerca(q, manca) {
  const zda = await caricaZ(q.giorno, q.zda || ''), giusta = zda === (q.zda || ''); if (!giusta) manca.add(q.zda);
  SENZA = { da: giusta && !servita(q.da, true), a: giusta && (q.za || '') === zda && !servita(q.a, false) }; let r = cercaIn(q);
  if ((q.za || '') === zda || !r.length) { if (q.za && q.za !== zda) manca.add(q.za); return r; }
  for (const prima of q.verso === 'arrivo' ? [0, 40, 90] : [0]) {
    if (prima) { await carica(q.giorno, zda); r = cercaIn({ ...q, min: q.min - prima }); }
    try { await carica(q.giorno, q.za || ''); SENZA.a = !servita(q.a, false); } catch { manca.add(q.za); return r; }
    const fatti = new Map();
    const l = r.map(v => {
      const j = v.tratti.findLastIndex(t => t.bus), u = v.tratti[j]; if (j < 0 || metri(u.fb[0], u.fb[1], q.a[2], q.a[3]) < 450) return v;
      const k = u.fb.join() + u.r; if (!fatti.has(k)) fatti.set(k, cercaIn({ da: [u.a, '', u.fb[0], u.fb[1]], a: q.a, min: u.r + 2, verso: 'partenza', modi: q.modi }).sort((x, y) => x.arriva - y.arriva)[0] || null);
      const w = fatti.get(k), coda = v.tratti.slice(j + 1); if (!w || !w.tratti.some(t => t.bus) || (!coda.some(t => t.taxi) && w.arriva > v.arriva + 10)) return v;
      const tratti = [...v.tratti.slice(0, j + 1), ...w.tratti];
      return { ...v, tratti, giro: giro(tratti, q.da, q.a) || undefined, arriva: w.arriva, durata: w.arriva - v.parte, cambi: tratti.filter(t => t.bus).length - 1, piedi: tratti.filter(t => !t.bus && !t.taxi).reduce((n, t) => n + (t.min || 0), 0) };
    }).filter(v => q.verso !== 'arrivo' || v.arriva <= q.min);
    if (l.length) return l.sort((x, y) => q.verso === 'arrivo' ? y.parte - x.parte : x.arriva - y.arriva);
  }
  return r;
}
onmessage = async e => {
  const q = e.data; if ('base' in q) { base = q.base; remoto = q.remoto || ''; return; }
  try {
    if (q.cosa) { const z = await caricaZ(q.giorno, q.zona || ''); return postMessage({ id: q.id, manca: z === (q.zona || '') ? [] : [q.zona], dati: { linee, mappa, linea: () => linea(q.nome), vicino: () => vicino(q), stazione: () => stazione(q) }[q.cosa]() }); }
    const manca = new Set(), percorsi = q.da ? await cerca(q, manca) : [];
    postMessage({ id: q.id, ok: 1, percorsi, manca: [...manca].filter(Boolean), metri: q.da ? Math.round(metri(q.da[2], q.da[3], q.a[2], q.a[3]) * 1.3) : 0, senza: q.da ? SENZA : null }); }
  catch (err) { postMessage({ id: q.id, errore: String(err && err.message || err) }); }
};
