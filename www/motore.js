/* Calcolo dei percorsi fuori dallo schermo principale. Motore: minotor 13.0.5 (MIT, Aubry Cholleton e collaboratori). */
importScripts('vendor/minotor.umd.js');
const { Router, RangeQuery, Query, StopsIndex, Timetable } = minotor;
let giorno = null, orari = null, fermate = null, router = null;

let base = '', remoto = '';
// i file scaricati dalla rete restano sul telefono per l'uso senza connessione; quelli dei giorni passati si cancellano
async function rete(b, f) {
  let c = null; try { c = await caches.open('orari'); } catch {}
  try { const r = await fetch(b + f, { cache: 'no-cache' }); if (r.ok && c) { await c.put(b + f, r.clone()); const oggi = new Date().toISOString().slice(0, 10); for (const k of await c.keys()) { const d = /o-(\d{4}-\d\d-\d\d)\.bin/.exec(k.url)?.[1]; if (d && d < oggi) c.delete(k); } } if (r.ok) return r; throw 0; }
  catch (e) { const v = c && await c.match(b + f); if (v) return v; throw e; }
}
// dentro l'app c'e' solo il Lazio: gli orari delle altre zone d'Italia si scaricano la prima volta che servono
async function prendi(f) {
  if (base) return rete(base, f);
  const r = await fetch(f).catch(() => null); if (r?.ok || !remoto) return r || Promise.reject(new Error('dati'));
  return rete(remoto, f);
}
async function leggi(f) {
  const r = await prendi(f); if (!r.ok) throw new Error('dati');
  const s = r.body.pipeThrough(new DecompressionStream('gzip'));
  return new Uint8Array(await new Response(s).arrayBuffer());
}
// un pacchetto di orari per zona: '' e' il Lazio con treni, bus a lunga percorrenza e navi d'Italia; le altre zone aggiungono i loro mezzi locali
const PACCHI = new Map();
// in memoria restano il Lazio e l'ultima zona usata (due se il telefono ha abbastanza memoria)
const MAXZ = (self.navigator?.deviceMemory || 2) >= 4 ? 2 : 1;
async function carica(g, z = '') {
  let p = PACCHI.get(z);
  if (!p || p.giorno !== g) {
    const pre = z ? z + '-' : '', f = p?.fermate || StopsIndex.fromData(await leggi('dati/' + pre + 'fermate.bin')), o = Timetable.fromData(await leggi('dati/' + pre + 'o-' + g + '.bin'));
    p = { giorno: g, fermate: f, orari: o, router: new Router(o, f) };
  }
  PACCHI.delete(z); if (z) { const altre = [...PACCHI.keys()].filter(k => k); while (altre.length >= MAXZ) PACCHI.delete(altre.shift()); }
  PACCHI.set(z, p); ({ orari, fermate, router } = p); giorno = g + z;
}
// se gli orari di una zona non si riescono a leggere restano treni, bus a lunga percorrenza e navi del pacchetto principale
async function caricaZ(g, z) { try { await carica(g, z); return z; } catch (e) { if (!z) throw e; await carica(g, ''); return ''; } }
const metri = (a, b, c, d) => { const r = Math.PI / 180, x = (d - b) * r * Math.cos((a + c) / 2 * r), y = (c - a) * r; return Math.hypot(x, y) * 6371000; };
const passi = m => Math.max(1, Math.round(m * 1.3 / 75));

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
    for (let t = 0; t < r.getNbTrips(); t++) v.corse.push(f.map((_, i) => i ? r.arrivalAt(i, t) : r.departureFrom(0, t)));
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
      const w = v && v.id === s.id ? v : { id: s.id, nome: x.name, tipo: x.type - 1, verso, fermata: s.name, d, ore: [] }; if (w !== v) vis.set(k, w);
      for (let t = 0; t < r.getNbTrips(); t++) { const o = r.departureFrom(i, t); if (o >= min + passi(d) - 1) w.ore.push(o); }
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
      if (i < n - 1) { const o = r.departureFrom(i, t); if (o >= min) P.set(o + x.name + verso, { o, nome: x.name, tipo: 2, capo: verso, altra: r.arrivalAt(n - 1, t), fermata: s.name }); }
      if (i > 0) { const o = r.arrivalAt(i, t); if (o >= min) A.set(o + x.name + viene, { o, nome: x.name, tipo: 2, capo: viene, altra: r.departureFrom(0, t), fermata: s.name }); }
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
      t.push({ bus: 1, ente, n, area, udr, tipo: l.route.type - 1, da: l.from.name, a: l.to.name, via, m: via.m ?? metri(l.from.lat, l.from.lon, l.to.lat, l.to.lon), p: l.departureTime, r: l.arrivalTime, fa: [l.from.lat, l.from.lon], fb: [l.to.lat, l.to.lon] });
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
  // senza fermate a portata di piedi si allarga la ricerca: l'ultimo tratto diventa in taxi
  const cercaF = (p, n, r) => { for (const k of [r, 1.5, 4, 10, 25, 60]) { const v = fermate.findStopsByLocation(p[2], p[3], n, k); if (v.length) return v; } return []; };
  const A = giusto ? [1, 2.5, 6, 15, 30].reduce((v, k) => v.length ? v : fermate.findStopsByLocation(da[2], da[3], k < 3 ? 150 : 1500, k).filter(serve), []) : cercaF(da, 60, .6), B = cercaF(a, 150, .5), tratto = d => d < 40 ? { min: 0 } : d > 1800 ? { taxi: 1, km: d * 1.35 / 1000, min: 5 + Math.round(d * 1.35 / 1000 * 1.8) } : { min: passi(d) };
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
        for (let t = 0; t < r.getNbTrips(); t++) { const p = r.departureFrom(i, t); if (p >= inizio + x0 && p <= fine) T.push([p, t]); }
        T.sort((x, y) => x[0] - y[0]); const limite = min - metri(s.lat, s.lon, a[2], a[3]) / 400 - 20;
        for (const [p, t] of verso === 'arrivo' ? T.filter(x => x[0] <= limite).slice(-2) : T.slice(0, 2)) {
          const v = f.map((y, k) => { const o = r.arrivalAt(i + 1 + k, t); return { y, o, voto: (verso === 'arrivo' ? o - p + (min - p) * .3 : o) + metri(y.lat, y.lon, a[2], a[3]) / 350 }; }).sort((x, y) => x.voto - y.voto);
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
async function cerca(q) {
  const zda = await caricaZ(q.giorno, q.zda || ''); let r = cercaIn(q);
  if ((q.za || '') === zda || !r.length) return r;
  for (const prima of q.verso === 'arrivo' ? [0, 40, 90] : [0]) {
    if (prima) { await carica(q.giorno, zda); r = cercaIn({ ...q, min: q.min - prima }); }
    try { await carica(q.giorno, q.za || ''); } catch { return r; }
    const fatti = new Map();
    const l = r.map(v => {
      const j = v.tratti.findLastIndex(t => t.bus), u = v.tratti[j]; if (j < 0 || metri(u.fb[0], u.fb[1], q.a[2], q.a[3]) < 450) return v;
      const k = u.fb.join() + u.r; if (!fatti.has(k)) fatti.set(k, cercaIn({ da: [u.a, '', u.fb[0], u.fb[1]], a: q.a, min: u.r + 2, verso: 'partenza', modi: q.modi }).sort((x, y) => x.arriva - y.arriva)[0] || null);
      const w = fatti.get(k), coda = v.tratti.slice(j + 1); if (!w || !w.tratti.some(t => t.bus) || (!coda.some(t => t.taxi) && w.arriva > v.arriva + 10)) return v;
      const tratti = [...v.tratti.slice(0, j + 1), ...w.tratti];
      return { ...v, tratti, arriva: w.arriva, durata: w.arriva - v.parte, cambi: tratti.filter(t => t.bus).length - 1, piedi: tratti.filter(t => !t.bus && !t.taxi).reduce((n, t) => n + (t.min || 0), 0) };
    }).filter(v => q.verso !== 'arrivo' || v.arriva <= q.min);
    if (l.length) return l.sort((x, y) => q.verso === 'arrivo' ? y.parte - x.parte : x.arriva - y.arriva);
  }
  return r;
}
onmessage = async e => {
  const q = e.data; if ('base' in q) { base = q.base; remoto = q.remoto || ''; return; }
  try {
    if (q.cosa) { await caricaZ(q.giorno, q.zona || ''); return postMessage({ id: q.id, dati: { linee, mappa, linea: () => linea(q.nome), vicino: () => vicino(q), stazione: () => stazione(q) }[q.cosa]() }); }
    postMessage({ id: q.id, ok: 1, percorsi: q.da ? await cerca(q) : [], metri: q.da ? Math.round(metri(q.da[2], q.da[3], q.a[2], q.a[3]) * 1.3) : 0 }); }
  catch (err) { postMessage({ id: q.id, errore: String(err && err.message || err) }); }
};
