{
// Tempo massimo di una richiesta: sui telefoni non aggiornati la funzione manca e si va avanti senza limite.
const scade = ms => AbortSignal.timeout ? AbortSignal.timeout(ms) : undefined;
// per i file dell'app (anche grossi): ms per cominciare a rispondere, poi nessun tempo massimo per finire (con poco campo ci vogliono minuti),
// ma se per 40 secondi non arriva piu' nulla si lascia perdere. Torna la risposta gia' scaricata tutta
async function scaricaTutto(u, opz, ms = 30000) {
  const ctl = new AbortController(); let t = setTimeout(() => ctl.abort(), ms);
  try {
    const r = await fetch(u, { ...opz, signal: ctl.signal }); if (!r.ok) return r;
    const fermo = () => { clearTimeout(t); t = setTimeout(() => ctl.abort(), 40000); }; fermo();
    if (!r.body?.getReader) return new Response(await r.arrayBuffer(), { headers: { 'content-type': r.headers.get('content-type') || 'application/json' } });
    const pezzi = [], lettore = r.body.getReader();
    for (;;) { const { done, value } = await lettore.read(); if (done) break; pezzi.push(value); fermo(); }
    return new Response(new Blob(pezzi), { headers: { 'content-type': r.headers.get('content-type') || 'application/json' } });
  } finally { clearTimeout(t); }
}
document.documentElement.classList.toggle('mela', /^Apple/.test(navigator.vendor || ''));
const $ = i => document.getElementById(i), esc = s => String(s).replace(/[&<>"']/g, c => '&#' + c.charCodeAt() + ';');
const hm = m => String(Math.floor(m / 60) % 24).padStart(2, '0') + ':' + String(m % 60).padStart(2, '0');
const minuti = n => L('{n} min', { n: +n }), dur = m => m < 60 ? minuti(m) : L('{n} h', { n: Math.floor(m / 60) }) + (m % 60 ? ' ' + minuti(m % 60) : '');
const iso = d => d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
// L'ora e il giorno sono sempre quelli italiani, anche se il telefono e' impostato su un altro fuso; ora solare e ora legale le conosce il sistema.
// scartoIT: minuti fra l'ora italiana e l'ora universale in un dato momento (60 con l'ora solare, 120 con l'ora legale).
const scartoIT = d => { try { const p = Object.fromEntries(new Intl.DateTimeFormat('en-CA', { timeZone: 'Europe/Rome', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', second: '2-digit', hourCycle: 'h23' }).formatToParts(d).map(x => [x.type, +x.value])); return Math.round((Date.UTC(p.year, p.month - 1, p.day, p.hour, p.minute, p.second) - Math.floor(d.getTime() / 1000) * 1000) / 60000); } catch { return -d.getTimezoneOffset(); } };
// oraItalia: una data le cui ore, minuti e giorno (letti con getHours, getDate...) sono quelli di un orologio in Italia adesso
const oraItalia = () => { const d = new Date(); return new Date(d.getTime() + (scartoIT(d) + d.getTimezoneOffset()) * 60000); };
// notte in cui cambia l'ora (ultima domenica di marzo e di ottobre): quel giorno lo scarto di notte e' diverso da quello di mezzogiorno
const cambiaOra = g => { const [y, m, d] = g.split('-').map(Number); return scartoIT(new Date(Date.UTC(y, m - 1, d, 11))) !== scartoIT(new Date(Date.UTC(y, m - 1, d, 0, 30))); };
const mem = { get(k) { try { return JSON.parse(localStorage.getItem(k)); } catch { return null; } }, set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch {} } };
// le ricerche non si salvano (dal 28/12/2026): se sul dispositivo e' rimasto l'elenco delle ultime ricerche di prima, si toglie
try { localStorage.removeItem('recenti'); } catch {}
const norm = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
// colori pubblicati: Astral e ATAC dai rispettivi siti, Cotral e metro dai file degli orari; --ente2 è il secondo colore dell'etichetta.
// «altro» è per le aziende di cui non abbiamo un colore pubblicato: un grigio-blu neutro, che non è il colore di nessuna azienda
const COL = { Astral: '#0066cc;--ente2:#00570e', Cotral: '#003c71', Atac: '#822433', Trenitalia: '#00643c', 'Linea Parking': '#ffd000;--testo:#131c2b', 'Airport Line': '#0033a1', 'Navetta Ciampino': '#eca91c;--testo:#131c2b', A: '#e27439;--testo:#131c2b', B: '#0570b5', C: '#008456', altro: '#46546b', Italo: '#8c0a2a', FlixBus: '#73d700;--testo:#17171c', 'BlaBlaCar Bus': '#c4344a', Laziomar: '#0b55c4', Toremar: '#0a5c8a', Delcomar: '#0a5c8a' };
const metro = t => /^n?M?E?M?([ABC])/.exec(/^(ME[ABC]|nM[ABC])/.test(t.n) ? t.n.replace(/^(ME|nM)/, 'M') : '')?.[1];
let trovati = [], elenco = [], filtro = 'Tutte', luoghi = [], giorni = [], verso = 'partenza', id = 0, scelta = { da: null, a: null };
// vivo: la copia online degli orari risponde, quindi i dati si rinnovano da soli ogni notte
let vivo = false, ricerca = 0, mostraRotta = null, ricorda = () => {};
const attese = new Map(), motore = new Worker('motore.js');
motore.onmessage = e => { attese.get(e.data.id)?.(e.data); attese.delete(e.data.id); };
motore.onerror = () => { for (const f of attese.values()) f({ errore: 'motore' }); attese.clear(); };
const chiedi = q => new Promise(r => { q.id = ++id; attese.set(q.id, r); motore.postMessage(q); });

const scomponi = (n, tipo) => { const [ente, x, area, udr] = n.split('|'); return { ente, n: x, area, udr, tipo }; };
const colore = t => t.nav ? COL[t.nav] || COL['Linea Parking'] : COL[t.tipo === 1 ? metro(t) : ''] || COL[t.ente] || COL.altro;
const linea = t => t.nav ? t.nav : t.tipo === 1 && metro(t) ? 'Metro ' + t.n.slice(2) : t.udr === 'z' && t.tipo === 1 && /^\d$/.test(t.n) ? 'M' + t.n : t.ente === 'Astral' ? t.n + ' ' + t.area : /^(Treno|Autobus sostitutivo)$/.test(t.n) ? L(t.n) : t.n;
const gestore = t => t.ente === 'Astral' ? 'Astral UdR ' + (t.udr || 4) : t.ente === 'Atac' ? 'ATAC' : t.ente === 'TROIANI' ? 'Troiani' : t.ente;
const LUNGHI = ['FlixBus', 'BlaBlaCar Bus'], NAVI = ['Laziomar', 'Toremar', 'Delcomar'];
const dett = t => LUNGHI.includes(t.ente) || t.tipo === 4 || t.udr === 'z' || t.ente === 'Italo' ? t.ente + ' → ' + testo(t.area || '') : t.ente === 'Cotral' ? 'Cotral, ' + t.area : t.ente === 'Trenitalia' ? 'Trenitalia → ' + t.area : gestore(t);

const quale = t => t.taxi ? 'taxi' : t.tipo === 4 ? 'nave' : LUNGHI.includes(t.ente) ? 'pullman' : t.nav ? 'navetta' : t.tipo === 1 ? 'metro' : t.tipo === 2 ? t.n === 'Leonardo Express' ? 'leonardo' : t.ente === 'Italo' ? 'italo' : /^Frecc/.test(t.n) ? 'freccia' : /^(Inter|Euro)/.test(t.n) ? 'intercity' : t.ente === 'Cotral' ? 'metromare' : 'treno' : t.tipo === 0 ? 'tram' : t.ente === 'Astral' ? 'astral' : t.ente === 'Cotral' || t.ente === 'Trenitalia' ? 'cotral' : t.udr === 'z' ? 'bus' : 'atac';
let ultima = '';
// scenari: il paesaggio segue i luoghi del viaggio, dalla partenza ai cambi fino all'arrivo
// chilometri fra due punti: un grado di longitudine vale meno chilometri man mano che si sale a nord (82,9 km nel Lazio, 77 a Bolzano, 88 a Catania)
const dist = (a, b, c, d) => Math.hypot((d - b) * 111.2 * Math.cos((a + c) * Math.PI / 360), (c - a) * 111.2);
const CITTA = [['castelli', 41.7212, 12.6725, 1.1], ['genzano', 41.7065, 12.691, 1.6], ['albano', 41.7295, 12.659, 1.5], ['gandolfo', 41.7475, 12.6505, 1.5], ['marino', 41.769, 12.66, 1.6], ['grottaferrata', 41.7865, 12.6675, 1.6], ['rocca', 41.762, 12.709, 1.9], ['nemi', 41.72, 12.716, 1.5], ['velletri', 41.688, 12.777, 2.6], ['viterbo', 42.418, 12.106, 6]];
// le scene d'Italia stanno in scene.js: fuori dal Lazio vince il luogo più vicino del loro elenco, nel Lazio resta la regola di sempre
const DOVE = typeof SCENE_DOVE === 'undefined' ? [] : SCENE_DOVE, scenaIT = k => typeof SCENE_IT !== 'undefined' && typeof SCENE_IT[k] === 'string', scenaC = k => !!document.getElementById('sc-' + k) || scenaIT(k);
function luogoScena(la, lo) {
  { const k = Math.cos(la * Math.PI / 180) * 111.2; let m = '', md = Infinity; for (const x of DOVE) { const d = Math.hypot((lo - x[2]) * k, (la - x[1]) * 111.2); if (d < md) { md = d; m = x[0]; } } if (m && scenaC(m)) return m; }
  if (dist(la, lo, 41.7936, 12.2517) < 5) return 'fiumicino'; if (dist(la, lo, 41.7994, 12.5949) < 1.6) return 'ciampino';
  if (dist(la, lo, 41.893, 12.494) < 12.5) return 'roma'; 
  const c = CITTA.find(x => dist(la, lo, x[1], x[2]) < x[3]); if (c) return c[0]; if (dist(la, lo, 41.81, 12.69) < 4.6) return 'frascati';
  if (la > 41.61 && la < 41.86 && lo > 12.53 && lo < 12.9) return 'castelli'; if (la < 41.61 || lo < 12.36 && la < 42.05) return 'mare';
  if (la > 42.03) return lo < 12.52 ? 'altolazio' : 'monti'; if (la > 41.86 && lo > 12.62) return 'aniene'; return lo > 12.85 ? 'monti' : lo < 12.4 ? 'altolazio' : 'roma';
}
// giorno, tramonto o notte secondo l'alba e il tramonto veri nel giorno e nell'ora del viaggio
const FINESTRE = ['#5b4438', '#6d5a45', '#6d4b36', '#35596f', '#4d4238', '#2c4a5e', '#7d5a3c'];
function luci(k) {
  const g = document.getElementById('sc-' + k)?.cloneNode(true); if (!g) return; g.removeAttribute('id'); g.removeAttribute('class');
  g.querySelectorAll('*').forEach(e => { if (e.tagName === 'g') return; if (FINESTRE.includes(e.getAttribute('fill'))) e.setAttribute('fill', '#ffd76e'); else e.remove(); }); $('luci').replaceChildren(g);
}
function luce() {
  const v = !$('v-percorso').hidden && $('g').value && $('o').value, [a, m, d] = (v ? $('g').value : iso(oraItalia())).split('-').map(Number), min = v ? $('o').value.split(':').reduce((h, x) => h * 60 + +x, 0) : adesso();
  const g = new Date(a, m - 1, d, 12), n = Math.round((g - new Date(a, 0, 1, 12)) / 864e5) + 1, r = Math.PI / 180, dec = -23.44 * Math.cos(2 * Math.PI / 365 * (n + 10)) * r, b = 2 * Math.PI * (n - 81) / 364, eq = 9.87 * Math.sin(2 * b) - 7.53 * Math.cos(b) - 1.5 * Math.sin(b);
  const arco = Math.acos((Math.sin(-.833 * r) - Math.sin(41.8 * r) * Math.sin(dec)) / (Math.cos(41.8 * r) * Math.cos(dec))) / r * 4, mezzo = 720 - 12.6 * 4 - eq + scartoIT(new Date(Date.UTC(a, m - 1, d, 11))), alba = mezzo - arco, tram = mezzo + arco, c = document.querySelector('.scena').classList;
  const sera = Math.abs(min - alba) < 30 || Math.abs(min - tram) < 30; c.toggle('sera', sera); c.toggle('notte', !sera && (min < alba || min > tram)); tempo(!v || ($('g').value === iso(oraItalia()) && Math.abs(min - adesso()) < 180));
}
// meteo di adesso nel disegno. Si chiede sempre lo stesso elenco di luoghi d'Italia, uguale per tutti, e si sceglie qui il più vicino al luogo mostrato:
// chi dà il meteo non sa dove sei né dove vai. I 12 luoghi del Lazio stanno qui, gli altri in scene.js (se non si carica resta il Lazio)
const ZONE = [[41.73, 12.67, 'Castelli Romani'], [41.89, 12.49, 'Roma'], [41.79, 12.25, 'Fiumicino'], [41.68, 12.78, 'Velletri'], [41.47, 12.9, 'Latina'], [41.64, 13.35, 'Frosinone'], [42.42, 12.1, 'Viterbo'], [42.4, 12.86, 'Rieti'], [42.09, 11.8, 'Civitavecchia'], [41.45, 12.62, 'Anzio'], [41.96, 12.8, 'Tivoli'], [41.26, 13.6, 'Formia']];
const PUNTI = ZONE.concat(typeof SCENE_METEO === 'undefined' ? [] : SCENE_METEO), VICINO = 45;
// il luogo di una scena: serve quando la scena non arriva da un luogo vero (giro d'Italia, scheda Linee)
const QUI = { roma: [41.89, 12.49], fiumicino: [41.79, 12.25], ciampino: [41.8, 12.59], frascati: [41.81, 12.68], altolazio: [42.42, 12.1], mare: [41.45, 12.62], aniene: [41.96, 12.8], monti: [42.4, 12.86] };
const centro = k => { const c = CITTA.find(x => x[0] === k); return c ? [c[1], c[2]] : QUI[k] || (typeof SCENE_QUI !== 'undefined' && SCENE_QUI[k]) || ZONE[0]; };
let meteo = null, meteoIl = 0, pausaM = 0, qui = null, fermo = 0, statoT = '';
async function leggiMeteo() {
  if (Date.now() < pausaM) return;
  try {
    const r = await fetch(`https://api.open-meteo.com/v1/forecast?latitude=${PUNTI.map(z => z[0])}&longitude=${PUNTI.map(z => z[1])}&current=temperature_2m,weather_code,wind_speed_10m,wind_gusts_10m&timezone=Europe%2FRome`, { signal: scade(10000) });
    if (r.status === 429) pausaM = Date.now() + 72e5; // troppe richieste dallo stesso indirizzo di rete: non si insiste, si riprova fra due ore
    if (!r.ok) throw 0;
    // si tengono solo le risposte fatte di numeri; il nome del luogo è il nostro, non arriva da fuori
    const j = await r.json(), num = Number.isFinite, l = (Array.isArray(j) ? j : [j]).slice(0, PUNTI.length).map((x, i) => ({ la: PUNTI[i][0], lo: PUNTI[i][1], n: PUNTI[i][2], t: x?.current?.temperature_2m, c: x?.current?.weather_code, v: x?.current?.wind_speed_10m, r: x?.current?.wind_gusts_10m })).filter(x => num(x.t) && num(x.c) && num(x.v) && num(x.r));
    if (!l.length) throw 0; meteo = l; meteoIl = Date.now();
  } catch { if (Date.now() - meteoIl > 72e5) meteo = null; } // se la richiesta non riesce resta il meteo di prima, finché ha meno di due ore
  luce();
}
// il meteo del luogo più vicino a un punto, se ce n'è uno entro 45 km
const meteoDi = p => { if (!meteo?.length || !Number.isFinite(p?.[0]) || !Number.isFinite(p[1])) return null; const km = x => dist(p[0], p[1], x.la, x.lo), m = meteo.reduce((a, b) => km(b) < km(a) ? b : a); return km(m) < VICINO ? m : null; };
function tempo(vale) {
  const S = document.querySelector('.scena'), m = vale ? meteoDi(qui || (scelta.da ? [scelta.da[2], scelta.da[3]] : ZONE[0])) : null, B = $('gradi'); B.hidden = !m;
  const c = m ? m.c : -1, neve = [71, 73, 75, 77, 85, 86].includes(c), lampi = c >= 95, pioggia = lampi ? 3 : { 51: 1, 53: 1, 55: 1, 56: 1, 57: 1, 61: 1, 63: 2, 65: 3, 66: 1, 67: 3, 80: 1, 81: 2, 82: 3 }[c] || 0, nebbia = c === 45 || c === 48, vento = !!m && (m.v >= 25 || m.r >= 45);
  S.dataset.cielo = !m ? '' : c < 2 ? 'sole' : c === 2 ? 'poche' : lampi || pioggia > 1 ? 'nero' : 'grigio'; S.classList.toggle('neve', neve); S.classList.toggle('nebbia', nebbia); S.style.setProperty('--giro', Math.max(14, 90 - (m?.v || 0) * 1.6) + 's');
  if (m) { const u = (n, k) => Math.round(n).toLocaleString(LOC, { style: 'unit', unit: k }), notte = S.classList.contains('notte'); B.textContent = `${lampi ? '⛈️' : neve ? '🌨️' : pioggia ? '🌧️' : nebbia ? '🌫️' : c === 3 ? '☁️' : notte ? '🌙' : c === 2 ? '⛅' : '☀️'} ${m.n} ${u(m.t, 'celsius')}${vento ? ` 💨 ${u(m.v, 'kilometer-per-hour')}` : ''}`; }
  anima(pioggia, neve, vento, lampi, m?.v || 0);
}
// pioggia, neve, foglie al vento e lampi, disegnati sopra la scena
function anima(pioggia, neve, vento, lampi, forza) {
  const st = [pioggia, neve, vento, lampi, Math.round(forza / 8)].join(), C = $('tempo'), x = C.getContext('2d'); if (st === statoT && C.width) return; statoT = st; cancelAnimationFrame(fermo);
  const q = Math.min(2, devicePixelRatio || 1), W = C.clientWidth, H = 176; C.width = W * q; C.height = H * q; x.scale(q, q); if (!pioggia && !neve && !vento) return;
  const caso = (a, b) => a + Math.random() * (b - a), tilt = Math.min(1.1, forza / 45), nuovo = n => Array.from({ length: Math.round(n * W / 360) }, () => ({ x: caso(-60, W), y: caso(-10, H), k: caso(.6, 1.2), f: caso(0, 6.3) }));
  const G = nuovo([0, 45, 90, 150][pioggia]), N = nuovo(neve ? 70 : 0), F = nuovo(vento ? 11 : 0), A = nuovo(vento ? 6 : 0), LEAF = ['#c98a2b', '#a65a2a', '#7f9a3c']; let prima = 0, lampo = 0, prossimo = 2500, saetta = null;
  const giro = (o, l = 60) => { if (o.y > H + 6 || o.x > W + l) { o.x = caso(-l, W); o.y = -8; if (tilt > .5 && Math.random() < .5) { o.x = -l; o.y = caso(-8, H); } } };
  const disegna = (t, dt) => {
    x.clearRect(0, 0, W, H); x.lineCap = 'round';
    if (pioggia) { x.strokeStyle = 'rgba(214,232,250,.62)'; x.lineWidth = pioggia > 2 ? 1.3 : 1; x.beginPath(); for (const o of G) { o.y += dt * .42 * o.k; o.x += dt * .42 * o.k * tilt; giro(o); const l = (5 + pioggia * 2.5) * o.k; x.moveTo(o.x, o.y); x.lineTo(o.x - l * tilt, o.y - l); if (o.y > 154 && o.k > .95) { x.moveTo(o.x - 3, 170); x.lineTo(o.x + 3, 170); } } x.stroke(); }
    if (neve) { x.fillStyle = '#fff'; for (const o of N) { o.y += dt * .035 * o.k; o.x += dt * (.03 * tilt + .012 * Math.sin(t / 700 + o.f)); giro(o); x.beginPath(); x.arc(o.x, o.y, 1.7 * o.k, 0, 7); x.fill(); } }
    if (vento) {
      x.strokeStyle = 'rgba(255,255,255,.5)'; x.lineWidth = 1.4; for (const o of A) { o.x += dt * .3 * o.k; if (o.x > W + 90) { o.x = -90; o.y = caso(8, 130); } const y = o.y % 130 + 6; x.beginPath(); x.moveTo(o.x - 70, y); x.bezierCurveTo(o.x - 45, y - 5, o.x - 25, y + 5, o.x, y); x.arc(o.x, y - 4, 4, 1.57, -2.2, true); x.stroke(); }
      F.forEach((o, i) => { o.x += dt * .17 * o.k; o.y += dt * (.012 + .05 * Math.sin(t / 420 + o.f)); if (o.x > W + 12) { o.x = -12; o.y = caso(30, 150); } o.y = Math.min(166, Math.max(12, o.y)); x.save(); x.translate(o.x, o.y); x.rotate(t / 260 * o.k + o.f); x.fillStyle = LEAF[i % 3]; x.beginPath(); x.ellipse(0, 0, 4.2, 1.9, 0, 0, 7); x.fill(); x.restore(); });
    }
    if (lampi) { if (t > prossimo) { lampo = 1; prossimo = t + caso(5000, 9000); let a = caso(W * .15, W * .85), y = 14; saetta = [[a, y]]; while (y < 80) { a += caso(-13, 13); y += caso(8, 15); saetta.push([a, y]); } } if (lampo > 0) { x.fillStyle = `rgba(235,240,255,${.22 * lampo})`; x.fillRect(0, 0, W, H); x.strokeStyle = `rgba(255,246,190,${lampo})`; x.lineWidth = 2.4; x.beginPath(); saetta.forEach((p, i) => i ? x.lineTo(...p) : x.moveTo(...p)); x.stroke(); lampo -= dt / 650; } }
  };
  if (matchMedia('(prefers-reduced-motion:reduce)').matches) return disegna(0, 0);
  const passo = t => { if (!document.hidden && scrollY < 330) disegna(t, Math.min(40, t - prima || 16)); prima = t; fermo = requestAnimationFrame(passo); }; fermo = requestAnimationFrame(passo);
}
addEventListener('resize', () => { statoT = ''; if (meteo) luce(); });
let giro = 0, via = 0;
// una scena d'Italia entra nel disegno solo quando serve (dopo l'ultima scena, sotto il viadotto) ed esce quando non si vede più: la pagina resta leggera
function metti(k) {
  if (document.getElementById('sc-' + k) || !scenaIT(k)) return;
  const g = document.createElementNS('http://www.w3.org/2000/svg', 'g'); g.setAttribute('class', 'sc'); g.id = 'sc-' + k; g.dataset.d = '1'; g.innerHTML = SCENE_IT[k];
  [...document.querySelectorAll('.sc')].at(-1).after(g); g.getBoundingClientRect();
}
// ogni voce è il nome di una scena oppure [scena, latitudine, longitudine] quando la scena arriva da un luogo vero: il meteo mostrato è quello del luogo
const sl = (la, lo) => [luogoScena(la, lo), la, lo];
function scenari(l) {
  clearInterval(giro); l = l.map(x => Array.isArray(x) ? x : [x]).filter(x => x[0] && scenaC(x[0])).filter((x, i, a) => x[0] !== a[i - 1]?.[0]); if (!l.length) l = [['castelli']];
  const mostra = x => {
    const k = x[0]; qui = Number.isFinite(x[1]) && Number.isFinite(x[2]) ? [x[1], x[2]] : centro(k); metti(k); luci(k); document.querySelectorAll('.sc').forEach(e => e.classList.toggle('on', e.id === 'sc-' + k));
    clearTimeout(via); via = setTimeout(() => document.querySelectorAll('.sc[data-d]:not(.on)').forEach(e => e.remove()), 1600); luce();
  }; let i = 0;
  if (matchMedia('(prefers-reduced-motion:reduce)').matches) return mostra(l.at(-1)); mostra(l[0]);
  if (l.length > 1) giro = setInterval(() => { if (!document.hidden) mostra(l[i = (i + 1) % l.length]); }, 5000);
}
const scenePercorso = t => scenari([sl(scelta.da[2], scelta.da[3]), ...t.filter(x => x.bus).flatMap(x => [sl(...x.fa), sl(...x.fb)]), sl(scelta.a[2], scelta.a[3])]);
const SCENE = { Tutte: ['castelli', 'roma', 'fiumicino', 'gandolfo', 'viterbo', 'frascati', 'altolazio', 'mare', 'aniene', 'monti', 'ciampino'], Astral: ['castelli', 'genzano', 'albano', 'gandolfo', 'nemi', 'marino', 'velletri', 'altolazio', 'aniene', 'mare', 'monti'], Cotral: ['castelli', 'mare', 'altolazio', 'aniene', 'monti'], ATAC: ['roma'], Metro: ['roma'], Tram: ['roma'], Treni: ['roma', 'fiumicino', 'castelli', 'mare', 'altolazio', 'firenze', 'bologna', 'milano', 'napoli', 'venezia', 'torino'], 'Altri bus di Roma': ['roma'], 'FlixBus, BlaBlaCar Bus': ['roma', 'monti', 'mare', 'napoli', 'firenze', 'bologna', 'milano'], Navi: ['mare'] };
// ad app vuota scorre il giro d'Italia, da nord a sud come un viaggio: si apre su Roma e poi riparte da un punto ogni volta diverso
const giroItalia = () => { if (typeof SCENE_GIRO === 'undefined') return SCENE.Tutte; if (matchMedia('(prefers-reduced-motion:reduce)').matches) return ['roma']; const p = Math.floor(Math.random() * SCENE_GIRO.length); return ['roma', ...SCENE_GIRO.slice(p), ...SCENE_GIRO.slice(0, p)]; };
function testata(tratti) {
  // con un percorso si vedono solo i mezzi usati, compresi taxi, Uber e i tratti a piedi
  const b = tratti.flatMap(t => t.taxi ? [['taxi', '', 'Taxi'], ['uber', '', 'NCC, Uber']] : t.bus || t.nav ? [[quale(t), quale(t) === 'metro' ? colore(t) : '', t.nav ? linea(t) : gestore(t)]] : t.min > 1 ? [['piedi', '', L('a piedi')]] : []);
  mezzi(b.length ? b : [['piedi', '', L('a piedi')]]);
}
// ogni mezzo in proporzione: riquadro [inizio, larghezza]; treni, metro e tram sul viadotto, gli altri sulla strada, in due file se sono tanti
const VISTA = { taxi: [24, 106], uber: [22, 108], piedi: [55, 40], sharing: [30, 92], bici: [44, 62] };
function mezzi(l) {
  const k = [...new Map(l.map(x => [x[0] + x[1], x])).values()], firma = k.join(); if (firma === ultima) return; ultima = firma;
  const su = k.filter(x => SU_ROTAIA.includes(x[0])).slice(0, 7), giu = k.filter(x => !SU_ROTAIA.includes(x[0])), largo = x => VISTA[x[0]]?.[1] || 150, due = giu.filter(x => !VISTA[x[0]]).length && giu.reduce((n, x) => n + largo(x), 0) > 420;
  const riga = (r, z, rot) => { $('mezzi').querySelector(r).innerHTML = z.map((x, i) => { const [a, w] = rot ? [0, 196] : VISTA[x[0]] || [0, 150]; return `<svg style="--i:${i};flex-basis:${w}px" viewBox="${a} 0 ${w} ${rot ? 44 : 58}">${x[0] === 'metro' ? METRO(x[1].split(';')[0]) : DIS[x[0]]}</svg>`; }).join(''); };
  $('mezzi').classList.toggle('due', !!due); riga('.bin', su, true); riga('.str', due ? giu.filter(x => !VISTA[x[0]]) : giu); riga('.pic', due ? giu.filter(x => VISTA[x[0]]) : []);
  $('mezzi').setAttribute('aria-label', [...new Set(k.map(x => x[2]))].join(', '));
}

const testo = s => { s = s.replace(/P\.ZA /g, 'PIAZZA ').replace(/L\.GO /g, 'LARGO ').replace(/STAZ\.NE /g, 'STAZIONE ').replace(/ \(H\)$/, ''); const x = s === s.toUpperCase() || s === s.toLowerCase() ? s.toLowerCase().replace(/(^|[\s'./(-])([a-zà-ù])/g, (m, a, b) => a + b.toUpperCase()).replace(/\s*\((M[a-c][^)]*)\)/i, ' (metro)').replace(/\//g, ', ') : s; return x; }, nome = s => esc(testo(s));

function motivi(l) {
  const min = f => Math.min(...l.map(f)), una = f => l.filter(v => f(v) === min(f)).length === 1;
  return l.map((v, i) => {
    const m = [];
    if (verso === 'partenza' && v.arriva === min(x => x.arriva)) m.push(L('arrivi prima'));
    if (verso === 'arrivo' && v.parte === Math.max(...l.map(x => x.parte))) m.push(L('parti più tardi'));
    if (v.durata === min(x => x.durata) && una(x => x.durata)) m.push(L('viaggio più breve'));
    if (v.cambi === min(x => x.cambi) && una(x => x.cambi)) m.push(L(v.cambi ? 'meno cambi' : 'nessun cambio'));
    if (v.piedi === min(x => x.piedi) && una(x => x.piedi)) m.push(L('cammini meno'));
    const s = m.slice(0, 2).join(', ');
    return i ? (s ? s[0].toUpperCase() + s.slice(1) : L('Alternativa')) : L('Consigliato') + ': ' + (s || L('il miglior equilibrio tra tempo, cambi e cammino'));
  });
}
// costo stimato: biglietti singoli per un adulto, comprati prima di salire. Tariffe lette il 26 dicembre 2026 (vedi Info)
const euro = n => (+n).toLocaleString(LOC, { style: 'currency', currency: 'EUR' });
const FT = [[10, 1.1], [20, 1.5], [30, 2.1], [40, 2.6], [50, 3], [60, 3.6], [70, 4.1], [80, 4.6], [90, 5.1], [100, 5.6], [125, 7], [150, 8.4], [175, 9.7], [200, 11], [225, 12.3], [250, 13.5]], FC = [[10, 1.1], [20, 1.3], [30, 2.2], [40, 2.8], [50, 3.4], [60, 3.9], [70, 4.3], [80, 4.5], [90, 5], [100, 5.3], [125, 6.1], [150, 6.9]];
// treni regionali fuori dal Lazio: tariffa 39 delle Marche (Trenitalia, in vigore nel 2026) come riferimento alto; le regioni meno care stanno intorno al 60%
const FM = [[10, 2.1], [20, 2.7], [30, 3.95], [40, 4.95], [50, 5.8], [60, 6.45], [70, 7.5], [80, 8.25], [90, 9.2], [100, 10.2], [110, 11.15], [120, 12.35], [130, 13.05], [140, 13.55], [150, 14.55], [160, 15.5], [170, 16.2], [180, 17.25], [190, 17.95], [200, 18.8], [220, 20.7], [240, 22.45], [260, 24.35], [280, 26.15], [300, 28.1], [320, 29.85], [340, 31.75], [360, 33.65], [380, 35.45], [400, 37.4], [420, 39.3], [440, 41.15], [460, 43], [480, 44.85], [500, 46.8], [520, 48.45], [540, 50.15], [560, 52.05], [580, 53.85], [600, 55.65], [620, 57.45], [640, 59.2], [660, 61.05], [680, 62.8], [700, 64.55]];
const decimo = x => Math.round(x * 10) / 10, tra60 = (km, su = 1) => { const p = fascia(FM, km); return p ? [decimo(p * .6), decimo(p * su)] : null; }, scala = (pieno, giu, q) => [decimo(Math.max(giu, pieno * q)), decimo(pieno)];
const fascia = (T, km) => T.find(x => km <= x[0])?.[1] ?? null;
const ANELLO = /^(roma |appiano|capannelle|cesano|fidene|fiera di roma|gemelli|ipogeo|la giustiniana|la rustica|la storta|lunghezza|magliana|muratella|nuovo salario|olgiata|ottavia|palmiro togliatti|ponte galeria|ponte di nona|quattro venti|salone|serenissima|settebagni|torricola|tor sapienza|valle aurelia|val d ala|vigna clara|villa bonelli)/, FCO = /^fiumicino aeroporto/;
const lontano = (p, q) => { const r = Math.PI / 180; return Math.hypot((q[1] - p[1]) * r * Math.cos(p[0] * r), (q[0] - p[0]) * r) * 6371; };
function costo(v) {
  const b = v.tratti.filter(t => t.bus), voci = [], nelLazio = p => p[0] > 41.15 && p[0] < 42.95 && p[1] > 11.4 && p[1] < 14.05; const astral = {}; let bit = -999, treno = false, metroU = false;
  for (let i = 0; i < b.length; i++) {
    const t = b[i];
    if (t.ente === 'Astral') { if (!(t.p < astral[t.udr] + 100)) { astral[t.udr] = t.p; voci.push(['Astral', 1.1]); } continue; }
    if (t.ente === 'Laziomar') { const isola = /Formia/.test(t.da) ? t.a : t.da, v = /veloce/.test(t.n), m = +$('g').value.slice(5, 7), estate = m > 3 && m < 11; voci.push([t.ente, /Anzio/.test(t.da + t.a) ? 25.2 : /Ventotene/.test(isola) ? v ? 22.1 : estate ? 15.1 : 14.5 : v ? 27.35 : estate ? 18.4 : 17.5]); continue; }
    const kmT = t.m / 1000 * 1.05;
    if (t.tipo === 4) { voci.push([t.ente, /ACTV/.test(t.ente) ? 9.5 : null]); continue; }
    // prezzi che cambiano con l'anticipo: da una stima del prezzo più basso a una stima del prezzo pieno, secondo i chilometri
    if (LUNGHI.includes(t.ente)) { voci.push([t.ente, [decimo(Math.max(4, .035 * kmT)), decimo(Math.max(9, .085 * kmT))], 'd']); continue; }
    if (t.ente === 'Italo') { voci.push(['Italo', t.tipo === 2 ? scala(Math.max(9.9, 8 + .16 * kmT), 9.9, .3) : null, 'd']); continue; }
    if (t.ente === 'Trenitalia' && /^Frecc/.test(t.n)) { voci.push(['Trenitalia', scala(8 + .165 * kmT, 9.9, .3), 'd']); continue; }
    if (t.ente === 'Trenitalia' && !['Leonardo Express', 'Treno', 'Autobus sostitutivo'].includes(t.n)) { voci.push(['Trenitalia', scala(Math.max(7.9, 5 + .1 * kmT), 7.9, .35), 'd']); continue; }
    // altre regioni: treni locali e bus fuori città secondo i chilometri, mezzi di città con il biglietto urbano
    if (t.udr === 'z') { voci.push([t.ente, t.tipo === 2 ? tra60(kmT) : kmT > 20 ? tra60(kmT, 1.15) : [1.3, 2.5], 's']); continue; }
    if (t.ente === 'Trenitalia') {
      if (t.n === 'Leonardo Express') { voci.push([t.n, 14]); continue; }
      let j = i, km = t.m / 1000; while (b[j + 1]?.ente === 'Trenitalia' && ['Treno', 'Autobus sostitutivo'].includes(b[j + 1].n)) km += b[++j].m / 1000;
      const st = n => norm(n).replace(/^stazione (di )?/, ''), x = st(t.da), y = st(b[j].a), ax = ANELLO.test(x), ay = ANELLO.test(y); i = j; let p;
      if (FCO.test(x) || FCO.test(y)) p = (FCO.test(x) ? ay || /^parco leonardo/.test(y) : ax || /^parco leonardo/.test(x)) ? 8 : 11;
      else if (ax && ay) { if (t.p < bit + 100 && !treno) { treno = true; continue; } p = 1; }
      else { if (ax || ay) { const c = ax ? t.fa : b[j].fb; if (/^roma /.test(ax ? x : y)) km += lontano(c, [41.901, 12.501]); } p = nelLazio(t.fa) && nelLazio(b[j].fb) ? fascia(FT, km * 1.04) : tra60(km * 1.04); }
      voci.push(['Trenitalia', p, Array.isArray(p) ? 's' : '']); continue;
    }
    if (t.ente === 'Cotral' && t.tipo === 3) { const s = norm(t.da + ' ' + t.a); voci.push(['Cotral', /fiumicino/.test(s) && /aeroporto/.test(s) && /termini|tiburtina/.test(s) ? 5 : fascia(FC, t.m / 1000 * 1.08)]); continue; }
    if (t.ente === 'Cotral' && /Extraurbana/.test(t.area)) { voci.push(['Cotral', null]); continue; }
    // biglietto BIT: 100 minuti, un solo viaggio in metro anche cambiando linea
    const sot = t.tipo === 1, seguito = sot && b[i - 1]?.tipo === 1; if (t.p >= bit + 100 || (sot && metroU && !seguito)) { bit = t.p; metroU = treno = false; voci.push(['ATAC', 1.5]); } if (sot) metroU = true;
  }
  return voci;
}
// dove si comprano i biglietti: solo i canali ufficiali, letti il 26 dicembre 2026
const COTRAL_SHOP = 'https://ecommerce.ticketing.cotralspa.it/app/purchase/home';
const COMPRA = { ATAC: 'https://www.atac.roma.it/biglietti-e-abbonamenti/app-atac-roma', Cotral: COTRAL_SHOP, Astral: COTRAL_SHOP, Trenitalia: 'https://www.trenitalia.com/', 'Leonardo Express': 'https://www.trenitalia.com/', Terravision: 'https://www.terravision.eu/italiano/', 'SIT Bus Shuttle': 'https://www.sitbusshuttle.com/', 'T.A.M. Bus': 'https://www.tambus.it/', 'Rome Airport Bus (Schiaffini, Autostradale)': 'https://romeairportbus.it/', 'Trotta (Fiumicino)': 'https://www.trotta.it/active/fiumicino_tpl.aspx', Italo: 'https://www.italotreno.com/', FlixBus: 'https://www.flixbus.it/', 'BlaBlaCar Bus': 'https://www.blablacar.it/bus', Laziomar: 'https://www.laziomar.it/prenota', Toremar: 'https://www.toremar.it/', Delcomar: 'https://www.delcomar.it/', Itabus: 'https://www.itabus.it/' };
const compra = l => `<div class="cp"><p><strong>${L('Compra i biglietti online')}</strong></p><div>${l.map(k => `<a target="_blank" rel="noopener" translate="no" href="${COMPRA[k]}">${k} ↗</a>`).join('')}</div>${l.includes('Astral') ? `<p>${L('Per le linee Astral scegli lo stesso Comune come origine e destinazione.')}</p>` : ''}</div>`;
// taxi: tariffa di Roma Capitale in vigore dal 21 maggio 2026 (partenza, chilometri, minimo 9 euro); il massimo tiene conto del traffico
const FESTE = ['01-01', '01-06', '04-25', '05-01', '06-02', '06-29', '08-15', '11-01', '12-08', '12-25', '12-26'];
function costoTaxi(n, min, p, q) {
  const c = x => lontano(x, [41.895, 12.487]) < 2.6, f = x => lontano(x, [41.7936, 12.2517]) < 3; if (p && q && ((c(p) && f(q)) || (f(p) && c(q)))) return [55, 55];
  const g = $('g').value, h = Math.floor(min / 60) % 24, s = new Date(g + 'T12:00').getDay(), via = h < 6 || h >= 22 ? 7.5 : s === 0 || s === 6 || FESTE.includes(g.slice(5)) ? 5 : 3.5;
  const t = Math.max(9, via + Math.min(n, 5) * 1.33 + Math.max(0, Math.min(n, 15) - 5) * 1.45 + Math.max(0, n - 15) * 1.73); return [Math.round(t), Math.ceil(t * 1.35)];
}
const variano = () => `<p class="va">${L('Prezzi indicativi, possono variare: non ne siamo responsabili.')}</p>`;
const tra = ([a, b]) => a === b ? euro(a) : `${euro(a)} – ${euro(b)}`;
function prezzi(v) {
  const c = costo(v), noto = c.filter(x => x[1] !== null), tx = v.tratti.filter(t => t.taxi).map(t => costoTaxi(t.km, t.fine ? v.arriva - t.min : v.parte, t.q0, t.q1)); if (!c.length && !tx.length) return ['', ''];
  const g = new Map(); for (const [k, p] of c) g.set(k, [...(g.get(k) || []), p]); const giu = x => Array.isArray(x) ? x[0] : x, su = x => Array.isArray(x) ? x[1] : x, una = x => x === null ? '?' : Array.isArray(x) ? tra(x) : euro(x);
  // più tratti dello stesso gestore: con una stima si mostra la somma, altrimenti i singoli biglietti
  const voce = p => { const n = p.filter(x => x !== null); return p.length > 1 && n.some(Array.isArray) ? tra([n.reduce((a, x) => a + giu(x), 0), n.reduce((a, x) => a + su(x), 0)]) + (n.length < p.length ? ' + ?' : '') : p.map(una).join(' + '); };
  const tot = tx.reduce((n, x) => [n[0] + x[0], n[1] + x[1]], [noto.reduce((n, x) => n + giu(x[1]), 0), noto.reduce((n, x) => n + su(x[1]), 0)]), dove = [...g.keys()].filter(k => COMPRA[k]), nota = (k, t) => c.some(x => x[2] === k && x[1] !== null) ? `<p class="va">${L(t)}</p>` : '';
  return [`<p class="pz"><strong>${!noto.length && !tx.length ? L('Prezzo non disponibile') : L('Spesa indicativa: circa {p}', { p: tra(tot) })}</strong> <span>${[...[...g].map(([k, p]) => esc(k) + ' ' + voce(p)), ...tx.map(x => 'Taxi ' + tra(x))].join(', ')}</span></p>${noto.length && noto.length < c.length ? `<p class="va">${L('Il prezzo di alcuni tratti non è disponibile.')}</p>` : ''}${nota('d', 'I prezzi di Frecce, Intercity, Italo e bus a lunga percorrenza cambiano con l’anticipo: qui c’è una stima.')}${nota('s', 'Fuori dal Lazio il prezzo è una stima: ogni regione e ogni città ha le sue tariffe.')}${variano()}${v.tratti.some(t => t.tipo === 4) ? avviso(L('Con il mare mosso la nave può non partire: controlla con la compagnia. Può aggiungersi la tassa di sbarco.')) : ''}`, dove.length ? compra(dove) : ''];
}
const km = n => (+n).toLocaleString(LOC, { maximumFractionDigits: n < 10 ? 1 : 0 }) + ' km';
// taxi e Uber: si aprono solo se l'utente tocca il collegamento
const uber = (p, q) => 'https://m.uber.com/ul/?action=setPickup' + [['pickup', p], ['dropoff', q]].filter(x => x[1]).map(([k, x]) => `&${k}[latitude]=${x[0].toFixed(5)}&${k}[longitude]=${x[1].toFixed(5)}&${k}[nickname]=${x[0].toFixed(4)},${x[1].toFixed(4)}`).join('');
const inRoma = p => lontano(p, [41.893, 12.494]) < 15 || lontano(p, [41.745, 12.33]) < 9 || lontano(p, [41.7936, 12.2517]) < 3;
const negozio = n => (/iPhone|iPad|Mac/.test(navigator.userAgent) ? 'https://apps.apple.com/it/search?term=' : 'https://play.google.com/store/search?c=apps&q=') + encodeURIComponent(n);
const TEL = { roma: [['Roma Capitale', '060609'], ['Radiotaxi 3570', '063570'], ['Pronto Taxi', '066645'], ['La Capitale', '064994']], castelli: [['Radio Taxi Castelli Romani', '0691522']] };
const inCastelli = p => p[0] > 41.64 && p[0] < 41.84 && p[1] > 12.58 && p[1] < 12.83;
const telefoni = l => l.map(x => `<a href="tel:${x[1]}">${x[0]}<b dir="ltr">${x[1]}</b></a>`).join('');
const appTaxi = (p, q) => (!p || inRoma(p) ? ['itTaxi', 'FREENOW', 'Chiama Taxi 060609'] : ['itTaxi', 'FREENOW']).map(n => `<a target="_blank" rel="noopener" href="${esc(negozio(n))}">${n}</a>`).join('') + `<a target="_blank" rel="noopener" href="${esc(p ? uber(p, q) : negozio('Uber'))}">Uber</a>`;
const taxi = (p, q, t) => { const n = [...(inCastelli(p) ? TEL.castelli : []), ...(inRoma(p) ? TEL.roma : [])], c = x => lontano(x, [41.895, 12.487]) < 2.6, f = x => lontano(x, [41.7936, 12.2517]) < 3; return `<div class="tx"><p><strong>${L(t)}</strong></p><p>Taxi, ${L('Spesa indicativa: circa {p}', { p: tra(costoTaxi(lontano(p, q) * 1.35, $('o').value.split(':').reduce((h, x) => h * 60 + +x, 0), p, q)) })}</p>${variano()}${(c(p) && f(q)) || (f(p) && c(q)) ? `<p>${L('Tra Fiumicino aeroporto e il centro di Roma, dentro le Mura Aureliane, il taxi ha una tariffa fissa: {p}.', { p: euro(55) })}</p>` : ''}${n.length ? `<p>${L('Chiama un taxi')}</p><div class="tel">${telefoni(n)}</div>` : ''}<p>${L('App consigliate')}</p><div class="tel ap">${appTaxi(p, q)}</div><a target="_blank" rel="noopener" href="https://www.google.com/maps/search/taxi/@${p[0].toFixed(5)},${p[1].toFixed(5)},13z">${L('Cerca un taxi vicino')}</a></div>`; };
// voli: orari, compagnie e terminal restano sul sito ufficiale, sempre aggiornato
// aeroporti d'Italia con voli di linea: [sigla, nome, latitudine e longitudine del terminal (OpenStreetMap), sito ufficiale, pagina ufficiale dei voli in partenza, in arrivo, altre parole per cercarlo, 1 se la pagina non e' in tempo reale].
// Pagine controllate una per una il 27 dicembre 2026; dove l'aeroporto non ha una pagina dei voli si apre il sito, e dove il sito non si lascia leggere dai programmi vale l'indirizzo trovato con Google.
const ADRV = (k, t) => `https://www.adr.it/it/pax-${k}-voli-in-tempo-reale?p_p_id=3_WAR_realtimeflightsportlet&p_p_lifecycle=0&p_p_state=normal&p_p_mode=view&_3_WAR_realtimeflightsportlet_tab=${t}&_3_WAR_realtimeflightsportlet_searchType=completeSmall`;
const AEROPORTI = [
  ['FCO', 'Roma Fiumicino', 41.7936, 12.2517, 'https://www.adr.it/fiumicino', ADRV('fco', 'departure'), ADRV('fco', 'arrival'), 'leonardo da vinci'],
  ['CIA', 'Roma Ciampino', 41.7994, 12.5949, 'https://www.adr.it/ciampino', ADRV('cia', 'departure'), ADRV('cia', 'arrival'), 'pastine'],
  ['AHO', 'Alghero', 40.63114, 8.2957, 'https://www.aeroportodialghero.it/', 'https://www.aeroportodialghero.it/voli/i-voli-di-oggi/?type=departures', 'https://www.aeroportodialghero.it/voli/i-voli-di-oggi/?type=arrivals', 'fertilia riviera del corallo'],
  ['AOI', 'Ancona', 43.60884, 13.35756, 'https://www.ancona-airport.com/', 'https://www.ancona-airport.com/passeggeri/voli/partenze/', 'https://www.ancona-airport.com/passeggeri/voli/arrivi/', 'falconara marche sanzio'],
  ['BRI', 'Bari', 41.13455, 16.76418, 'https://www.aeroportidipuglia.it/', '', '', 'palese karol wojtyla'],
  ['BGY', 'Bergamo Orio al Serio', 45.66592, 9.69869, 'https://www.milanbergamoairport.it/', 'https://www.milanbergamoairport.it/it/voli-tempo-reale/', '', 'milano bergamo caravaggio'],
  ['BLQ', 'Bologna', 44.52952, 11.29293, 'https://www.bologna-airport.it/', 'https://www.bologna-airport.it/voli/vola-da-bologna/voli-in-tempo-reale/?idC=62178', '', 'marconi borgo panigale'],
  ['BZO', 'Bolzano', 46.4625, 11.33001, 'https://www.bolzanoairport.it/it/', 'https://www.bolzanoairport.it/it/voli-di-linea', '', 'bozen dolomiti', 1],
  ['BDS', 'Brindisi', 40.65797, 17.93917, 'https://www.aeroportidipuglia.it/', '', '', 'salento casale papola'],
  ['CAG', 'Cagliari', 39.25395, 9.06015, 'https://www.sogaer.it/', 'https://www.sogaer.it/it/voli-tempo-reale', '', 'elmas'],
  ['CTA', 'Catania', 37.47017, 15.06545, 'https://www.aeroporto.catania.it/', 'https://www.aeroporto.catania.it/voli', '', 'fontanarossa bellini'],
  ['CIY', 'Comiso', 36.99833, 14.60715, 'https://www.aeroportodicomiso.eu/', '', '', 'ragusa pio la torre'],
  ['CRV', 'Crotone', 38.99492, 17.07731, 'https://sacal.it/', '', '', 'sant anna pitagora'],
  ['CUF', 'Cuneo', 44.54755, 7.61859, 'https://cuneoairport.com/', '', '', 'levaldigi'],
  ['EBA', 'Isola d’Elba', 42.76278, 10.2375, 'https://www.elbaisland-airport.it/', '', '', 'marina di campo la pila'],
  ['FLR', 'Firenze', 43.8022, 11.20097, 'https://firenze-airport.it/', 'https://firenze-airport.it/it/passeggeri/voli/partenze', 'https://firenze-airport.it/it/passeggeri/voli/arrivi', 'peretola vespucci'],
  ['FOG', 'Foggia', 41.43397, 15.54398, 'https://www.aeroportidipuglia.it/', '', '', 'gino lisa'],
  ['FRL', 'Forlì', 44.19826, 12.07068, 'https://www.forli-airport.com/', '', '', 'ridolfi'],
  ['GOA', 'Genova', 44.41487, 8.85051, 'https://www.airport.genova.it/', 'https://www.airport.genova.it/orario-voli/', '', 'cristoforo colombo sestri'],
  ['SUF', 'Lamezia Terme', 38.90941, 16.24539, 'https://sacal.it/it/lamezia-terme/', '', '', 'sant eufemia calabria'],
  ['LMP', 'Lampedusa', 35.50061, 12.61896, 'https://aeroportodilampedusa.it/', 'https://aeroportodilampedusa.it/voli', '', ''],
  ['LIN', 'Milano Linate', 45.46135, 9.27937, 'https://www.milanolinate-airport.com/it', 'https://www.milanolinate-airport.com/it/voli/partenze', 'https://www.milanolinate-airport.com/it/voli/arrivi', 'forlanini'],
  ['MXP', 'Milano Malpensa', 45.62775, 8.7143, 'https://www.milanomalpensa-airport.com/it', 'https://www.milanomalpensa-airport.com/it/voli/partenze', 'https://www.milanomalpensa-airport.com/it/voli/arrivi', 'terminal 1'],
  ['NAP', 'Napoli', 40.8779, 14.28241, 'https://www.aeroportodinapoli.it/it/', 'https://www.aeroportodinapoli.it/it/partenze', 'https://www.aeroportodinapoli.it/it/arrivi', 'capodichino'],
  ['OLB', 'Olbia', 40.90328, 9.5162, 'https://www.geasar.it/', 'https://www.geasar.it/voli/i-voli-di-oggi/?type=departures', 'https://www.geasar.it/voli/i-voli-di-oggi/?type=arrivals', 'costa smeralda'],
  ['PMO', 'Palermo', 38.18631, 13.10508, 'https://www.aeroportodipalermo.it/', 'https://www.aeroportodipalermo.it/voli/', '', 'punta raisi falcone borsellino cinisi'],
  ['PNL', 'Pantelleria', 36.81838, 11.96721, 'https://www.aeroportodipantelleria.it/', 'https://www.aeroportodipantelleria.it/info-voli/arrivi-partenze/', '', ''],
  ['PMF', 'Parma', 44.82142, 10.29757, 'https://www.parma-airport.it/', 'https://www.parma-airport.it/it/flights.aspx', '', 'giuseppe verdi'],
  ['PEG', 'Perugia', 43.09502, 12.50288, 'https://www.airport.umbria.it/', '', '', 'umbria san francesco assisi sant egidio'],
  ['PSR', 'Pescara', 42.43012, 14.18796, 'https://www.abruzzoairport.com/', 'https://www.abruzzoairport.com/index.php/voli-in-tempo-reale/', '', 'abruzzo'],
  ['PSA', 'Pisa', 43.69837, 10.39939, 'https://pisa-airport.it/', 'https://pisa-airport.it/it/passeggeri/voli/partenze', 'https://pisa-airport.it/it/passeggeri/voli/arrivi', 'galileo galilei san giusto'],
  ['REG', 'Reggio Calabria', 38.07412, 15.65356, 'https://sacal.it/it/reggio-calabria/', '', '', 'stretto tito minniti'],
  ['RMI', 'Rimini', 44.02265, 12.61922, 'https://riminiairport.com/it/', 'https://riminiairport.com/it/voli/', '', 'fellini san marino miramare'],
  ['QSR', 'Salerno', 40.62025, 14.92054, 'https://www.aeroportosalerno.it/it/', 'https://www.aeroportosalerno.it/it/partenze-in-tempo-reale', 'https://www.aeroportosalerno.it/it/arrivi-in-tempo-reale', 'costa d amalfi pontecagnano'],
  ['TRN', 'Torino', 45.19132, 7.64397, 'https://www.aeroportoditorino.it/it', 'https://www.aeroportoditorino.it/it/tofly/voli/partenze-arrivi', 'https://www.aeroportoditorino.it/it/tofly/voli/partenze-arrivi?set=arrivi', 'caselle sandro pertini'],
  ['TPS', 'Trapani', 37.90181, 12.49613, 'https://www.airgest.it/', 'https://www.airgest.it/voli-del-giorno', '', 'birgi marsala vincenzo florio'],
  ['TSF', 'Treviso', 45.65463, 12.20458, 'https://www.trevisoairport.it/it_it', 'https://www.trevisoairport.it/it_it/voli/partenze', 'https://www.trevisoairport.it/it_it/voli/arrivi', 'canova sant angelo venezia'],
  ['TRS', 'Trieste', 45.82141, 13.48544, 'https://triesteairport.it/it/', '', '', 'ronchi dei legionari friuli'],
  ['VCE', 'Venezia', 45.50479, 12.3395, 'https://www.veneziaairport.it/it_it', 'https://www.veneziaairport.it/it_it/voli/partenze', 'https://www.veneziaairport.it/it_it/voli/arrivi/', 'marco polo tessera'],
  ['VRN', 'Verona', 45.40281, 10.9071, 'https://www.aeroportoverona.it/it_it', 'https://www.aeroportoverona.it/it_it/voli/partenze', 'https://www.aeroportoverona.it/it_it/voli/arrivi/', 'catullo villafranca']
];
const AEREI = new Map(AEROPORTI.map(x => [x[0].toLowerCase(), x])), raggioScalo = x => x[0] === 'FCO' ? 4 : x[0] === 'MXP' ? 3.2 : 1.6; let volo = ['fco', 'departure'];
const nomeScalo = k => k === 'fco' ? L('Aeroporto di Fiumicino') : k === 'cia' ? L('Aeroporto di Ciampino') : L('Aeroporto di {x}', { x: AEREI.get(k)[1] }), luogoScalo = k => k === 'fco' ? 'Fiumicino aeroporto, terminal' : k === 'cia' ? 'Ciampino aeroporto' : AEREI.get(k)[1] + ' aeroporto';
// terminal di partenza a Fiumicino: voli del tabellone ADR del 26 dicembre 2026 e avvisi ADR sulla pagina dei terminal
const TERMINAL = { 1: 'Aegean, Aeroitalia, Air Europa, Air France, airBaltic, AlbaStar, Austrian, Brussels Airlines, Bulgaria Air, Croatia Airlines, Dan Air, easyJet, Eurowings, Iberia, ITA Airways, KLM, KM Malta Airlines, Ryanair, TAP, Tarom, Transavia', 3: 'Aer Lingus, Aerolíneas Argentinas, Air Algérie, Air Cairo, British Airways, Neos, Pegasus, Qatar Airways, Royal Air Maroc, Saudia, Turkish Airlines, Wizz Air' }; let ter = 0;
const compagnie = () => { const l = Object.entries(TERMINAL).flatMap(([t, c]) => c.split(', ').map(n => [n, t])).filter(x => !ter || +x[1] === ter).sort((a, b) => a[0].localeCompare(b[0])); return `<details class="cmp"${ter ? ' open' : ''}><summary>${L('Compagnie e terminal di partenza')}</summary>${volo[0] === 'cia' ? '<p><strong>Ciampino</strong>: Ryanair</p>' : `<div class="filtri">${[[0, L('Tutte')], [1, 'Terminal 1'], [3, 'Terminal 3']].map(([t, n]) => `<button type="button" data-ter="${t}" aria-pressed="${ter === t}">${n}</button>`).join('')}</div><ul>${l.map(x => `<li>${x[0]} <b>T${x[1]}</b></li>`).join('')}</ul>`}<p>${L('Elenco del {d}, non completo. Controlla sempre la carta d’imbarco e il tabellone.', { d: lungo('2026-12-26') })}</p></details>`; };
const tabellone = (k = volo[0], t = volo[1]) => { const x = AEREI.get(k); return (t === 'arrival' && x[6]) || x[5] || x[4]; };
const dentroVoli = () => { const x = AEREI.get(volo[0]), due = !!x[6], b = (v, t) => `<button type="button" data-volo="${v}" data-i="1" aria-pressed="${volo[1] === v}">${t}</button>`, t = !x[5] ? L('Sito ufficiale') : x[8] ? L('Orario dei voli') : L('Voli in tempo reale'); return `<strong>✈ ${L('Voli in tempo reale')}</strong><p>${L('Orari, compagnie, terminal e ritardi di ogni volo, sul sito ufficiale dell’aeroporto.')}</p>${due ? `<div class="filtri">${b('departure', L('Partenze'))}${b('arrival', L('Arrivi'))}</div>` : ''}<a target="_blank" rel="noopener" href="${esc(tabellone())}">${t}: ${esc(x[1])}${due ? ', ' + L(volo[1] === 'arrival' ? 'Arrivi' : 'Partenze') : ''} ↗</a>${SCALI[volo[0]] ? compagnie() : ''}`; };
const voli = (...l) => { if (l.length) { const a = AEROPORTI.find(x => l.some(p => dist(p[2], p[3], x[2], x[3]) < raggioScalo(x))); if (!a) return ''; volo = [a[0].toLowerCase(), dist(l[0][2], l[0][3], a[2], a[3]) < raggioScalo(a) ? 'arrival' : 'departure']; } return `<div class="tx vo">${dentroVoli()}</div>`; };
document.addEventListener('click', e => { const b = e.target.closest('[data-volo],[data-ter]'); if (!b) return; if (b.dataset.ter) ter = +b.dataset.ter; else volo[b.dataset.i] = b.dataset.volo; document.querySelectorAll('.vo').forEach(x => { x.innerHTML = dentroVoli(); }); });
// filtri: mezzi da usare e ordine dei risultati, ricordati sul telefono
let modi = [0, 1, 2, 3, 4], ordina = 'Consigliato';
const maiu = t => t[0].toUpperCase() + t.slice(1);
function filtri() {
  const b = (d, on, t) => `<button type="button" ${d} aria-pressed="${on}">${esc(maiu(t))}</button>`;
  $('filtri').innerHTML = `<summary>${L('Filtri')}${modi.length < 5 || ordina !== 'Consigliato' ? ' •' : ''}</summary><div class="filtri">${[[3, L('Autobus')], [2, L('Treni')], [1, 'Metro'], [0, 'Tram'], [4, L('Navi')]].map(([m, t]) => b(`data-m="${m}"`, modi.includes(m), t)).join('')}</div><div class="filtri">${['Consigliato', 'viaggio più breve', 'meno cambi', 'cammini meno', 'più economico'].map(o => b(`data-o="${o}"`, o === ordina, L(o))).join('')}</div>`;
}
// mezzo con cui iniziare il viaggio
let primo = '';
const mezziPrimi = () => { $('primo').innerHTML = [['', L('Qualsiasi mezzo')], ['cotral', L('Autobus') + ' Cotral'], ['atac', L('Autobus') + ' ATAC (Roma)'], ['astral', L('Autobus') + ' Astral'], ['treno', L('Treno')], ['metro', 'Metro'], ['tram', 'Tram'], ['pullman', 'FlixBus, BlaBlaCar Bus'], ['nave', L('Nave')]].map(([k, t]) => `<option value="${k}"${k === primo ? ' selected' : ''}>${esc(maiu(t))}</option>`).join(''); };
$('primo').addEventListener('change', e => { primo = e.target.value; if (scelta.da && scelta.a) cerca(); });
$('filtri').addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b) return;
  if (b.dataset.o) ordina = b.dataset.o; else { const m = +b.dataset.m, n = modi.includes(m) ? modi.filter(x => x !== m) : [...modi, m]; if (!n.length) return; modi = n; }
  filtri(); if (scelta.da && scelta.a) cerca();
});
// senza una ricerca il disegno mostra tutti i mezzi
const riposo = () => { mezzi([['metro', colore({ bus: 1, ente: 'Atac', tipo: 1, n: 'MEA' }), 'Metro'], ['tram', '', 'Tram'], ['metromare', '', 'Metromare'], ['treno', '', 'Trenitalia'], ['leonardo', '', 'Leonardo Express'], ['freccia', '', 'Frecciarossa'], ['intercity', '', 'Intercity'], ['cotral', '', 'Cotral'], ['atac', '', 'ATAC'], ['astral', '', 'Astral'], ['navetta', '', 'Fiumicino'], ['pullman', '', 'Pullman'], ['nave', '', L('Nave')], ['taxi', '', 'Taxi'], ['uber', '', 'NCC, Uber'], ['sharing', '', 'Car sharing'], ['bici', '', L('Bicicletta')], ['piedi', '', L('a piedi')]]); scenari(giroItalia()); };
// azzera: svuota partenza, destinazione, filtri e risultati e rimette giorno e ora di adesso
$('azzera').addEventListener('click', () => { ricerca++; setTimeout(ricorda);
  id++; scelta = { da: null, a: null }; trovati = []; $('da').value = $('a').value = ''; $('ris').innerHTML = '';
  modi = [0, 1, 2, 3, 4]; ordina = 'Consigliato'; primo = ''; mezziPrimi(); svelti(); filtri(); $('m-p').click();
  $('g').value = giornoVero(); $('o').value = hm(adesso()); riposo(); scrollTo(0, 0);
});
let scioperi = null, STATO = null, NOVITA = null, attesaSt = null;
// stato delle fonti (stato.json): dice quali orari sono finiti. Se non si legge nessuna corsa si puo' dare per certa, e si riprova alla richiesta dopo.
// Chi ne ha bisogno aspetta al massimo sei secondi
const leggiStato = () => STATO || !leggiJ ? Promise.resolve() : attesaSt ||= leggiJ('dati/stato.json').then(x => { const o = y => y && typeof y === 'object' && !Array.isArray(y); if (!o(x) || !o(x.scaduti)) throw 0; STATO = x; infoStato(); if (elenco.length) disegnaLinee(true); }).catch(() => { attesaSt = null; });
const aspettaStato = () => Promise.race([leggiStato(), new Promise(r => setTimeout(r, 6000))]), senzaStato = () => STATO ? '' : `<p class="avv2">⚠ ${L('Non riesco a controllare se questi orari sono ancora in vigore: verifica con l’azienda.')}</p>`;
// i file che arrivano dalla rete sono dati, non pagine: si tengono solo le voci fatte come ci si aspetta, i testi si mostrano sempre come testo
// e l'indirizzo della fonte vale solo se e' un sito pubblico italiano (.gov.it)
const eGiorno = x => typeof x === 'string' && /^\d{4}-\d\d-\d\d$/.test(x);
// un luogo e' buono se ha nome, tipo e coordinate: gli altri si scartano invece di far cadere l'app
const eLuogo = x => Array.isArray(x) && typeof x[0] === 'string' && x[0] && typeof x[1] === 'string' && Number.isFinite(x[2]) && Number.isFinite(x[3]);
function soloScioperi(s) {
  const t = x => typeof x === 'string' ? x.slice(0, 300) : ''; if (!s || !Array.isArray(s.elenco)) return null;
  return { fonte: /^https:\/\/[a-z0-9.-]+\.gov\.it\//.test(s.fonte || '') ? s.fonte : 'https://scioperi.mit.gov.it/mit2/public/scioperi', elenco: s.elenco.filter(x => x && eGiorno(x.dal) && eGiorno(x.al)).map(x => ({ ...x, ore: t(x.ore), aziende: t(x.aziende), fasce: t(x.fasce), ente: Array.isArray(x.ente) ? x.ente.filter(y => typeof y === 'string') : undefined })) };
}
const data = g => { const [y, m, d] = g.split('-').map(Number); return new Date(y, m - 1, d).toLocaleDateString(LOC, { weekday: 'short', day: 'numeric', month: 'long' }); };
// nel Lazio o subito accanto (due rettangoli, tolta la conca di Terni): serve per gli scioperi che riguardano solo Roma e il Lazio e per mettere prima i luoghi del Lazio nella ricerca
const nelLazio = (la, lo) => la > 40.78 && la < 42.84 && (la >= 41.9 ? lo > 11.45 && lo < 13.35 && !(la > 42.48 && lo > 12.28 && lo < 12.76) : lo > 11.95 && lo < (la < 41.35 ? 13.88 : 14.03));
function avvisoScioperi(g) {
  // gli scioperi solo di Roma e del Lazio non si mostrano a chi viaggia tutto fuori dal Lazio
  const qui = !scelta.da || !scelta.a || nelLazio(scelta.da[2], scelta.da[3]) || nelLazio(scelta.a[2], scelta.a[3]);
  // solo gli scioperi del giorno scelto: quelli dei giorni dopo non si mostrano
  const e = (scioperi?.elenco || []).filter(x => !x.fuori && (qui || !x.lazio) && x.dal <= g && x.al >= g); if (!e.length) return '';
  return `<details class="sci" open><summary>⚠ ${L('Sciopero')}: ${data(g)}</summary><ul>${e.map(x => `<li><strong>${data(x.dal)}${x.al !== x.dal ? ' – ' + data(x.al) : ''}</strong>, ${esc(x.ore)}<br>${L(x.chi === 'treni' ? 'Treni' : 'Bus e metro')}${x.aziende ? ' (' + esc(x.aziende) + ')' : ''}${x.stato === 'possibile' ? ', ' + L('possibile, da confermare') : ''}${x.fasce ? '<br>' + L('Fasce garantite: {x}', { x: esc(x.fasce) }) : ''}</li>`).join('')}</ul><p>${L('Controlla prima di partire.')} <a target="_blank" rel="noopener" href="${esc(scioperi.fonte)}">scioperi.mit.gov.it</a></p></details>`;
}
function scegli(k, l) { scelta[k] = l; $(k).value = l[0]; }
// minuti liberi prima di salire sul mezzo k: da quando arrivi alla fermata (tratto a piedi compreso) a quando parte; null se non è un cambio
function margine(T, k) { if (!T[k]?.bus) return null; let j = k - 1, piedi = 0; while (j >= 0 && !T[j].bus && !T[j].nav) { piedi += T[j].taxi ? 0 : T[j].min || 0; j--; } return j >= 0 && T[j].bus ? T[k].p - T[j].r - piedi : null; }
// coincidenza stretta: 3 minuti o meno prima di un mezzo che non sia la metro (che passa spesso: se la perdi prendi la successiva)
const stretta = (T, k) => { const n = margine(T, k); return n !== null && n <= 3 && T[k].tipo !== 1 ? Math.max(0, n) : null; }, testoStretta = n => n < 1 ? L('Coincidenza stretta: nessun margine') : L('Coincidenza stretta: solo {n} min', { n });
// sciopero che tocca i mezzi di questo percorso nella data scelta
const colpito = (x, t) => t.bus && !(x.lazio && t.fa && t.fb && !nelLazio(...t.fa) && !nelLazio(...t.fb)) && (x.ente ? x.ente.includes(t.ente) : x.chi === 'treni' ? t.tipo === 2 : [0, 1, 3].includes(t.tipo) && !LUNGHI.includes(t.ente) && t.ente !== 'Trenitalia');
function scioperoPer(v) {
  const g = $('g').value;
  return (scioperi?.elenco || []).filter(x => x.dal <= g && x.al >= g && v.tratti.some(t => colpito(x, t))).map(x => `<p class="avv2">⚠ ${L('Sciopero')}: ${esc(x.aziende || '')}, ${esc(x.ore || '')}${x.stato === 'possibile' ? ', ' + L('possibile, da confermare') : ''}${x.fasce ? '. ' + L('Fasce garantite: {x}', { x: esc(x.fasce) }) : ''}. ${L('Controlla prima di partire.')}</p>`).join('');
}
// metro di Roma senza orari validi (stato.json, «degradato»): linea per linea, i giorni che mancano nel file di Roma. Quei giorni la metro non e' nei percorsi
const metroManca = g => Object.entries(STATO?.degradato?.metro?.linee || {}).filter(([l, v]) => /^[A-Z]\d?$/.test(l) && Array.isArray(v?.giorni) && v.giorni.includes(g)).sort();
function avvisoMetro(g) {
  const m = metroManca(g); if (!m.length) return ''; const d = m.map(x => x[1].letto).filter(eGiorno).sort()[0];
  return avviso(`<strong>${L('Metro di Roma, linee {x}', { x: esc(m.map(x => x[0]).join(', ')) })}</strong>: ${segnoStato('ignoto', g)}. ${L('In questo giorno la metro non è nei percorsi.')} ${esc(testoFonti([['Roma Mobilità', '', '', d || '']]))}.`);
}
// orario finito: l'azienda ha pubblicato gli orari fino a un certo giorno (stato.json); per i giorni dopo restano le linee con l'ultimo orario noto, e lo diciamo
const dataAnno = g => { const [y, m, d] = g.split('-').map(Number); return new Date(y, m - 1, d).toLocaleDateString(LOC, { day: 'numeric', month: 'long', year: 'numeric' }); };
const finitoIl = (t, zona, g) => { const d = STATO?.scaduti?.[t.udr === 'z' ? zona : '']?.[t.ente === 'Astral' ? 'Astral|' + (t.udr || 4) : t.ente]; return eGiorno(d) && g > d ? d : ''; };
const testoFinito = d => L('Orario pubblicato fino al {d}: per questo giorno vale l’ultimo orario noto. Verifica con l’azienda.', { d: dataAnno(d) });
// orario che parte piu' avanti: l'azienda ha pubblicato solo quello (stato.json, futuri). Per i giorni che vengono prima le linee ci sono gia'
// con quell'orario, e lo diciamo; dal giorno di partenza l'orario vale normalmente e l'avviso non c'e' piu'
const futuroDal = (t, zona, g) => { const d = STATO?.futuri?.[t.udr === 'z' ? zona : '']?.[t.ente === 'Astral' ? 'Astral|' + (t.udr || 4) : t.ente]; return eGiorno(d) && g < d ? d : ''; };
const testoFuturo = d => L('Orario in vigore dal {d}: per questo giorno vale già l’orario nuovo. Verifica con l’azienda.', { d: dataAnno(d) });
function finitoPer(v) {
  const g = $('g').value, z = zonaDi(scelta.da), chi = new Map(), poi = new Map();
  for (const t of v.tratti) { const d = t.bus && finitoIl(t, t.z ?? z, g), f = t.bus && futuroDal(t, t.z ?? z, g); if (d) chi.set(gestore(t), d); if (f) poi.set(gestore(t), f); }
  const b = v.tratti.filter(t => t.bus), s = !b.length ? '' : b.some(t => statoCorse(t, t.z ?? z, g, salita(t)) === 'ignoto') ? 'ignoto' : 'previsto';
  // da quando abbiamo il file: lo dice la fermata di salita, che conosce la sua fonte
  const fonti = [...new Map(s === 'ignoto' ? b.flatMap(t => statoVoce(salita(t), g)?.fonti || []).map(f => [f[0], f]) : []).values()];
  return (s === 'ignoto' ? `<p class="avv2">${segnoStato(s, g)}.${fonti.length ? ' ' + esc(testoFonti(fonti)) + '.' : ''}</p>` : s ? `<p class="sta">${segnoStato(s, g)}</p>` : '') + [...chi].map(([a, d]) => `<p class="avv2">⚠ <span translate="no">${esc(a)}</span>: ${testoFinito(d)}</p>`).join('') + [...poi].map(([a, d]) => `<p class="avv2">⚠ <span translate="no">${esc(a)}</span>: ${testoFuturo(d)}</p>`).join('');
}
// viaggio di notte nel giorno in cui cambia l'ora: fra le 2 e le 3 gli orari pubblicati possono non valere (un'ora non esiste o si ripete)
function oraPer(v) {
  const g = $('g').value, [y, m, d] = g.split('-').map(Number), T = v.tratti.filter(t => t.bus), fra = (a, b) => T.some(t => t.p < b && t.r >= a);
  return (cambiaOra(g) && fra(60, 240)) || (cambiaOra(iso(new Date(y, m - 1, d + 1))) && fra(1500, 1680)) ? `<p class="avv2">⚠ ${L('In questa notte cambia l’ora: gli orari tra le 2 e le 3 possono non valere. Verifica con l’azienda.')}</p>` : '';
}
// maltempo adesso vicino alla partenza (pioggia forte, neve, nebbia, temporale, raffiche): solo per chi parte entro tre ore
function maltempo(min) {
  if ($('g').value !== iso(oraItalia()) || Math.abs(min - adesso()) > 180) return ''; const m = meteoDi([scelta.da[2], scelta.da[3]]);
  return m && (m.c >= 95 || [45, 48, 65, 67, 73, 75, 82, 86].includes(m.c) || m.r >= 70) ? `<p class="avv2">⚠ ${L('Maltempo in zona: possibili ritardi.')}</p>` : '';
}
function carta(v, titolo, i) {
  const T = v.tratti, strip = T.map(t => t.bus || t.nav ? `<span class="t" style="--ente:${colore(t)}">${esc(linea(t))}</span>` : t.taxi ? '<span class="t" style="--ente:#f4d548;--testo:#131c2b">Taxi</span>' : t.min > 1 ? `<span class="pi">${L('a piedi')} ${minuti(t.min)}</span>` : '').join('');
  // attesa alla fermata prima di salire sul mezzo k: da quando ci arrivi (tratto a piedi compreso) a quando parte
  const sosta = k => { const n = margine(T, k), s = stretta(T, k); return s !== null ? `<b class="tardi">⚠ ${testoStretta(s)}</b>` : n === null || n < 1 ? '' : L('Attesa: {n} min', { n }); };
  // avvisi in cima alla scheda: sciopero nella data scelta e cambi con pochi minuti di margine
  const stretti = T.map((t, k) => stretta(T, k)).filter(n => n !== null), avvisi = scioperoPer(v) + finitoPer(v) + oraPer(v) + (Array.isArray(v.giro) ? `<p class="avv2">⚠ ${L('Giro lungo: {a} di viaggio per {b} in linea d’aria. Può costare di più: controlla se ti conviene.', { a: km(+v.giro[0]), b: km(+v.giro[1]) })}</p>` : '') + (stretti.length ? `<p class="avv2">⚠ ${testoStretta(Math.min(...stretti))}</p>` : '');
  const tabellone = t => t.tipo === 2 && ['Trenitalia', 'Italo', 'Trenord'].includes(t.ente) ? `<a class="tab" target="_blank" rel="noopener" href="${RFI[t.da] ? `https://iechub.rfi.it/ArriviPartenze/${['en', 'fr', 'de'].includes(LINGUA) ? LINGUA + '/' : ''}ArrivalsDepartures/Monitor?PlaceId=${encodeURIComponent(RFI[t.da])}&amp;Arrivals=False` : 'https://www.viaggiatreno.it/infomobilita/index.jsp'}">${L('Binario e ritardi in tempo reale')} ↗</a>` : '';
  const fasi = T.map((t, k) => t.nav
    ? `<li style="--ente:${colore(t)}"><time>${hm(t.p)}</time><div>${k ? (t.nav === 'Navetta Ciampino' ? 'Ciampino aeroporto' : 'Fiumicino aeroporto, terminal') : esc(scelta.da[0])}<br><span class="t">${linea(t)}</span>${(k ? scelta.a : scelta.da)[5] ? ' ' + L(k ? 'Scendi a' : 'Sali a') + ` <strong translate="no">${esc(fermaAz(k ? scelta.a : scelta.da, !!k))}</strong>` : ''}<small>${L('Attesa fino a {n} min', { n: t.ogni })}, ${k && (/Cargo City/.test(scelta.a[0]) || ['car', 'spe', 'ser'].includes(scelta.a[5])) ? L('tragitto oltre 15 min, passando dall’Hilton') : L('tragitto circa {n} min', { n: t.via })}</small></div></li>` : t.bus
    // ogni mezzo ha due righe con l'orario: dove sali e dove scendi
    ? `${k && T[k - 1].bus && sosta(k) ? `<li class="f"><span></span><div>${sosta(k)}</div></li>` : ''}<li class="sali" style="--ente:${colore(t)}"><time>${hm(t.p)}</time><div><span class="atto">${L('Sali a')}</span> <strong>${nome(t.da)}</strong><span class="rt-s" id="rt-${i}-${k}-s"></span><span class="t">${esc(linea(t))}</span><small>${esc(dett(t))}, ${dur(t.r - t.p)}, <b dir="ltr">${lunga(t.m * 1.1)}</b></small>${t.via?.length ? `<details class="via"><summary>${L('Fermate intermedie: {n}', { n: t.via.length })}</summary><ul>${t.via.map(f => `<li><time>${hm(f[1])}</time> ${nome(f[0])}</li>`).join('')}</ul></details>` : ''}${tabellone(t)}</div></li><li class="scendi" style="--punto:${colore(t).split(';')[0]}"><time>${hm(t.r)}</time><div><span class="atto">${L('Scendi a')}</span> <strong>${nome(t.a)}</strong><span class="rt-s" id="rt-${i}-${k}-g"></span></div></li>`
    : t.taxi ? `<li style="--ente:#d9b400"><time>${hm(k ? v.arriva - t.min : v.parte)}</time><div>${k ? '' : esc(scelta.da[0]) + '<br>'}<span class="t" style="--ente:#f4d548;--testo:#131c2b">Taxi</span> ${km(t.km)}, ${minuti(t.min)}<small>→ ${t.fine ? esc(t.a) : nome(t.a)}</small>${taxi(t.q0, t.q1, 'Per questo tratto non abbiamo trovato mezzi pubblici: puoi farlo in taxi.')}</div></li>`
    : t.min > 0 ? `<li class="f"><span></span><div>${L('A piedi circa {n} min fino a {x}', { n: t.min, x: t.fine ? esc(t.a) : nome(t.a) })}, <b dir="ltr">${lunga(t.m ?? t.min * 75)}</b>${sosta(k + 1) ? `<small>${sosta(k + 1)}</small>` : ''}${t.min >= 15 && t.q0 ? taxi(t.q0, t.q1, 'A piedi è lontano: puoi prendere un taxi.') : ''}</div></li>` : sosta(k + 1) ? `<li class="f"><span></span><div>${sosta(k + 1)}</div></li>` : '').join('');
  const inizio = T[0] && !T[0].bus && !T[0].nav && !T[0].taxi && T[0].min > 0 ? `<li class="scendi"><time>${hm(v.parte)}</time><div><strong>${esc(scelta.da[0])}</strong></div></li>` : '', fine = T.at(-1)?.bus ? '' : `<li class="scendi"><time>${hm(v.arriva)}</time><div><strong>${esc(scelta.a[0])}</strong></div></li>`;
  const [pz, acquisto] = prezzi(v);
  return `<article class="p" data-i="${i}"><h3>${titolo}</h3><div class="or"><b dir="ltr">${hm(v.parte)} – ${hm(v.arriva)}</b><span>${dur(v.durata)}, ${v.cambi === 0 ? L('nessun cambio') : LINGUA === 'it' && v.cambi === 1 ? '1 cambio' : L('{n} cambi', { n: v.cambi })}, <b dir="ltr">${lunga(T.reduce((n, t) => n + (t.bus ? t.m * 1.1 : t.taxi ? t.km * 1000 : t.nav ? 0 : t.m ?? t.min * 75), 0))}</b></span></div><div class="ln">${strip}</div>${avvisi}<p class="rt-r" id="rt-${i}" hidden></p>${pz}<div class="ar-l"><button type="button" class="ar-t" data-mappa="${i}">${L('Vedi sulla mappa')}</button><button type="button" class="ar-t" data-cond="${i}">${L('Condividi')}</button></div><details class="fo"${i ? '' : ' open'}><summary>${L('Fermate e orari')}</summary><ol class="fasi">${inizio}${fasi}${fine}</ol><p class="va" id="rt-${i}-f" hidden></p></details>${acquisto}</article>`;
}
const attesa = () => `<p class="stato">${L('Caricamento…')}</p>`;
const avviso = t => `<p class="avv">${t}</p>`;
// i mezzi locali di una zona non si sono scaricati: i risultati ci sono lo stesso (treni e linee nazionali), ma va detto
// Capodanno 2027, Metromare (Roma-Lido): ultimo treno alle 21 del 31/12, poi bus sostitutivi fino alle 2 (avviso Cotral A6189), che negli
// orari aperti non ci sono. Vale solo quella notte, per chi parte o arriva lungo la linea: si puo' togliere dal 2 gennaio 2027
function avvisoCapodanno(g, min) {
  if (!(g === '2026-12-31' && min >= 20 * 60 || g === '2027-01-01' && min < 3 * 60)) return '';
  if (![scelta.da, scelta.a].some(p => p[2] > 41.70 && p[2] < 41.877 && p[3] > 12.26 && p[3] < 12.485)) return '';
  const it = document.documentElement.lang.startsWith('it');
  return avviso((it ? 'Notte di Capodanno, Metromare: ultimo treno alle 21:00 del 31 dicembre. Dalle 21:30 alle 02:00 bus sostitutivi ogni 30 minuti da Porta San Paolo e da Cristoforo Colombo. Questi bus non sono nei percorsi qui sotto.' : 'New Year’s Eve, Metromare line: last train at 21:00 on 31 December. From 21:30 to 02:00 replacement buses every 30 minutes from Porta San Paolo and Cristoforo Colombo. These buses are not included in the routes below.')
    + ' <a href="https://cotralspa.it/modifiche-al-servizio/?newsId=A6189" target="_blank" rel="noopener">' + (it ? 'Avviso Cotral' : 'Cotral notice') + '</a>');
}
// Capodanno 2027, dalle 2:30 alle 8 del 1° gennaio: bus notturno nME piazza Venezia - stazione Lido Centro, che tra Piramide e Lido Centro
// segue il percorso della Metromare (piano feste di Roma Mobilita'); non e' negli orari aperti. Si puo' togliere dal 2 gennaio 2027
function avvisoCapodannoNme(g, min) {
  if (g !== '2027-01-01' || min < 2 * 60 || min >= 8 * 60) return '';
  if (![scelta.da, scelta.a].some(p => p[2] > 41.70 && p[2] < 41.877 && p[3] > 12.26 && p[3] < 12.485)) return '';
  const it = document.documentElement.lang.startsWith('it');
  return avviso((it ? 'Notte di Capodanno: dalle 02:30 alle 08:00 del 1° gennaio c’è il bus notturno nME da piazza Venezia alla stazione Lido Centro, che da Piramide segue il percorso della Metromare. Non è nei percorsi qui sotto.' : 'New Year’s night: from 02:30 to 08:00 on 1 January the nME night bus runs from Piazza Venezia to Lido Centro station, following the Metromare route from Piramide. It is not included in the routes below.')
    + ' <a href="https://romamobilita.it/primo-piano/festivita-2026-il-piano-della-mobilita-sino-al-6-gennaio/" target="_blank" rel="noopener">' + (it ? 'Piano di Roma Mobilità' : 'Roma Mobilità plan') + '</a>');
}
// una fermata, non un paese, un luogo pubblico o una fermata delle navette
const eFermata = l => !['Centri', 'Paese', 'Luogo', 'Noto', 'Azienda', 'ADR'].includes(l[1]) && !l[4];
// ---- stato di una fermata nel giorno scelto (stati.js): corse previste, nessuna corsa prevista, orari non garantiti. Sempre scritto a parole
// giorno per esteso, con il giorno della settimana: «venerdì 1 gennaio 2027»
const giornoL = g => { const [y, m, d] = g.split('-').map(Number); return new Date(y, m - 1, d).toLocaleDateString(LOC, { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' }); };
// il giorno da proporre: oggi, anche quando gli orari di oggi non ci sono (e allora lo si dice, senza far passare un altro giorno per oggi)
const giornoVero = () => { const o = iso(oraItalia()); return giorni.length && o < giorni[0] ? giorni[0] : o; };
const SEGNO = { previsto: '✓', nessuna: '⊘', ignoto: '⚠' };
const testoStato = (s, g) => L(s === 'previsto' ? 'Corse previste per {d}' : s === 'nessuna' ? 'Nessuna corsa prevista per {d}' : 'Orari non garantiti per {d} – verifica con il gestore', { d: giornoL(g) });
const testoFonti = f => f.slice(0, 3).map(x => L(x[3] ? 'Fonte: {x}, ultimo aggiornamento {u}' : 'Fonte: {x}', { x: x[0], u: x[3] ? dataAnno(x[3]) : '' })).join('. ');
const segnoStato = (s, g) => s ? `<span class="st st-${s}">${SEGNO[s]} ${esc(testoStato(s, g))}</span>` : '';
// le fermate del catalogo per quadratini: serve a ritrovare la voce di un punto preso dalla mappa o da una linea
const CALENDARI = new Map(), QUADRI = new Map(); let messi = 0;
function attorno(la, lo, m) {
  if (messi > luoghi.length) { messi = 0; QUADRI.clear(); }
  for (; messi < luoghi.length; messi++) { const l = luoghi[messi]; if (!l.fe) continue; const k = STATI.quadri(l[2], l[3], 0)[0], v = QUADRI.get(k); if (v) v.push(l); else QUADRI.set(k, [l]); }
  const v = []; for (const k of STATI.quadri(la, lo, m)) for (const l of QUADRI.get(k) || []) { const d = dist(la, lo, l[2], l[3]) * 1000; if (d <= m) v.push([d, l]); }
  return v.sort((a, b) => a[0] - b[0]);
}
// di che tipo e' nel file dei luoghi la fermata di una linea ('' per le altre zone, dove l'azienda e' scritta in un altro modo)
const tipoE = (ente, tipo, udr) => udr === 'z' ? '' : ente === 'Trenitalia' || ente === 'Italo' || ente === 'Cotral' && tipo !== 3 ? 'Treno' : NAVI.includes(ente) ? 'Porto' : ['Astral', 'Cotral', ...LUNGHI].includes(ente) ? ente : 'Roma';
// la voce del catalogo che corrisponde a una fermata: stesso nome (le due paline della stessa fermata sono una voce sola) o stesso punto, e stessa azienda quando la si sa.
// Se non e' sicuro quale sia non se ne prende nessuna: lo stato di un'altra fermata vicina sarebbe sbagliato
function voceDi(n, la, lo, tipo) {
  const v = attorno(la, lo, 450).filter(x => !tipo || x[1][1] === tipo), k = norm(testo(n)), k2 = norm(testo(STATI.estesa(n))), pari = v.filter(x => x[1].n === k || x[1].n === k2), qui = v.filter(x => x[0] < 5);
  if (pari.length) return pari[0][0] < 5 || new Set(pari.map(x => x[1][1])).size === 1 ? pari[0][1] : null;
  return qui.length === 1 ? qui[0][1] : null;
}
// stato di una voce del catalogo. Senza calendario (il file manca, o non corrisponde all'elenco) non si sa: «orari non garantiti», con l'azienda se la voce la nomina, senza date inventate
const GENERICI = ['Roma', 'Treno', 'Porto', 'bus', 'Mappa'], statoVoce = (l, g) => !l ? null : l.cal ? STATI.stato(l.cal, l.tipo, g) : { s: 'ignoto', fonti: GENERICI.includes(l.ente || l[1]) ? [] : [[l.ente || l[1], '', '', '']] };
function statoLuogo(l, g) {
  if (!l || l[4]) return null;
  if (l.fe) return statoVoce(l, g);
  if (l[1] === 'Centri') return STATI.insieme(attorno(l[2], l[3], 450).map(x => statoVoce(x[1], g)));
  return eFermata(l) ? statoVoce(voceDi(l[0], l[2], l[3], l[1] === 'Mappa' ? '' : l[1]), g) || { s: 'ignoto', fonti: [] } : null;
}
// una fermata toccata sulla mappa o nell'elenco di una linea: si porta dietro la sua voce del catalogo, se c'e'
const presa = (n, la, lo, v) => { const l = [testo(n), 'Mappa', la, lo]; if (v) { l.fe = 1; l.cal = v.cal; l.tipo = v.tipo; l.ente = v[1]; } return l; };
// le voci di un file dei luoghi con il loro calendario; se manca, o i due file non vanno d'accordo, le fermate restano (fe) e il loro stato e' «non garantito»
function conCalendario(l, c, z) { l = Array.isArray(l) ? l : []; const cal = STATI.apri(c, l); CALENDARI.set(z, cal); l.forEach((x, i) => { if (!eLuogo(x)) return; if (z || eFermata(x)) x.fe = 1; if (cal && cal.di[i] >= 0) { x.fe = 1; x.cal = cal; x.tipo = cal.di[i]; } }); return l.filter(eLuogo); }
// fermate locali di una zona, con i loro stati: si leggono una volta sola, quando servono
function leggiZona(z) {
  if (!z || !leggiJ || zoneLette.has(z)) return zoneLette.get(z) || Promise.resolve(false);
  const p = Promise.all([leggiJ('luoghi-' + z + '.json'), leggiJ('dati/' + z + '-calendari.json').catch(() => null)]).then(([l, c]) => { for (const x of conCalendario(l, c, z)) { if (x[4]) { x.f = 1; x.length = 4; } x[0] = testo(x[0]); indice(x, norm(x[1])); luoghi.push(x); } paroleLuoghi = null; preparaParole(); return true; }).catch(() => { zoneLette.delete(z); return false; });
  zoneLette.set(z, p); return p;
}
// si aspettano gli stati delle fermate di queste zone, ma con poco campo non oltre sei secondi: i percorsi valgono anche senza
const aspettaZone = (...z) => Promise.race([Promise.all(z.filter(Boolean).map(leggiZona)), new Promise(r => setTimeout(r, 6000))]);
// stato della partenza e della destinazione, in cima ai percorsi; «senza» e' quello che dice il motore: nel giorno scelto non c'e' una fermata servita entro 450 metri
function statiScelti(g, senza, viaggi) {
  return ['da', 'a'].map(k => {
    const l = scelta[k], q = statoLuogo(l, g), vicina = viaggi && senza?.[k] === true && eFermata(l) ? ' ' + L('Il percorso usa la fermata servita più vicina.') : '', n = `<strong translate="no">${esc(l[0])}</strong>: `, tenuto = CALENDARI.get('')?.centri?.[l[0]];
    const nota = l[1] === 'Centri' && eGiorno(tenuto) ? `<p class="va">${n}${L('posizione dall’ultima copia verificata il {d}, perché questa fermata non è negli orari di oggi.', { d: dataAnno(tenuto) })}</p>` : '';
    if (!q) return nota;
    if (q.s === 'previsto') return `<p class="sta">${n}${segnoStato(q.s, g)}${vicina ? '.' + vicina : ''}</p>` + nota;
    return avviso(`${n}${segnoStato(q.s, g)}.${q.fonti.length ? ' ' + esc(testoFonti(q.fonti)) + '.' : ''}${vicina}`) + nota;
  }).join('');
}
// il giorno scelto e' fuori da quelli preparati: nessun percorso, perche' sarebbe inventato. Si dice che cosa manca, di chi sono gli orari e di quando
function fuoriGiorni(g) {
  const fonti = STATI.insieme(['da', 'a'].map(k => statoLuogo(scelta[k], g)))?.fonti || [];
  return avviso(`${segnoStato('ignoto', g)}. ${L('Orari disponibili fino al {d}.', { d: lungo(giorni.at(-1)) })}${fonti.length ? ' ' + esc(testoFonti(fonti)) + '.' : AGG?.giorno ? ' ' + L('Dati aggiornati il {d}.', { d: lungo(AGG.giorno) }) : ''}`);
}
// stato delle corse di un'azienda nel giorno g: se il suo orario per quel giorno e' finito o non e' ancora partito, le corse mostrate sono quelle dell'ultimo orario noto
// Senza stato.json, senza il calendario della fermata di salita o in una zona rimasta con la copia di prima non si puo' dire che sono previste.
// v: la voce della fermata, quando c'e'
const tenuta = z => Array.isArray(STATO?.zone_tenute) && STATO.zone_tenute.includes(z), senzaCal = z => CALENDARI.has(z) && !CALENDARI.get(z);
const statoCorse = (t, zona, g, v = null) => { const z = t.udr === 'z' ? zona : ''; return !STATO || !giorni.includes(g) || t.tipo === 1 && t.ente === 'Atac' && metroManca(g).some(x => 'ME' + x[0] === t.n) || finitoIl(t, zona, g) || futuroDal(t, zona, g) || senzaCal(z) || tenuta(z) && statoVoce(v, g)?.s !== 'previsto' ? 'ignoto' : 'previsto'; };
const salita = t => voceDi(t.da, ...t.fa, tipoE(t.ente, t.tipo, t.udr));
const senzaZona = m => Array.isArray(m) && m.length ? avviso(L('Non riesco a scaricare i mezzi locali di {z}: per ora vedi solo treni e linee nazionali. Controlla la connessione e riprova.', { z: m.map(k => esc(NOMI_ZONE[k] || k)).join(', ') })) : '';

async function cerca(ev) {
  ev?.preventDefault(); const R = $('ris');
  if (['da', 'a'].some(k => $(k).value.trim() && (!scelta[k] || $(k).value !== scelta[k][0]))) await leggiFrazioni();
  for (const k of ['da', 'a']) if (!scelta[k] || $(k).value !== scelta[k][0]) scelta[k] = $(k).value.trim() ? trova($(k).value)[0] || null : null;
  if (!scelta.da || !scelta.a) { R.innerHTML = avviso(L('Scegli un luogo dall’elenco che appare mentre scrivi.')); return; } ricorda();
  $('da').value = scelta.da[0]; $('a').value = scelta.a[0];
  if (scelta.da[0] === scelta.a[0]) { R.innerHTML = avviso(L('Partenza e destinazione coincidono.')); return; }
  const g = $('g').value, [h, m] = $('o').value.split(':').map(Number);
  const turno = ++ricerca; if (!eGiorno(g)) { R.innerHTML = ''; return; }   // campo del giorno vuoto o a meta'
  R.innerHTML = attesa();   // subito: mentre si aspetta non devono restare i percorsi di prima
  await aspettaZone(zonaDi(scelta.da), zonaDi(scelta.a));
  if (turno !== ricerca) return; if (!giorni.includes(g)) { trovati = []; R.innerHTML = fuoriGiorni(g); return; }
  // dopo la mezzanotte valgono ancora le corse notturne del giorno prima
  let min = h * 60 + m, gg = g; const ieri = giorni[giorni.indexOf(g) - 1]; if (h < 3 && ieri) { gg = ieri; min += 1440; }
  // navette di Fiumicino: passano a frequenza, quindi si aggiunge una stima di attesa e tragitto
  const nav = (l, o) => { if (!l[4]) return null; if (l[4] === 'Navetta Ciampino') return { nav: l[4], ogni: 12, via: 10, stima: 22 }; const n = Math.floor(o / 60) % 24, ogni = l[4] === 'Airport Line' || (n >= 1 && n < 5) ? 15 : 7; return { nav: l[4], ogni, via: 15, stima: ogni + 15 }; };
  if (scelta.da[4] || scelta.a[4] || scelta.da[5] || scelta.a[5] || scelta.da[7] || scelta.a[7]) if (scelta.da[2] === scelta.a[2]) {
    if (!scelta.da[5] && !scelta.a[5]) {
      const fco = scelta.da[2] < 41.796, k = fco ? traFermate(scelta.da, scelta.a, n => nav([0, 0, 0, 0, n], min).ogni) : !scelta.da[4] && !scelta.a[4] ? `<article class="p"><h3>${L('Consigliata')}</h3><p>${L('a piedi')}</p></article>` : '';
      if (fco || k) { const u = ['Linea Parking', 'Airport Line'].filter(x => k.includes(x)); testata(u.length ? u.map(x => ({ nav: x })) : [{ min: 5 }]); scenari([sl(scelta.da[2], scelta.da[3])]); R.innerHTML = k || avviso(L('Nessun collegamento trovato. Prova un altro orario o una fermata vicina.')); return; }
    }
    // stessa zona dell'aeroporto: una navetta, oppure due con il cambio al Parcheggio Terminal Scoperto
    const n = [nav(scelta.da, min), nav(scelta.a, min)].filter(Boolean), l = n.filter((x, i) => !n.slice(0, i).some(y => y.nav === x.nav)); if (scelta.da[5] || scelta.a[5]) { const k = traNavette(scelta.da, scelta.a), u = ['Linea Parking', 'Airport Line', 'Navetta Ciampino'].filter(x => k.includes(x)); testata(u.length ? u.map(x => ({ nav: x })) : [{ min: 5 }]); scenari([sl(scelta.da[2], scelta.da[3])]); R.innerHTML = k; return; }
    testata(l); scenari([sl(scelta.da[2], scelta.da[3])]);
    R.innerHTML = l.map(x => `<article class="p"><h3>${x.nav}</h3><div class="or"><b>${L('ogni {n} min', { n: x.ogni })}</b><span>${L('gratis')}${x.ogni === 12 ? ', ' + L('dalle {a} alle {b}', { a: '05:00', b: '24:00' }) : ''}</span></div></article>`).join('') + (l.length > 1 ? avviso(L('Cambia navetta al Parcheggio Terminal Scoperto.')) : l[0].nav === 'Airport Line' && n.length < 2 ? avviso(L('Devi andare ai Terminal partenze? Al Parcheggio Terminal Scoperto puoi passare alla Linea Parking.')) : ''); return; }
  const n1 = nav(scelta.da, min), n2 = nav(scelta.a, min), piu = verso === 'partenza' ? (n1?.stima || 0) : -(n2?.stima || 0);
  // Sardegna: le navi dal continente non pubblicano orari aperti, quindi non si cerca a vuoto
  const sard = (isolaDi(scelta.da) === 'sa') !== (isolaDi(scelta.a) === 'sa'), lontani = dist(scelta.da[2], scelta.da[3], scelta.a[2], scelta.a[3]) > 80;
  // conta solo le ricerche di percorso: una risposta superata si scarta, ma le altre richieste al motore (linee, fermate vicine) non la annullano
  const mia = ++ricerca, x = sard ? { percorsi: [], metri: 1e9 } : await chiedi({ giorno: gg, da: scelta.da, a: scelta.a, min: min + piu, verso, modi, primo, zda: zonaDi(scelta.da), za: zonaDi(scelta.a) }); if (mia !== ricerca) return;
  if (x.errore) { R.innerHTML = avviso(L('Non riesco a leggere gli orari. Controlla la connessione e riprova.')); return; }
  const manca = new Set(x.manca || []); await aspettaStato(); if (mia !== ricerca) return;
  // fra mezzanotte e le tre contano anche le prime corse del giorno nuovo: si cerca in tutti e due i giorni e si tengono i percorsi migliori
  if (gg !== g && !sard) {
    const y = await chiedi({ giorno: g, da: scelta.da, a: scelta.a, min: h * 60 + m + piu, verso, modi, primo, zda: zonaDi(scelta.da), za: zonaDi(scelta.a) }); if (mia !== ricerca) return;
    for (const k of y.manca || []) manca.add(k);
    for (const v of y.percorsi || []) { v.parte += 1440; v.arriva += 1440; for (const t of v.tratti) { if (t.p != null) t.p += 1440; if (t.r != null) t.r += 1440; for (const f of t.via || []) f[1] += 1440; } }
    if (y.percorsi?.length) x.percorsi = [...x.percorsi, ...y.percorsi].sort((p, q) => p.costo - q.costo).slice(0, 5);
  }
  const l = x.percorsi, prezzo = v => costo(v).reduce((n, y) => n + (Array.isArray(y[1]) ? (y[1][0] + y[1][1]) / 2 : y[1] ?? 50), 0);
  for (const v of l) {
    const a = nav(scelta.da, v.parte), b = nav(scelta.a, v.arriva);
    if (a) { v.tratti.unshift({ ...a, p: v.parte - a.stima }); v.parte -= a.stima; } if (b) { v.tratti.forEach(t => { if (t.fine) t.a = b.nav === 'Navetta Ciampino' ? 'Ciampino aeroporto' : 'Fiumicino aeroporto, terminal'; }); v.tratti.push({ ...b, p: v.arriva }); v.arriva += b.stima; }
    v.durata = v.arriva - v.parte; v.cambi += (a ? 1 : 0) + (b ? 1 : 0);
  }
  const chiave = { 'viaggio più breve': v => v.durata, 'meno cambi': v => v.cambi * 1e4 + v.durata, 'cammini meno': v => v.piedi * 1e4 + v.durata, 'più economico': v => prezzo(v) * 1e4 + v.durata }[ordina]; if (chiave) l.sort((p, q) => chiave(p) - chiave(q));
  trovati = l; testata(sard ? [{ bus: 1, tipo: 4, ente: L('Navi') }] : l[0]?.tratti || []); scenePercorso(l[0]?.tratti || []);
  const nota = l.length || sard ? '' : avviso(L(primo ? 'Nessun percorso inizia con questo mezzo: provane un altro.' : 'Nessun collegamento trovato negli orari che abbiamo. Non vuol dire che non ci siano mezzi: prova un altro orario o una fermata vicina, oppure chiedi all’azienda.'));
  const vicino = x.metri <= 2500 ? `<article class="p"><h3>${L('a piedi')}</h3><div class="or"><b>${minuti(Math.max(1, Math.round(x.metri / 75)))}</b><span>${(x.metri / 1000).toLocaleString(LOC, { maximumFractionDigits: 1 })} km</span></div></article>` : '';
  const t = motivi(l); if (chiave && l.length) t[0] = L(ordina)[0].toUpperCase() + L(ordina).slice(1); R.innerHTML = avvisoCapodanno(g, h * 60 + m) + avvisoCapodannoNme(g, h * 60 + m) + senzaZona([...manca]) + avvisoScioperi(g) + maltempo(h * 60 + m) + ([scelta.da, scelta.a].some(p => nelLazio(p[2], p[3])) ? avvisoMetro(g) : '') + statiScelti(g, x.senza, l.length > 0) + voli(scelta.da, scelta.a) + busDiretti(scelta.da, scelta.a, h * 60 + m) + nota + (l.length || lontani ? '' : taxi([scelta.da[2], scelta.da[3]], [scelta.a[2], scelta.a[3]], 'Per questo tratto non abbiamo trovato mezzi pubblici: puoi farlo in taxi.')) + vicino + l.map((v, i) => carta(v, t[i], i)).join('') + altre(l) + isole() + inAereo() + inAuto() + lunghi() + (l.length ? senzaStato() : '') + `<p class="stato" style="font-size:14px">${L('Orari e prezzi sono indicativi: non siamo responsabili di errori di alcun genere.')}</p>`;
  giornoT = gg; rtFino = Date.now() + 20 * 60000; tempoReale().catch(() => {});
}
const lungo = g => { const [y, m, d] = g.split('-').map(Number); return new Date(y, m - 1, d).toLocaleDateString(LOC, { day: 'numeric', month: 'long', year: 'numeric' }); };

// ---- ricerca dei luoghi: ignora le parole di servizio, capisce le abbreviazioni e, se non trova nulla, tollera errori di battitura
const SERVIZIO = new Set('di del dello della dei degli delle dell a al allo alla ai agli alle all il lo la i gli le l un una in per da dal dalla fermata e ed the to of train railway'.split(' '));
const SIGLE = [[/\bp (zza|za|zzale)\b|\bpza\b|\bpzza\b/, 'piazza'], [/\bv le\b/, 'viale'], [/\bv\b/, 'via'], [/\bc so\b/, 'corso'], [/\bl (go|rgo)\b/, 'largo'], [/\bstaz ne\b|\bstaz\b|\bfs\b/, 'stazione'], [/\bosp\b/, 'ospedale'], [/\bs\b/, 'san santa santo sant'], [/\bss\b/, 'santi santissima santissimo'], [/\bg\b/, 'giovanni'], [/\bf lli\b/, 'fratelli'], [/\bcimit\b/, 'cimitero']];
// h: i luoghi del Lazio, dove l'app e' nata, vengono prima a parita' di nome (Roma Termini prima di Termini Imerese); non i paesi delle province accanto
const ACCANTO = / \((Grosseto|Siena|Terni|Perugia|Macerata|Ascoli Piceno|Teramo|L’Aquila|Pescara|Chieti|Isernia|Campobasso|Caserta|Benevento|Napoli)\)$/;
const indice = (x, altro = '') => { const n = norm(x[0]); x.n = n; x.h = nelLazio(x[2], x[3]) && !ACCANTO.test(x[0]) ? -30 : 0; x.k = ' ' + n + ' ' + SIGLE.filter(y => y[0].test(n)).map(y => y[1]).join(' ') + (altro ? ' ' + altro : ''); };
let paroleLuoghi = null;
// frazioni e quartieri del resto d'Italia (frazioni.json: Overture Maps Foundation e OpenStreetMap, ODbL). Sono piu' di cinquantamila: si leggono
// una volta sola, quando si tocca per la prima volta un campo di ricerca, e a pezzi, cosi' il telefono resta pronto a rispondere.
// fz: 1 frazione, 2 quartiere. Nell'elenco vengono dopo i comuni con lo stesso nome
let attesaFr = null;
const leggiFrazioni = () => !leggiJ ? Promise.resolve() : attesaFr ||= (async () => {
  try {
    // se la copia online non ha ancora il file (o non risponde) si prova quella che sta dentro l'app
    const l = await leggiJ('frazioni.json').catch(() => fetch('frazioni.json').then(r => r.ok ? r.json() : Promise.reject(0))); if (!Array.isArray(l)) throw 0; let n = 0;
    for (const x of l) {
      if (n >= 90000) break;
      if (!Array.isArray(x) || typeof x[0] !== 'string' || !x[0] || x[0].length > 90 || !Number.isFinite(x[1]) || !Number.isFinite(x[2]) || x[1] < 35 || x[1] > 47.5 || x[2] < 6 || x[2] > 19) continue;
      const y = [x[0], 'Paese', x[1], x[2]]; indice(y); y.h = 0; y.fz = x[3] === 1 ? 2 : 1; luoghi.push(y);
      if (++n % 5000 === 0) await new Promise(r => setTimeout(r));
    }
    paroleLuoghi = null; preparaParole(); const I = document.activeElement; if (I && ['da', 'a', 'vq'].includes(I.id)) I.dispatchEvent(new Event('input'));
  } catch { attesaFr = null; }
})();
// distanza tra due parole, contando una coppia di lettere scambiate come un solo errore; si ferma oltre il massimo
function errori(a, b, max) {
  if (Math.abs(a.length - b.length) > max) return max + 1;
  let p2, p = Array.from({ length: b.length + 1 }, (_, i) => i);
  for (let i = 1; i <= a.length; i++) {
    const c = [i]; let min = i;
    for (let j = 1; j <= b.length; j++) { c[j] = Math.min(p[j] + 1, c[j - 1] + 1, p[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1)); if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) c[j] = Math.min(c[j], p2[j - 2] + 1); if (c[j] < min) min = c[j]; }
    if (min > max) return max + 1; p2 = p; p = c;
  }
  return p[b.length];
}
// lettere di una parola, un bit per lettera: se due parole distano n errori, le lettere dell'una che mancano all'altra sono al massimo n.
// Con le frazioni le parole dei luoghi sono piu' di centomila: cosi' quasi tutte si scartano subito, senza calcolare la distanza
const lettere = s => { let m = 0; for (let i = 0; i < s.length; i++) { const c = s.charCodeAt(i) - 97; m |= 1 << (c >= 0 && c < 26 ? c : 26); } return m; };
let mascheLuoghi = null;
// l'elenco delle parole si prepara in anticipo e a pezzi appena arrivano luoghi nuovi (frazioni, fermate di una zona): la prima ricerca con un errore
// di battitura non deve fermare il telefono. Se intanto i luoghi cambiano il lavoro si butta: lo rifa' chi li ha cambiati, oppure simili() tutto insieme
async function preparaParole() {
  const n = luoghi.length, S = new Set(); if (paroleLuoghi) return;
  for (let i = 0; i < n; i++) { for (const w of luoghi[i].k.split(' ')) if (w.length > 2) S.add(w); if (i % 6000 === 5999) { await new Promise(r => setTimeout(r)); if (luoghi.length !== n || paroleLuoghi) return; } }
  paroleLuoghi = [...S]; mascheLuoghi = Int32Array.from(paroleLuoghi, lettere);
}
function simili(w) {
  if (!paroleLuoghi) { paroleLuoghi = [...new Set(luoghi.flatMap(l => l.k.split(' ')))].filter(x => x.length > 2); mascheLuoghi = Int32Array.from(paroleLuoghi, lettere); }
  const max = w.length < 4 ? 0 : w.length < 8 ? 1 : 2; if (!max) return [];
  const v = [], mw = lettere(w);
  for (let i = 0; i < paroleLuoghi.length; i++) {
    let manca = mw & ~mascheLuoghi[i], n = 0; while (manca && n <= max) { manca &= manca - 1; n++; } if (n > max) continue;
    const x = paroleLuoghi[i], d = Math.min(errori(w, x, max), x.length > w.length ? errori(w, x.slice(0, w.length), max) : 9); if (d <= max) v.push([d, x]);
  }
  const m = Math.min(...v.map(x => x[0])); return v.filter(x => x[0] === m).map(x => x[1]);
}
// Città e paesi hanno un nome vero e una coda che serve solo a dire dov'è il punto: la provincia tra parentesi («Montefortino (Fermo)»)
// o, dopo la virgola, la fermata centrale («Labico, Piazza ... / Via Lago di Como»). Si calcolano alla prima ricerca e restano sul luogo.
// La provincia si riconosce perché la stessa parentesi compare molte volte; un soprannome come «(NOC)» una volta sola.
let province = null; const VIA = /\b(via|viale|v le|piazza|piazzale|p za|p zza|pza|pzza|p le|largo|l go|corso|c so|vicolo|strada|lungomare|contrada|circonvallazione)\b/;
function nomeVero(l) {
  if (l.p !== undefined) return l;
  if (!province) { const c = new Map(); for (const x of luoghi) if ((x[1] === 'Centri' || x[1] === 'Paese') && x[0].endsWith(')') && !x[0].includes(',')) { const k = x[0].slice(x[0].lastIndexOf('(')); c.set(k, (c.get(k) || 0) + 1); } province = new Set([...c].filter(x => x[1] > 4).map(x => x[0])); }
  const v = l[0].indexOf(','), pr = v < 0 && l[0].endsWith(')') && province.has(l[0].slice(l[0].lastIndexOf('(')));
  l.pr = pr; l.p = ' ' + norm(pr ? l[0].slice(0, l[0].lastIndexOf('(')) : v < 0 ? l[0] : l[0].slice(0, v)) + ' '; l.t = v < 0 ? '' : ' ' + norm(l[0].slice(v + 1)) + ' ';
  const m = l.t && !l[4] ? VIA.exec(l.t) : null; l.s = m ? m.index : -1;   // dove comincia, nella coda, il nome di una via o di una piazza; le fermate delle navette non contano
  return l;
}
// nomi stranieri delle città più cercate e parole comuni di chi non parla italiano: valgono come il nome italiano
const ESTERI = Object.fromEntries(Object.entries({ roma: 'rome rzym', milano: 'mailand milaan mediolan milao', firenze: 'florence florenz florencia florenca florencie florencja', venezia: 'venice venise venedig venecia veneza venetie wenecja benatky',
  napoli: 'naples neapel napoles napels neapol', torino: 'turin turijn turyn', genova: 'genoa genes genua', padova: 'padua padoue', mantova: 'mantua mantoue', siracusa: 'syracuse syrakus', bolzano: 'bozen', bressanone: 'brixen', brunico: 'bruneck', vipiteno: 'sterzing', pompei: 'pompeii pompeji',
  aeroporto: 'airport flughafen aeropuerto luchthaven lotnisko letiste flygplats repuloter', stazione: 'station bahnhof gare estacion estacao dworzec nadrazi', vaticano: 'vatican vatikan vaticaan watykan', colosseo: 'colosseum coliseum kolosseum colisee coliseo coliseu koloseum',
  ospedale: 'hospital krankenhaus hopital ziekenhuis', porto: 'port harbour harbor hafen puerto' }).flatMap(([it, v]) => v.split(' ').map(x => [x, it])));
function trova(q) {
  const tutta = norm(q); let t = tutta.split(' ').filter(Boolean); if (!t.length) return [];
  const u = t.filter((w, i) => !SERVIZIO.has(w) || (i === t.length - 1 && t.length === 1)); if (u.length) t = u;
  const PESO = { Centri: -100, ADR: -97, Noto: -97, Paese: -85, Luogo: -70, Treno: -62, Porto: -75, FlixBus: -6, Astral: -8 };
  const cerca = (g, minimo) => {
    const v = [], w0 = g[0][0], conVia = g.some(w => w.some(x => VIA.test(x)));
    for (const l of luoghi) {
      const k = l.k; let si = 0, inizio = 0;
      for (const w of g) { if (w.some(x => k.includes(x))) si++; if (w.some(x => k.includes(' ' + x))) inizio++; }
      if (si < minimo) continue;
      // Un paese trovato solo per la provincia («Montefortino (Fermo)» cercando Fermo) vale come una fermata qualsiasi. Uno trovato solo per la via
      // della sua fermata centrale («Labico, ... Via Lago di Como» cercando Como) vale come un luogo pubblico, a meno che non si cerchi proprio una via.
      // Una frazione del Lazio viene prima solo se il suo nome comincia con la parola cercata («Capri» prima di «Piccola Capri, Ardea»).
      const paese = l[1] === 'Centri' || l[1] === 'Paese'; let peso = PESO[l[1]] || (l.f ? PESO.Treno : 0), lazio = l.h || 0, capo = l.n.startsWith(w0) || l.n.startsWith('l ' + w0), preciso = 0;   // le stazioni delle altre regioni («Como Lago», «Sorrento») pesano come le stazioni
      if (paese) {
        nomeVero(l); const nelNome = g.some(w => w.some(x => l.p.includes(' ' + x))), perVia = !nelNome && !l.pr && l.s >= 0 && !conVia && g[0].some(x => l.t.indexOf(' ' + x) > l.s);
        // un paese trovato solo per la provincia vale poco; una frazione o un quartiere trovati solo per il nome del loro comune («…, Perugia» cercando Perugia) vengono dopo le fermate
        if (!nelNome && (l.pr || l.fz)) peso = l.fz ? 10 : -20, lazio = 0; else if (l.fz) peso = l.fz === 2 ? -74 : -78; else if (perVia) peso = PESO.Luogo; else if (l[1] === 'Paese' && !g[0].some(x => l.p.startsWith(' ' + x))) lazio = 0;
        if (l[1] === 'Centri' && !perVia) { capo ||= g[0].some(x => l.t.startsWith(' ' + x)); if (l.n === tutta || l.t.trim() === tutta) preciso = -12; }   // «Roma, Colosseo» cercando Colosseo; il nome esatto di una città
      }
      v.push([(l[1] === 'Azienda' ? (w0.length > 2 && k.includes(' ' + w0) ? -90 : 0) : peso) - (si - g.length) * -300 + (capo ? -20 : 0) + preciso + (/^(fiumicino|ciampino) aeroporto( terminal)?$/.test(l.n) ? -45 : /^\w+ aeroporto terminal/.test(l.n) ? -30 : 0) + (inizio === g.length ? -40 : 0) + (l[1] === 'Treno' && l.n.startsWith('stazione ' + w0) ? /centrale|termini|novella|porta nuova|principe|s lucia|garibaldi$/.test(l.n.slice(9 + w0.length)) ? -75 : -45 : l.f && capo ? -25 : 0) + lazio + (g.every(w => w.some(x => k.includes(' ' + x + ' '))) ? -35 : 0) + l.n.length / 10, l]);
    }
    return v.sort((a, b) => a[0] - b[0]).slice(0, 8).map(x => x[1]);
  };
  let g = t.map(w => ESTERI[w] ? [ESTERI[w], w] : [w]), v = cerca(g, g.length);
  // «aeroporto di Roma», «Rome airport»: prima i due aeroporti di Roma
  if (g.length === 2 && g.some(w => w[0] === 'aeroporto') && g.some(w => w[0] === 'roma')) { const due = x => /^(fiumicino|ciampino) aeroporto( terminal)?$/.test(x.n); v = [...luoghi.filter(due).sort((a, b) => a.n < b.n ? 1 : -1), ...v.filter(x => !due(x))].slice(0, 8); }
  if (v.length) return v;
  g = t.map(w => ESTERI[w] ? [ESTERI[w], w] : luoghi.some(l => l.k.includes(w)) ? [w] : simili(w)).filter(w => w.length); if (!g.length) return [];
  v = cerca(g, g.length); if (v.length) return v;
  // nessun luogo ha tutte le parole: contano di più quelle rare, come il nome del paese, e si ignorano numeri civici e lettere sole
  g = g.filter(w => w[0].length > 2); if (!g.length) return [];
  const raro = g.map(w => Math.log(luoghi.length / (1 + luoghi.filter(l => w.some(x => l.k.includes(' ' + x))).length)));
  return luoghi.map(l => [g.reduce((n, w, i) => n + (w.some(x => l.k.includes(' ' + x)) ? raro[i] : 0), 0) + (l[1] === 'Centri' ? .5 : 0) - l.n.length / 200, l]).filter(x => x[0] > .5).sort((a, b) => b[0] - a[0]).slice(0, 8).map(x => x[1]);
}
for (const k of ['da', 'a', 'vq', 'sq']) {
  const I = $(k), U = $('s-' + k), st = k === 'sq'; let on = -1, voci = [];
  const chiudi = () => { U.hidden = true; I.setAttribute('aria-expanded', 'false'); on = -1; };
  const prendi = l => { scelta[k] = l; I.value = l[0]; chiudi(); if (k === 'vq') vicini(); if (st) { $('s-grandi').value = ''; stazione(); } };
  const mostra = () => {
    // un campo vuoto, o con dentro il luogo gia' scelto, non propone niente: l'elenco compare solo quando si scrive
    if (!I.value.trim() || scelta[k]?.[0] === I.value) return chiudi();
    const base = st ? trovaStazioni(I.value) : trova(I.value); voci = base.slice(0, 9);
    U.innerHTML = voci.map((l, i) => `<li role="option"><button type="button" tabindex="-1" data-i="${i}">${esc(l[0])}<small>${l.fz ? L(l.fz === 2 ? 'Quartiere' : 'Frazione') : /^(Centri|Paese)$/.test(l[1]) ? L('Luogo principale') : l[1] === 'Porto' ? L('Nave') : l[1] === 'Treno' ? L('Stazione') : l.f ? L('Stazione') + ' ' + esc(l[1]) : l[1] === 'Azienda' ? L('Aziende e uffici') : /^(Luogo|Noto)$/.test(l[1]) ? L('Luogo pubblico') : L('Fermata') + (l[1] === 'Mappa' ? '' : l[1] === 'ADR' ? ', ' + esc(l[4] || 'Terminal') : ' ' + esc(l[1]))}</small>${segnoStato(eGiorno($('g').value) && statoLuogo(l, st || k === 'vq' ? giornoVero() : $('g').value)?.s, st || k === 'vq' ? giornoVero() : $('g').value)}</button></li>`).join('') || '<li style="padding:10px">' + L('Nessun luogo trovato') + '</li>';
    U.hidden = false; I.setAttribute('aria-expanded', 'true'); on = -1;
    const z = I.value.trim().length > 2 && [...zonePerNome(I.value), ...base.slice(0, 4).map(zonaDi), ...['da', 'a', 'vq'].map(x => zonaDi(scelta[x]))].find(x => x && !zoneLette.has(x));
    if (z && leggiJ) leggiZona(z).then(si => { if (si && document.activeElement === I) mostra(); });
  };
  I.addEventListener('focus', () => { I.select(); mostra(); if (!st) leggiFrazioni(); }); // con le fermate di altre regioni l'elenco e' lungo: si aspetta un attimo che finisca di scrivere
  let fra = 0; I.addEventListener('input', () => { clearTimeout(fra); if (luoghi.length > 70000) fra = setTimeout(mostra, 120); else mostra(); });
  I.addEventListener('blur', () => setTimeout(chiudi, 180));
  I.addEventListener('keydown', e => {
    if (e.key === 'Escape') chiudi();
    if (e.key === 'Enter' && on >= 0) { e.preventDefault(); prendi(voci[on]); }
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); on = (on + (e.key === 'ArrowDown' ? 1 : -1) + voci.length) % voci.length; U.querySelectorAll('button').forEach((b, i) => b.classList.toggle('on', i === on)); }
  });
  U.addEventListener('pointerdown', e => e.preventDefault());
  U.addEventListener('click', e => { const b = e.target.closest('button'); if (b) { prendi(voci[b.dataset.i]); I.blur(); } });
}
$('f').addEventListener('submit', e => { document.activeElement?.blur(); cerca(e); });
$('cambia').addEventListener('click', () => { [scelta.da, scelta.a] = [scelta.a, scelta.da]; [$('da').value, $('a').value] = [$('a').value, $('da').value]; if (scelta.da && scelta.a) cerca(); });
for (const [b, v] of [['m-p', 'partenza'], ['m-a', 'arrivo']]) $(b).addEventListener('click', () => { verso = v; $('m-p').setAttribute('aria-pressed', v === 'partenza'); $('m-a').setAttribute('aria-pressed', v === 'arrivo'); });
document.querySelector('nav').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; document.querySelectorAll('nav button').forEach(x => x === b ? x.setAttribute('aria-current', 'page') : x.removeAttribute('aria-current')); apri(b.dataset.v); ricorda(); });
for (const k of ['g', 'o']) $(k).addEventListener('input', luce);
// cambia il giorno: gli stati e i percorsi sullo schermo sono del giorno di prima, quindi si rifanno subito (il mezzo secondo serve a chi scrive la data a mano)
{ let fra = 0; $('g').addEventListener('input', () => { clearTimeout(fra); if (!$('ris').innerHTML || !scelta.da || !scelta.a) return; ricerca++; $('ris').innerHTML = attesa(); fra = setTimeout(cerca, 500); }); }
// azzera tutto quello che l'app ha salvato sul dispositivo: Casa, Lavoro, carburante, lingua scelta e orari scaricati (e le ultime ricerche, se sono rimaste da una versione di prima).
// Si tolgono solo le voci dell'app, una per una: il resto della memoria del sito non si tocca
const SALVATE = ['recenti', 'casa', 'lavoro', 'carb', 'grado', 'base', 'lingua'];
$('canc').addEventListener('click', async e => { for (const k of SALVATE) try { localStorage.removeItem(k); } catch {} try { await caches.delete('orari'); } catch {} svelti(); if ($('auto-c')) $('auto-c').innerHTML = dentroAuto(); e.target.textContent = L('Dati azzerati'); });
function apri(x) {
  for (const v of ['percorso', 'vicino', 'linee', 'navette', 'info']) $('v-' + v).hidden = v !== x;
  scrollTo(0, 0);
  if (x === 'navette') mezziScalo(); else if (x === 'percorso' && scelta.da && scelta.a) testata(trovati[0]?.tratti || []), scenePercorso(trovati[0]?.tratti || []); else if (x === 'percorso') riposo();
  if (x === 'vicino') vicini(); if (x === 'linee') caricaLinee();
}
const oggiG = () => { const d = oraItalia(), o = iso(d); if (giorni.includes(o)) return o; const w = o > giorni.at(-1) && giorni.find(x => { const [y, m, g] = x.split('-').map(Number); return new Date(y, m - 1, g).getDay() === d.getDay(); }); return w || giorni[0]; }, adesso = () => { const d = oraItalia(); return d.getHours() * 60 + d.getMinutes(); };
// il primo giorno feriale vero (un venerdi' di Capodanno non lo e'): serve per l'elenco delle linee e per la rete sulla mappa, che quel giorno sono complete
const feriale = () => giorni.find(x => { const [y, m, d] = x.split('-').map(Number); return x >= oggiG() && new Date(y, m - 1, d).getDay() !== 6 && !festivo(x) && !x.endsWith('12-26'); }) || oggiG();
const posizione = (k, fatto, errore) => { const no = () => errore(L('Posizione non disponibile. Consenti l’accesso alla posizione oppure scrivi il paese o la fermata.')); if (!navigator.geolocation) return no(); navigator.geolocation.getCurrentPosition(p => { scelta[k] = [L('La mia posizione'), 'Centri', p.coords.latitude, p.coords.longitude]; $(k).value = scelta[k][0]; fatto(); }, no, { enableHighAccuracy: true, timeout: 10000, maximumAge: 60000 }); };
$('gps').addEventListener('click', () => posizione('da', () => scelta.a && cerca(), t => { $('ris').innerHTML = avviso(t); }));
$('gps2').addEventListener('click', () => posizione('vq', vicini, t => { $('vr').innerHTML = avviso(t); }));
let giroV = 0;
// la scheda Vicino si apre vuota: l'app non ci scrive nessun luogo. Si riempie solo quando chi la usa sceglie un luogo o tocca «Usa la mia posizione»,
// e torna vuota con «Azzera» o cancellando il testo del campo
const vuotaVicino = () => { giroV++; scelta.vq = null; $('vr').innerHTML = ''; riposo(); ricorda(); };
$('v-az').addEventListener('click', () => { $('vq').value = ''; vuotaVicino(); });
$('vq').addEventListener('input', () => { if (scelta.vq && !$('vq').value.trim()) vuotaVicino(); });
async function vicini() {
  if (!scelta.vq) return vuotaVicino();
  ricorda(); const mia = ++giroV, R = $('vr'); R.innerHTML = attesa();
  scenari([sl(scelta.vq[2], scelta.vq[3])]); const x = await chiedi({ giorno: oggiG(), cosa: 'vicino', da: scelta.vq, min: adesso(), zona: zonaV = zonaDi(scelta.vq) }); if (mia !== giroV) return; if (x.errore) { R.innerHTML = avviso(L('Non riesco a leggere gli orari. Controlla la connessione e riprova.')); return; }
  await Promise.all([aspettaZone(zonaV), aspettaStato()]); if (mia !== giroV) return; const vero = iso(oraItalia()), vecchi = giorni.includes(vero) ? '' : avviso(`${segnoStato('ignoto', vero)}. ${L('Orari del {d}', { d: lungo(oggiG()) })}.`);
  // le fermate qui intorno dove oggi non passa niente, o di cui non si sa: ci sono anche loro, con il loro stato
  const altreF = attorno(scelta.vq[2], scelta.vq[3], 1000 / 1.3).map(([d, f]) => [d, f, statoVoce(f, vero).s]).filter(y => y[2] !== 'previsto').slice(0, 12), ferme = altreF.length ? `<h3 style="margin:22px 0 8px">${L('Altre fermate entro 1 km')}</h3>` + altreF.map(([d, f, s]) => `<div class="riga"><strong translate="no">${esc(f[0])}</strong><small>${esc(f[1])}, ${L('a piedi')} ${minuti(Math.max(1, Math.round(d * 1.3 / 75)))}</small>${segnoStato(s, vero)}</div>`).join('') : '';
  const sz = vecchi + senzaStato() + senzaZona(x.manca), l = x.dati.map(v => ({ ...v, ...scomponi(v.nome, v.tipo) })); if (!l.length) { testata([]); R.innerHTML = sz + avviso(L('Nessuna partenza entro circa 1 km nel resto della giornata.')) + ferme; return; }
  testata([...new Map(l.map(t => [quale(t) + colore(t), { ...t, bus: 1 }])).values()].slice(0, 4));
  R.innerHTML = sz + l.map((t, i) => `${i === 0 ? '<h3 style="margin:14px 0 8px">' + L('La linea più vicina') + '</h3>' : i === 1 ? '<h3 style="margin:22px 0 8px">' + L('Altre linee entro 1 km') + '</h3>' : ''}<button type="button" class="riga" data-l="${esc(t.nome)}"${datiF(t)}><span class="t" style="--ente:${colore(t)}">${esc(linea(t))}</span><strong>→ ${nome(t.verso)}</strong><small>${nome(t.fermata)}, ${L('a piedi')} ${minuti(t.piedi)}</small><span class="ore">${t.ore.map(hm).join('&ensp;')}</span>${segnoStato(statoCorse(t, t.udr === 'z' ? zonaV : '', vero, voceDi(t.fermata, ...t.p, tipoE(t.ente, t.tipo, t.udr))), vero)}</button>`).join('') + ferme;
}
// la fermata di una riga: posizione, verso della corsa, primo orario e minuti a piedi. Serve a mostrarla con il pallino pieno nell'elenco della linea
const datiF = t => Array.isArray(t.p) && Number.isFinite(+t.p[0]) && Number.isFinite(+t.p[1]) ? ` data-p="${+t.p[0]},${+t.p[1]}" data-o="${+t.ore[0]}" data-w="${+t.piedi}" data-verso="${esc(t.verso)}"` : '';
const fermataDi = b => { const p = (b.dataset.p || '').split(',').map(Number); return p.length === 2 && p.every(Number.isFinite) ? { p, ora: +b.dataset.o, piedi: +b.dataset.w, verso: b.dataset.verso || '' } : null; };
const stessaF = (l, n, p) => { const d = dist(l[2], l[3], p[0], p[1]) * 1000; return d < 40 || (d < 450 && l[1] !== 'Centri' && l[1] !== 'Paese' && norm(l[0]) === norm(testo(n))); };
$('vr').addEventListener('click', e => { const b = e.target.closest('[data-l]'); if (b) mostraLinea(b.dataset.l, 'vicino', undefined, fermataDi(b)); });
const ROMA = t => !['Astral', 'Cotral', 'Trenitalia', ...LUNGHI, ...NAVI].includes(t.ente);
const GRUPPI = { Tutte: () => 1, Astral: t => t.ente === 'Astral', Cotral: t => t.ente === 'Cotral', ATAC: t => t.ente === 'Atac', Metro: t => t.tipo === 1, Tram: t => t.tipo === 0, Treni: t => t.tipo === 2, 'Altri bus di Roma': t => ROMA(t) && t.ente !== 'Atac', 'FlixBus, BlaBlaCar Bus': t => LUNGHI.includes(t.ente), Navi: t => t.tipo === 4 };
const pulsanti = () => { $('lf').hidden = !!zonaL; $('lf').innerHTML = Object.keys(GRUPPI).map(k => `<button type="button" data-k="${k}" aria-pressed="${k === filtro}">${L(k)}</button>`).join(''); };
$('lf').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; filtro = b.dataset.k; pulsanti(); sottoFiltri(); disegnaLinee(); });
// altri filtri senza scrivere: l'Unità di Rete per Astral e il comune o il capolinea, scelti da un elenco
let udrL = '', postoL = '', zonaL = '', enteL = ''; const ELENCHI = new Map(), NOMI_ZONE = { no: 'Piemonte, Valle d’Aosta e Liguria', lo: 'Lombardia', ne: 'Trentino-Alto Adige e Veneto', fv: 'Friuli-Venezia Giulia', er: 'Emilia-Romagna', ce: 'Toscana e Marche', am: 'Abruzzo e Molise', su: 'Campania, Puglia, Basilicata e Calabria', si: 'Sicilia', sa: 'Sardegna' }; const nomiLinea = t => t.area ? (t.ente === 'Cotral' ? t.area.split(' - ') : [t.area]).map(x => x.trim()).filter(Boolean) : [];
function sottoFiltri() {
  // fuori dal Lazio le linee si scelgono per azienda
  if (zonaL) { const az = [...new Set(elenco.map(t => t.ente))].sort((a, b) => a.localeCompare(b, 'it')); if (!az.includes(enteL)) enteL = ''; $('lf2').innerHTML = az.length > 1 ? `<select id="le" aria-label="${L('Tutte le aziende')}" translate="no"><option value="">${L('Tutte le aziende')} (${az.length})</option>${az.map(x => `<option${x === enteL ? ' selected' : ''}>${esc(x)}</option>`).join('')}</select>` : ''; return; }
  const base = elenco.filter(t => GRUPPI[filtro](t)), udr = filtro === 'Astral' ? [...new Set(base.map(t => t.udr).filter(Boolean))].sort((a, b) => a - b) : []; if (!udr.includes(udrL)) udrL = '';
  const nomi = [...new Set(base.filter(t => !udrL || t.udr === udrL).flatMap(nomiLinea))].sort((a, b) => a.localeCompare(b, 'it')); if (!nomi.includes(postoL)) postoL = '';
  $('lf2').innerHTML = (udr.length ? `<div class="filtri" role="group" translate="no"><button type="button" data-u="" aria-pressed="${!udrL}">${L('Tutte')}</button>${udr.map(u => `<button type="button" data-u="${esc(u)}" aria-pressed="${u === udrL}">UdR ${esc(u)}</button>`).join('')}</div>` : '') + (nomi.length > 1 ? `<select id="lp" aria-label="${L('Comune o capolinea')}" translate="no"><option value="">${L('Comune o capolinea')}</option>${nomi.map(x => `<option${x === postoL ? ' selected' : ''}>${esc(x)}</option>`).join('')}</select>` : '');
}
$('lf2').addEventListener('click', e => { const b = e.target.closest('[data-u]'); if (!b) return; udrL = b.dataset.u; sottoFiltri(); disegnaLinee(); });
$('lf2').addEventListener('change', e => { if (e.target.id === 'lp') { postoL = e.target.value; disegnaLinee(); } if (e.target.id === 'le') { enteL = e.target.value; disegnaLinee(); } });
$('lz').addEventListener('change', e => { zonaL = e.target.value; enteL = udrL = postoL = ''; filtro = 'Tutte'; $('lq').value = ''; pulsanti(); caricaLinee(true); });
// i mezzi del gruppo scelto compaiono anche nel disegno in alto
const vetrina = () => { const m = (ente, tipo, n) => ({ bus: 1, ente, tipo, n, area: '' }); testata({ Tutte: [m('Astral', 3, '1'), m('Cotral', 3, '1'), m('Atac', 3, '1'), m('Trenitalia', 2, 'Treno'), m('Atac', 1, 'MEA')], Astral: [m('Astral', 3, '1')], Cotral: [m('Cotral', 3, '1'), m('Cotral', 2, 'Metromare')], ATAC: [m('Atac', 3, '1'), m('Atac', 0, '8'), m('Atac', 1, 'MEA')], Metro: [m('Atac', 1, 'MEA'), m('Atac', 1, 'MEB'), m('Atac', 1, 'MEC')], Tram: [m('Atac', 0, '8')], Treni: [m('Trenitalia', 2, 'Treno'), m('Trenitalia', 2, 'Leonardo Express')], 'Altri bus di Roma': [m('TROIANI', 3, '1')], 'FlixBus, BlaBlaCar Bus': [m('FlixBus', 3, 'FlixBus')], Navi: [m('Laziomar', 4, 'Laziomar')] }[filtro]); scenari(zonaL && typeof SCENE_ZONA !== 'undefined' && SCENE_ZONA[zonaL] || SCENE[filtro]); };
$('lq').addEventListener('input', disegnaLinee);
$('l-az').addEventListener('click', () => { $('lq').value = ''; filtro = 'Tutte'; udrL = postoL = enteL = ''; if (zonaL) { zonaL = ''; $('lz').value = ''; pulsanti(); return caricaLinee(true); } pulsanti(); sottoFiltri(); disegnaLinee(); });
// novita' sui percorsi trovate dal confronto di ogni notte (novita.json): linee nuove, tornate, senza corse, fermate aggiunte o non piu' servite
const TIPI_NOV = { a: 'Linee nuove', n: 'Linee nuove', r: 'Linee tornate negli orari', s: 'Linee senza corse da tre settimane', c: 'Percorsi cambiati' };
// l'ultima modifica al percorso di una linea trovata dal confronto notturno, da mostrare nella sua pagina (stessa chiave di novita.py: azienda e linea)
const chiaveNov = t => t.udr === 'z' ? [t.ente, t.n] : t.ente === 'Astral' ? ['Astral UdR ' + (t.udr || 4), t.n] : t.ente === 'Cotral' ? ['Cotral', t.n === 'Cotral' ? t.area : `${t.n} ${t.area || ''}`.trim()] : [t.ente, t.n];
const nomiNov = l => l.map(n => `<span translate="no">${esc(n)}</span>`).join(', '), altreNov = (n, m) => n > m ? ' ' + L('e altre {n}', { n: (n - m).toLocaleString(LOC) }) : '';
const testoCambiata = c => `${c.np ? `${L('Fermate aggiunte')}: ${nomiNov(c.piu)}${altreNov(c.np, c.piu.length)}. ` : ''}${c.nm ? `${L('Fermate non più servite')}: ${nomiNov(c.meno)}${altreNov(c.nm, c.meno.length)}.` : ''}`;
function cambiata(t, zona) {
  const [a, l] = chiaveNov(t);
  for (const x of NOVITA?.voci || []) if (x.t === 'c' && (x.z || '') === zona && x.a === a) { const c = (x.l || []).find(c => c.n === l); if (c) return { g: x.g, c }; }
  return null;
}
async function novita() {
  const B = $('nov'), z = zonaL; if (!NOVITA) { try { NOVITA = await leggiJ('dati/novita.json'); } catch { B.innerHTML = ''; return; } } if (z !== zonaL) return;
  const v = (NOVITA.voci || []).filter(x => (x.z || '') === z && TIPI_NOV[x.t] && Array.isArray(x.l)), aperto = B.querySelector('details')?.open;
  if (!v.length) { B.innerHTML = NOVITA.giorno ? `<p class="stato" style="padding:0 0 10px">${L('Nessuna novità recente sui percorsi.')}</p>` : ''; return; }
  const perG = new Map(); for (const x of v) perG.set(x.g, [...(perG.get(x.g) || []), x]);
  const nomi = nomiNov, altre = altreNov, voce = c => `<li><span class="t" translate="no">${esc(c.n)}</span> ${testoCambiata(c)}</li>`;
  B.innerHTML = `<details class="nov"${aperto ? ' open' : ''}><summary>${L('Novità sui percorsi')}</summary><p>${L('Trovate confrontando gli orari pubblicati, notte per notte. Sono indicazioni, non avvisi ufficiali: verifica con l’azienda.')}</p>${[...perG].map(([g, xs]) => `<h3>${esc(data(g))}</h3><ul>${xs.map(x => `<li><strong translate="no">${esc(x.a)}</strong>, ${L(TIPI_NOV[x.t])}: ${x.t === 'c' ? `<ul>${x.l.map(voce).join('')}</ul>${altre(x.n, x.l.length)}` : nomi(x.l) + altre(x.n, x.l.length)}</li>`).join('')}</ul>`).join('')}</details>`;
}
async function caricaLinee(cambia) {
  novita();
  if (!cambia && elenco.length) return vetrina();
  const z = zonaL; if (ELENCHI.has(z)) { elenco = ELENCHI.get(z); sottoFiltri(); return disegnaLinee(); }
  elenco = []; $('lf2').innerHTML = ''; $('lr').innerHTML = attesa();
  const g = feriale();
  const tutte = new Map(); for (const k of [...new Set([oggiG(), g])]) { const x = await chiedi({ giorno: k, cosa: 'linee', zona: z }); if (z !== zonaL) return; if (x.errore) { $('lr').innerHTML = avviso(L('Non riesco a leggere gli orari. Controlla la connessione e riprova.')); return; } if (x.manca?.length) { $('lr').innerHTML = senzaZona(x.manca); return; } for (const v of x.dati) if (!tutte.has(v.nome) && (!z || v.nome.endsWith('|z'))) tutte.set(v.nome, { ...v, ...scomponi(v.nome, v.tipo), g: k }); }
  const num = (a, b) => a.n.localeCompare(b.n, 'it', { numeric: true });
  elenco = [...tutte.values()].map(t => ({ ...t, q: norm([linea(t), gestore(t), t.area, z ? t.ente : ''].join(' ')) })).sort(z ? (a, b) => a.ente.localeCompare(b.ente, 'it') || num(a, b) || (a.area || '').localeCompare(b.area || '') : (a, b) => (a.ente !== 'Astral') - (b.ente !== 'Astral') || (a.ente !== 'Cotral') - (b.ente !== 'Cotral') || (ROMA(a) && ROMA(b) ? (a.tipo === 3) - (b.tipo === 3) || (a.ente !== 'Atac') - (b.ente !== 'Atac') : 0) || (a.area || '').localeCompare(b.area || '') || num(a, b));
  ELENCHI.set(z, elenco); sottoFiltri(); disegnaLinee();
}
// elenco a pagine: avanti e indietro, oppure la pagina scelta dall'elenco, senza dover scrivere
let paginaL = 0; const PER = 50, frecce = () => document.documentElement.dir === 'rtl' ? ['→', '←'] : ['←', '→'];
function disegnaLinee(stessa) {
  vetrina(); if (stessa !== true) paginaL = 0;
  const q = norm($('lq').value).split(' ').filter(Boolean), l = elenco.filter(t => (zonaL ? !enteL || t.ente === enteL : GRUPPI[filtro](t) && (!udrL || t.udr === udrL) && (!postoL || nomiLinea(t).includes(postoL))) && q.every(w => (' ' + t.q).includes(' ' + w)));
  const n = Math.max(1, Math.ceil(l.length / PER)); paginaL = Math.max(0, Math.min(paginaL, n - 1)); const a = paginaL * PER, v = l.slice(a, a + PER), [ind, av] = frecce(), num = x => (+x).toLocaleString(LOC);
  // oggi la linea passa? L'elenco tiene anche le linee che passano in un altro giorno (feriali): va detto
  const oggiL = giornoVero(), statoL = t => { if (attesaSt && !STATO) return ''; const s = statoCorse(t, zonaL, oggiL); return s === 'previsto' && t.g !== oggiL ? 'nessuna' : s; };
  const pag = k => l.length > PER ? `<div class="sfoglia" translate="no"><button type="button" data-pag="-1"${paginaL ? '' : ' disabled'}>${ind} ${L('Indietro')}</button><select aria-label="${L('Linee: {n}', { n: l.length })}" data-pagina="${k}">${Array.from({ length: n }, (_, i) => `<option value="${i}"${i === paginaL ? ' selected' : ''}>${num(i * PER + 1)}–${num(Math.min(l.length, (i + 1) * PER))}</option>`).join('')}</select><button type="button" data-pag="1"${paginaL < n - 1 ? '' : ' disabled'}>${L('Avanti')} ${av}</button></div>` : '';
  $('lr').innerHTML = (attesaSt ? '' : senzaStato()) + (!zonaL && ['Tutte', 'ATAC', 'Metro'].includes(filtro) ? avvisoMetro(oggiL) : '') + `<p class="stato" style="padding:14px 0 6px">${L('Linee: {n}', { n: num(l.length) })}</p>` + pag(0) + v.map(t => `<button type="button" class="riga" data-l="${esc(t.nome)}"><span class="t" style="--ente:${colore(t)}">${esc(linea(t))}</span><strong>${esc(t.udr === 'z' ? t.ente + ' → ' + testo(t.area || '') : ['Cotral', 'Trenitalia', ...LUNGHI, ...NAVI].includes(t.ente) ? t.area : gestore(t))}</strong>${segnoStato(statoL(t), oggiL)}</button>`).join('') + pag(1) + (v.length > 12 ? `<p style="text-align:center;margin:0"><button type="button" class="ar-t" data-su="1">↑ ${L('Filtri')}</button></p>` : '');
  // se le parole dei pulsanti sono lunghe l'elenco delle pagine va a capo, largo quanto lo schermo
  for (const e of $('lr').querySelectorAll('.sfoglia')) e.classList.toggle('capo', e.querySelector('select').offsetWidth < 84);
}
const vaiPagina = (p, giu) => { paginaL = p; disegnaLinee(true); if (giu) $('lr').scrollIntoView({ block: 'start' }); };
$('lr').addEventListener('change', e => { if (e.target.dataset.pagina) vaiPagina(+e.target.value, e.target.dataset.pagina === '1'); });
$('lr').addEventListener('click', e => { if (e.target.closest('[data-su]')) return $('lq').closest('.camp').scrollIntoView({ block: 'start' }); const p = e.target.closest('[data-pag]'); if (p) vaiPagina(paginaL + +p.dataset.pag, p.parentNode !== $('lr').querySelector('.sfoglia')); });
$('lr').addEventListener('click', e => { const b = e.target.closest('[data-l]'); if (b) mostraLinea(b.dataset.l, 'linee', zonaL); });
async function mostraLinea(n, da, zl = zonaV, mia = null) {
  document.querySelectorAll('nav button').forEach(x => x.dataset.v === 'linee' ? x.setAttribute('aria-current', 'page') : x.removeAttribute('aria-current')); apri('linee');
  const U = $('l-una'); $('l-elenco').hidden = true; U.hidden = false; U.innerHTML = attesa();
  const t0 = elenco.find(t => t.nome === n), prove = [...new Set([oggiG(), t0?.g, ...giorni.filter(g => g >= oggiG())])].filter(Boolean); let v = [], g;
  for (g of prove) { v = (await chiedi({ giorno: g, cosa: 'linea', nome: n, zona: da ? zl : '' })).dati || []; if (v.length) break; }
  const t = { ...scomponi(n, t0?.tipo ?? 3), bus: 1 }; if (!v.length) { U.innerHTML = avviso(L('Non riesco a leggere gli orari. Controlla la connessione e riprova.')); return; }
  testata([t]); { const p = v[0].punti; scenari([p[0], p[p.length >> 1], p.at(-1)].map(x => sl(...x))); } let i = 0, c = 0; const ora = g === iso(oraItalia()) ? adesso() : 0, prossima = () => { c = Math.max(0, v[i].corse.findIndex(x => x[0] >= ora)); };
  // aperta da una fermata vicina: si sceglie il percorso che ci passa nel verso letto e la corsa di quell'orario
  // una corsa ad anello puo' passare due volte dalla stessa fermata: nel percorso scelto si segna solo il passaggio della riga (yMia: percorso e posto nell'elenco)
  let yMia = null; const quiMia = (x, k) => !!mia && Math.abs(x.punti[k][0] - mia.p[0]) < 4e-5 && Math.abs(x.punti[k][1] - mia.p[1]) < 4e-5, eMia = (x, k) => yMia && x === v[yMia[0]] ? k === yMia[1] : quiMia(x, k);
  { const pass = mia ? v.flatMap((x, j) => x.fermate.map((_, k) => k).filter(k => k < x.fermate.length - 1 && quiMia(x, k)).map(k => [j, k])) : [], dir = y => v[y[0]].fermate.at(-1) === mia.verso;
    const y = pass.find(y => dir(y) && v[y[0]].corse.some(o => o[y[1]] === mia.ora)) || pass.find(dir) || pass[0];
    if (y) { yMia = y; i = y[0]; c = v[i].corse.findIndex(o => o[y[1]] === mia.ora); if (c < 0) c = Math.max(0, v[i].corse.findIndex(o => o[y[1]] >= ora)); } else prossima(); }
  const fin = finitoIl(t, /\|z$/.test(n) ? zl : '', g), fut = futuroDal(t, /\|z$/.test(n) ? zl : '', g), cam = cambiata(t, /\|z$/.test(n) ? zl : '');
  await aspettaStato();
  // stato di oggi e del giorno mostrato: se oggi la linea non passa si vedono gli orari del primo giorno in cui passa, e lo si dice
  const oggiV = giornoVero(), zt = /\|z$/.test(n) ? zl : '', sg = statoCorse(t, zt, g), so = g === oggiV ? '' : statoCorse(t, zt, oggiV) === 'previsto' ? 'nessuna' : statoCorse(t, zt, oggiV), statiL = (so ? `<p class="sta">${segnoStato(so, oggiV)}</p>` : '') + (sg ? `<p class="sta">${segnoStato(sg, g)}</p>` : '');
  U.innerHTML = `<button type="button" id="ind" style="font-weight:700;color:var(--tinta);padding:0">${L('Torna indietro')}</button><h2 style="margin-top:6px"><span class="t" style="--ente:${colore(t)};font-size:22px;padding:5px 12px">${esc(linea(t))}</span></h2><p style="margin-top:8px">${esc(dett(t))}. ${L('Orari del {d}', { d: lungo(g) })}</p>${senzaStato()}${statiL}${fin ? `<p class="avv2">⚠ ${testoFinito(fin)}</p>` : ''}${fut ? `<p class="avv2">⚠ ${testoFuturo(fut)}</p>` : ''}${cam ? `<p class="avv2">${esc(data(cam.g))}. ${testoCambiata(cam.c)}</p>` : ''}<p style="margin-top:6px;color:var(--soft)">${L('Tocca una fermata per sceglierla come partenza o destinazione.')}</p><div class="due"><div><label for="lv">${L('Percorso')}</label><select id="lv">${v.map((x, k) => `<option value="${k}">${nome(x.fermate[0])} → ${nome(x.fermate.at(-1))} (${L('Fermate: {n}', { n: x.fermate.length })})</option>`).join('')}</select></div><div><label for="lc">${L('Corsa in partenza alle')}</label><select id="lc"></select></div></div><button type="button" class="azz" id="cart-b">${L('Cartina del percorso')}</button><ol class="ferm" id="lfm" style="--ente:${colore(t)}"></ol>`;
  const corse = () => { $('lc').innerHTML = v[i].corse.map((x, k) => `<option value="${k}"${k === c ? ' selected' : ''}>${hm(x[0])}</option>`).join(''); fm(); }, fm = () => { const x = v[i]; $('lfm').innerHTML = x.fermate.map((f, k) => `<li><time>${hm(x.corse[c][k])}</time><div><button type="button" class="fs" data-f="${k}" aria-expanded="false">${nome(f)}</button>${eMia(x, k) && mia.piedi > 0 ? `<small>${L('a piedi')} ${minuti(mia.piedi)}</small>` : ''}</div></li>`).join(''); segna(); },
    // pallino pieno sulle fermate che interessano: quella vicina da cui si e' aperta la linea e quelle scelte come partenza o destinazione
    segna = () => { const x = v[i]; [...$('lfm').children].forEach((li, k) => { const s = eMia(x, k) || [scelta.da, scelta.a].some(l => l && stessaF(l, x.fermate[k], x.punti[k])); li.classList.toggle('mia', s); if (s) li.setAttribute('aria-current', 'true'); else li.removeAttribute('aria-current'); }); };
  $('lv').value = i; corse(); $('lv').onchange = e => { i = +e.target.value; prossima(); corse(); };
  // la fermata vicina puo' essere in fondo a un elenco lungo: la si porta a meta' schermo
  if (mia) { const li = yMia && i === yMia[0] ? $('lfm').children[yMia[1]] : $('lfm').querySelector('.mia'); if (li && li.getBoundingClientRect().bottom > innerHeight - 90) li.scrollIntoView({ block: 'center' }); } $('lc').onchange = e => { c = +e.target.value; fm(); };
  $('cart-b').onclick = () => cartina(n, /\|z$/.test(n) ? zl : '', t, v[i], v[i].corse[c], new Set([...$('lfm').children].flatMap((li, k) => li.classList.contains('mia') || li.classList.contains('tocca') ? [k] : [])), sg && testoStato(sg, g));
  $('lfm').onclick = e => {
    const q = e.target.closest('[data-q]'), b = e.target.closest('[data-f]'), box = $('lfm').querySelector('.qui');
    if (q) { const k = +box.dataset.k, x = v[i].punti[k]; scegli(q.dataset.q, presa(v[i].fermate[k], x[0], x[1], voceDi(v[i].fermate[k], x[0], x[1], tipoE(t.ente, t.tipo, t.udr)))); q.textContent = '✓ ' + q.textContent; segna(); return; }
    if (!b) return; const gia = b.nextElementSibling === box && box; box?.previousElementSibling.setAttribute('aria-expanded', 'false'); box?.closest('li').classList.remove('tocca'); box?.remove(); if (gia) return;
    b.setAttribute('aria-expanded', 'true'); b.closest('li').classList.add('tocca'); b.insertAdjacentHTML('afterend', `<div class="qui" data-k="${esc(b.dataset.f)}"><button type="button" data-q="da">${L('Parto da qui')}</button><button type="button" data-q="a">${L('Arrivo qui')}</button></div>`);
  };
  $('ind').onclick = () => { U.hidden = true; $('l-elenco').hidden = false; if (da) document.querySelector(`nav [data-v=${da}]`).click(); else { disegnaLinee(); scrollTo(0, 0); } };
}
$('ris').addEventListener('toggle', e => { if (e.target.classList?.contains('fo') && e.target.open) { const i = e.target.closest('.p').dataset.i; if (trovati[i]) testata(trovati[i].tratti), scenePercorso(trovati[i].tratti); } }, true);

// ---- cartina del percorso di una linea. Il motore e' Leaflet 1.9.4 (BSD-2, in vendor/); lo sfondo e' di OpenStreetMap e si carica solo con la rete.
// Il tracciato e' quello pubblicato dall'azienda (dati/tracciati-N.json, preparati ogni notte); dove manca si uniscono le fermate. Sempre indicativo.
const TRAC = new Map(), CA = { m: null, oss: null, io: null, cerchio: null, lim: null }; let LF = null;
const parteT = n => { let h = 0; for (const b of new TextEncoder().encode(n)) h += b; return h % 8; };
const tracciatiDi = (n, z) => { const k = (z ? z + '-' : '') + 'tracciati-' + parteT(n); if (!TRAC.has(k)) TRAC.set(k, (leggiJ ? leggiJ('dati/' + k + '.json') : Promise.reject()).catch(() => ({}))); return TRAC.get(k).then(d => d[n] || []); };
const polilinea = s => { const o = []; let i = 0, la = 0, lo = 0; while (i < s.length) { for (let k = 0; k < 2; k++) { let r = 0, sh = 0, b; do { b = s.charCodeAt(i++) - 63; r |= (b & 31) << sh; sh += 5; } while (b >= 32); const d = r & 1 ? ~(r >> 1) : r >> 1; if (k) lo += d; else la += d; } o.push([la / 1e5, lo / 1e5]); } return o; };
// quanto un tracciato segue le fermate, nell'ordine: a ogni fermata il punto del tracciato piu' vicino, senza mai tornare indietro (anche sulle linee
// circolari, dove il tracciato ripassa dalle stesse strade). Restituisce la distanza media in metri, le fermate lontane e i punti trovati
function segue(pl, st) {
  const c = Math.cos(st[0][0] * Math.PI / 180) * 111320, X = pl.map(p => p[1] * c), Y = pl.map(p => p[0] * 110540), n = pl.length, K = st.length;
  let prima = new Float64Array(n); const dietro = [], D = [], T = [];
  for (let k = 0; k < K; k++) {
    const x = st[k][1] * c, y = st[k][0] * 110540, ora = new Float64Array(n), da = new Int32Array(n), d = new Float32Array(n), t = new Float32Array(n); let m = Infinity, im = 1;
    for (let i = 1; i < n; i++) {
      const ax = X[i - 1], ay = Y[i - 1], dx = X[i] - ax, dy = Y[i] - ay, l2 = dx * dx + dy * dy, u = l2 ? Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / l2)) : 0; d[i] = Math.hypot(x - ax - u * dx, y - ay - u * dy); t[i] = u;
      if (k && prima[i] < m) { m = prima[i]; im = i; } ora[i] = Math.min(d[i], 400) + (k ? m : 0); da[i] = im;
    }
    dietro.push(da); D.push(d); T.push(t); prima = ora;
  }
  let i = 1; for (let j = 2; j < n; j++) if (prima[j] < prima[i]) i = j;
  const pos = new Array(K); let tot = 0, lontane = 0;
  for (let k = K - 1; k >= 0; k--) { pos[k] = [D[k][i], i, T[k][i]]; tot += D[k][i]; if (D[k][i] > 120) lontane++; i = dietro[k][i]; }
  // due fermate sullo stesso tratto: restano in ordine anche dentro il tratto
  for (let k = 1; k < K; k++) if (pos[k][1] === pos[k - 1][1] && pos[k][2] < pos[k - 1][2]) pos[k][2] = pos[k - 1][2];
  return { media: tot / K, lontane, pos };
}
// fra i tracciati della linea, quello che segue meglio le fermate del percorso scelto, tagliato fra la prima e l'ultima fermata
function tracciato(lista, st) {
  let meglio = null;
  for (const e of lista) { let pl; try { pl = polilinea(e); } catch { continue; } if (pl.length < 2) continue; const r = segue(pl, st); if (r.media <= 55 && r.lontane <= st.length * .15 && (!meglio || r.media < meglio.r.media)) meglio = { pl, r }; }
  if (!meglio) return null;
  const { pl, r } = meglio, a = r.pos[0], b = r.pos.at(-1), tra = (q) => { const p = pl[q[1] - 1], w = pl[q[1]]; return [p[0] + (w[0] - p[0]) * q[2], p[1] + (w[1] - p[1]) * q[2]]; };
  return b[1] > a[1] || (b[1] === a[1] && b[2] > a[2]) ? [tra(a), ...pl.slice(a[1], b[1]), tra(b)] : pl;
}
let attesaLF = null;
const caricaLeaflet = () => attesaLF || (attesaLF = Promise.all([
  new Promise((ok, no) => { const c = document.createElement('link'); c.rel = 'stylesheet'; c.href = 'vendor/leaflet.css'; c.onload = ok; c.onerror = no; document.head.append(c); }),
  new Promise((ok, no) => { const j = document.createElement('script'); j.src = 'vendor/leaflet.js'; j.onload = () => window.L?.map ? ok() : no(); j.onerror = no; document.head.append(j); })
]).then(() => (LF = window.L)).catch(e => { attesaLF = null; throw e; }));
const fermaIo = () => { if (CA.oss != null) navigator.geolocation.clearWatch(CA.oss); CA.oss = null; CA.io?.remove(); CA.cerchio?.remove(); CA.io = CA.cerchio = null; $('ca-io').setAttribute('aria-pressed', 'false'); };
$('cartina').addEventListener('close', () => { fermaIo(); CA.m?.remove(); CA.m = null; });
$('ca-x').onclick = () => $('cartina').close();
$('ca-tutta').onclick = () => { if (CA.m && CA.lim) CA.m.fitBounds(CA.lim, { padding: [26, 26] }); };
$('ca-io').onclick = () => {
  if (CA.oss != null) return fermaIo(); if (!CA.m) return;
  const no = () => { fermaIo(); $('ca-n').insertAdjacentHTML('afterbegin', `<b>${L('Posizione non disponibile: consenti l’accesso alla posizione.')}</b> `); };
  if (!navigator.geolocation) return no(); $('ca-io').setAttribute('aria-pressed', 'true'); let primo = true;
  CA.oss = navigator.geolocation.watchPosition(p => {
    if (!CA.m) return; const q = [p.coords.latitude, p.coords.longitude], r = Math.min(p.coords.accuracy || 30, 2000);
    if (!CA.io) { CA.cerchio = LF.circle(q, { radius: r, color: '#0b63ce', weight: 1, fillOpacity: .12, interactive: false }).addTo(CA.m); CA.io = LF.circleMarker(q, { radius: 9, color: '#fff', weight: 3, fillColor: '#0b63ce', fillOpacity: 1 }).addTo(CA.m).bindPopup(esc(L('Io sono qui'))); }
    else { CA.io.setLatLng(q); CA.cerchio.setLatLng(q).setRadius(r); }
    if (primo) { primo = false; CA.m.setView(q, Math.max(CA.m.getZoom(), 16)); }
  }, no, { enableHighAccuracy: true, maximumAge: 5000, timeout: 25000 });
};
async function cartina(n, zona, t, x, orari, mie, stato) {
  const D = $('cartina'), N = $('ca-n'), col = colore(t).split(';')[0], ult = x.punti.length - 1;
  $('ca-t').innerHTML = `<span class="t" style="--ente:${colore(t)}">${esc(linea(t))}</span>`; $('ca-s').textContent = `${testo(x.fermate[0])} → ${testo(x.fermate[ult])}`; N.textContent = L('Carico la cartina…');
  if (!D.open) D.showModal();
  let lista = [];
  try { [, lista] = await Promise.all([caricaLeaflet(), tracciatiDi(n, zona)]); } catch { N.textContent = L('Non riesco a caricare la cartina.'); return; }
  if (!D.open) return; fermaIo(); CA.m?.remove();
  const m = CA.m = LF.map('ca-m', { zoomControl: true, attributionControl: true, zoomSnap: .5 }); m.attributionControl.setPrefix('<a href="https://leafletjs.com/" target="_blank" rel="noopener">Leaflet</a>');
  // tessere di OpenStreetMap: indirizzo unico, attribuzione visibile, nessuna tessera messa da parte o scaricata in anticipo
  if (vivo) LF.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', { maxZoom: 19, attribution: '&copy; <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap contributors</a>' }).addTo(m);
  const vero = tracciato(lista, x.punti), via = vero || x.punti;
  LF.polyline(via, { color: '#131c2b', weight: 9, opacity: .85, interactive: false }).addTo(m); LF.polyline(via, { color: col, weight: 5, opacity: 1, dashArray: vero ? null : '3 11', interactive: false }).addTo(m);
  // frecce del senso di marcia lungo il percorso
  { const k = Math.PI / 180, mt = (a, b) => Math.hypot((b[0] - a[0]) * 110540, (b[1] - a[1]) * 111320 * Math.cos(a[0] * k)); let tot = 0; for (let i = 1; i < via.length; i++) tot += mt(via[i - 1], via[i]);
    const ogni = Math.max(350, tot / 16); let fatto = ogni / 2, corso = 0;
    for (let i = 1; i < via.length; i++) { const a = via[i - 1], b = via[i], l = mt(a, b); while (l > 0 && corso + l >= fatto) { const f = (fatto - corso) / l, g = Math.atan2((b[1] - a[1]) * Math.cos(a[0] * k), b[0] - a[0]) / k; LF.marker([a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f], { icon: LF.divIcon({ className: 'ca-v', html: `<i style="transform:rotate(${g.toFixed(0)}deg)"></i>`, iconSize: [18, 16] }), interactive: false, keyboard: false }).addTo(m); fatto += ogni; } corso += l; } }
  x.punti.forEach((p, k) => {
    const capo = k === 0 || k === ult, nm = testo(x.fermate[k]);
    LF.marker(p, { icon: LF.divIcon(capo ? { className: 'ca-c', html: k ? '■' : '▶', iconSize: [26, 26] } : mie?.has(k) ? { className: 'ca-f ca-mia', html: '', iconSize: [20, 20] } : { className: 'ca-f', html: '', iconSize: [14, 14] }), title: nm, alt: nm, keyboard: true, zIndexOffset: capo ? 500 : mie?.has(k) ? 400 : 0 })
      .bindPopup(`<strong translate="no">${esc(nm)}</strong><br>${orari ? `<span dir="ltr">${hm(orari[k])}</span> · ` : ''}${esc(L('Fermata {a} di {b}', { a: k + 1, b: ult + 1 }))}${stato ? '<br>' + esc(stato) : ''}${capo ? '<br>' + esc(L(k ? 'Capolinea di arrivo' : 'Capolinea di partenza')) : ''}`).addTo(m);
  });
  m.getContainer().style.setProperty('--ente', col);
  CA.lim = LF.latLngBounds(via.concat(x.punti)); m.fitBounds(CA.lim, { padding: [26, 26] });
  N.innerHTML = `${stato ? `<b>${esc(stato)}</b>. ` : ''}<b>${L('Percorso indicativo')}</b>: ${L('può cambiare per deviazioni o lavori. Fa fede quello indicato dall’azienda.')} ${L(vero ? 'Tracciato pubblicato dall’azienda.' : 'Tracciato non disponibile: le fermate sono unite in linea retta.')}${vivo ? '' : ' ' + L('Senza connessione si vedono solo la linea e le fermate.')}`;
  setTimeout(() => CA.m === m && m.invalidateSize(), 250);
}

// mappa da toccare, disegnata con le fermate e le linee: funziona senza rete e senza servizi esterni
{
  const D = $('mappa'), T = $('tela'), X = T.getContext('2d'); let dati = null, rete = null, rotta = null, z = 0, cx = 0, cy = 0, W = 0, H = 0, passo = 'da', punti = [], att = false; const sel = { da: null, a: null };
  const mx = lon => (lon + 180) / 360, my = lat => { const s = Math.sin(lat * Math.PI / 180); return .5 - Math.log((1 + s) / (1 - s)) / (4 * Math.PI); };
  const sx = x => (x - cx) * z + W / 2, sy = y => (y - cy) * z + H / 2, KM = 1 / 40075 / Math.cos(41.8 * Math.PI / 180);
  const dopo = () => { if (!att) { att = true; requestAnimationFrame(() => { att = false; disegna(); }); } };
  const scritta = (t, x, y, f, c) => { X.font = f; X.lineWidth = 4; X.strokeStyle = '#fffffff0'; X.lineJoin = 'round'; X.strokeText(t, x, y); X.fillStyle = c; X.fillText(t, x, y); };
  function disegna() {
    const d = devicePixelRatio || 1; W = T.clientWidth; H = T.clientHeight; if (!W) return; if (T.width !== Math.round(W * d) || T.height !== Math.round(H * d)) { T.width = Math.round(W * d); T.height = Math.round(H * d); }
    X.setTransform(d, 0, 0, d, 0, 0); X.fillStyle = '#eef1e6'; X.fillRect(0, 0, W, H); if (!dati) return; X.globalAlpha = rotta ? .35 : 1; // con un percorso la rete resta sullo sfondo, piu' chiara
    const km = z * KM, x0 = cx - W / 2 / z, x1 = cx + W / 2 / z, y0 = cy - H / 2 / z, y1 = cy + H / 2 / z, B = dati.bus;
    X.beginPath(); for (let i = 0; i < B.length; i += 4) { if (Math.max(B[i], B[i + 2]) < x0 || Math.min(B[i], B[i + 2]) > x1 || Math.max(B[i + 1], B[i + 3]) < y0 || Math.min(B[i + 1], B[i + 3]) > y1) continue; X.moveTo(sx(B[i]), sy(B[i + 1])); X.lineTo(sx(B[i + 2]), sy(B[i + 3])); }
    X.lineCap = X.lineJoin = 'round'; if (km > 14) { X.strokeStyle = '#c9c6b4'; X.lineWidth = km > 60 ? 7 : 4; X.stroke(); X.strokeStyle = '#fff'; X.lineWidth = km > 60 ? 5 : 2.5; X.stroke(); } else { X.strokeStyle = '#c4c2ae'; X.lineWidth = 1; X.stroke(); }
    for (const [c, l, p] of dati.ferro) { X.beginPath(); for (let i = 0; i < p.length; i += 2) X[i ? 'lineTo' : 'moveTo'](sx(p[i]), sy(p[i + 1])); X.strokeStyle = c; X.lineWidth = l; X.stroke(); }
    punti = []; const occ = [], libero = (x, y, w) => { if (occ.some(o => Math.abs(o[0] - x) < (o[2] + w) / 2 && Math.abs(o[1] - y) < 16)) return false; occ.push([x, y, w]); return true; };
    X.textAlign = 'center'; X.textBaseline = 'alphabetic';
    // le scritte del percorso hanno la precedenza: il posto si prenota subito, si scrivono dopo i punti della rete
    const scritteR = rotta ? rotta.nodi.map(n => { const x = Math.min(Math.max(sx(n.x), n.t.length * 3.5 + 6), W - n.t.length * 3.5 - 6), y = sy(n.y); return libero(x, y + 24, n.t.length * 7 + 8) ? [n.t, x, y + 22] : null; }).filter(Boolean) : [];
    for (const p of dati.punti) {
      if (p.x < x0 || p.x > x1 || p.y < y0 || p.y > y1) continue; const ferro = p.t < 3; if (!ferro && km < 22) continue; if (p.t === 0 && km < 22) continue;
      const x = sx(p.x), y = sy(p.y), r = p.t === 1 || p.t === 2 ? 5.5 : km > 60 ? 5 : 3; X.beginPath(); X.arc(x, y, r, 0, 7); X.fillStyle = '#fff'; X.fill(); X.lineWidth = 2.5; X.strokeStyle = p.c; X.stroke(); p.sx = x; p.sy = y; punti.push(p);
    }
    // segno diverso, non solo colore: una sbarra dove non passa niente, un punto interrogativo dove non si sa
    for (const p of punti) { const s = p.q?.s; if (!s || s === 'previsto') continue; X.beginPath(); if (s === 'nessuna') { X.moveTo(p.sx - 4, p.sy + 4); X.lineTo(p.sx + 4, p.sy - 4); X.lineWidth = 2; X.strokeStyle = '#8c0a2a'; X.stroke(); } else { X.fillStyle = '#7a4a00'; X.font = '800 10px Archivo, sans-serif'; X.fillText('?', p.sx, p.sy + 3.5); } }
    X.globalAlpha = 1;
    // il percorso trovato: ogni mezzo con il suo colore e un bordo bianco, i tratti a piedi o in taxi a puntini
    if (rotta) for (const s of rotta.tratti) { X.beginPath(); s.p.forEach((q, i) => X[i ? 'lineTo' : 'moveTo'](sx(q[0]), sy(q[1]))); if (s.c) { X.strokeStyle = '#fff'; X.lineWidth = 9; X.stroke(); X.strokeStyle = s.c; X.lineWidth = 5.5; X.stroke(); } else { X.setLineDash([1, 9]); X.strokeStyle = '#465066'; X.lineWidth = 4.5; X.stroke(); X.setLineDash([]); } }
    if (rotta) {
      if (km > 30) for (const s of rotta.tratti) if (s.c) for (const q of s.p.slice(1, -1)) { X.beginPath(); X.arc(sx(q[0]), sy(q[1]), 2.8, 0, 7); X.fillStyle = '#fff'; X.fill(); X.lineWidth = 1.5; X.strokeStyle = s.c; X.stroke(); }
      for (const n of rotta.nodi) { X.beginPath(); X.arc(sx(n.x), sy(n.y), 6.5, 0, 7); X.fillStyle = '#fff'; X.fill(); X.lineWidth = 3.5; X.strokeStyle = n.c; X.stroke(); }
      for (const [t, x, y] of scritteR) scritta(t, x, y, '700 12.5px Archivo, sans-serif', '#131c2b');
    }
    for (const c of dati.centri) { if (c.x < x0 || c.x > x1 || c.y < y0 || c.y > y1) continue; const x = sx(c.x), y = sy(c.y); if (libero(x, y - 10, c.b.length * 8 + 10)) { X.beginPath(); X.arc(x, y, 4, 0, 7); X.fillStyle = '#1a56b0'; X.fill(); scritta(c.b, x, y - 9, '700 14px Archivo, sans-serif', '#0e2443'); } c.sx = x; c.sy = y; punti.push(c); }
    if (km > 26) for (const p of [...punti].sort((a, b) => (a.t ?? 9) % 3 - (b.t ?? 9) % 3)) { if (p.b || (p.t === 3 && km < 95)) continue; const n = testo(p.n); if (libero(p.sx, p.sy - 10, n.length * 6.5)) { scritta(n, p.sx, p.sy - 9, '600 12px Archivo, sans-serif', '#131c2b'); const w = parolaStato[p.q?.s]; if (w && km > 140 && libero(p.sx, p.sy + 16, L(w).length * 6.2)) scritta(L(w), p.sx, p.sy + 17, '600 11px Archivo, sans-serif', '#8c0a2a'); } }
    for (const [k, c, l] of [['da', '#0b7a3b', 'A'], ['a', '#c8202f', 'B']]) { const s = sel[k]; if (!s) continue; const x = sx(mx(s[3])), y = sy(my(s[2])); X.beginPath(); X.moveTo(x, y); X.bezierCurveTo(x - 6, y - 12, x - 16, y - 18, x - 16, y - 30); X.arc(x, y - 30, 16, Math.PI, 0); X.bezierCurveTo(x + 16, y - 18, x + 6, y - 12, x, y); X.fillStyle = c; X.fill(); X.lineWidth = 2; X.strokeStyle = '#fff'; X.stroke(); X.fillStyle = '#fff'; X.font = '800 17px Archivo, sans-serif'; X.fillText(l, x, y - 24); }
  }
  let ultimoT = null;
  const stato = () => { const q = ultimoT && (sel.da === ultimoT || sel.a === ultimoT) ? statoLuogo(ultimoT, giornoM) : null; $('m-st').hidden = !q; $('m-st').innerHTML = q ? `<strong translate="no">${esc(ultimoT[0])}</strong>: ${segnoStato(q.s, giornoM)}${q.fonti.length ? '. ' + esc(testoFonti(q.fonti)) : ''}` : ''; $('m-t').textContent = L(passo === 'da' ? 'Tocca la partenza' : 'Tocca la destinazione'); $('m-da').setAttribute('aria-pressed', passo === 'da'); $('m-aa').setAttribute('aria-pressed', passo === 'a'); $('m-da').lastElementChild.textContent = sel.da?.[0] || '…'; $('m-aa').lastElementChild.textContent = sel.a?.[0] || '…'; $('m-ok').disabled = !(sel.da && sel.a); dopo(); };
  const zoom = (f, x = W / 2, y = H / 2) => { const n = Math.min(Math.max(z * f, (rotta ? .2 : 1.6) / KM), 700 / KM), wx = cx + (x - W / 2) / z, wy = cy + (y - H / 2) / z; cx = wx - (x - W / 2) / n; cy = wy - (y - H / 2) / n; z = n; dopo(); };
  function tocca(x, y) {
    if (rotta) return zoom(1.8, x, y);
    let m = null, dm = 34; for (const p of punti) { const d = Math.hypot(p.sx - x, p.sy - y) - (p.b ? 6 : 0); if (d < dm) { dm = d; m = p; } }
    if (!m) { const km = z * KM; zoom(km < 22 ? Math.min(3, 26 / km) : 1.8, x, y); return; }
    sel[passo] = m.b ? m.l : m.k ? m.l : presa(m.n, m.lat, m.lon, m.l); ultimoT = sel[passo]; if (passo === 'da') passo = 'a'; stato();
  }
  const dita = new Map(); let mosso = 0, molte = false;
  T.addEventListener('pointerdown', e => { T.setPointerCapture(e.pointerId); if (!dita.size) { mosso = 0; molte = false; } dita.set(e.pointerId, [e.offsetX, e.offsetY]); if (dita.size > 1) molte = true; });
  T.addEventListener('pointermove', e => {
    const p = dita.get(e.pointerId); if (!p) return; const q = [e.offsetX, e.offsetY], altro = [...dita].find(x => x[0] !== e.pointerId)?.[1]; mosso += Math.hypot(q[0] - p[0], q[1] - p[1]);
    if (altro) { const a = Math.hypot(p[0] - altro[0], p[1] - altro[1]), b = Math.hypot(q[0] - altro[0], q[1] - altro[1]); if (a > 8) zoom(b / a, (q[0] + altro[0]) / 2, (q[1] + altro[1]) / 2); cx -= (q[0] - p[0]) / 2 / z; cy -= (q[1] - p[1]) / 2 / z; } else { cx -= (q[0] - p[0]) / z; cy -= (q[1] - p[1]) / z; }
    dita.set(e.pointerId, q); dopo();
  });
  const su = e => { setTimeout(altraZona); if (dita.delete(e.pointerId) && e.type === 'pointerup' && !dita.size && !molte && mosso < 9) tocca(e.offsetX, e.offsetY); };
  T.addEventListener('pointerup', su); T.addEventListener('pointercancel', su);
  T.addEventListener('wheel', e => { e.preventDefault(); zoom(Math.exp(-e.deltaY / 400), e.offsetX, e.offsetY); altraZona(); }, { passive: false });
  $('z-piu').onclick = () => { zoom(1.7); altraZona(); }; $('z-meno').onclick = () => zoom(1 / 1.7); $('m-x').onclick = () => D.close();
  $('m-da').onclick = () => { passo = 'da'; stato(); }; $('m-aa').onclick = () => { passo = 'a'; stato(); };
  $('m-az').onclick = () => { sel.da = sel.a = null; passo = 'da'; stato(); };
  $('m-ok').onclick = () => { scegli('da', sel.da); scegli('a', sel.a); D.close(); cerca(); };
  new ResizeObserver(dopo).observe(T);
  D.addEventListener('close', () => { rotta = null; D.classList.remove('solo'); });
  // le fermate sulla mappa sono quelle del catalogo intero: quelle della rete (con le linee che ci passano) piu' quelle dove nel giorno disegnato non passa niente,
  // e le fermate locali delle altre zone, lette quando ci si arriva sopra. Di ognuna si tiene lo stato nel giorno scelto
  const TIPI_E = { Treno: 2, Porto: 4 }, coloreE = e => (COL[{ Roma: 'Atac', Porto: 'Laziomar' }[e] || e] || COL.altro).split(';')[0];
  let giornoM = '';
  function componi() {
    if (!dati || dati.finto) return; giornoM = eGiorno($('g').value) ? $('g').value : giornoVero(); const visti = new Set(), st = l => statoVoce(l, giornoM) || { s: 'ignoto', fonti: [] };
    dati.punti = rete.map(p => { const l = voceDi(p[0], p[1], p[2], tipoE(p[4], p[3])); if (l) visti.add(l); return { n: p[0], lat: p[1], lon: p[2], x: mx(p[2]), y: my(p[1]), t: p[3], c: p[3] < 3 ? '#131c2b' : (COL[p[4]] || COL.altro).split(';')[0], q: st(l), l }; });
    // la stessa stazione pubblicata anche da Italo («Roma Termini» e «Stazione Roma Termini») si disegna una volta sola, con la voce del catalogo. Solo se il nome
    // e' proprio lo stesso: una stazione vicina con un altro nome puo' essere un'altra, e resta sulla mappa con gli orari non garantiti
    dati.punti = dati.punti.filter(p => p.l || p.t !== 2 || !STATI.doppia(norm(testo(p.n)), attorno(p.lat, p.lon, 450).filter(x => x[1][1] === 'Treno').map(x => x[1].n)));
    for (const l of luoghi) if (l.fe && !visti.has(l)) { const t = l.f ? 2 : l[1] === 'Roma' && /, metro [A-Z/\d]+$/.test(l[0]) ? 1 : TIPI_E[l[1]] ?? 3; dati.punti.push({ n: l[0], lat: l[2], lon: l[3], x: mx(l[3]), y: my(l[2]), t, c: t < 3 ? '#131c2b' : coloreE(l[1]), q: st(l), l, k: 1 }); }
    $('m-leg').innerHTML = `<b>${esc(giornoL(giornoM))}</b>` + [['previsto', 'Corse previste'], ['nessuna', 'Nessuna corsa prevista'], ['ignoto', 'Orari non garantiti']].map(([s, t]) => `<span><i class="lg lg-${s}"></i>${esc(L(t))}</span>`).join('');
  }
  // arrivati sopra un'altra zona d'Italia, abbastanza vicini da vedere le fermate: si leggono le sue
  const altraZona = () => { if (rotta || !dati || dati.finto || z * KM < 22) return; const q = zonaDi([0, 0, latDa(cy), cx * 360 - 180]); if (q && !zoneLette.has(q)) leggiZona(q).then(si => { if (si && D.open) { componi(); dopo(); } }); };
  const latDa = y => (2 * Math.atan(Math.exp((.5 - y) * 2 * Math.PI)) - Math.PI / 2) * 180 / Math.PI;
  const parolaStato = { previsto: '', nessuna: 'Nessuna corsa prevista', ignoto: 'Orari non garantiti' };
  const centri = () => luoghi.filter(l => l[1] === 'Centri' && !l[4]).map(l => ({ b: l[0].split(',')[0].replace(/\s*\(.*$/, ''), l, x: mx(l[3]), y: my(l[2]) }));
  // un percorso sulla mappa: non serve la rete, bastano le fermate del viaggio e i nomi dei paesi intorno
  mostraRotta = v => {
    const P = (la, lo) => [mx(lo), my(la)], tr = [], nodi = [], A = P(scelta.da[2], scelta.da[3]), B = P(scelta.a[2], scelta.a[3]); let qui = A;
    v.tratti.forEach((t, k) => {
      if (t.bus) { const p = [P(t.fa[0], t.fa[1]), ...(t.via || []).filter(f => f[2]).map(f => P(f[2], f[3])), P(t.fb[0], t.fb[1])], c = colore(t).split(';')[0]; tr.push({ p, c }); nodi.push({ x: p[0][0], y: p[0][1], c, t: hm(t.p) + ' ' + testo(t.da) }, { x: p.at(-1)[0], y: p.at(-1)[1], c, t: hm(t.r) + ' ' + testo(t.a) }); qui = p.at(-1); }
      else if (!t.nav) { const poi = v.tratti.slice(k + 1).find(x => x.bus), fino = poi ? P(poi.fa[0], poi.fa[1]) : B; if (t.taxi || t.min > 0) tr.push({ p: [qui, fino], c: '' }); qui = fino; }
    });
    rotta = { tratti: tr, nodi }; sel.da = scelta.da; sel.a = scelta.a; D.classList.add('solo'); D.showModal(); $('m-t').textContent = hm(v.parte) + ' – ' + hm(v.arriva); W = T.clientWidth; H = T.clientHeight;
    if (!dati) dati = { finto: 1, bus: new Float64Array(0), ferro: [], punti: [], centri: centri() };
    const tutti = [...tr.flatMap(s => s.p), A, B], xs = tutti.map(q => q[0]), ys = tutti.map(q => q[1]), dx = Math.max(...xs) - Math.min(...xs), dy = Math.max(...ys) - Math.min(...ys);
    // il viaggio occupa il centro: ai lati resta posto per le scritte, in basso per i pulsanti + e −
    z = Math.min(Math.max(Math.min((W - 110) / (dx || 1e-9), (H - 190) / (dy || 1e-9)), .2 / KM), 700 / KM); cx = (Math.max(...xs) + Math.min(...xs)) / 2; cy = (Math.max(...ys) + Math.min(...ys)) / 2 + 20 / z; dopo();
  };
  $('apri-m').onclick = async () => {
    sel.da = sel.a = null; passo = 'da'; D.showModal(); stato(); W = T.clientWidth; H = T.clientHeight;
    if (!z) { z = W / 34 / KM; cx = mx(12.62); cy = my(41.77); }
    if (!dati || dati.finto) {
      $('m-t').textContent = L('Caricamento…'); const g = feriale();
      const r = await chiedi({ giorno: g, cosa: 'mappa' }); if (r.errore) { $('m-t').textContent = L('Non riesco a leggere gli orari. Controlla la connessione e riprova.'); return; }
      const m = r.dati, b = m.bus; const B = new Float64Array(b.length); for (let i = 0; i < b.length; i += 2) { B[i] = mx(b[i + 1]); B[i + 1] = my(b[i]); }
      const col = (n, t) => colore({ ...scomponi(n, t), bus: 1 }).split(';')[0], ferro = m.ferro.map(([n, t, p]) => { const q = []; for (let i = 0; i < p.length; i += 2) q.push(mx(p[i + 1]), my(p[i])); return [t === 2 ? '#5a6b62' : col(n, t), t === 1 ? 5 : t === 2 ? 3 : 2, q]; }).sort((a, b) => a[1] - b[1]);
      rete = m.punti; dati = { bus: B, ferro, punti: [], centri: centri() };
    }
    componi(); stato();
  };
}

// ---- treni in tempo reale: binario e ritardo dei treni Trenitalia che partono entro un'ora e mezza circa.
// Fonte: flusso SIRI di BusOne (https://busone.app), gratuito per usi personali e non commerciali con attribuzione; il client si presenta come chiedono le sue condizioni.
let giornoT = '', rtBlocchi = null, rtLetto = 0, rtFino = 0;
const rtDato = (c, n) => (new RegExp('<' + n + '>([^<]*)<').exec(c)?.[1] || '').replace(/&apos;/g, '’').replace(/&amp;/g, '&').replace(/&quot;/g, '"');
const rtMin = s => { const m = /(\d{4})-(\d\d)-(\d\d)[T ](\d\d):(\d\d)(?::(\d\d))?/.exec(s); return m ? Date.UTC(+m[1], m[2] - 1, +m[3], +m[4], +m[5], +(m[6] || 0)) / 60000 : NaN; };
const rtQuando = (g, m) => { const [y, mo, d] = g.split('-').map(Number); return new Date(Date.UTC(y, mo - 1, d, 0, m)).toISOString().slice(0, 16); }, rtNome = s => norm(s.replace(/^Stazione\s+/i, ''));
async function rtLeggi(nuovo) {
  if (!rtBlocchi || nuovo || Date.now() - rtLetto > 55000) {
    const x = await fetch('https://proxy.busone.app/trenitalia/siri-et.xml', { headers: { 'X-BusOne-Client': 'Italia mobilita, app gratuita (github.com/SviluppoItaliaDigitale/castelli-in-bus)', 'X-BusOne-Use': 'personal' }, signal: scade(15000) });
    if (!x.ok) return false; rtBlocchi = (await x.text()).split('<EstimatedVehicleJourney>'); rtLetto = Date.now();
  }
  return true;
}
async function tempoReale(nuovo) {
  const g = giornoT, T0 = trovati, ora = rtMin(new Date().toLocaleString('sv-SE', { timeZone: 'Europe/Rome' })), cand = []; if (!g) return;
  // solo i treni di adesso: in partenza entro 100 minuti o già in viaggio
  T0.forEach((v, i) => v.tratti.forEach((t, k) => { if (t.bus && t.tipo === 2 && t.ente === 'Trenitalia' && rtMin(rtQuando(g, t.p)) - ora < 100 && rtMin(rtQuando(g, t.r)) - ora > -20) cand.push([i, k, t]); }));
  if (!cand.length) return;
  if (!await rtLeggi(nuovo) || T0 !== trovati) return;
  const letto = /<ResponseTimestamp>[^<]{11}(\d\d:\d\d)/.exec(rtBlocchi[0])?.[1] || '', righe = new Map(), metti = (id, h) => { const e = $(id); if (e) e.innerHTML = h; };
  for (const [i, k, t] of cand) {
    // stesso treno: stessa stazione e stesso orario previsto di partenza, e più avanti la stazione dove scendi
    const quando = rtQuando(g, t.p), da = rtNome(t.da), a = rtNome(t.a); let sali = null, scendi = null;
    for (const b of rtBlocchi) {
      if (!b.includes('<AimedDepartureTime>' + quando)) continue; sali = scendi = null;
      for (const m of b.matchAll(/<(Recorded|Estimated)Call>([\s\S]*?)<\/\1Call>/g)) { const n = norm(rtDato(m[2], 'StopPointName')); if (!sali) { if (n === da && rtDato(m[2], 'AimedDepartureTime').startsWith(quando)) sali = m[2]; } else if (n === a) { scendi = m[2]; break; } }
      if (sali && scendi) break; sali = null;
    }
    if (!sali) continue;
    const bin = rtDato(sali, 'DeparturePlatformName'), e = rtDato(sali, 'ExpectedDepartureTime') || rtDato(sali, 'ActualDepartureTime'), rit = e ? Math.round(rtMin(e) - rtMin(rtDato(sali, 'AimedDepartureTime'))) : null;
    const s1 = [bin && `<b>${L('Binario {x}', { x: esc(bin) })}</b>`, rit === null ? '' : rit >= 1 ? `<b class="tardi">${L('ritardo {n} min', { n: rit })}</b>` : `<b class="puntuale">${L('in orario')}</b>`].filter(Boolean).join(', ');
    const ea = rtDato(scendi, 'ExpectedArrivalTime') || rtDato(scendi, 'ActualArrivalTime'), ba = rtDato(scendi, 'ArrivalPlatformName'), ritA = ea ? Math.round(rtMin(ea) - rtMin(rtDato(scendi, 'AimedArrivalTime'))) : 0;
    const s2 = [ritA >= 1 && `<b class="tardi">${L('arrivo previsto {o}', { o: esc(ea.slice(11, 16)) })}</b>`, ba && L('Binario {x}', { x: esc(ba) })].filter(Boolean).join(', ');
    const TT = T0[i].tratti, poi = TT.findIndex((x, j) => j > k && x.bus), mar = poi > 0 && TT[poi].tipo !== 1 ? margine(TT, poi) : null, rischio = mar !== null && ritA > mar ? `<b class="tardi">⚠ ${L('Con questo ritardo rischi di perdere la coincidenza.')}</b>` : '';
    metti(`rt-${i}-${k}-s`, s1); metti(`rt-${i}-${k}-g`, [s2, rischio].filter(Boolean).join('<br>')); if (s1 || rischio) righe.set(i, [...(righe.get(i) || []), `${esc(linea(t))} ${hm(t.p)}: ${[s1, rischio].filter(Boolean).join('. ')}`]);
  }
  for (const [i, l] of righe) { const e = $('rt-' + i), f = $('rt-' + i + '-f'); if (e) { e.innerHTML = l.join('<br>'); e.hidden = false; } if (f) { f.textContent = L('Binario e ritardi in tempo reale') + ': BusOne, Trenitalia' + (letto ? ', ' + letto : ''); f.hidden = false; } }
}
// finché la ricerca è recente e lo schermo è acceso si rilegge ogni due minuti
setInterval(() => { if (Date.now() < rtFino && document.visibilityState === 'visible' && trovati.length) tempoReale(true).catch(() => {}); }, 120000);

// ---- zone d'Italia, percorso in auto, isole, scorciatoie
let CARB = null, AGG = null, RFI = {}, ZONE_C = {}, leggiJ = null, zonaV = '', strada = null; const zoneLette = new Map();
// quale pacchetto di orari serve un punto: prima le celle piccole dei confini fra regioni (chiave "+"), poi quelle di un quarto di grado
// la sigla della zona finisce nel nome dei file da scaricare: vale solo se e' fatta di due o tre lettere
const zonaDi = l => { if (!l) return ''; const f = ZONE_C['+']?.[Math.round(l[2] * 20) + ',' + Math.round(l[3] * 20)], z = f !== undefined ? f : ZONE_C[Math.round(l[2] * 4) + ',' + Math.round(l[3] * 4)] || ''; return typeof z === 'string' && /^[a-z]{2,3}$/.test(z) ? z : ''; };
// «milano duomo»: il nome di una città fuori dal Lazio basta per leggere le fermate della sua zona
let nomiZone = null;
function zonePerNome(q) {
  if (!nomiZone) { if (!Object.keys(ZONE_C).length) return []; nomiZone = new Map(); for (const l of luoghi) if ((l[1] === 'Centri' || l[1] === 'Paese') && !l.fz && zonaDi(l)) { const k = norm(l[0].replace(/\s*\(.*$/, '')); if (!nomiZone.has(k) || l[1] === 'Centri') nomiZone.set(k, zonaDi(l)); } }
  const t = norm(q).split(' ').filter(Boolean), z = [];
  t.forEach((w, i) => { for (const k of [w, t.slice(i, i + 2).join(' '), t.slice(i, i + 3).join(' ')]) { const x = k.length > 3 && nomiZone.get(k); if (x && !z.includes(x)) z.push(x); } });
  return z;
}
const isolaDi = l => l[3] < 10 && l[2] < 41.4 && l[2] > 38.7 ? 'sa' : l[2] < 38.33 && l[3] > 12.3 && l[3] < (l[2] > 37.9 ? 15.6 : 15.7) ? 'si' : l[2] < 41.05 && l[3] > 12.8 && l[3] < 13.5 ? 'po' : '';
// in auto: una stima subito; la strada vera solo se la chiedi, perché si calcola in rete (routing.openstreetmap.de, dati OpenStreetMap)
const CONS = { Benzina: [6.5, 'l'], Gasolio: [5.5, 'l'], GPL: [8.5, 'l'], Metano: [4.2, 'kg'], Elettrica: [17, 'kWh'] }, GRADI = [.7, .85, 1, 1.15, 1.3, 1.5];
// i parcheggi di Lunga Sosta di Fiumicino hanno le coordinate dei terminal (per calcolare i mezzi, poi c'e' la navetta): in auto si arriva al
// parcheggio, circa 2 km piu' a est (OpenStreetMap, «Easy Parking», relazione 12817964, verificato il 29/12/2026)
const perAuto = l => /^Fiumicino, (parcheggio Lunga Sosta|Parcheggio (viola|arancione|blu|grigio|verde))$/.test(l[0]) ? [l[0], l[1], 41.7971, 12.2786] : l;
function dentroAuto() {
  const da = perAuto(scelta.da), a = perAuto(scelta.a), k = [da[2], da[3], a[2], a[3]].join(), s = strada?.k === k ? strada : null, kmA = s ? s.km : dist(da[2], da[3], a[2], a[3]) * 1.3, minA = s ? s.min : Math.max(2, Math.round(kmA / (kmA < 10 ? 28 : kmA < 50 ? 50 : 85) * 60));
  const c = CONS[mem.get('carb')] ? mem.get('carb') : 'Benzina', [base, unita] = CONS[c], g = GRADI.includes(mem.get('grado')) ? mem.get('grado') : 1, n = x => x.toLocaleString(LOC, { maximumFractionDigits: 1 });
  const pz = c === 'Elettrica' ? [.3, .65] : CARB?.prezzi?.[c] ? [CARB.prezzi[c], CARB.prezzi[c]] : null, spesa = pz && pz.map(x => Math.round(kmA * base * g / 100 * x * 10) / 10);
  return `<h3>${L('In auto')}</h3><div class="or"><b>${dur(minA)}</b><span><b dir="ltr">${km(kmA)}</b>${s ? '' : ', ' + L('stima')}</span></div>
${spesa ? `<p class="pz"><strong>${L('Carburante: circa {p}', { p: tra(spesa) })}</strong> <span dir="ltr">${pz[0] === pz[1] ? euro(pz[0]) : tra(pz)}/${unita}</span></p>` : ''}
<div class="q"><div><label for="au-c">${L('Carburante')}</label><select id="au-c">${Object.keys(CONS).map(x => `<option value="${x}"${x === c ? ' selected' : ''}>${x === 'GPL' ? x : L(x)}</option>`).join('')}</select></div><div><label for="au-l">${L('Consumo ogni 100 km')}</label><select id="au-l">${GRADI.map(x => `<option value="${x}"${x === g ? ' selected' : ''}>${n(base * x)} ${unita}</option>`).join('')}</select></div></div>
<button type="button" class="lk" data-auto0="1">${L('Azzera')}</button>
<p class="va">${L('Tempo senza traffico. Pedaggi e parcheggio esclusi.')}${c !== 'Elettrica' && CARB?.data ? ' ' + L('Prezzi medi dei carburanti: Ministero delle Imprese e del Made in Italy, {d}.', { d: lungo(CARB.data) }) : ''}</p>
<div class="ar-l">${s ? '' : `<button type="button" class="ar-t" data-strada="1">${L('Calcola il percorso in auto')}</button>`}<a target="_blank" rel="noopener" href="https://www.google.com/maps/dir/?api=1&origin=${da[2]},${da[3]}&destination=${a[2]},${a[3]}&travelmode=driving">${L('Apri il navigatore')} ↗</a></div>
${s ? '' : `<p class="va" id="au-n">${L('Per calcolare la strada, partenza e arrivo vengono inviati al servizio di OpenStreetMap.')}</p>`}`;
}
const inAuto = () => dist(scelta.da[2], scelta.da[3], scelta.a[2], scelta.a[3]) < 1 || isolaDi(scelta.da) !== isolaDi(scelta.a) ? '' : `<article class="p" id="auto-c" translate="no">${dentroAuto()}</article>`;
// grandi navi per Sardegna e Sicilia: non pubblicano orari aperti, quindi rotte, durate indicative e siti delle compagnie (letti il 26 dicembre 2026)
const PORTI = { Civitavecchia: ['Porto di Civitavecchia', 42.09723, 11.78724], Livorno: ['Porto di Livorno Porto Mediceo', 43.553337, 10.300574], Genova: ['Stazione Genova Piazza Principe', 44.417435, 8.921184], Napoli: ['Stazione Napoli Centrale', 40.852232, 14.27291], 'Villa San Giovanni': ['Stazione Villa S.Giovanni', 38.214847, 15.634346], Olbia: ['Stazione Olbia', 40.924599, 9.498301], 'Porto Torres': ['Porto Torres', 40.838997, 8.400984], Cagliari: ['Stazione Cagliari', 39.216084, 9.107992], 'Golfo Aranci': ['Stazione Golfo Aranci', 40.994716, 9.627688], Messina: ['Stazione Messina Centrale', 38.183264, 15.561288], Palermo: ['Stazione Palermo Centrale', 38.108859, 13.367517] };
const NAVI_ISOLE = { sa: [['Civitavecchia', 'Olbia', 330, 480], ['Civitavecchia', 'Porto Torres', 480, 480], ['Civitavecchia', 'Cagliari', 780, 900], ['Livorno', 'Olbia', 420, 540], ['Livorno', 'Golfo Aranci', 390, 660], ['Genova', 'Olbia', 600, 720], ['Genova', 'Porto Torres', 660, 840], ['Napoli', 'Cagliari', 870, 900]], si: [['Villa San Giovanni', 'Messina', 20, 20], ['Napoli', 'Palermo', 510, 600], ['Civitavecchia', 'Palermo', 780, 780], ['Genova', 'Palermo', 1170, 1320]] };
const COMPAGNIE = { sa: [['Tirrenia', 'https://www.tirrenia.it/'], ['Moby', 'https://www.moby.it/'], ['Grimaldi Lines', 'https://www.grimaldi-lines.com/'], ['GNV', 'https://www.gnv.it/'], ['Sardinia Ferries', 'https://www.corsica-ferries.it/']], si: [['Caronte & Tourist', 'https://www.carontetourist.it/'], ['GNV', 'https://www.gnv.it/'], ['Grimaldi Lines', 'https://www.grimaldi-lines.com/']] };
function isole() {
  const x = isolaDi(scelta.da), y = isolaDi(scelta.a), k = x === y ? '' : NAVI_ISOLE[y] ? y : NAVI_ISOLE[x] ? x : ''; if (!k) return '';
  const via = y !== k; // si lascia l'isola: la nave parte dal porto dell'isola
  return `<article class="p" translate="no"><h3>${L(k === 'sa' ? 'Navi per la Sardegna' : 'Navi per la Sicilia')}</h3><p class="va">${L('Gli orari di queste navi non sono nell’app: li trovi sui siti delle compagnie.')}</p><div class="ar-l">${COMPAGNIE[k].map(c => sito(c[1], esc(c[0]))).join('')}</div><ul class="ar">${NAVI_ISOLE[k].map(([p, q, a, b]) => `<li><strong>${via ? q + ' → ' + p : p + ' → ' + q}</strong><p>${a === b ? dur(a) : dur(a) + ' – ' + dur(b)}</p><button type="button" class="ar-t" data-vai="${via ? q : p}">${L('Cerca un percorso fino a qui')}</button></li>`).join('')}</ul></article>`;
}
// viaggi lunghi e verso Sicilia e Sardegna: gli aeroporti vicini alla partenza e all'arrivo; gli orari dei voli restano sui siti ufficiali
function inAereo() {
  const { da, a } = scelta, dkm = dist(da[2], da[3], a[2], a[3]), x = isolaDi(da), y = isolaDi(a), mare = x !== y && [x, y].some(k => k === 'sa' || k === 'si'); if (dkm < (mare ? 150 : 300)) return '';
  const vicini = p => AEROPORTI.map(s => [dist(p[2], p[3], s[2], s[3]), s]).filter(v => v[0] < 130).sort((u, v) => u[0] - v[0]).slice(0, 2), A = vicini(da), B = vicini(a).filter(v => !A.some(u => u[1] === v[1])); if (!A.length || !B.length) return '';
  const riga = ([d, s], arr) => { const k = s[0].toLowerCase(); return `<li><strong>${esc(s[1])} (${s[0]})</strong><p>${km(Math.round(d))}</p><div class="ar-l">${sito(tabellone(k, arr ? 'arrival' : 'departure'), s[5] ? L(s[6] ? arr ? 'Arrivi' : 'Partenze' : s[8] ? 'Orario dei voli' : 'Voli in tempo reale') : L('Sito ufficiale'))}<button type="button" class="ar-t" data-luogo="${arr ? 'da' : 'a'}" data-n="${esc(luogoScalo(k))}">${L(arr ? 'Cerca un percorso da qui' : 'Cerca un percorso fino a qui')}</button></div></li>`; };
  const citta = s => ({ FCO: 'Rome', CIA: 'Rome', LIN: 'Milan', MXP: 'Milan', BGY: 'Milan' })[s[0]] || s[0], g = $('g').value, gf = `https://www.google.com/travel/flights?q=${encodeURIComponent(`Flights from ${citta(A[0][1])} to ${citta(B[0][1])} on ${g}`)}&hl=${LINGUA}`;
  return `<article class="p" translate="no"><h3>✈ ${L('In aereo')}</h3><p class="va">${L('Per questo viaggio c’è anche l’aereo. Gli orari dei voli non sono nell’app: li trovi sui siti ufficiali.')}</p><h4 class="ar-h" style="font-size:16px;margin-top:12px">${L('Vicino alla partenza')}</h4><ul class="ar">${A.map(v => riga(v, false)).join('')}</ul><h4 class="ar-h" style="font-size:16px;margin-top:12px">${L('Vicino all’arrivo')}</h4><ul class="ar">${B.map(v => riga(v, true)).join('')}</ul><div class="ar-l">${sito(gf, L('Cerca i voli su Google'))}</div></article>`;
}
const lunghi = () => dist(scelta.da[2], scelta.da[3], scelta.a[2], scelta.a[3]) > 80 && !isolaDi(scelta.da) && !isolaDi(scelta.a) ? `<div class="tx" translate="no"><p>${L('Per i viaggi lunghi ci sono anche Itabus e MarinoBus: gli orari sono sui loro siti.')}</p><div class="ar-l">${sito('https://www.itabus.it/', 'Itabus')}${sito('https://www.marinobus.it/', 'MarinoBus')}</div></div>` : '';
const altre = l => l.length ? `<div class="filtri" style="margin:4px 0 16px"><button type="button" data-ora="-">${frecce()[0]} ${L('Partenze prima')}</button><button type="button" data-ora="+">${L('Partenze dopo')} ${frecce()[1]}</button><button type="button" data-ora="u">${L('Ultima corsa')}</button></div>` : '';
// casa e lavoro: un tocco al posto di scrivere
function svelti() { const c = mem.get('casa'), l = mem.get('lavoro'), b = (k, n, p) => `<button type="button" data-sv="${k}"${p ? '' : ' class="nuovo"'}>${p ? '' : '+ '}${L(n)}</button>`; $('svelti').innerHTML = b('casa', 'Casa', c) + b('lavoro', 'Lavoro', l) + (c || l ? `<button type="button" data-sv="via" aria-label="${L('Azzera')}: ${L('Casa')}, ${L('Lavoro')}">✕</button>` : ''); }
document.addEventListener('change', e => { if (e.target.id === 'au-c') mem.set('carb', e.target.value); else if (e.target.id === 'au-l') mem.set('grado', +e.target.value); else return; $('auto-c').innerHTML = dentroAuto(); });
document.addEventListener('click', async e => {
  const b = e.target.closest('[data-strada],[data-ora],[data-cond],[data-vai],[data-sv],[data-mappa],[data-auto0]'); if (!b) return;
  if (b.dataset.auto0) { mem.set('carb', null); mem.set('grado', null); $('auto-c').innerHTML = dentroAuto(); return; }
  if (b.dataset.mappa) { const v = trovati[+b.dataset.mappa]; if (v && mostraRotta) mostraRotta(v); return; }
  if (b.dataset.strada) {
    const da = perAuto(scelta.da), a = perAuto(scelta.a), k = [da[2], da[3], a[2], a[3]].join(); b.disabled = true;
    try { const r = await fetch(`https://routing.openstreetmap.de/routed-car/route/v1/driving/${da[3]},${da[2]};${a[3]},${a[2]}?overview=false`, { signal: scade(12000) }).then(x => x.json()); if (r.code !== 'Ok') throw 0; const kmS = r.routes[0].distance / 1000, minS = Math.round(r.routes[0].duration / 60); if (!(kmS > 0 && kmS < 3000 && minS > 0 && minS < 6000)) throw 0; strada = { k, km: kmS, min: minS }; if ($('auto-c')) $('auto-c').innerHTML = dentroAuto(); }
    catch { b.disabled = false; if ($('au-n')) $('au-n').textContent = L('Stima in linea d’aria: senza connessione non posso calcolare la strada.'); }
  } else if (b.dataset.ora) {
    const p = trovati.map(v => v.parte), k = b.dataset.ora; if (!p.length) return;
    if (k === 'u') { $('m-a').click(); $('o').value = '23:59'; } else { $('m-p').click(); $('o').value = hm(k === '+' ? Math.min(1439, Math.max(...p) + 1) : Math.max(0, Math.min(...p) - 60)); }
    cerca();
  } else if (b.dataset.cond) {
    const v = trovati[+b.dataset.cond]; if (!v) return;
    const t = [`${scelta.da[0]} → ${scelta.a[0]}`, `${data($('g').value)}, ${hm(v.parte)} – ${hm(v.arriva)} (${dur(v.durata)})`, ...v.tratti.filter(x => x.bus || x.nav || x.taxi).map(x => x.bus ? `${hm(x.p)} ${linea(x)}: ${testo(x.da)} → ${hm(x.r)} ${testo(x.a)}` : x.nav || 'Taxi'), 'Italia mobilità'].join('\n');
    try { if (navigator.share) await navigator.share({ text: t }); else { await navigator.clipboard.writeText(t); b.textContent = '✓ ' + L('Condividi'); } } catch {}
  } else if (b.dataset.vai) { const p = PORTI[b.dataset.vai]; if (!p) return; scegli('a', [p[0], p[0].startsWith('Stazione') ? 'Treno' : 'Porto', p[1], p[2]]); cerca(); scrollTo(0, 0); }
  else {
    const k = b.dataset.sv; if (k === 'via') { mem.set('casa', null); mem.set('lavoro', null); return svelti(); }
    const p = mem.get(k); if (!p) { if (scelta.da && $('da').value === scelta.da[0]) { mem.set(k, [...scelta.da].slice(0, 8)); svelti(); } else $('ris').innerHTML = avviso(L('Scrivi il luogo in Partenza, poi tocca di nuovo: lo salvo qui.')); return; }
    if (!$('da').value || scelta.da?.[0] === p[0]) scegli('da', p); else scegli('a', p);
    if (scelta.da && scelta.a && $('da').value && $('a').value && scelta.da[0] !== scelta.a[0]) cerca();
  }
});
// ---- aeroporti
/* Tutti i mezzi degli aeroporti. Stalli e orari letti su adr.it, posizioni da OpenStreetMap (ODbL), il 26 dicembre 2026; prezzi indicativi dai siti delle compagnie.
   bus: [compagnia, stallo, destinazione, prezzo da, ogni quanti minuti, prima corsa, ultima corsa, anche di notte, sito dei biglietti] */
const SCHIAFFINI = ['Rome Airport Bus (Schiaffini, Autostradale)', 'https://romeairportbus.it/'];
const TERRA = 'https://www.terravision.eu/italiano/', SITBUS = 'https://www.sitbusshuttle.com/', TRENI = 'https://www.trenitalia.com/', COTRALB = 'https://ecommerce.ticketing.cotralspa.it/app/purchase/home';
const SCALI = {
  fco: { t: 'Aeroporto di Fiumicino', da: 'Fiumicino aeroporto, terminal', p: [41.7936, 12.2517], uscita: [41.79456, 12.25062], scena: 'fiumicino', stalli: 'Gli stalli sono alla Bus Station, al livello arrivi del Terminal 3.', mappa: [41.7936, 12.24913], fonte: 'https://www.adr.it/pax-fco-autobus',
    bus: [
      ['Terravision', '18', 'Roma Termini', 4, '20–30', '05:10', '00:30', 0, TERRA + 'airport_transfer/bus-aeroporto-fiumicino-roma/', 'ter', 50, [41.79368, 12.24918]],
      ['T.A.M. Bus', '17', 'Roma Ostiense, Termini', 6, '25–60', '', '', 1, 'https://www.tambus.it/', 'tam', 60, [41.79375, 12.24924]],
      [SCHIAFFINI[0], '19', 'Roma Termini', 6.9, '20–70', '06:00', '23:55', 0, SCHIAFFINI[1], 'rab', 50, [41.7936, 12.24913]],
      ['SIT Bus Shuttle', '16', 'Vaticano, Aurelia, Roma Termini', 7, '15–30', '07:15', '01:15', 0, SITBUS, 'sit', 50, [41.79382, 12.2493]]],
    locali: [
      ['Cotral', 'Fermata T3', 'Roma Cornelia (Metro A), Roma EUR Magliana (Metro B), Roma Tiburtina, Lido di Ostia, Ladispoli, Cerveteri, Civitavecchia, Manziana, Vejano', null, COTRALB, [41.79405, 12.24971]],
      ['Trotta, 8', 'Terminal 3 arrivi, uscita 3', 'Fiumicino Centro', 1, 'https://www.trotta.it/active/fiumicino_tpl.aspx', [41.79455, 12.25087]]],
    treni: [['Leonardo Express', 'Stazione Fiumicino Aeroporto', 'Roma Termini', 14, TRENI, [41.7936, 12.2517], null, null, 32], ['FL1', 'Stazione Fiumicino Aeroporto', 'Trastevere, Ostiense, Tuscolana, Tiburtina, Orte', 8, TRENI, [41.7936, 12.2517]]],
    altre: [['FlixBus', '22, 24, 25', 'Napoli, Bari, Milano, Genova, Ancona, Siena…', 'https://www.flixbus.it/'], ['Itabus', '20, 22, 23', 'Salerno, Sorrento, Lecce, Catania', 'https://www.itabus.it/'], ['Prontobus', '20', 'Pescara, Chieti', 'https://www.prontobusitalia.it/'], ['Di Carlo Bus', '21', 'Pescara', 'https://dicarlobus.com/'], ['Clikbus', '22', 'Pescara', 'https://clikbus.it/'], ['Gaspari Bus', '20, 21', 'San Benedetto del Tronto', 'https://www.gasparionline.it/'], ['Roma Linee', '20, 21', 'Civitanova Marche', 'https://www.stefanomignani.it/'], ['FrecciaRoma', '22', 'Fermo', 'https://www.frecciaroma.it/'], ['Express Bus', '22', 'Salerno', 'https://www.expressbus.it/'], ['Leonetti', '23', 'Salerno', 'https://www.ttileonettibus.it/'], ['Fiumicino Express', '24', 'Napoli', 'https://www.fiumicinoexpress.com/'], ['Tiemme', '23', 'Siena', 'https://www.tiemmespa.it/'], ['Sulga', '23', 'Perugia', 'https://www.sulga.it/'], ['Civitatours', '23', 'Civitavecchia', 'https://www.civitatis.com/it/civitavecchia/autobus-civitavecchia-aeroporto-fiumicino/'], ['Ferrovie del Gargano', '22', 'Vieste', 'https://www.ferroviedelgargano.com/'], ['Marino', '21', 'Gravina in Puglia', 'https://www.marinobus.it/'], ['Hotel', '1, 2, 4', 'Hotel Mercure, Fly Decò, Holiday Inn EUR']],
    noleggio: ['Gli uffici sono nella Torre Uffici 2, collegata ai Terminal a piedi.', [41.7946, 12.25245], 'https://www.adr.it/pax-fco-noleggio-auto'],
    sharing: ['Le auto sono sulla terrazza del parcheggio Breve Sosta Terminal 1. Devi essere già iscritto.', [41.79416, 12.25456]],
    bici: 1, auto: 'https://www.adr.it/pax-fco-auto-e-moto' },
  cia: { t: 'Aeroporto di Ciampino', da: 'Ciampino aeroporto', p: [41.799082, 12.59053], uscita: [41.7992, 12.5907], scena: 'ciampino', stalli: 'Gli stalli sono davanti alle partenze internazionali.', mappa: [41.79891, 12.59103], fonte: 'https://www.adr.it/pax-cia-autobus',
    bus: [
      ['SIT Bus Shuttle', '02', 'Roma Termini', 6, '', '', '', 0, SITBUS, '', 40, [41.79891, 12.59103]],
      ['Terravision', '01', 'Roma Termini', 6.5, '30–60', '08:00', '22:30', 0, TERRA, '', 40, [41.79891, 12.59103]],
      [SCHIAFFINI[0], '03', 'Roma Termini', 8, '20–90', '05:55', '22:30', 0, SCHIAFFINI[1], 'rabc', 40, [41.79891, 12.59103]]],
    locali: [
      ['Ciampino Airlink', '07', 'Stazione Ciampino, Roma Termini', 2.7, TRENI, [41.79864, 12.59114], ['15–60', '05:55', '23:30'], 'air'],
      ['Atral', '07', 'Roma Anagnina (Metro A)', null, 'https://www.atral-lazio.com/', [41.79864, 12.59114]],
      ['ATAC 520, 720', 'Aeroporto Ciampino', 'Cinecittà (Metro A), Laurentina (Metro B)', 1.5, 'https://www.atac.roma.it/biglietti-e-abbonamenti/app-atac-roma', [41.799, 12.59056]],
      ['Astral Ciampino 5', 'Piazzale Leonardo da Vinci', 'Stazione Ciampino', 1.1, COTRALB, [41.799, 12.5906]],
      ['Cotral', 'Via Appia', 'Roma Anagnina, Albano, Genzano, Velletri, Marino, Rocca di Papa, Latina, Nettuno', null, COTRALB, [41.7974, 12.5877]]],
    treni: [['Trenitalia', 'Stazione Ciampino', 'Roma Termini, Frascati, Albano, Velletri, Cassino', null, TRENI, [41.8043, 12.5996]]],
    altre: [['FlixBus', '04, 06', 'Salerno, Ancona, Bergamo, Milano, Urbino…', 'https://www.flixbus.it/'], ['Itabus', '05', 'Napoli', 'https://www.itabus.it/'], ['Fiumicino Express', '06', 'Napoli', 'https://www.fiumicinoexpress.com/'], ['Express Bus', '05, 06', 'Salerno', 'https://www.expressbus.it/'], ['Prontobus', '05', 'Pescara, Chieti', 'https://www.prontobusitalia.it/'], ['Clikbus', '05, 06', 'Pescara', 'https://www.clikbus.it/'], ['Gaspari Bus', '05, 06', 'San Benedetto del Tronto', 'https://www.gasparionline.it/'], ['Roma Linee', '05', 'Civitanova Marche', 'https://www.stefanomignani.it/'], ['Marino', '05', 'Gravina in Puglia', 'https://www.marinobus.it/']],
    noleggio: ['Gli uffici sono in Via Mameli, nei parcheggi P6, P8 e P12. Ci arrivi con la navetta gratuita.', [41.79563, 12.58981], 'https://www.adr.it/pax-cia-noleggio-auto'],
    sharing: ['Le auto sono nel parcheggio P5. Devi essere già iscritto.', [41.79808, 12.58911]],
    navetta: 1, auto: 'https://www.adr.it/pax-cia-auto-e-moto' }
};
// partenze dall'aeroporto lette su adr.it il 26/12/2026 (Terravision da Ciampino cambia ogni giorno: solo la fascia)
const ORE = {
  sit: '00:15 00:40 01:15 07:15 07:45 07:55 08:15 08:30 08:50 09:05 09:25 09:40 10:00 10:25 10:40 10:55 11:10 11:25 11:45 12:00 12:25 12:30 12:45 13:00 13:15 13:45 14:00 14:15 14:30 15:00 15:15 15:30 15:50 16:30 17:00 17:20 17:40 18:00 18:15 18:30 19:00 19:30 20:00 20:30 20:45 21:00 21:25 21:45 22:00 22:30 23:00 23:30 23:50',
  tam: '00:15 01:30 02:30 03:00 03:30 04:30 05:40 06:40 08:00 08:45 09:25 09:50 10:30 10:55 11:25 12:00 12:25 12:55 13:20 13:40 14:25 14:50 15:30 16:00 16:30 17:05 17:45 18:30 19:30 20:20 20:50 21:30 22:00 22:35 23:30',
  ter: '00:30 05:10 06:10 06:30 06:50 07:10 07:30 07:50 08:10 08:30 08:45 09:10 09:30 09:50 10:10 10:30 10:50 11:10 11:30 12:05 12:10 12:30 12:50 13:30 13:50 14:10 14:30 15:05 15:10 15:30 15:50 16:20 16:30 16:50 17:10 17:30 18:10 18:15 18:30 18:50 19:30 19:50 20:10 20:30 20:50 21:15 21:30 21:50 22:10 22:50 23:30',
  rab: '06:00 06:20 07:00 07:30 08:25 09:15 09:30 09:50 10:30 11:15 12:00 13:00 13:15 13:40 14:30 15:00 15:30 16:30 17:00 17:30 17:50 18:20 19:20 19:50 20:30 21:20 22:00 23:10 23:55',
  rabc: '05:55 06:10 06:45 07:45 08:30 09:45 10:30 11:00 11:40 12:20 13:00 13:25 14:30 14:50 15:10 15:45 16:25 17:00 17:30 18:00 18:20 19:10 20:00 20:40 21:00 22:30',
  air: '05:55 06:15 06:30 06:55 07:50 08:25 08:35 09:00 09:10 09:35 10:15 10:55 11:10 11:25 12:00 12:20 13:10 14:10 14:50 15:20 16:00 16:45 16:50 17:05 17:10 17:35 17:55 18:10 18:30 19:00 19:10 19:30 20:10 20:30 21:10 21:30 22:15 22:40 23:30',
  airf: '06:00 06:55 07:35 08:10 08:30 08:55 09:50 10:45 11:57 12:30 13:20 14:00 14:30 14:50 15:20 16:25 17:30 18:30 19:20 19:45 21:00 21:30 22:05 22:30'
};
// chi parte da ogni stallo, dal tabellone di adr.it del 26, 27 e 28/12/2026: [stallo, [compagnia, destinazioni]...]
const PIAZZALE = {
  fco: [[1, ['Navetta hotel', 'Hotel Mercure']], [2, ['Navetta hotel', 'Hotel Fly Decò']], [4, ['Navetta hotel', 'Holiday Inn EUR']], [16, ['SIT Bus Shuttle', 'Roma Termini']], [17, ['T.A.M. Bus', 'Roma Termini']], [18, ['Terravision', 'Roma Termini']], [19, ['Rome Airport Bus (Schiaffini, Autostradale)', 'Roma Termini']],
    [20, ['Prontobus', 'Pescara, Chieti'], ['Itabus', 'Salerno, Sorrento'], ['Gaspari Bus', 'San Benedetto del Tronto'], ['Roma Linee', 'Civitanova Marche']],
    [21, ['Di Carlo Bus', 'Pescara'], ['Gaspari Bus', 'San Benedetto del Tronto'], ['Roma Linee', 'Civitanova Marche'], ['Marino', 'Gravina in Puglia']],
    [22, ['Clikbus', 'Pescara'], ['FrecciaRoma', 'Fermo'], ['Express Bus', 'Salerno'], ['Itabus', 'Lecce, Catania'], ['Ferrovie del Gargano', 'Vieste'], ['FlixBus', 'Catanzaro Lido']],
    [23, ['Leonetti', 'Salerno'], ['Tiemme', 'Siena'], ['Sulga', 'Perugia'], ['Civitatours', 'Civitavecchia'], ['Itabus', 'Sorrento, Lecce']],
    [24, ['FlixBus', 'Napoli, Salerno, Bari, Taranto, Maglie, San Giovanni Rotondo, Agrigento, Genova, Bergamo, Ancona, Porto d’Ascoli, Siena'], ['Fiumicino Express', 'Napoli']],
    [25, ['FlixBus', 'Milano, Napoli, Foggia, San Giovanni Rotondo, Catanzaro Lido, Macerata, Ascoli Piceno, Ancona, Urbino, Termoli, Siena']]],
  cia: [[1, ['Terravision', 'Roma Termini']], [2, ['SIT Bus Shuttle', 'Roma Termini']], [3, ['Rome Airport Bus (Schiaffini, Autostradale)', 'Roma Termini']], [4, ['FlixBus', 'Salerno, Avellino, San Giovanni Rotondo, Bergamo, Milano, Ancona, Urbino']],
    [5, ['Itabus', 'Napoli'], ['Prontobus', 'Pescara, Chieti'], ['Clikbus', 'Pescara'], ['Gaspari Bus', 'San Benedetto del Tronto'], ['Roma Linee', 'Civitanova Marche'], ['Marino', 'Gravina in Puglia'], ['Express Bus', 'Salerno']],
    [6, ['Fiumicino Express', 'Napoli'], ['Express Bus', 'Salerno'], ['FlixBus', 'Salerno'], ['Clikbus', 'Pescara'], ['Gaspari Bus', 'San Benedetto del Tronto']],
    [7, ['Ciampino Airlink', 'Stazione Ciampino'], ['Atral', 'Roma Anagnina (Metro A)']]]
};
let scalo = 'fco';
// distanza a piedi stimata: linea d'aria piu' un terzo
const lunga = m => m < 1000 ? Math.max(10, Math.round(m / 10) * 10) + ' m' : (m / 1000).toLocaleString(LOC, { maximumFractionDigits: 1 }) + ' km';
// percorsi a piedi misurati su OpenStreetMap (routing.openstreetmap.de, 26/12/2026) dove la linea d'aria inganna
const MISURE = { '41.7937,12.2508': 260, '41.7946,12.25245': 300, '41.7936,12.2517': 260, '41.79416,12.25456': 660, '41.79808,12.58911': 320, '41.79646,12.58871': 460, '41.79563,12.58981': 570, '41.7974,12.5877': 330, '41.79737,12.59137': 250 };
const daUscita = (s, p) => L('circa {x} dal terminal', { x: `<b dir="ltr">${lunga(MISURE[p.join()] || dist(...s.uscita, ...p) * 1300)}</b>` });
const luogoG = q => `<a target="_blank" rel="noopener" href="https://www.google.com/maps/search/?api=1&query=${Array.isArray(q) ? q.join(',') : encodeURIComponent(q)}">${L('Dove si trova')} ↗</a>`;
const sito = (u, t) => u ? `<a target="_blank" rel="noopener" href="${u}">${t} ↗</a>` : '';
const passa = (o, a, b, notte) => [o && L('ogni {n} min', { n: o }), a && L('dalle {a} alle {b}', { a, b }), notte && L('anche di notte')].filter(Boolean).join(', ');
const festivo = g => { const [y, m, d] = g.split('-').map(Number); return new Date(y, m - 1, d).getDay() === 0 || ['1-1', '1-6', '4-25', '5-1', '6-2', '8-15', '11-1', '12-8', '12-25'].includes(m + '-' + d); };
const minOra = x => +x.slice(0, 2) * 60 + +x.slice(3);
// prossime partenze dopo un orario; con la durata anche l'arrivo stimato
const partenze = (k, ora, n) => { const l = ORE[k].split(' '), i = l.findIndex(x => minOra(x) >= ora); return i < 0 ? l.slice(0, n) : [...l.slice(i), ...l.slice(0, i)].slice(0, n); };
const orari = (k, ora, via) => k ? `<p class="ar-o"><strong>${L('Partenze')}</strong> ${partenze(k, ora, 3).map(x => `<b dir="ltr">${x}${via ? ' → ' + hm(minOra(x) + via) : ''}</b>`).join(' ')}</p><details class="via"><summary>${L('Tutti gli orari')}</summary><p dir="ltr">${ORE[k].split(' ').join(' &nbsp;')}</p></details>` : '';
const rigaBus = (nome, dove, verso, prezzo, orari, link) => `<li><div class="ar-n"><strong translate="no">${nome}</strong>${prezzo ? `<b>${L('da {p}', { p: euro(prezzo) })}</b>` : ''}</div>${dove ? `<p>${dove}</p>` : ''}<p translate="no">→ ${verso}</p>${orari || ''}<div class="ar-l">${link}</div></li>`;
const stallo = n => /^[\d, ]+$/.test(n) ? `<span class="ar-s">${L('Stallo {n}', { n })}</span>` : `<span translate="no">${n}</span>`;
const pullman = (s, via, ora = adesso()) => `<ul class="ar">${s.bus.map(x => rigaBus(x[0], via ? '' : `${stallo(x[1])}, ${daUscita(s, x[11])}`, via || x[2], x[3], `<p>${[x[0].startsWith('SIT') && s === SCALI.cia ? '09:20, 11:00' : passa(...x.slice(4, 8)), L('tragitto circa {n} min', { n: x[10] })].filter(Boolean).join(', ')}</p>${via ? '' : orari(x[9], ora, x[10])}`, sito(x[8], L('Biglietti')) + (via ? '' : luogoG(x[11])))).join('')}</ul>`;
const letto = s => `<p class="va">${L('Stalli e orari letti sul sito dell’aeroporto il {d}. Controlla prima di partire.', { d: lungo('2026-12-26') })} ${sito(s.fonte, 'adr.it')}</p>`;
// nei risultati: bus diretti quando il viaggio e' fra un aeroporto e il centro di Roma
function busDiretti(a, b, ora) {
  const c = p => dist(p[2], p[3], 41.901, 12.501) < 4.5, s = Object.entries(SCALI).find(([, s]) => [a, b].some(p => dist(p[2], p[3], ...s.p) < 1.6)); if (!s) return '';
  const parte = dist(a[2], a[3], ...s[1].p) < 1.6, tasto = `<button type="button" class="ar-t" data-scalo="${s[0]}">${L('Tutti i mezzi dell’aeroporto')}</button>`;
  return c(parte ? b : a) ? `<article class="p"><h3>${L('Bus diretti per Roma')}${parte ? '' : ' ⇄'}</h3><details class="fo"><summary>Terravision, SIT, TAM, Rome Airport Bus</summary>${parte ? `<p>${L(s[1].stalli)}</p>` : ''}${pullman(s[1], parte ? '' : s[1].da.split(',')[0], ora)}${variano()}${letto(s[1])}</details>${tasto}</article>` : tasto;
}
// ---- aziende e uffici dentro gli aeroporti. Fonti: adr.it, enac.gov.it, siti delle aziende, OpenStreetMap; zona: [luogo, posizione, fermata Linea Parking, fermata Airport Line, fermata Airport Line venendo dall'Hilton se diversa]
const UD = 'ADR uffici direzionali, NPU, ITA Airways';
const ZONA = {
  tu1: ['Torre Uffici 1 (EPUA 1)', [41.7937, 12.2508], 'Terminal 3 arrivi', 'Terminal 3 arrivi'], tu2: ['Torre Uffici 2 (EPUA 2)', [41.7946, 12.25245], 'Terminal 3 arrivi', 'Terminal 3 arrivi'],
  t3: ['Terminal 3', [41.7955, 12.2505], 'Terminal 3 arrivi', 'Terminal 3 arrivi'], fs: ['Stazione ferroviaria', [41.7936, 12.2517], 'Terminal 3 arrivi', 'Terminal 3 arrivi'],
  nas: ['Via Alberto Nassetti', [41.7894, 12.2594], UD, 'Via Santoro', 'Via Remotti'], schio: ['Piazza Almerico da Schio', [41.7911, 12.2594], UD, 'Via Santoro'], rac: ['Via Pier Paolo Racchetti', [41.7884, 12.2582], UD, 'Via Santoro', 'Via Remotti'], seg: ['Via Carlo Seganti', [41.7897, 12.2586], UD, 'Via Santoro', 'Via Remotti'],
  pin: ['Via Francesco De Pinedo', [41.7894, 12.2489], '', 'Linate'], sto: ['Via Mario Stoppani', [41.7896, 12.2491], '', 'Linate'], lin: ['Largo Linate', [41.7905, 12.2495], '', 'Linate'],
  pos: ['Centro Poste Italiane', [41.7879, 12.263], 'PR19, Poste Italiane', 'PR17 e PR18'], hil: ['Via Arturo Ferrarin', [41.7914, 12.2555], 'Parcheggio Terminal Scoperto, PR10', 'Parcheggio Terminal Scoperto, PR8'], mus: ['Via Alessandro Guidoni', [41.7871, 12.2542], '', 'Museo delle Navi'],
  car: ['Cargo City, piazzale Caduti Italiani in Bosnia', [41.8014, 12.2723], '', 'Cargo City'], spe: ['Cargo City, Edificio Spedizionieri, via Mario Castoldi', [41.7997, 12.2718], '', 'Cargo City'], ser: ['Cargo City, Edificio Servizi Comuni, via Mario Castoldi', [41.8015, 12.2726], '', 'Cargo City'], zar: ['Via Antonio Zara', [41.7969, 12.2751], '', 'Via Zara'], hgi: ['Via Vittorio Bragadin', [41.8001, 12.2733], '', 'Hilton Garden Inn'],
  v5: ['Via Furio Lauri, Varco 5', [41.78883, 12.26549], '', 'PR17 e PR18'],
  arti: ['Viale delle Arti 123, Fiumicino', null], port: ['Via Portuense 2400, Fiumicino', null],
  mam: ['Via Mario Mameli', [41.79646, 12.58871], 'P6'], gen: ['Via Appia Nuova 1651, Aviazione Generale', [41.79737, 12.59137], '']
};
// [nome, zona, dettaglio, anno della fonte se vecchia]
const AZIENDE = {
  fco: [['ADR, Aeroporti di Roma', 'rac', 'n. 1'], ['ADR Infrastrutture', 'schio'], ['ADR, Ufficio Tesseramento (tesserino e patente aeroportuale)', 'tu1', 'piano 3'], ['ADR Tel', 'rac', 'n. 1'], ['Fiumicino Energia', 'rac', 'n. 1'], ['SASN', 'tu1'], ['PREVAER', 'tu1'], ['Carte d’Identità al volo', 't3'], ['Opera Romana Pellegrinaggi', 't3'], ['Airport Cleaning', 'rac', 'n. 1', 2022], ['Aegean Airlines', 'tu2'], ['Agenzia delle Dogane', 't3'], ['Aeroservizi', 'spe', 'uffici 8B, 9B'], ['Air Canada', 'tu1', 'stanza 535'], ['Air Consult', 'tu1', 'piano 4, stanza 404', 2015], ['Air France, biglietteria', 't3'], ['Air Serbia', 'tu2'], ['ALHA Airport', 'car', '', 2020], ['Asiana Airlines', 'tu1', 'stanza 617'], ['ASM Import', 'spe'], ['Atitech, ricezione materiali', 'schio'], ['Aviapartner', 'arti'], ['Aviation Services', 'tu2', 'stanza 536'], ['BAS', 'spe', '', 2015], ['BCUBE, Fiumicino Logistica Europa', 'car', '', 2020], ['BDS 69', 'spe', 'stanza 133'], ['Carabinieri', 'lin'], ['Cathay Pacific', 'tu2'], ['CFC Management', 'tu1'], ['Chiesa Santa Maria degli Angeli', 'lin', 'Via Fratelli Wright'], ['Croatia Airlines', 'tu2', 'stanza 518'], ['CSP Cargo', 'spe', 'stanza 18, 19B'], ['Delta Air Lines, biglietteria', 't3'], ['ENAC, Direzione Lazio', 'tu1'], ['ENAV', 'tu1'], ['Expeditors', 'arti'], ['FedEx', 'port', '', 2015], ['GH Aircraft Cleaning', 'arti', '', 2015], ['Guardia di Finanza', 'zar'], ['Hilton Rome Airport', 'hil'], ['Hilton Garden Inn', 'hgi'], ['IFSC, Italian Flight Safety Committee', 'tu1', 'stanza 501'], ['I-SEC Italia', 'tu1', 'stanza 537', 2015], ['ITA Airways', 'nas', 'n. 2, Palazzina Alfa'], ['ITR Handling', 'tu1', 'stanza 637', 2015], ['Korean Air', 'tu1', 'stanza 628'], ['LSG Sky Chefs, Gate Gourmet', 'seg', 'n. 1', 2020], ['Museo delle Navi', 'mus'], ['NAYAK Aircraft Services', 'pin', 'Edificio 33A'], ['PIF, Posto di controllo frontaliero', 'car'], ['Polizia di Stato', 'lin'], ['Polizia Ferroviaria', 'fs'], ['Polizia Locale Fiumicino', 'tu1'], ['Poste Italiane, centro di smistamento', 'pos'], ['RAI, Rifornimenti Aeroporti Italiani', 'pin', 'n. 56', 2015], ['SACID', 'ser', 'piano 2, ingresso ovest'], ['Servizio Fitosanitario', 'ser', 'piano 1, stanze 85, 86'], ['Singapore Airlines', 'tu2', 'piano 5'], ['Skytanking', 'pin', 'n. 44', 2015], ['Swissport', 'schio', 'Palazzina Bravo'], ['United Airlines', 'tu2'], ['USMAF, Sanità aerea', 'sto', 'n. 20'], ['Vigili del Fuoco', 'lin'], ['Worldair', 'spe', 'stanza 21B', 2015], ['Xpress', 'car', '', 2020]],
  cia: [['Argos VIP Private Handling', 'gen'], ['Avincis', 'mam'], ['Avis, Budget, Maggiore', 'mam', 'P12'], ['Europcar', 'mam', 'P8'], ['Hertz, Thrifty, Dollar', 'mam', 'P8'], ['Jetex', 'gen'], ['Locauto, Enterprise', 'mam', 'P8'], ['Sixt, Autovia', 'mam', 'P6']]
};
// edifici con un nome proprio: [nome, zona piu' vicina (da li' la fermata), dove, posizione se nota]. Si aggiunge solo cio' che ha una fonte:
// i primi tre dalle stesse fonti delle aziende, gli altri da OpenStreetMap (ODbL) e da Overture Maps (CDLA Permissive 2.0, Apache 2.0), letti il 27 dicembre 2026;
// la Torre Uffici 3 dal sito di ADR Ingegneria. I nomi di Google Maps non si copiano: per quelli c'e' il pulsante che apre Google Maps
const EDIFICI = { fco: [['Palazzina Alfa', 'nas', 'Via Alberto Nassetti 2'], ['Palazzina Bravo', 'schio', 'Piazza Almerico da Schio, RPU'], ['Edificio 33A', 'pin', 'Via Francesco De Pinedo'],
  ['Centro Addestramento, Training Academy (già Alitalia)', 'rac', 'Via Pier Paolo Racchetti', [41.78802, 12.25994]], ['ADR Security Training Center', 'schio', 'Piazza Almerico da Schio', [41.79057, 12.25997]],
  ['Area Tecnica', 'schio', 'Piazza Almerico da Schio', [41.79102, 12.26023]], ['Varco 5', 'v5', 'Via Furio Lauri', [41.78883, 12.26549]], ['Centro Meccanizzazione Postale (CMP)', 'pos', 'Via Gino Cappannini', [41.78801, 12.263]],
  ['Torre Uffici 3 (Open)', 'tu2', 'collegata al Parcheggio Multipiano A', [41.79336, 12.25581]],
  ['Palazzina NPU e SIM', 'rac', '', [41.78772, 12.25936]], ['Terminal 5 (T5)', 'lin', '', [41.79093, 12.24671]], ['Edificio Cargo', 'car', 'Cargo City', [41.8023, 12.27187]], ['Centro Smistamento Cargo', 'car', 'Cargo City', [41.80281, 12.27163]],
  ['Area Commerciale di Cargo City', 'ser', '', [41.8012, 12.27274]], ['Vertiporto di Pianabella', 'zar', '', [41.79562, 12.27427]], ['Parcheggio Multipiano A', 'tu2', '', [41.79318, 12.25492]], ['Parcheggio Multipiano B', 'tu2', '', [41.79412, 12.25377]],
  ['Parcheggio Multipiano C', 'tu2', '', [41.79381, 12.25317]], ['Parcheggio Multipiano D', 'fs', '', [41.79399, 12.25217]], ['Air Rooms', 'tu2', '', [41.79482, 12.25295]], ['Polizia di Frontiera', 'sto', '', [41.7889, 12.2515]]], cia: [] };
// luoghi di riferimento di un aeroporto: edifici e vie dove c'e' almeno un'azienda, piu' gli edifici con un nome proprio
const luoghiScalo = k => [...[...new Set(AZIENDE[k].map(a => a[1]))].map(z => [ZONA[z][0], z, '']), ...EDIFICI[k]].sort((x, y) => x[0].localeCompare(y[0]));
const norma = s => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
const TS = 'Parcheggio Terminal Scoperto, PR10', APIEDI = ['tu1', 'tu2', 't3', 'fs', 'gen'];
// da dove si parte: T terminal, P parcheggio Lunga Sosta, H Hilton e Cargo City. Restituisce le navette da prendere, in ordine
function consiglia(da, z) {
  const [, , a, b, h] = ZONA[z];
  if (z === 'mam') return [['Navetta Ciampino', 'Parcheggio ' + a]]; if (z === 'gen' || (da === 'T' && APIEDI.includes(z))) return [];
  if (da === 'H') return [['Airport Line', h || b]];
  if (a) return [['Linea Parking', a]];
  return da === 'T' ? [['Airport Line', b]] : [['Linea Parking', ['pin', 'sto', 'lin', 'mus'].includes(z) ? 'Terminal 3 arrivi' : TS], ['Airport Line', b]];
}
// metri a piedi dalla fermata all'azienda, misurati allo stesso modo
const METRI = { nas: ['Via Santoro', 70], schio: ['Via Santoro', 220], rac: ['Via Santoro', 230], seg: ['Via Santoro', 290], pin: ['Linate', 280], sto: ['Linate', 220], lin: ['Linate', 150], pos: ['PR17 e PR18', 290], car: ['Cargo City', 260], spe: ['Cargo City', 320], ser: ['Cargo City', 170], zar: ['Via Zara', 340], tu1: ['Terminal 3 arrivi', 260], tu2: ['Terminal 3 arrivi', 300], fs: ['Terminal 3 arrivi', 260] };
const passoNav = ([n, x], verbo = 'Scendi a', z = '') => `<span class="t" translate="no" style="--ente:${COL[n]}">${n}</span> ${L(verbo)} <strong translate="no">${x}</strong>${METRI[z]?.[0] === x ? `, ${L('a piedi')} <b dir="ltr">${lunga(METRI[z][1])}</b>` : ''}`;
const passiNav = (l, z) => l.length > 1 ? `<ol class="az-p">${l.map((x, i) => `<li>${passoNav(x, 'Scendi a', i === l.length - 1 ? z : '')}</li>`).join('')}</ol>` : `<p>${passoNav(l[0], 'Scendi a', z)}</p>`;
const fermaAz = (l, arrivo) => l[6] || (l[4] === 'Linea Parking' ? ZONA[l[5]][2] : l[4] === 'Airport Line' ? (arrivo ? ZONA[l[5]][3] : ZONA[l[5]][4] || ZONA[l[5]][3]) : 'Parcheggio ' + ZONA[l[5]][2]);
const aPiediDa = (s, z) => `<p>${L('a piedi')}, ${daUscita(s, ZONA[z][1])}</p>`;
let azDa = 'T';
// le aziende dentro gli aeroporti diventano mete della ricerca principale
const puntoScalo = k => luoghi.find(x => x[0] === SCALI[k].da) || [SCALI[k].da, 'Centri', ...SCALI[k].p];
const luoghiAziende = () => Object.entries(AZIENDE).flatMap(([k, l]) => { const q = puntoScalo(k); return [...l, ...luoghiScalo(k).filter(x => !['t3', 'fs'].includes(x[1]))].filter(([n, z]) => ZONA[z][1] && !['hgi', 'mus', 'zar', 'pos'].includes(z)).map(([n, z, d]) => { const x = [`${n} (${L(SCALI[k].t)})`, 'Azienda', q[2], q[3], consiglia('T', z)[0]?.[0], z, /P8|P12/.test(d) ? 'Parcheggio P8' : '']; indice(x, k === 'fco' ? 'fco fiumicino leonardo da vinci' : 'cia ciampino'); return x; }); });
// tutte le fermate delle navette come luoghi di partenza e di arrivo: [aeroporto, nome, linea, fermata, altre parole]
const FERME = [
  ['fco', 'Terminal 1 partenze', '', 'Terminal 1 partenze', 't1 check in imbarchi'], ['fco', 'Terminal 1 arrivi', '', 'Terminal 1 arrivi', 't1'], ['fco', 'Terminal 3 partenze', '', 'Terminal 3 partenze', 't3 check in imbarchi'], ['fco', 'Terminal 3 arrivi', '', 'Terminal 3 arrivi', 't3 bus station stalli pullman'],
  ['fco', 'Parcheggio Terminal Scoperto, PR8 e PR10', 'Linea Parking', 'Parcheggio Terminal Scoperto', 'airport line cambio navetta'], ['fco', 'Via Remotti, ADR e PR10', 'Airport Line', 'Via Remotti', ''], ['fco', 'Linate, PR5, Chiesa, Vigili del Fuoco', 'Airport Line', 'Linate', 'carabinieri polizia vvf caserma'],
  ['cia', 'terminal partenze', '', 'Terminal', 'cia imbarchi'], ['cia', 'terminal arrivi', '', 'Terminal', 'cia'], ['cia', 'parcheggio P5', 'Navetta Ciampino', 'Parcheggio P5', ''], ['cia', 'parcheggio P10', 'Navetta Ciampino', 'Parcheggio P10', ''], ['cia', 'parcheggio P11', 'Navetta Ciampino', 'Parcheggio P11', '']];
const luoghiNavette = () => FERME.map(([k, n, linea, f, altro]) => { const q = puntoScalo(k), x = [(k === 'fco' ? 'Fiumicino aeroporto, ' : 'Ciampino aeroporto, ') + n, 'ADR', q[2], q[3], linea, '', '', f]; indice(x, k === 'fco' ? 'fco leonardo da vinci navetta ' + altro : 'cia pastine navetta ' + altro); return x; });
// da un terminal o da una fermata delle navette a un'altra, a Fiumicino: linea unica, cambio al Terminal Scoperto o a piedi
const NOMI = { 'parcheggio Lunga Sosta': 'Parcheggio viola', 'PR19, Poste Italiane': 'PR19 Poste Italiane', 'uffici direzionali ADR e ITA Airways': 'ADR uffici direzionali', 'Via Zara, Guardia di Finanza': 'Via Zara', 'PR17 e PR18, varco 5': 'PR17 e PR18', 'Via Santoro, NPU': 'Via Santoro' }, SCOPERTO = 'Parcheggio Terminal Scoperto', GIRO = ['Terminal 1 partenze', 'Terminal 3 partenze', 'Terminal 1 arrivi', 'Terminal 3 arrivi'];
function traFermate(da, a, ogni) {
  const f = l => l[7] || (l[4] ? NOMI[l[0].replace(/^Fiumicino, /, '')] || l[0].replace(/^Fiumicino, /, '') : 'Terminal 3 arrivi'), linee = l => { const x = f(l); return x === SCOPERTO || x === 'Terminal 3 arrivi' ? ['Linea Parking', 'Airport Line'] : l[4] ? [l[4]] : ['Linea Parking']; };
  const x = f(da), y = f(a), P = passoNav, ol = v => `<ol class="az-p">${v.map(t => `<li>${t}</li>`).join('')}</ol>`, tra = (n, i, j) => [P([n, i], 'Sali a'), P([n, j])], piedi = L('a piedi')[0].toUpperCase() + L('a piedi').slice(1);
  const box = (v, usate) => `<article class="p"><h3>${L('Consigliata')}</h3>${v}<p class="az-f">${usate.map(n => `<span class="t" translate="no" style="--ente:${COL[n]}">${n}</span> <b>${L('ogni {n} min', { n: ogni(n) })}</b>, ${L('gratis')}`).join('<br>')}</p></article>`;
  if (x === y) return '';
  const T = z => GIRO.includes(z); if (T(x) && T(y)) { const v = GIRO.indexOf(x) < GIRO.indexOf(y); return `<article class="p"><h3>${L('Consigliata')}</h3><p>${piedi}</p></article>` + (v ? box(ol(tra('Linea Parking', x, y)), ['Linea Parking']).replace(L('Consigliata'), L('In alternativa')) : ''); }
  const c = linee(da).filter(n => linee(a).includes(n)); if (c.length) return c.slice(0, 1).map(n => box(ol(tra(n, x, y)), [n])).join('');
  // da un terminal l'Airport Line si prende agli arrivi del Terminal 3
  if (T(x) && linee(a)[0] === 'Airport Line') return box(ol([`${piedi} → <strong translate="no">Terminal 3 arrivi</strong>`, ...tra('Airport Line', 'Terminal 3 arrivi', y)]), ['Airport Line']);
  const n1 = linee(da)[0], n2 = linee(a)[0]; return box(ol([...tra(n1, x, SCOPERTO), ...tra(n2, SCOPERTO, y)]), [n1, n2]);
}
// stessa zona dell'aeroporto: come spostarsi con le navette da un luogo a un'azienda, o viceversa
function traNavette(da, a) {
  const k = !da[5] && da[4] === 'Linea Parking' ? 'P' : da[4] === 'Airport Line' ? 'H' : 'T', s = da[2] > 41.796 ? SCALI.cia : SCALI.fco, p = [];
  if (da[5] && a[5] && da[4] && da[4] !== 'Navetta Ciampino') return `<article class="p"><h3>${L('Consigliata')}</h3><p>${passoNav(['Airport Line', ZONA[da[5]][3]], 'Sali a')}</p><p>${passoNav(['Airport Line', ZONA[a[5]][3]], 'Scendi a', a[5])}</p><p class="va">${L('Fermata consigliata in base alla posizione: verifica prima di partire.')}</p></article>`;
  if (da[5] && da[4]) p.push(`<p>${passoNav([da[4], da[6] || (da[4] === 'Linea Parking' ? ZONA[da[5]][2] : da[4] === 'Airport Line' ? ZONA[da[5]][4] || ZONA[da[5]][3] : 'Parcheggio ' + ZONA[da[5]][2])], 'Sali a')}</p>`);
  if (a[5]) { const c = consiglia(k, a[5]).map(x => a[6] ? [x[0], a[6]] : x); if (da[7] && c.length && s === SCALI.fco) p.push(`<p>${passoNav([c[0][0], c[0][0] === 'Airport Line' ? 'Terminal 3 arrivi' : da[7]], 'Sali a')}</p>`); p.push(c.length ? passiNav(c, a[5]) : aPiediDa(s, a[5])); } else if (a[7] && da[4] && s === SCALI.fco) p.push(da[4] === 'Linea Parking' || a[7] === 'Terminal 3 arrivi' ? `<p>${passoNav([da[4], a[7]])}</p>` : `<p>${passoNav([da[4], SCOPERTO])}</p><p>${passoNav(['Linea Parking', SCOPERTO], 'Sali a')}</p><p>${passoNav(['Linea Parking', a[7]])}</p>`); else if (a[4] && a[4] !== da[4]) p.push(avviso(L('Cambia navetta al Parcheggio Terminal Scoperto.')));
  return `<article class="p"><h3>${L('Consigliata')}</h3>${p.join('')}<p class="va">${L('Fermata consigliata in base alla posizione: verifica prima di partire.')}</p></article>`;
}
let azVista = 'az', azAperta = '';
function elencoAziende() {
  const s = SCALI[scalo], q = norma($('az-q')?.value.trim() || ''), pq = q.split(/\s+/).filter(Boolean), ha = t => { t = norma(t); return pq.every(w => t.includes(w)); }, l = AZIENDE[scalo].filter(a => ha([a[0], a[2] || '', ZONA[a[1]][0]].join(' '))).sort((x, y) => x[0].localeCompare(y[0]));
  const passi = (z, d) => ZONA[z][1] ? consiglia(azDa, z).map(x => /P8|P12/.test(d || '') && scalo === 'cia' ? [x[0], 'Parcheggio P8'] : x) : null;
  // dove si scende: [navetta, fermata]; senza navetta, a piedi dal terminal o fuori dall'aeroporto
  const scende = (z, d) => { const c = passi(z, d); return !c ? ['', L('Fuori dall’aeroporto')] : c.length ? c.at(-1) : ['', L('A piedi dal terminal')]; };
  const dettaglio = ([n, z, d, y, qui]) => {
    const [, p0, , b] = ZONA[z], p = qui || p0, c = passi(z, d) || [], alt = azDa === 'T' && c[0]?.[0] === 'Linea Parking' && b;
    return `<div class="az-d">${y ? `<p class="va">${L('indirizzo del {a}, da verificare', { a: y })}</p>` : ''}${!p ? `<p>${L('Fuori dall’aeroporto: le navette non ci arrivano.')}</p>` : `<p class="az-c">${L('Consigliata')}</p>${c.length ? passiNav(c, qui ? '' : z) : `<p>${L('a piedi')}, ${daUscita(s, p)}</p>`}${alt ? `<p class="az-c">${L('In alternativa')}</p><p>${passoNav(['Airport Line', b], 'Scendi a', qui ? '' : z)}</p>` : ''}<div class="ar-l">${luogoG(p)}${luoghi.some(x => x[1] === 'Azienda' && x[0].startsWith(n + ' (')) ? `<button type="button" class="ar-t" data-fino="${esc(n)}">${L('Cerca un percorso fino a qui')}</button>` : ''}</div>`}</div>`;
  };
  const riga = a => { const [n, z, d] = a, [ln, f] = scende(z, d), ap = azAperta === n; return `<li><button type="button" class="az-r" data-az="${esc(n)}" aria-expanded="${ap}"><strong translate="no">${n}</strong><span translate="no">${ZONA[z][0]}${d ? ', ' + d : ''}</span><span class="az-f">${ln ? `<span class="t" translate="no" style="--ente:${COL[ln]}">${ln}</span> ` : ''}<b${ln ? ' translate="no"' : ''}>${f}</b></span></button>${ap ? dettaglio(a) : ''}</li>`; };
  // edifici e vie: dove si scende e quali aziende ci sono dentro
  const P = luoghiScalo(scalo).filter(a => ha([a[0], a[2], ZONA[a[1]][0]].join(' ')));
  const dentro = ([n, z]) => AZIENDE[scalo].filter(x => x[1] === z && (n === ZONA[z][0] || (x[2] || '').includes(n))).map(x => x[0]);
  const rigaL = a => { const [n, z, d] = a, [ln, f] = scende(z, ''), ap = azAperta === n, den = dentro(a); return `<li><button type="button" class="az-r" data-az="${esc(n)}" aria-expanded="${ap}"><strong translate="no">${n}</strong>${d ? `<span translate="no">${d}</span>` : ''}<span class="az-f">${ln ? `<span class="t" translate="no" style="--ente:${COL[ln]}">${ln}</span> ` : ''}<b${ln ? ' translate="no"' : ''}>${f}</b></span>${den.length ? `<span class="az-q">${L('Qui ci sono: {x}', { x: `<span translate="no">${den.join(', ')}</span>` })}</span>` : ''}</button>${ap ? dettaglio([n, z, '', undefined, a[3]]) : ''}</li>`; };
  const titolo = (t, n) => `<li class="az-g"><h4>${t} <small>${n}</small></h4></li>`;
  let h = l.map(riga).join('');
  if (q) h = (P.length ? titolo(L('Edifici e vie'), P.length) + P.map(rigaL).join('') : '') + (l.length ? titolo(L('Aziende e uffici'), l.length) + h : '');
  else if (azVista === 'ed') h = P.map(rigaL).join('');
  else if (azVista === 'fe') { const g = new Map(); for (const a of l) { const k = scende(a[1], a[2]).join('|'); g.set(k, [...(g.get(k) || []), a]); }
    h = [...g].sort((x, y) => !x[0].split('|')[0] - !y[0].split('|')[0] || x[0].localeCompare(y[0])).map(([k, v]) => { const [ln, f] = k.split('|'); return titolo(`${ln ? `<span class="t" translate="no" style="--ente:${COL[ln]}">${ln}</span> ` : ''}<span${ln ? ' translate="no"' : ''}>${f}</span>`, v.length) + v.map(riga).join(''); }).join(''); }
  const scritto = $('az-q')?.value.trim() || '', fuori = scritto.length > 1 ? `<li class="az-gm"><a target="_blank" rel="noopener" href="https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(scritto + ' ' + s.t)}">${L('Cerca «{x}» su Google Maps', { x: `<span translate="no">${esc(scritto)}</span>` })} ↗</a></li>` : '';
  $('az-l').innerHTML = (h || `<li>${L('Nessun risultato')}</li>`) + fuori;
  const V = $('az-v'); if (V) V.innerHTML = [['az', 'In ordine alfabetico'], ['fe', 'Per fermata'], ['ed', 'Edifici e vie']].map(([k, t]) => `<button type="button" data-azv="${k}" aria-pressed="${k === azVista}">${L(t)}</button>`).join('');
  const N = $('az-n'); if (N) N.textContent = L('{n} aziende e uffici. Tocca un nome per le indicazioni.', { n: l.length });
  const D = $('az-da'); if (D) D.innerHTML = scalo === 'cia' ? '' : [['T', 'Dal Terminal'], ['P', 'Dal parcheggio Lunga Sosta'], ['H', 'Dall’Hilton e da Cargo City']].map(([k, t]) => `<button type="button" data-azda="${k}" aria-pressed="${k === azDa}">${L(t)}</button>`).join('');
}
document.addEventListener('input', e => { if (e.target.id === 'az-q') elencoAziende(); });
function disegnaScalo() {
  const s = SCALI[scalo], h = t => `<h3 class="ar-h">${t}</h3>`, loc = x => rigaBus(x[0], stallo(x[1]) + (dist(...s.uscita, ...x[5]) < 0.7 ? ', ' + daUscita(s, x[5]) : ''), x[2], x[3], x[6] ? `<p>${passa(...x[6])}. ${L('In 10 minuti alla stazione di Ciampino, poi treno per Roma Termini.')}</p>${orari(festivo(oggiG()) ? 'airf' : 'air', adesso(), 10)}` : x[8] ? `<p>${L('tragitto circa {n} min', { n: x[8] })}</p>` : '', sito(x[4], L('Biglietti')) + luogoG(x[5]));
  $('scalo-s').innerHTML = AEROPORTI.map(x => `<option value="${x[0].toLowerCase()}"${x[0].toLowerCase() === scalo ? ' selected' : ''}>${esc(x[1])} (${x[0]})</option>`).join('');
  $('nav-fco').hidden = scalo !== 'fco';
  if (!s) { $('aer').innerHTML = altroScalo(); return mezziVicini(); }
  $('aer').innerHTML = `<button type="button" class="ar-t" data-cerca="${s.da}">${L('Cerca un percorso da qui')}</button> <button type="button" class="ar-t" data-nav="1">${L('Navette')}</button> <button type="button" class="ar-t" data-azapri="1">${L('Aziende e uffici')} (${AZIENDE[scalo].length})</button>
<details class="fo" id="aziende"><summary>${L('Aziende e uffici')} (${AZIENDE[scalo].length})</summary><label for="az-q">${L('Cerca un’azienda o un ufficio')}</label><div class="az"><input id="az-q" type="search" autocomplete="off" placeholder="Swissport, ENAC, Torre Uffici 2…"><button type="button" class="azz" data-azz="1">${L('Azzera')}</button></div><p class="va" id="az-n"></p><div class="filtri" role="group" id="az-v"></div>${scalo === 'fco' ? `<p style="margin-top:10px"><strong>${L('Da dove parti?')}</strong></p>` : ''}<div id="az-da"></div><p class="va" style="margin-top:10px">${L('Fermata consigliata in base alla posizione: verifica prima di partire.')}</p><ul class="ar" id="az-l"></ul></details>
${h(L('Bus diretti per Roma'))}<p>${L(s.stalli)} ${luogoG(s.mappa)}</p>${pullman(s)}
${h(L('Tutti gli stalli'))}<ul class="ar pz-s">${PIAZZALE[scalo].map(([n, ...z]) => `<li><span class="ar-s">${L('Stallo {n}', { n })}</span>${z.map(([c, d]) => { const u = [...s.altre.map(x => [x[0], x[3]]), ...s.bus.map(x => [x[0], x[8]]), ...s.locali.map(x => [x[0], x[4]])].find(x => x[0] === c)?.[1]; return `<p translate="no"><strong>${u ? `<a target="_blank" rel="noopener" href="${u}">${c} ↗</a>` : c}</strong> → ${d}</p>`; }).join('')}</li>`).join('')}</ul>
${h('Cotral, ' + L('Altri bus'))}<ul class="ar">${s.locali.map(loc).join('')}</ul>
${h(L('Treni'))}<ul class="ar">${s.treni.map(loc).join('')}</ul>
${variano()}${letto(s)}
${h('Taxi, NCC, Uber')}<p>${L('L’auto con conducente (NCC) va prenotata prima.')}</p><div class="tx" translate="no"><h3>${L('Chiama un taxi')}</h3><div class="tel">${telefoni(scalo === 'cia' ? [...TEL.castelli, ...TEL.roma] : TEL.roma)}</div><h3>${L('App consigliate')}</h3><div class="tel ap">${appTaxi()}</div></div>
${h('Car sharing')}<p>${L(s.sharing[0])} ${daUscita(s, s.sharing[1])[0].toUpperCase() + daUscita(s, s.sharing[1]).slice(1)}.</p><div class="ar-l">${sito('https://enjoy.eni.com/', 'Enjoy')}${sito('https://www.free2move.com/', 'Free2move')}${luogoG(s.sharing[1])}</div>
${h(L('Noleggio auto'))}<p>${L(s.noleggio[0])} ${daUscita(s, s.noleggio[1])[0].toUpperCase() + daUscita(s, s.noleggio[1]).slice(1)}.</p><div class="ar-l">${luogoG(s.noleggio[1])}${sito(s.noleggio[2], 'adr.it')}</div>
${s.bici ? h(L('Bicicletta')) + `<p>${L('La ciclovia Pedalaria va dal Terminal 3 a Fiumicino in 3,5 km.')}</p><div class="ar-l">${luogoG('Pedalaria pista ciclabile aeroporto Fiumicino')}${sito('https://www.adr.it/bicicletta', 'adr.it')}</div>` : ''}
${h(L('Auto e moto'))}${s.bici ? `<p>${L('Per accompagnare o prendere qualcuno, nell’area Kiss&Go hai 15 minuti gratuiti.')}</p>` : ''}<div class="ar-l">${sito(s.auto, 'adr.it')}</div>
<details class="fo ar-a"><summary>${L('Bus per altre città')}</summary><ul class="ar">${s.altre.map(x => rigaBus(x[0], stallo(x[1]), x[2], null, '', sito(x[3], L('Biglietti')))).join('')}</ul></details>
${s.navetta ? `<div class="nav" style="border-color:#eca91c"><h3>${L('Navetta gratuita')}</h3><div class="att"><b>12 min</b><span>${L('dalle {a} alle {b}', { a: '05:00', b: '24:00' })}</span></div><ol translate="no" class="ferm nf" style="--ente:#eca91c">${['Terminal arrivi e partenze', 'Parcheggio P5', 'Parcheggio P6<small>Autonoleggio</small>', 'Parcheggio P10', 'Parcheggio P11', 'Parcheggio P10', 'Parcheggio P8<small>Autonoleggio</small>', 'Parcheggio P5'].map((x, i) => `<li><span>${i + 1}</span><div>${x}</div></li>`).join('')}</ol><p>${L('Percorso preso dal cartello dell’aeroporto: può essere cambiato.')}</p></div>` : ''}`;
  elencoAziende();
}
// gli altri aeroporti d'Italia: percorso da e per l'aeroporto, bus e treni che partono li' vicino, taxi, sito ufficiale
function altroScalo() {
  const x = AEREI.get(scalo), n = esc(luogoScalo(scalo)), p = [x[2], x[3]];
  return `<h3 class="ar-h" translate="no">${nomeScalo(scalo)} (${x[0]})</h3><button type="button" class="ar-t" data-luogo="da" data-n="${n}">${L('Cerca un percorso da qui')}</button> <button type="button" class="ar-t" data-luogo="a" data-n="${n}">${L('Cerca un percorso fino a qui')}</button>
<h3 class="ar-h">${L('Bus e treni dall’aeroporto')}</h3><p class="va">${L('Partenze di oggi dalle fermate entro 1 km, dagli orari pubblici.')}</p><div id="as-v">${attesa()}</div>
<h3 class="ar-h">Taxi, NCC, Uber</h3><div class="tx" translate="no"><p>${L('App consigliate')}</p><div class="tel ap">${appTaxi(p)}</div><a target="_blank" rel="noopener" href="https://www.google.com/maps/search/taxi/@${p[0].toFixed(5)},${p[1].toFixed(5)},13z">${L('Cerca un taxi vicino')}</a></div>
<div class="ar-l" style="margin-top:14px">${sito(x[4], L('Sito ufficiale'))}${luogoG(p)}</div>${variano()}<p class="va">${L('Collegamenti ai siti ufficiali controllati il {d}.', { d: lungo('2026-12-27') })}</p>`;
}
const righeVicine = l => l.map(t => `<button type="button" class="riga" data-l="${esc(t.nome)}"${datiF(t)}><span class="t" style="--ente:${colore(t)}">${esc(linea(t))}</span><strong>→ ${nome(t.verso)}</strong><small>${nome(t.fermata)}, ${L('a piedi')} ${minuti(t.piedi)}</small><span class="ore">${t.ore.map(hm).join('&ensp;')}</span>${segnoStato(statoCorse(t, t.udr === 'z' ? zonaDi([0, 0, ...AEREI.get(scalo).slice(2, 4)]) : '', giornoVero()), giornoVero())}</button>`).join('');
let giroA = 0;
async function mezziVicini() {
  const x = AEREI.get(scalo), l = [luogoScalo(scalo), 'Centri', x[2], x[3]], mia = ++giroA, r = await chiedi({ giorno: oggiG(), cosa: 'vicino', da: l, min: adesso(), zona: zonaDi(l) }), e = $('as-v'); if (mia !== giroA || !e) return;
  const v = r.errore ? [] : r.dati.map(t => ({ ...t, ...scomponi(t.nome, t.tipo) })); zonaV = zonaDi(l);
  e.innerHTML = r.errore ? avviso(L('Non riesco a leggere gli orari. Controlla la connessione e riprova.')) : senzaZona(r.manca) + (righeVicine(v) || avviso(L('Nessuna partenza entro circa 1 km nel resto della giornata.')));
  if (!$('v-navette').hidden && !$('as-a').hidden && v.length) testata([...new Map(v.map(t => [quale(t) + colore(t), { ...t, bus: 1 }])).values()].slice(0, 4));
}
function mezziScalo() {
  if (!$('as-s').hidden) { mezzi([['freccia', '', 'Frecciarossa'], ['treno', '', 'Trenitalia'], ['italo', '', 'Italo']]); return scenari([scelta.sq ? sl(scelta.sq[2], scelta.sq[3]) : 'roma']); }
  if (!SCALI[scalo]) { const x = AEREI.get(scalo); mezzi([['bus', '', 'Bus'], ['taxi', '', 'Taxi'], ['uber', '', 'NCC, Uber']]); return scenari([sl(x[2], x[3])]); }
  mezzi([['treno', '', 'Trenitalia'], ...(scalo === 'fco' ? [['leonardo', '', 'Leonardo Express']] : []), ['pullman', '', 'Pullman'], ['cotral', '', 'Cotral'], ...(scalo === 'cia' ? [['atac', '', 'ATAC'], ['astral', '', 'Astral']] : []), ['navetta', '', 'ADR'], ['taxi', '', 'Taxi'], ['uber', '', 'NCC, Uber'], ['sharing', '', 'Car sharing'], ...(scalo === 'fco' ? [['bici', '', L('Bicicletta')]] : [])]); scenari([SCALI[scalo].scena]);
}
document.addEventListener('click', e => {
  const b = e.target.closest('[data-scalo],[data-cerca],[data-nav],[data-azda],[data-fino],[data-azz],[data-az],[data-azv],[data-azapri],[data-luogo],[data-as],[data-st]'); if (!b) return;
  if (b.dataset.az) { azAperta = azAperta === b.dataset.az ? '' : b.dataset.az; return elencoAziende(); }
  if (b.dataset.azv) { azVista = b.dataset.azv; return elencoAziende(); }
  if (b.dataset.azapri) { const d = $('aziende'); d.open = true; return d.scrollIntoView({ block: 'start' }); }
  if (b.dataset.as) return scheda2(b.dataset.as);
  if (b.dataset.st) { stTab = b.dataset.st; disegnaStazione(); return void rtStazione().catch(() => {}); }
  if (b.dataset.luogo) { const l = luoghi.find(x => x[0] === b.dataset.n) || (scelta.sq?.[0] === b.dataset.n && scelta.sq); if (!l) return; const k = b.dataset.luogo; document.querySelector('nav [data-v=percorso]').click(); scegli(k, l); if (b.dataset.o) { $('m-p').click(); $('o').value = b.dataset.o; } if (b.dataset.verso) { const v = luoghi.find(x => x[0] === b.dataset.verso); if (v) scegli('a', v); } if (scelta.da && scelta.a && scelta.da[0] !== scelta.a[0]) cerca(); else { if (scelta.da?.[0] === scelta.a?.[0]) { scelta[k === 'da' ? 'a' : 'da'] = null; $(k === 'da' ? 'a' : 'da').value = ''; } $('ris').innerHTML = ''; trovati = []; $(k === 'da' ? 'a' : 'da').focus(); } return; }
  if (b.dataset.azz) { $('az-q').value = ''; azDa = 'T'; azAperta = ''; return elencoAziende(); }
  if (b.dataset.azda) { azDa = b.dataset.azda; return elencoAziende(); }
  if (b.dataset.fino) { const l = luoghi.find(x => x[1] === 'Azienda' && x[0].startsWith(b.dataset.fino + ' (')); document.querySelector('nav [data-v=percorso]').click(); scegli('a', l); if (scelta.da) cerca(); else { $('ris').innerHTML = ''; trovati = []; $('da').focus(); } return; }
  if (b.dataset.nav) return (scalo === 'fco' ? $('nav-fco') : $('aer').querySelector('.nav')).scrollIntoView();
  if (b.dataset.cerca) { const l = luoghi.find(x => x[0] === b.dataset.cerca); document.querySelector('nav [data-v=percorso]').click(); if (l) scegli('da', l); scelta.a = null; $('a').value = ''; $('ris').innerHTML = ''; trovati = []; return; }
  scalo = b.dataset.scalo; volo = [scalo, volo[1]]; scheda2('a', true); $('voli').innerHTML = voli(); disegnaScalo(); if (b.classList.contains('ar-t')) document.querySelector('nav [data-v=navette]').click(); else mezziScalo();
});
$('scalo-s').addEventListener('change', e => { scalo = e.target.value; volo = [scalo, volo[1]]; $('voli').innerHTML = voli(); disegnaScalo(); mezziScalo(); });
$('aer').addEventListener('click', e => { const b = e.target.closest('#as-v [data-l]'); if (b) mostraLinea(b.dataset.l, 'navette', undefined, fermataDi(b)); });
// ---- stazioni: i treni in partenza e in arrivo, dagli orari; binario e ritardo quando BusOne li pubblica; tabellone ufficiale di RFI con un tocco
const GRANDI = ['Roma Termini', 'Roma Tiburtina', 'Milano Centrale', 'Milano Porta Garibaldi', 'Napoli Centrale', 'Torino Porta Nuova', 'Torino Porta Susa', 'Firenze S.M.Novella', 'Bologna C.Le', 'Venezia S.Lucia', 'Venezia Mestre', 'Verona Porta Nuova', 'Padova', 'Genova Piazza Principe', 'Genova Brignole', 'Trieste Centrale', 'Bolzano', 'Pisa Centrale', 'Ancona', 'Pescara', 'Bari Centrale', 'Lecce', 'Salerno', 'Reggio Di Calabria Centrale', 'Palermo Centrale', 'Catania Centrale', 'Messina Centrale', 'Cagliari'];
const ferro = l => l[1] === 'Treno' || l.f;
function trovaStazioni(q) {
  const t = norm(q).split(' ').filter(w => w && !SERVIZIO.has(w) && w !== 'stazione').map(w => ESTERI[w] ? [ESTERI[w], w] : [w]); if (!t.length) return [];
  return luoghi.filter(l => ferro(l) && t.every(w => w.some(x => l.k.includes(' ' + x)))).map(l => [(/(centrale|termini|c le|novella|porta nuova|principe|s lucia)$/.test(l.n) ? -4 : 0) + (l.n.replace(/^stazione /, '').startsWith(t[0][0]) ? -3 : 0) + (l[1] === 'Treno' ? -1 : 0) + l.n.length / 10, l]).sort((a, b) => a[0] - b[0]).slice(0, 9).map(x => x[1]);
}
let stTab = 'p', stDati = null, giroS = 0;
function scheda2(k, zitto) {
  $('as-a').hidden = k !== 'a'; $('as-s').hidden = k !== 's'; document.querySelectorAll('#as [data-as]').forEach(b => b.setAttribute('aria-pressed', b.dataset.as === k));
  if (k === 's' && !$('s-grandi').options.length) $('s-grandi').innerHTML = `<option value="">${L('Stazioni principali')}</option>` + GRANDI.filter(n => luoghi.some(l => l[0] === 'Stazione ' + n)).map(n => `<option value="Stazione ${esc(n)}">${esc(n.replace('C.Le', 'Centrale').replace('S.M.Novella', 'Santa Maria Novella').replace('S.Lucia', 'Santa Lucia').replace(' Di ', ' di '))}</option>`).join('');
  if (!zitto) { mezziScalo(); if (k === 's' && scelta.sq) stazione(); }
}
$('s-grandi').addEventListener('change', e => { const l = luoghi.find(x => x[0] === e.target.value); if (!l) return; scelta.sq = l; $('sq').value = nome(l[0]); stazione(); });
$('s-az').addEventListener('click', () => { giroS++; scelta.sq = stDati = null; $('sq').value = ''; $('s-grandi').value = ''; $('sr').innerHTML = `<p class="stato">${L('Scegli una stazione o scrivi il suo nome.')}</p>`; mezziScalo(); });
async function stazione() {
  const l = scelta.sq, R = $('sr'); if (!l) return; const mia = ++giroS; R.innerHTML = attesa(); mezziScalo();
  const g = oggiG(), min = g === iso(oraItalia()) ? adesso() : 0, z = zonaDi(l), x = await chiedi({ giorno: g, cosa: 'stazione', da: l, min, zona: z }); if (mia !== giroS) return;
  if (x.errore) { R.innerHTML = avviso(L('Non riesco a leggere gli orari. Controlla la connessione e riprova.')); return; }
  stDati = { l, g, ...x.dati, manca: x.manca, g2: '', partenze2: [], arrivi2: [] };
  // a fine giornata restano pochi treni: si aggiungono i primi di domani
  const g2 = giorni[giorni.indexOf(g) + 1]; if (g2 && Math.min(stDati.partenze.length, stDati.arrivi.length) < 8) { const y = await chiedi({ giorno: g2, cosa: 'stazione', da: l, min: 0, zona: z }); if (mia !== giroS) return; if (!y.errore) Object.assign(stDati, { g2, partenze2: y.dati.partenze.slice(0, 15), arrivi2: y.dati.arrivi.slice(0, 15) }); }
  disegnaStazione(); rtStazione().catch(() => {});
}
function disegnaStazione() {
  if (!stDati) return; const { l, g2 } = stDati, arr = stTab === 'a', v = arr ? stDati.arrivi : stDati.partenze, v2 = arr ? stDati.arrivi2 : stDati.partenze2, id = RFI[l[0]], n = esc(l[0]);
  const uff = id ? `https://iechub.rfi.it/ArriviPartenze/${['en', 'fr', 'de'].includes(LINGUA) ? LINGUA + '/' : ''}ArrivalsDepartures/Monitor?PlaceId=${encodeURIComponent(id)}&amp;Arrivals=${arr ? 'True' : 'False'}` : 'https://www.viaggiatreno.it/infomobilita/index.jsp';
  const riga = (t, i) => { const s = scomponi(t.nome, 2), capo = luoghi.find(x => x[0] === t.capo); return `<li><time>${hm(t.o)}</time><div><span class="t" style="--ente:${colore(s)}">${esc(linea(s))}</span> <strong>${arr ? '←' : '→'} ${nome(t.capo.replace(/^Stazione /, ''))}</strong><small>${esc(gestore(s))}, ${L(arr ? 'partenza {o}' : 'arrivo {o}', { o: hm(t.altra) })}</small>${i === null ? '' : `<small class="rt-s" id="st-${i}"></small>`}${!arr && capo && i !== null ? `<button type="button" class="lk" data-luogo="da" data-n="${n}" data-verso="${esc(t.capo)}" data-o="${hm(t.o)}">${L('Percorso')}</button>` : ''}</div></li>`; };
  const vero = giornoVero(), sq = statoLuogo(l, vero);
  $('sr').innerHTML = `${senzaZona(stDati.manca)}<h3 class="ar-h" translate="no">${nome(l[0])}</h3>${sq ? `<p class="${sq.s === 'previsto' ? 'sta' : 'avv2'}">${segnoStato(sq.s, vero)}${sq.fonti.length ? '. ' + esc(testoFonti(sq.fonti)) + '.' : ''}</p>` : ''}${stDati.g !== vero ? `<p class="sta">${L('Orari del {d}', { d: lungo(stDati.g) })}</p>` : ''}<div class="filtri" role="group"><button type="button" data-st="p" aria-pressed="${!arr}">${L('Partenze')}</button><button type="button" data-st="a" aria-pressed="${arr}">${L('Arrivi')}</button></div>
${v.length ? `<ul class="tb" translate="no">${v.map(riga).join('')}</ul>` : v2.length ? '' : avviso(L('Nessun treno nel resto della giornata.'))}${v2.length ? `<h3 class="ar-h" style="font-size:17px">${lungo(g2)}</h3><ul class="tb" translate="no">${v2.map(t => riga(t, null)).join('')}</ul>` : ''}
<p class="va" id="st-f" hidden></p><p class="va">${stDati.g !== vero ? '' : L('Orari pubblici di oggi. Binario e ritardo compaiono per i treni Trenitalia vicini alla partenza.')}</p>
<div class="ar-l"><a target="_blank" rel="noopener" href="${uff}">${L('Binario e ritardi in tempo reale')}: ${id ? 'RFI' : 'Viaggiatreno'} ↗</a>${luogoG([l[2], l[3]])}</div>
<button type="button" class="ar-t" data-luogo="da" data-n="${n}">${L('Cerca un percorso da qui')}</button> <button type="button" class="ar-t" data-luogo="a" data-n="${n}">${L('Cerca un percorso fino a qui')}</button>`;
}
// binario e ritardo dei treni Trenitalia di questa stazione: stesso minuto previsto e, se due treni partono insieme, stessa destinazione
async function rtStazione(nuovo) {
  const d = stDati; if (!d || d.g !== iso(oraItalia())) return; const arr = stTab === 'a', campo = arr ? 'Arrival' : 'Departure', ora = rtMin(new Date().toLocaleString('sv-SE', { timeZone: 'Europe/Rome' }));
  const cand = (arr ? d.arrivi : d.partenze).map((t, i) => [t, i]).filter(([t]) => t.nome.startsWith('Trenitalia|') && rtMin(rtQuando(d.g, t.o)) - ora < 100); if (!cand.length || !await rtLeggi(nuovo) || d !== stDati || arr !== (stTab === 'a')) return;
  const qui = rtNome(d.l[0]), M = new Map();
  for (const b of rtBlocchi) { if (!b.includes('StopPointName')) continue; const c = [...b.matchAll(/<(Recorded|Estimated)Call>([\s\S]*?)<\/\1Call>/g)].map(m => m[2]); for (const x of c) if (norm(rtDato(x, 'StopPointName')) === qui) { const k = rtDato(x, 'Aimed' + campo + 'Time').slice(0, 16); if (k) M.set(k, [...(M.get(k) || []), [x, norm(rtDato(arr ? c[0] : c.at(-1), 'StopPointName'))]]); } }
  let n = 0; for (const [t, i] of cand) {
    const l = M.get(rtQuando(d.g, t.o)) || [], x = (l.length === 1 ? l[0] : l.find(y => y[1] === rtNome(t.capo)))?.[0], e = $('st-' + i); if (!x || !e) continue;
    const bin = rtDato(x, campo + 'PlatformName'), q = rtDato(x, 'Expected' + campo + 'Time') || rtDato(x, 'Actual' + campo + 'Time'), rit = q ? Math.round(rtMin(q) - rtMin(rtDato(x, 'Aimed' + campo + 'Time'))) : null;
    e.innerHTML = [bin && `<b>${L('Binario {x}', { x: esc(bin) })}</b>`, rit === null ? '' : rit >= 1 ? `<b class="tardi">${L('ritardo {n} min', { n: rit })}</b>` : `<b class="puntuale">${L('in orario')}</b>`].filter(Boolean).join(', '); n++;
  }
  const f = $('st-f'), letto = /<ResponseTimestamp>[^<]{11}(\d\d:\d\d)/.exec(rtBlocchi[0])?.[1] || ''; if (f && n) { f.textContent = L('Binario e ritardi in tempo reale') + ': BusOne, Trenitalia' + (letto ? ', ' + letto : ''); f.hidden = false; }
}
setInterval(() => { if (!document.hidden && !$('v-navette').hidden && !$('as-s').hidden && scelta.sq) stazione(); }, 120000);
// ---- fine aeroporti

// traduce i testi fissi della pagina e ridisegna quelli variabili
const fissi = [];
{ const salta = 'script,style,svg,option,#ris,#vr,#sr,#lr,#l-una,#lf,.sug,[translate=no]', w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); for (let n; (n = w.nextNode());) { const x = n.data.trim(); if (x && !n.parentElement.closest(salta)) fissi.push([v => { n.data = n.data.replace(n.data.trim(), v); }, x]); }
  for (const a of ['placeholder', 'aria-label']) document.querySelectorAll(`[${a}]`).forEach(e => fissi.push([v => e.setAttribute(a, v), e.getAttribute(a)])); }
function lingua() {
  document.documentElement.lang = LINGUA; document.documentElement.dir = LINGUA === 'ar' ? 'rtl' : 'ltr';
  for (const [f, x] of fissi) f(L(x)); $('voli').innerHTML = voli(); disegnaScalo(); $('s-grandi').innerHTML = ''; if (!$('as-s').hidden) scheda2('s', true); if (stDati) disegnaStazione(); else $('sr').innerHTML = `<p class="stato">${L('Scegli una stazione o scrivi il suo nome.')}</p>`; mezziPrimi(); svelti(); filtri(); $('compra-i').innerHTML = variano() + compra(Object.keys(COMPRA)); $('taxi-i').innerHTML = `<h3>${L('Chiama un taxi')}</h3><div class="tel">${telefoni([...TEL.castelli, ...TEL.roma])}</div><h3>${L('App consigliate')}</h3><div class="tel ap">${appTaxi()}</div><p>${L('Tra Fiumicino aeroporto e il centro di Roma, dentro le Mura Aureliane, il taxi ha una tariffa fissa: {p}.', { p: euro(55) })}</p>`; pulsanti(); ultima = '';
  if (giorni.length) $('per').textContent = L('Orari disponibili fino al {d}.', { d: lungo(giorni.at(-1)) }) + (AGG?.giorno ? ' ' + L(vivo ? 'Dati aggiornati il {d}: si aggiornano da soli ogni notte.' : 'Dati aggiornati il {d}.', { d: lungo(AGG.giorno) }) : '');
  infoStato(); avvisoNuova(); avvisoFermi(); if ($('lz').options[0]) $('lz').options[0].textContent = L('Lazio e linee nazionali'); if (NOVITA && $('nov').innerHTML) novita();
}
// Dentro l'app Android. I dati si aggiornano da soli dalla copia online; le funzioni nuove arrivano con una versione nuova dell'app.
// Quando online c'e' scritto che ne e' uscita una piu' nuova di questa (versione.json, con l'indirizzo dello store), compare l'invito ad aggiornarla.
let NUOVA = '';
// orari fermi: sul dispositivo non ci sono quelli di oggi (app senza rete da giorni). Si dice in cima, non lo si scopre cercando
const avvisoFermi = () => { $('fermi').innerHTML = giorni.length && iso(oraItalia()) > giorni.at(-1) ? avviso(L('Gli orari sul dispositivo arrivano fino al {d}: quelli di oggi non ci sono. Collegati a internet per scaricare quelli nuovi.', { d: lungo(giorni.at(-1)) })) : ''; };
const DENTRO = !!window.Capacitor?.isNativePlatform?.(), avvisoNuova = () => { $('nuova').innerHTML = NUOVA ? `<p class="avv" style="margin:14px 0 0">${L('È disponibile una versione più nuova dell’app.')} <a href="${esc(NUOVA)}" target="_blank" rel="noopener" style="font-weight:700;color:inherit">${L('Aggiorna')} ↗</a></p>` : ''; };
// Tasto indietro di Android: chiude la cartina o la pagina aperta, poi torna alla prima scheda, poi esce dall'app. Un solo ascoltatore in tutta l'app.
{ const App = window.Capacitor?.Plugins?.App;
  if (DENTRO && App?.addListener) App.addListener('backButton', () => {
    const d = document.querySelector('dialog[open]'); if (d) return d.close();
    if (!$('l-una').hidden && !$('v-linee').hidden && $('ind')) return $('ind').click();
    if (document.querySelector('nav [aria-current]')?.dataset.v !== 'percorso') return document.querySelector('nav [data-v=percorso]').click();
    App.exitApp?.();
  }); }
// Barra di stato del telefono (ora, batteria). Dove la pagina arriva fin sotto la barra (Android 15 e successivi), li' sotto c'e' sempre il blu dell'intestazione:
// chiediamo le icone chiare, perche' con il tema chiaro Android le metterebbe scure e sul blu non si leggono. Dove la pagina non arriva sotto la barra non si tocca niente.
{ const Barre = window.Capacitor?.Plugins?.SystemBars; let chiare = false;
  const barra = () => { const sotto = parseFloat(getComputedStyle(document.body, '::before').height) > 0; if (sotto === chiare) return; chiare = sotto; try { Barre.setStyle({ style: sotto ? 'DARK' : 'DEFAULT', bar: 'StatusBar' })?.catch?.(() => {}); } catch {} };
  if (DENTRO && Barre?.setStyle) { new MutationObserver(barra).observe(document.documentElement, { attributes: true, attributeFilter: ['style'] }); addEventListener('resize', barra); barra(); } }
// come l'app si tiene aggiornata da sola, e che cosa e' successo stanotte alle fonti (stato.json)
function infoStato() {
  const t = Object.keys(STATO?.tenute || {}).length, n = (Array.isArray(STATO?.nuove) ? STATO.nuove : []).filter(x => x && typeof x === 'object').map(x => x.attribuzione || (x.file ? `${x.file} (${x.origine}, ${x.regione})` : `${x.nome} (${x.origine})`));
  $('per2').textContent = [L('Ogni notte l’app cerca da sola orari nuovi, linee nuove e percorsi cambiati. Se un orario scade, le linee restano con l’ultimo orario noto, e l’app lo segnala.'), L('Se un’azienda pubblica solo l’orario che parte più avanti, l’app lo usa già e lo segnala.'), t ? L('Stanotte {n} fonti non hanno risposto: per quelle resta la copia dei giorni scorsi.', { n: t }) : '', n.length ? L('Fonti nuove aggiunte da sole: {x}.', { x: n.join('; ') }) : ''].filter(Boolean).join(' ');
}
$('lingua').innerHTML = Object.entries(LINGUE).map(([k, v]) => `<option value="${k}" lang="${k}">${v}</option>`).join(''); $('lingua').value = LINGUA;
$('lingua').addEventListener('change', e => { cambiaLingua(e.target.value); mem.set('lingua', LINGUA); lingua(); const x = document.querySelector('nav [aria-current]').dataset.v; if (!$('l-una').hidden) $('ind')?.click(); if (elenco.length) { sottoFiltri(); disegnaLinee(true); } if (scelta.da && scelta.a) cerca().then(() => { if (x !== 'percorso') apri(x); }); });

// orari piu' recenti: li pubblica ogni giorno il repository; senza rete restano quelli gia' scaricati o quelli dentro l'app
const REMOTO = window.ORARI_URL || 'https://sviluppoitaliadigitale.github.io/castelli-in-bus/';
const uscita = a => a && eGiorno(a.giorno) ? a.giorno + ' ' + (/^\d\d:\d\d$/.test(a.ora || '') ? a.ora : '00:00') : '';
async function scegliBase() {
  const [locale, qui] = await Promise.all([fetch('dati/giorni.json').then(r => r.json()), fetch('dati/aggiornato.json').then(r => r.json()).catch(() => null)]); let base = '';
  try { const r = await fetch(REMOTO + 'dati/aggiornato.json', { cache: 'no-store', signal: scade(5000) }); if (r.ok) { const online = uscita(await r.json()); vivo = !!online; if (online && online > uscita(qui)) { base = REMOTO; mem.set('base', base); } } }
  catch { if (mem.get('base') === REMOTO && !locale.includes(iso(oraItalia()))) base = REMOTO; }
  motore.postMessage({ base, remoto: REMOTO }); return base;
}
// l'app resta aperta per giorni (Android la tiene in memoria): quando torna in primo piano in un giorno diverso da quello in cui e' partita
// si ricarica, cosi' ha gli orari e la data di oggi. Dentro Claude no: li' la pagina si aggiorna gia' da sola
{ const partita = iso(oraItalia()); document.addEventListener('visibilitychange', () => { if (!document.hidden && !window.claude && iso(oraItalia()) !== partita) location.reload(); }); }
if (DENTRO) Promise.all([fetch('versione.json').then(r => r.json()), fetch(REMOTO + 'versione.json', { cache: 'no-store', signal: scade(6000) }).then(r => r.json())]).then(([qui, online]) => { if (online.n > qui.n && /^https:\/\/play\.google\.com\//.test(online.store || '')) { NUOVA = online.store; avvisoNuova(); } }).catch(() => {});
leggiMeteo(); setInterval(() => { if (!document.hidden) leggiMeteo(); }, 18e5); document.addEventListener('visibilitychange', () => { if (!document.hidden && Date.now() - meteoIl > 18e5) leggiMeteo(); });
(async () => {
  try {
    const B = await scegliBase(), una = async n => { let c = null; try { c = /^https:/.test(n) && await caches.open('orari'); } catch {} try { const r = await scaricaTutto(n, { cache: 'no-cache' }); if (!r.ok) throw 0; if (c) await c.put(n, r.clone()); return await r.json(); } catch (e) { const v = c && await c.match(n); if (v) return v.json(); throw e; } };
    // dentro l'app c'e' solo il necessario: quello che manca si prende dalla copia online
    const leggi = f => B ? una(B + f) : una(f).catch(() => una(REMOTO + f)); leggiJ = leggi;
    const [l, g, cal] = await Promise.all([leggi('luoghi.json'), leggi('dati/giorni.json'), leggi('dati/calendari.json').catch(() => null)]);
    scioperi = soloScioperi(await leggi('scioperi.json').catch(() => null)); luoghi = conCalendario(l, cal, ''); if (luoghi.length < 100) throw new Error('luoghi'); luoghi.forEach(x => indice(x, /^Fiumicino( aeroporto)?,/.test(x[0]) ? 'fco aeroporto leonardo da vinci ' + (x[4] ? 'navetta' : '') : x[0].startsWith('Ciampino aeroporto') ? 'cia pastine' : '')); luoghi.push(...luoghiAziende(), ...luoghiNavette(), ...AEROPORTI.slice(2).map(x => { const l = [x[1] + ' aeroporto', 'Centri', x[2], x[3]]; indice(l, x[0].toLowerCase() + ' ' + x[7]); return l; })); giorni = Array.isArray(g) ? g.filter(eGiorno).sort() : []; if (!giorni.length) throw new Error('giorni');
    [ZONE_C, CARB, AGG] = await Promise.all([leggi('dati/zone.json').catch(() => ({})), leggi('carburanti.json').catch(() => null), leggi('dati/aggiornato.json').catch(() => null)]); if (!ZONE_C || typeof ZONE_C !== 'object') ZONE_C = {}; if (!eGiorno(AGG?.giorno)) AGG = null;
    CARB = CARB && typeof CARB === 'object' ? { data: eGiorno(CARB.data) ? CARB.data : '', prezzi: Object.fromEntries(Object.entries(CARB.prezzi || {}).filter(([k, v]) => CONS[k] && Number.isFinite(v) && v > 0 && v < 20)) } : null;
    { const ci = new Set(Object.values(ZONE_C).filter(x => typeof x === 'string' && /^[a-z]{0,3}$/.test(x))); $('lz').innerHTML = `<option value="">${esc(L('Lazio e linee nazionali'))}</option>` + [...Object.keys(NOMI_ZONE).filter(k => ci.has(k)), ...[...ci].filter(k => k && !NOMI_ZONE[k]).sort()].map(k => `<option value="${esc(k)}">${esc(NOMI_ZONE[k] || k)}</option>`).join(''); $('lz').closest('.camp').hidden = ci.size < 1; } leggi('aeroporti.json').then(x => { for (const [k, v] of Object.entries(x?.ore || {})) if (k in ORE && typeof v === 'string' && /^\d\d:\d\d( \d\d:\d\d){0,200}$/.test(v)) ORE[k] = v; }).catch(() => {}); leggi('rfi.json').then(x => { RFI = x || {}; }).catch(() => {}); leggiStato(); leggi('dati/novita.json').then(x => { NOVITA = x; }).catch(() => {});
    const d = oraItalia(), oggi = iso(d); $('g').min = giorni[0];   // nessun giorno massimo: oltre l'ultimo giorno preparato l'app dice che gli orari non sono garantiti
    $('g').value = giornoVero(); $('o').value = hm(d.getHours() * 60 + d.getMinutes());
    lingua();
    $('da').value = $('a').value = $('ris').innerHTML = ''; riposo(); // si apre sempre vuota, e le ricerche fatte non si salvano
    // solo dentro Claude: se esce una versione nuova mentre la pagina è aperta, si ricarica da sola; quello che avevi scelto torna al suo posto
    const caldo = window.claude?.hot;
    if (caldo) {
      const taglia = l => Array.isArray(l) ? l.slice(0, 8) : null;
      ricorda = () => caldo.snapshot?.(() => ({ da: taglia(scelta.da), a: taglia(scelta.a), vq: taglia(scelta.vq), g: $('g').value, o: $('o').value, arrivo: verso === 'arrivo', primo, scheda: document.querySelector('nav [aria-current=page]')?.dataset.v || 'percorso' })); ricorda();
      const riprendi = s => {
        const buono = l => Array.isArray(l) && typeof l[0] === 'string' && Number.isFinite(l[2]) && Number.isFinite(l[3]); if (!s || typeof s !== 'object') return;
        if (giorni.includes(s.g)) $('g').value = s.g; if (/^\d\d:\d\d$/.test(s.o || '')) $('o').value = s.o; if (s.arrivo) $('m-a').click();
        if (typeof s.primo === 'string' && [...$('primo').options].some(x => x.value === s.primo)) $('primo').value = primo = s.primo;
        for (const k of ['da', 'a', 'vq']) if (buono(s[k])) scegli(k, s[k]);
        if (['vicino', 'linee', 'navette', 'info'].includes(s.scheda)) document.querySelector(`nav [data-v=${s.scheda}]`).click(); else if (scelta.da && scelta.a) cerca();
      };
      if (caldo.ready) caldo.ready(riprendi); else riprendi(caldo.data ?? {});
    }
  } catch { $('ris').innerHTML = avviso(L('Non riesco a leggere gli orari. Controlla la connessione e riprova.')); }
})();
window.__partita = true; // letto da index.html: se manca, l'app non e' partita e la pagina lo dice
}
