{
const $ = i => document.getElementById(i), esc = s => String(s).replace(/[&<>"']/g, c => '&#' + c.charCodeAt() + ';');
const hm = m => String(Math.floor(m / 60) % 24).padStart(2, '0') + ':' + String(m % 60).padStart(2, '0');
const minuti = n => L('{n} min', { n }), dur = m => m < 60 ? minuti(m) : L('{n} h', { n: Math.floor(m / 60) }) + (m % 60 ? ' ' + minuti(m % 60) : '');
const iso = d => d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
const mem = { get(k) { try { return JSON.parse(localStorage.getItem(k)); } catch { return null; } }, set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch {} } };
const norm = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
// colori pubblicati: Astral e ATAC dai rispettivi siti, Cotral e metro dai file degli orari; --ente2 è il secondo colore dell'etichetta
const COL = { Astral: '#0066cc;--ente2:#00570e', Cotral: '#003c71', Atac: '#822433', Trenitalia: '#00643c', 'Linea Parking': '#ffd000;--testo:#24121a', 'Airport Line': '#0033a1', A: '#e27439;--testo:#24121a', B: '#0570b5', C: '#008456', altro: '#822433' };
const metro = t => /^n?M?E?M?([ABC])/.exec(/^(ME[ABC]|nM[ABC])/.test(t.n) ? t.n.replace(/^(ME|nM)/, 'M') : '')?.[1];
let trovati = [], elenco = [], filtro = 'Tutte', luoghi = [], giorni = [], verso = 'partenza', id = 0, scelta = { da: null, a: null };
const attese = new Map(), motore = new Worker('motore.js');
motore.onmessage = e => { attese.get(e.data.id)?.(e.data); attese.delete(e.data.id); };
motore.onerror = () => { for (const f of attese.values()) f({ errore: 'motore' }); attese.clear(); };
const chiedi = q => new Promise(r => { q.id = ++id; attese.set(q.id, r); motore.postMessage(q); });

const scomponi = (n, tipo) => { const [ente, x, area, udr] = n.split('|'); return { ente, n: x, area, udr, tipo }; };
const colore = t => t.nav ? COL[t.nav] || COL['Linea Parking'] : COL[t.tipo === 1 ? metro(t) : ''] || COL[t.ente] || COL.altro;
const linea = t => t.nav ? t.nav : t.tipo === 1 && metro(t) ? 'Metro ' + t.n.slice(2) : t.ente === 'Astral' ? t.n + ' ' + t.area : /^(Treno|Autobus sostitutivo)$/.test(t.n) ? L(t.n) : t.n;
const gestore = t => t.ente === 'Astral' ? 'Astral UdR ' + (t.udr || 4) : t.ente === 'Atac' ? 'ATAC' : t.ente === 'TROIANI' ? 'Troiani' : t.ente;
const dett = t => t.ente === 'Cotral' ? 'Cotral, ' + t.area : t.ente === 'Trenitalia' ? 'Trenitalia → ' + t.area : gestore(t);

const quale = t => t.taxi ? 'taxi' : t.nav ? 'navetta' : t.tipo === 1 ? 'metro' : t.tipo === 2 ? t.n === 'Leonardo Express' ? 'leonardo' : t.ente === 'Cotral' ? 'metromare' : 'treno' : t.tipo === 0 ? 'tram' : t.ente === 'Astral' ? 'astral' : t.ente === 'Cotral' || t.ente === 'Trenitalia' ? 'cotral' : 'atac';
let ultima = '';
// scenari: il paesaggio segue i luoghi del viaggio, dalla partenza ai cambi fino all'arrivo
const dist = (a, b, c, d) => Math.hypot((d - b) * 82.9, (c - a) * 111.2);
const CITTA = [['castelli', 41.7212, 12.6725, 1.1], ['genzano', 41.7065, 12.691, 1.6], ['albano', 41.7295, 12.659, 1.5], ['gandolfo', 41.7475, 12.6505, 1.5], ['marino', 41.769, 12.66, 1.6], ['grottaferrata', 41.7865, 12.6675, 1.6], ['rocca', 41.762, 12.709, 1.9], ['nemi', 41.72, 12.716, 1.5], ['velletri', 41.688, 12.777, 2.6], ['viterbo', 42.418, 12.106, 6]];
function luogoScena(la, lo) {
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
  const v = !$('v-percorso').hidden && $('g').value && $('o').value, [a, m, d] = (v ? $('g').value : iso(new Date())).split('-').map(Number), min = v ? $('o').value.split(':').reduce((h, x) => h * 60 + +x, 0) : adesso();
  const g = new Date(a, m - 1, d, 12), n = Math.round((g - new Date(a, 0, 1, 12)) / 864e5) + 1, r = Math.PI / 180, dec = -23.44 * Math.cos(2 * Math.PI / 365 * (n + 10)) * r, b = 2 * Math.PI * (n - 81) / 364, eq = 9.87 * Math.sin(2 * b) - 7.53 * Math.cos(b) - 1.5 * Math.sin(b);
  const arco = Math.acos((Math.sin(-.833 * r) - Math.sin(41.8 * r) * Math.sin(dec)) / (Math.cos(41.8 * r) * Math.cos(dec))) / r * 4, mezzo = 720 - 12.6 * 4 - eq - g.getTimezoneOffset(), alba = mezzo - arco, tram = mezzo + arco, c = document.querySelector('.scena').classList;
  const sera = Math.abs(min - alba) < 30 || Math.abs(min - tram) < 30; c.toggle('sera', sera); c.toggle('notte', !sera && (min < alba || min > tram)); tempo(!v || ($('g').value === iso(new Date()) && Math.abs(min - adesso()) < 180));
}
// meteo di adesso nel disegno. Si chiedono sempre le stesse zone e si sceglie qui la piu' vicina alla partenza: il viaggio non esce dal telefono
const ZONE = [[41.73, 12.67], [41.89, 12.49], [41.79, 12.25], [41.68, 12.78], [41.47, 12.9], [41.64, 13.35], [42.42, 12.1], [42.4, 12.86], [42.09, 11.8], [41.45, 12.62], [41.96, 12.8], [41.26, 13.6]];
let meteo = null, fermo = 0, statoT = '';
async function leggiMeteo() {
  try {
    const r = await fetch(`https://api.open-meteo.com/v1/forecast?latitude=${ZONE.map(z => z[0])}&longitude=${ZONE.map(z => z[1])}&current=temperature_2m,weather_code,wind_speed_10m,wind_gusts_10m&timezone=Europe%2FRome`, { signal: AbortSignal.timeout(8000) }); if (!r.ok) throw 0;
    meteo = (await r.json()).map((x, i) => ({ la: ZONE[i][0], lo: ZONE[i][1], t: x.current.temperature_2m, c: x.current.weather_code, v: x.current.wind_speed_10m, r: x.current.wind_gusts_10m }));
  } catch { try { const m = await fetch('meteo.json').then(r => r.json()); meteo = Date.now() - new Date(m.ora) < 72e5 ? m.zone : null; } catch { meteo = null; } }
  luce();
}
function tempo(vale) {
  const S = document.querySelector('.scena'), da = scelta.da ? [scelta.da[2], scelta.da[3]] : ZONE[0], m = vale && meteo ? meteo.reduce((a, b) => dist(...da, b.la, b.lo) < dist(...da, a.la, a.lo) ? b : a) : null, B = $('gradi'); B.hidden = !m;
  const c = m ? m.c : -1, neve = [71, 73, 75, 77, 85, 86].includes(c), lampi = c >= 95, pioggia = lampi ? 3 : { 51: 1, 53: 1, 55: 1, 56: 1, 57: 1, 61: 1, 63: 2, 65: 3, 66: 1, 67: 3, 80: 1, 81: 2, 82: 3 }[c] || 0, nebbia = c === 45 || c === 48, vento = !!m && (m.v >= 25 || m.r >= 45);
  S.dataset.cielo = !m ? '' : c < 2 ? 'sole' : c === 2 ? 'poche' : lampi || pioggia > 1 ? 'nero' : 'grigio'; S.classList.toggle('neve', neve); S.classList.toggle('nebbia', nebbia); S.style.setProperty('--giro', Math.max(14, 90 - (m?.v || 0) * 1.6) + 's');
  if (m) { const u = (n, k) => Math.round(n).toLocaleString(LOC, { style: 'unit', unit: k }), notte = S.classList.contains('notte'); B.textContent = `${lampi ? '⛈️' : neve ? '🌨️' : pioggia ? '🌧️' : nebbia ? '🌫️' : c === 3 ? '☁️' : notte ? '🌙' : c === 2 ? '⛅' : '☀️'} ${u(m.t, 'celsius')}${vento ? ` 💨 ${u(m.v, 'kilometer-per-hour')}` : ''}`; }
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
let giro = 0;
function scenari(l) {
  clearInterval(giro); l = l.filter((x, i) => x && x !== l[i - 1]); if (!l.length) l = ['castelli'];
  const mostra = k => { luci(k); document.querySelectorAll('.sc').forEach(e => e.classList.toggle('on', e.id === 'sc-' + k)); }; let i = 0; luce();
  if (matchMedia('(prefers-reduced-motion:reduce)').matches) return mostra(l.at(-1)); mostra(l[0]);
  if (l.length > 1) giro = setInterval(() => { if (!document.hidden) mostra(l[i = (i + 1) % l.length]); }, 5000);
}
const scenePercorso = t => scenari([luogoScena(scelta.da[2], scelta.da[3]), ...t.filter(x => x.bus).flatMap(x => [luogoScena(...x.fa), luogoScena(...x.fb)]), luogoScena(scelta.a[2], scelta.a[3])]);
const SCENE = { Tutte: ['castelli', 'roma', 'fiumicino', 'gandolfo', 'viterbo', 'frascati', 'altolazio', 'mare', 'aniene', 'monti', 'ciampino'], Astral: ['castelli', 'genzano', 'albano', 'gandolfo', 'nemi', 'marino', 'velletri', 'altolazio', 'aniene', 'mare', 'monti'], Cotral: ['castelli', 'mare', 'altolazio', 'aniene', 'monti'], ATAC: ['roma'], Metro: ['roma'], Tram: ['roma'], Treni: ['roma', 'fiumicino', 'castelli', 'mare', 'altolazio'], 'Altri bus di Roma': ['roma'] };
function testata(tratti) {
  // con un percorso si vedono solo i mezzi usati, compresi taxi, Uber e i tratti a piedi
  const b = tratti.flatMap(t => t.taxi ? [['taxi', '', 'Taxi'], ['uber', '', 'NCC, Uber']] : t.bus || t.nav ? [[quale(t), quale(t) === 'metro' ? colore(t) : '', t.nav ? linea(t) : gestore(t)]] : t.min > 1 ? [['piedi', '', L('a piedi')]] : []);
  mezzi(b.length ? b : [['piedi', '', L('a piedi')]]);
}
// ogni mezzo in proporzione: riquadro [inizio, larghezza]; treni, metro e tram sul viadotto, gli altri sulla strada, in due file se sono tanti
const VISTA = { taxi: [24, 106], uber: [22, 108], piedi: [55, 40] };
function mezzi(l) {
  const k = [...new Map(l.map(x => [x[0] + x[1], x])).values()], firma = k.join(); if (firma === ultima) return; ultima = firma;
  const su = k.filter(x => SU_ROTAIA.includes(x[0])).slice(0, 5), giu = k.filter(x => !SU_ROTAIA.includes(x[0])), largo = x => VISTA[x[0]]?.[1] || 150, due = giu.filter(x => !VISTA[x[0]]).length && giu.reduce((n, x) => n + largo(x), 0) > 420;
  const riga = (r, z, rot) => { $('mezzi').querySelector(r).innerHTML = z.map((x, i) => { const [a, w] = rot ? [0, 196] : VISTA[x[0]] || [0, 150]; return `<svg style="--i:${i};flex-basis:${w}px" viewBox="${a} 0 ${w} ${rot ? 44 : 58}">${x[0] === 'metro' ? METRO(x[1].split(';')[0]) : DIS[x[0]]}</svg>`; }).join(''); };
  $('mezzi').classList.toggle('due', !!due); riga('.bin', su, true); riga('.str', due ? giu.filter(x => !VISTA[x[0]]) : giu); riga('.pic', due ? giu.filter(x => VISTA[x[0]]) : []);
  $('mezzi').setAttribute('aria-label', [...new Set(k.map(x => x[2]))].join(', '));
}

const testo = s => { s = s.replace(/P\.ZA /g, 'PIAZZA ').replace(/L\.GO /g, 'LARGO ').replace(/STAZ\.NE /g, 'STAZIONE ').replace(/ \(H\)$/, ''); const x = s === s.toUpperCase() ? s.toLowerCase().replace(/(^|[\s'./(-])([a-zà-ù])/g, (m, a, b) => a + b.toUpperCase()).replace(/\s*\((M[a-c][^)]*)\)/i, ' (metro)').replace(/\//g, ', ') : s; return x; }, nome = s => esc(testo(s));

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
const euro = n => n.toLocaleString(LOC, { style: 'currency', currency: 'EUR' });
const FT = [[10, 1.1], [20, 1.5], [30, 2.1], [40, 2.6], [50, 3], [60, 3.6], [70, 4.1], [80, 4.6], [90, 5.1], [100, 5.6], [125, 7], [150, 8.4], [175, 9.7], [200, 11], [225, 12.3], [250, 13.5]], FC = [[10, 1.1], [20, 1.3], [30, 2.2], [40, 2.8], [50, 3.4], [60, 3.9], [70, 4.3], [80, 4.5], [90, 5], [100, 5.3], [125, 6.1], [150, 6.9]];
const fascia = (T, km) => T.find(x => km <= x[0])?.[1] ?? null;
const ANELLO = /^(roma |appiano|capannelle|cesano|fidene|fiera di roma|gemelli|ipogeo|la giustiniana|la rustica|la storta|lunghezza|magliana|muratella|nuovo salario|olgiata|ottavia|palmiro togliatti|ponte galeria|ponte di nona|quattro venti|salone|serenissima|settebagni|torricola|tor sapienza|valle aurelia|val d ala|vigna clara|villa bonelli)/, FCO = /^fiumicino aeroporto/;
const lontano = (p, q) => { const r = Math.PI / 180; return Math.hypot((q[1] - p[1]) * r * Math.cos(p[0] * r), (q[0] - p[0]) * r) * 6371; };
function costo(v) {
  const b = v.tratti.filter(t => t.bus), voci = []; const astral = {}; let bit = -999, treno = false, metroU = false;
  for (let i = 0; i < b.length; i++) {
    const t = b[i];
    if (t.ente === 'Astral') { if (!(t.p < astral[t.udr] + 100)) { astral[t.udr] = t.p; voci.push(['Astral', 1.1]); } continue; }
    if (t.ente === 'Trenitalia') {
      if (t.n === 'Leonardo Express') { voci.push([t.n, 14]); continue; }
      let j = i, km = t.m / 1000; while (b[j + 1]?.ente === 'Trenitalia' && b[j + 1].n !== 'Leonardo Express') km += b[++j].m / 1000;
      const st = n => norm(n).replace(/^stazione (di )?/, ''), x = st(t.da), y = st(b[j].a), ax = ANELLO.test(x), ay = ANELLO.test(y); i = j; let p;
      if (FCO.test(x) || FCO.test(y)) p = (FCO.test(x) ? ay || /^parco leonardo/.test(y) : ax || /^parco leonardo/.test(x)) ? 8 : 11;
      else if (ax && ay) { if (t.p < bit + 100 && !treno) { treno = true; continue; } p = 1; }
      else { if (ax || ay) { const c = ax ? t.fa : b[j].fb; if (/^roma /.test(ax ? x : y)) km += lontano(c, [41.901, 12.501]); } p = fascia(FT, km * 1.04); }
      voci.push(['Trenitalia', p]); continue;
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
const COMPRA = { ATAC: 'https://www.atac.roma.it/biglietti-e-abbonamenti/app-atac-roma', Cotral: COTRAL_SHOP, Astral: COTRAL_SHOP, Trenitalia: 'https://www.trenitalia.com/', 'Leonardo Express': 'https://www.trenitalia.com/' };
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
  const c = costo(v), noto = c.filter(x => x[1] !== null), tx = v.tratti.filter(t => t.taxi).map(t => costoTaxi(t.km, t.fine ? v.arriva - t.min : v.parte, t.q0, t.q1)); if (!c.length && !tx.length) return '';
  const g = new Map(); for (const [k, p] of c) g.set(k, [...(g.get(k) || []), p]); const b = noto.reduce((n, x) => n + x[1], 0), tot = tx.reduce((n, x) => [n[0] + x[0], n[1] + x[1]], [b, b]), dove = [...g.keys()].filter(k => COMPRA[k]);
  return `<p class="pz"><strong>${noto.length < c.length ? L('Prezzo non disponibile') : L('Spesa indicativa: circa {p}', { p: tra(tot) })}</strong> <span>${[...[...g].map(([k, p]) => esc(k) + ' ' + p.map(x => x === null ? '?' : euro(x)).join(' + ')), ...tx.map(x => 'Taxi ' + tra(x))].join(', ')}</span></p>${variano()}${dove.length ? compra(dove) : ''}`;
}
const km = n => n.toLocaleString(LOC, { maximumFractionDigits: n < 10 ? 1 : 0 }) + ' km';
// taxi e Uber: si aprono solo se l'utente tocca il collegamento
const uber = (p, q) => 'https://m.uber.com/ul/?action=setPickup' + [['pickup', p], ['dropoff', q]].map(([k, x]) => `&${k}[latitude]=${x[0].toFixed(5)}&${k}[longitude]=${x[1].toFixed(5)}&${k}[nickname]=${x[0].toFixed(4)},${x[1].toFixed(4)}`).join('');
const inRoma = p => lontano(p, [41.893, 12.494]) < 15 || lontano(p, [41.745, 12.33]) < 9 || lontano(p, [41.7936, 12.2517]) < 3;
const negozio = n => (/iPhone|iPad|Mac/.test(navigator.userAgent) ? 'https://apps.apple.com/it/search?term=' : 'https://play.google.com/store/search?c=apps&q=') + encodeURIComponent(n);
const TEL = { roma: [['Roma Capitale', '060609'], ['Radiotaxi 3570', '063570'], ['Pronto Taxi', '066645'], ['La Capitale', '064994']], castelli: [['Radio Taxi Castelli Romani', '0691522']] };
const inCastelli = p => p[0] > 41.64 && p[0] < 41.84 && p[1] > 12.58 && p[1] < 12.83;
const telefoni = l => l.map(x => `<a href="tel:${x[1]}">${x[0]}<b dir="ltr">${x[1]}</b></a>`).join('');
const appTaxi = (p, q) => ['itTaxi', 'FREENOW', 'Chiama Taxi 060609'].map(n => `<a target="_blank" rel="noopener" href="${esc(negozio(n))}">${n}</a>`).join('') + `<a target="_blank" rel="noopener" href="${esc(p ? uber(p, q) : negozio('Uber'))}">Uber</a>`;
const taxi = (p, q, t) => { const n = [...(inCastelli(p) ? TEL.castelli : []), ...(inRoma(p) ? TEL.roma : [])], c = x => lontano(x, [41.895, 12.487]) < 2.6, f = x => lontano(x, [41.7936, 12.2517]) < 3; return `<div class="tx"><p><strong>${L(t)}</strong></p><p>Taxi, ${L('Spesa indicativa: circa {p}', { p: tra(costoTaxi(lontano(p, q) * 1.35, $('o').value.split(':').reduce((h, x) => h * 60 + +x, 0), p, q)) })}</p>${variano()}${(c(p) && f(q)) || (f(p) && c(q)) ? `<p>${L('Tra Fiumicino aeroporto e il centro di Roma, dentro le Mura Aureliane, il taxi ha una tariffa fissa: {p}.', { p: euro(55) })}</p>` : ''}${n.length ? `<p>${L('Chiama un taxi')}</p><div class="tel">${telefoni(n)}</div>` : ''}<p>${L('App consigliate')}</p><div class="tel ap">${appTaxi(p, q)}</div><a target="_blank" rel="noopener" href="https://www.google.com/maps/search/taxi/@${p[0].toFixed(5)},${p[1].toFixed(5)},13z">${L('Cerca un taxi vicino')}</a></div>`; };
// voli: orari, compagnie e terminal restano sul sito ufficiale, sempre aggiornato
const AEREI = [['Fiumicino', 'fco', 41.7936, 12.2517, 4], ['Ciampino', 'cia', 41.7994, 12.5949, 1.6]]; let volo = ['fco', 'departure'];
// terminal di partenza a Fiumicino: voli del tabellone ADR del 26 dicembre 2026 e avvisi ADR sulla pagina dei terminal
const TERMINAL = { 1: 'Aegean, Aeroitalia, Air Europa, Air France, airBaltic, AlbaStar, Austrian, Brussels Airlines, Bulgaria Air, Croatia Airlines, Dan Air, easyJet, Eurowings, Iberia, ITA Airways, KLM, KM Malta Airlines, Ryanair, TAP, Tarom, Transavia', 3: 'Aer Lingus, Aerolíneas Argentinas, Air Algérie, Air Cairo, British Airways, Neos, Pegasus, Qatar Airways, Royal Air Maroc, Saudia, Turkish Airlines, Wizz Air' }; let ter = 0;
const compagnie = () => { const l = Object.entries(TERMINAL).flatMap(([t, c]) => c.split(', ').map(n => [n, t])).filter(x => !ter || +x[1] === ter).sort((a, b) => a[0].localeCompare(b[0])); return `<details class="cmp"${ter ? ' open' : ''}><summary>${L('Compagnie e terminal di partenza')}</summary>${volo[0] === 'cia' ? '<p><strong>Ciampino</strong>: Ryanair</p>' : `<div class="filtri">${[[0, L('Tutte')], [1, 'Terminal 1'], [3, 'Terminal 3']].map(([t, n]) => `<button type="button" data-ter="${t}" aria-pressed="${ter === t}">${n}</button>`).join('')}</div><ul>${l.map(x => `<li>${x[0]} <b>T${x[1]}</b></li>`).join('')}</ul>`}<p>${L('Elenco del {d}, non completo. Controlla sempre la carta d’imbarco e il tabellone.', { d: lungo('2026-12-26') })}</p></details>`; };
const tabellone = () => `https://www.adr.it/it/pax-${volo[0]}-voli-in-tempo-reale?p_p_id=3_WAR_realtimeflightsportlet&p_p_lifecycle=0&p_p_state=normal&p_p_mode=view&_3_WAR_realtimeflightsportlet_tab=${volo[1]}&_3_WAR_realtimeflightsportlet_searchType=completeSmall`;
const dentroVoli = () => { const b = (v, i, t) => `<button type="button" data-volo="${v}" data-i="${i}" aria-pressed="${volo[i] === v}">${t}</button>`; return `<strong>✈ ${L('Voli in tempo reale')}</strong><p>${L('Orari, compagnie, terminal e ritardi di ogni volo, sul sito ufficiale dell’aeroporto.')}</p><div class="filtri">${AEREI.map(x => b(x[1], 0, x[0])).join('')}${b('departure', 1, L('Partenze'))}${b('arrival', 1, L('Arrivi'))}</div><a target="_blank" rel="noopener" href="${esc(tabellone())}">${L('Voli in tempo reale')}: ${volo[0] === 'fco' ? 'Fiumicino' : 'Ciampino'}, ${L(volo[1] === 'arrival' ? 'Arrivi' : 'Partenze')} ↗</a>${compagnie()}`; };
const voli = (...l) => { const a = AEREI.filter(x => !l.length || l.some(p => dist(p[2], p[3], x[2], x[3]) < x[4])); if (!a.length) return ''; if (l.length) volo = [a[0][1], dist(l[0][2], l[0][3], a[0][2], a[0][3]) < a[0][4] ? 'arrival' : 'departure']; return `<div class="tx vo">${dentroVoli()}</div>`; };
document.addEventListener('click', e => { const b = e.target.closest('[data-volo],[data-ter]'); if (!b) return; if (b.dataset.ter) ter = +b.dataset.ter; else volo[b.dataset.i] = b.dataset.volo; document.querySelectorAll('.vo').forEach(x => { x.innerHTML = dentroVoli(); }); });
// filtri: mezzi da usare e ordine dei risultati, ricordati sul telefono
let modi = [0, 1, 2, 3], ordina = 'Consigliato';
const maiu = t => t[0].toUpperCase() + t.slice(1);
function filtri() {
  const b = (d, on, t) => `<button type="button" ${d} aria-pressed="${on}">${esc(maiu(t))}</button>`;
  $('filtri').innerHTML = `<summary>${L('Filtri')}${modi.length < 4 || ordina !== 'Consigliato' ? ' •' : ''}</summary><div class="filtri">${[[3, L('Autobus')], [2, L('Treni')], [1, 'Metro'], [0, 'Tram']].map(([m, t]) => b(`data-m="${m}"`, modi.includes(m), t)).join('')}</div><div class="filtri">${['Consigliato', 'viaggio più breve', 'meno cambi', 'cammini meno', 'più economico'].map(o => b(`data-o="${o}"`, o === ordina, L(o))).join('')}</div>`;
}
$('filtri').addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b) return;
  if (b.dataset.o) ordina = b.dataset.o; else { const m = +b.dataset.m, n = modi.includes(m) ? modi.filter(x => x !== m) : [...modi, m]; if (!n.length) return; modi = n; }
  filtri(); if (scelta.da && scelta.a) cerca();
});
// senza una ricerca il disegno mostra tutti i mezzi
const riposo = () => { mezzi([['metro', colore({ bus: 1, ente: 'Atac', tipo: 1, n: 'MEA' }), 'Metro'], ['tram', '', 'Tram'], ['metromare', '', 'Metromare'], ['treno', '', 'Trenitalia'], ['leonardo', '', 'Leonardo Express'], ['cotral', '', 'Cotral'], ['atac', '', 'ATAC'], ['astral', '', 'Astral'], ['navetta', '', 'Fiumicino'], ['taxi', '', 'Taxi'], ['uber', '', 'NCC, Uber'], ['piedi', '', L('a piedi')]]); scenari(SCENE.Tutte); };
// azzera: svuota partenza, destinazione, filtri e risultati e rimette giorno e ora di adesso
$('azzera').addEventListener('click', () => {
  id++; scelta = { da: null, a: null }; trovati = []; $('da').value = $('a').value = ''; $('ris').innerHTML = '';
  modi = [0, 1, 2, 3]; ordina = 'Consigliato'; filtri(); $('m-p').click();
  $('g').value = oggiG(); $('o').value = hm(adesso()); riposo(); scrollTo(0, 0);
});
let scioperi = null;
const data = g => { const [y, m, d] = g.split('-').map(Number); return new Date(y, m - 1, d).toLocaleDateString(LOC, { weekday: 'short', day: 'numeric', month: 'long' }); };
function avvisoScioperi(g) {
  const fra = (a, b) => (new Date(a) - new Date(b)) / 864e5, e = (scioperi?.elenco || []).filter(x => x.al >= g && fra(x.dal, g) <= 30); if (!e.length) return '';
  return `<details class="sci"${e.some(x => x.dal <= g) ? ' open' : ''}><summary>⚠ ${L('Sciopero')}: ${data(e[0].dal)}</summary><ul>${e.map(x => `<li><strong>${data(x.dal)}${x.al !== x.dal ? ' – ' + data(x.al) : ''}</strong>, ${x.ore}<br>${L(x.chi === 'treni' ? 'Treni' : 'Bus e metro')}${x.aziende ? ' (' + x.aziende + ')' : ''}${x.stato === 'possibile' ? ', ' + L('possibile, da confermare') : ''}${x.fasce ? '<br>' + L('Fasce garantite: {x}', { x: x.fasce }) : ''}</li>`).join('')}</ul><p>${L('Controlla prima di partire.')} <a target="_blank" rel="noopener" href="${scioperi.fonte}">scioperi.mit.gov.it</a></p></details>`;
}
function scegli(k, l) { scelta[k] = l; $(k).value = l[0]; }
function carta(v, titolo, i) {
  const strip = v.tratti.map(t => t.bus || t.nav ? `<span class="t" style="--ente:${colore(t)}">${esc(linea(t))}</span>` : t.taxi ? '<span class="t" style="--ente:#f4d548;--testo:#24121a">Taxi</span>' : t.min > 1 ? `<span class="pi">${L('a piedi')} ${minuti(t.min)}</span>` : '').join('');
  const fasi = v.tratti.map((t, k) => t.nav
    ? `<li style="--ente:${colore(t)}"><time>${hm(t.p)}</time><div>${k ? 'Fiumicino aeroporto, terminal' : esc(scelta.da[0])}<br><span class="t">${linea(t)}</span><small>${L('Attesa fino a {n} min', { n: t.ogni })}, ${k && /Cargo City/.test(scelta.a[0]) ? L('tragitto oltre 15 min, passando dall’Hilton') : L('tragitto circa {n} min', { n: t.via })}</small></div></li>` : t.bus
    ? `<li style="--ente:${colore(t)}"><time>${hm(t.p)}</time><div>${nome(t.da)}<br><span class="t">${esc(linea(t))}</span><small>${esc(dett(t))}, ${dur(t.r - t.p)}. ${L('Scendi alle {o}, fermata {x}', { o: hm(t.r), x: nome(t.a) })}</small>${t.via?.length ? `<details class="via"><summary>${L('Fermate intermedie: {n}', { n: t.via.length })}</summary><ul>${t.via.map(f => `<li><time>${hm(f[1])}</time> ${nome(f[0])}</li>`).join('')}</ul></details>` : ''}</div></li>`
    : t.taxi ? `<li style="--ente:#d9b400"><time>${hm(k ? v.arriva - t.min : v.parte)}</time><div>${k ? '' : esc(scelta.da[0]) + '<br>'}<span class="t" style="--ente:#f4d548;--testo:#24121a">Taxi</span> ${km(t.km)}, ${minuti(t.min)}<small>→ ${t.fine ? esc(t.a) : nome(t.a)}</small>${taxi(t.q0, t.q1, 'Qui i mezzi pubblici non arrivano: completa il viaggio in taxi.')}</div></li>`
    : t.min > 0 ? `<li class="f"><span></span><div>${L('A piedi circa {n} min fino a {x}', { n: t.min, x: t.fine ? esc(t.a) : nome(t.a) })}${t.min >= 15 && t.q0 ? taxi(t.q0, t.q1, 'A piedi è lontano: puoi prendere un taxi.') : ''}</div></li>` : '').join('');
  return `<article class="p" data-i="${i}"><h3>${titolo}</h3><div class="or"><b dir="ltr">${hm(v.parte)} – ${hm(v.arriva)}</b><span>${dur(v.durata)}, ${v.cambi === 0 ? L('nessun cambio') : LINGUA === 'it' && v.cambi === 1 ? '1 cambio' : L('{n} cambi', { n: v.cambi })}</span></div><div class="ln">${strip}</div>${prezzi(v)}<details class="fo"${i ? '' : ' open'}><summary>${L('Fermate e orari')}</summary><ol class="fasi">${fasi}<li><time>${hm(v.arriva)}</time><div>${esc(scelta.a[0])}</div></li></ol></details></article>`;
}
const attesa = () => `<p class="stato">${L('Caricamento…')}</p>`;
const avviso = t => `<p class="avv">${t}</p>`;

async function cerca(ev) {
  ev?.preventDefault(); const R = $('ris');
  for (const k of ['da', 'a']) if (!scelta[k] || $(k).value !== scelta[k][0]) scelta[k] = $(k).value.trim() ? trova($(k).value)[0] || null : null;
  if (!scelta.da || !scelta.a) { R.innerHTML = avviso(L('Scegli un luogo dall’elenco che appare mentre scrivi.')); return; }
  $('da').value = scelta.da[0]; $('a').value = scelta.a[0];
  if (scelta.da[0] === scelta.a[0]) { R.innerHTML = avviso(L('Partenza e destinazione coincidono.')); return; }
  const g = $('g').value, [h, m] = $('o').value.split(':').map(Number);
  if (!giorni.includes(g)) { R.innerHTML = avviso(L('Orari disponibili fino al {d}.', { d: lungo(giorni.at(-1)) })); return; }
  R.innerHTML = attesa();
  // dopo la mezzanotte valgono ancora le corse notturne del giorno prima
  let min = h * 60 + m, gg = g; const ieri = giorni[giorni.indexOf(g) - 1]; if (h < 3 && ieri) { gg = ieri; min += 1440; }
  // navette di Fiumicino: passano a frequenza, quindi si aggiunge una stima di attesa e tragitto
  const nav = (l, o) => { if (!l[4]) return null; const n = Math.floor(o / 60) % 24, ogni = l[4] === 'Airport Line' || (n >= 1 && n < 5) ? 15 : 7; return { nav: l[4], ogni, via: 15, stima: ogni + 15 }; };
  if (scelta.da[4] || scelta.a[4]) if (scelta.da[2] === scelta.a[2]) {
    // stessa zona dell'aeroporto: una navetta, oppure due con il cambio al Parcheggio Terminal Scoperto
    const n = [nav(scelta.da, min), nav(scelta.a, min)].filter(Boolean), l = n.filter((x, i) => !n.slice(0, i).some(y => y.nav === x.nav)); testata(l); scenari(['fiumicino']);
    R.innerHTML = l.map(x => `<article class="p"><h3>${x.nav}</h3><div class="or"><b>${L('ogni {n} min', { n: x.ogni })}</b><span>${L('gratis')}</span></div></article>`).join('') + (l.length > 1 ? avviso(L('Cambia navetta al Parcheggio Terminal Scoperto.')) : l[0].nav === 'Airport Line' && n.length < 2 ? avviso(L('Devi andare ai Terminal partenze? Al Parcheggio Terminal Scoperto puoi passare alla Linea Parking.')) : ''); return; }
  const n1 = nav(scelta.da, min), n2 = nav(scelta.a, min), piu = verso === 'partenza' ? (n1?.stima || 0) : -(n2?.stima || 0);
  const mio = id + 1, x = await chiedi({ giorno: gg, da: scelta.da, a: scelta.a, min: min + piu, verso, modi }); if (id !== mio) return;
  if (x.errore) { R.innerHTML = avviso(L('Non riesco a leggere gli orari. Controlla la connessione e riprova.')); return; }
  const l = x.percorsi, prezzo = v => costo(v).reduce((n, y) => n + (y[1] ?? 50), 0);
  for (const v of l) {
    const a = nav(scelta.da, v.parte), b = nav(scelta.a, v.arriva);
    if (a) { v.tratti.unshift({ ...a, p: v.parte - a.stima }); v.parte -= a.stima; } if (b) { v.tratti.push({ ...b, p: v.arriva }); v.arriva += b.stima; }
    v.durata = v.arriva - v.parte; v.cambi += (a ? 1 : 0) + (b ? 1 : 0);
  }
  const chiave = { 'viaggio più breve': v => v.durata, 'meno cambi': v => v.cambi * 1e4 + v.durata, 'cammini meno': v => v.piedi * 1e4 + v.durata, 'più economico': v => prezzo(v) * 1e4 + v.durata }[ordina]; if (chiave) l.sort((p, q) => chiave(p) - chiave(q));
  trovati = l; testata(l[0]?.tratti || []); scenePercorso(l[0]?.tratti || []);
  const nota = l.length ? '' : avviso(L('Nessun collegamento trovato. Prova un altro orario o una fermata vicina.'));
  const vicino = x.metri <= 2500 ? `<article class="p"><h3>${L('a piedi')}</h3><div class="or"><b>${minuti(Math.max(1, Math.round(x.metri / 75)))}</b><span>${(x.metri / 1000).toLocaleString(LOC, { maximumFractionDigits: 1 })} km</span></div></article>` : '';
  const t = motivi(l); if (chiave && l.length) t[0] = L(ordina)[0].toUpperCase() + L(ordina).slice(1); R.innerHTML = avvisoScioperi(g) + voli(scelta.da, scelta.a) + nota + (l.length ? '' : taxi([scelta.da[2], scelta.da[3]], [scelta.a[2], scelta.a[3]], 'Qui i mezzi pubblici non arrivano: completa il viaggio in taxi.')) + vicino + l.map((v, i) => carta(v, t[i], i)).join('') + `<p class="stato" style="font-size:14px">${L('Orari e prezzi sono indicativi: non siamo responsabili di errori di alcun genere.')}</p>`;
  const u = [[scelta.da, scelta.a], ...(mem.get('recenti') || []).filter(r => !(r[0][0] === scelta.da[0] && r[1][0] === scelta.a[0]))].slice(0, 4); mem.set('recenti', u);
}
const lungo = g => { const [y, m, d] = g.split('-').map(Number); return new Date(y, m - 1, d).toLocaleDateString(LOC, { day: 'numeric', month: 'long', year: 'numeric' }); };

function trova(q) {
  const t = norm(q).split(' ').filter(Boolean); if (!t.length) return luoghi.filter(l => l[1] === 'Centri').slice(0, 8);
  const v = []; for (const l of luoghi) { const n = l.n; if (t.every(w => n.includes(w))) v.push([(l[1] === 'Centri' ? -100 : l[1] === 'Astral' ? -8 : 0) + (n.startsWith(t[0]) ? -20 : 0) + (t.every(w => (' ' + n).includes(' ' + w)) ? -15 : 0) + n.length / 10, l]); }
  return v.sort((a, b) => a[0] - b[0]).slice(0, 8).map(x => x[1]);
}
for (const k of ['da', 'a', 'vq']) {
  const I = $(k), U = $('s-' + k); let on = -1, voci = [];
  const chiudi = () => { U.hidden = true; I.setAttribute('aria-expanded', 'false'); on = -1; };
  const prendi = l => { scelta[k] = l; I.value = l[0]; chiudi(); if (k === 'vq') vicini(); };
  const mostra = () => {
    const rec = I.value && scelta[k]?.[0] !== I.value ? [] : [...new Map((mem.get('recenti') || []).flat().map(l => [l[0], l])).values()].slice(0, 4);
    const base = trova(scelta[k]?.[0] === I.value ? '' : I.value); voci = [...rec, ...base.filter(l => !rec.some(r => r[0] === l[0]))].slice(0, 9);
    U.innerHTML = voci.map((l, i) => `<li role="option"><button type="button" tabindex="-1" data-i="${i}">${esc(l[0])}<small>${l[1] === 'Centri' ? L('Luogo principale') : l[1] === 'Treno' ? L('Stazione') : L('Fermata') + (l[1] === 'Mappa' ? '' : ' ' + l[1])}</small></button></li>`).join('') || '<li style="padding:10px">' + L('Nessun luogo trovato') + '</li>';
    U.hidden = false; I.setAttribute('aria-expanded', 'true'); on = -1;
  };
  I.addEventListener('focus', () => { I.select(); mostra(); }); I.addEventListener('input', mostra);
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
document.querySelector('nav').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; document.querySelectorAll('nav button').forEach(x => x === b ? x.setAttribute('aria-current', 'page') : x.removeAttribute('aria-current')); apri(b.dataset.v); });
for (const k of ['g', 'o']) $(k).addEventListener('input', luce);
$('canc').addEventListener('click', e => { mem.set('recenti', []); e.target.textContent = L('Ricerche cancellate'); });
function apri(x) {
  for (const v of ['percorso', 'vicino', 'linee', 'navette', 'info']) $('v-' + v).hidden = v !== x;
  scrollTo(0, 0);
  if (x === 'navette') testata([{ nav: 'Linea Parking' }]), scenari(['fiumicino']); else if (x === 'percorso' && scelta.da && scelta.a) testata(trovati[0]?.tratti || []), scenePercorso(trovati[0]?.tratti || []); else if (x === 'percorso') riposo();
  if (x === 'vicino') vicini(); if (x === 'linee') caricaLinee();
}
const oggiG = () => { const o = iso(new Date()); return giorni.includes(o) ? o : giorni[0]; }, adesso = () => { const d = new Date(); return d.getHours() * 60 + d.getMinutes(); };
const posizione = (k, fatto, errore) => { const no = () => errore(L('Posizione non disponibile. Consenti l’accesso alla posizione oppure scrivi il paese o la fermata.')); if (!navigator.geolocation) return no(); navigator.geolocation.getCurrentPosition(p => { scelta[k] = [L('La mia posizione'), 'Centri', p.coords.latitude, p.coords.longitude]; $(k).value = scelta[k][0]; fatto(); }, no, { enableHighAccuracy: true, timeout: 10000, maximumAge: 60000 }); };
$('gps').addEventListener('click', () => posizione('da', () => scelta.a && cerca(), t => { $('ris').innerHTML = avviso(t); }));
$('gps2').addEventListener('click', () => posizione('vq', vicini, t => { $('vr').innerHTML = avviso(t); }));
async function vicini() {
  if (!scelta.vq) { scelta.vq = scelta.da || luoghi[0]; $('vq').value = scelta.vq[0]; }
  const R = $('vr'); R.innerHTML = attesa();
  scenari([luogoScena(scelta.vq[2], scelta.vq[3])]); const x = await chiedi({ giorno: oggiG(), cosa: 'vicino', da: scelta.vq, min: adesso() }); if (x.errore) { R.innerHTML = avviso(L('Non riesco a leggere gli orari. Controlla la connessione e riprova.')); return; }
  const l = x.dati.map(v => ({ ...v, ...scomponi(v.nome, v.tipo) })); if (!l.length) { testata([]); R.innerHTML = avviso(L('Nessuna partenza entro circa 1 km nel resto della giornata.')); return; }
  testata([...new Map(l.map(t => [quale(t) + colore(t), { ...t, bus: 1 }])).values()].slice(0, 4));
  R.innerHTML = l.map((t, i) => `${i === 0 ? '<h3 style="margin:14px 0 8px">' + L('La linea più vicina') + '</h3>' : i === 1 ? '<h3 style="margin:22px 0 8px">' + L('Altre linee entro 1 km') + '</h3>' : ''}<button type="button" class="riga" data-l="${esc(t.nome)}"><span class="t" style="--ente:${colore(t)}">${esc(linea(t))}</span><strong>→ ${nome(t.verso)}</strong><small>${nome(t.fermata)}, ${L('a piedi')} ${minuti(t.piedi)}</small><span class="ore">${t.ore.map(hm).join('&ensp;')}</span></button>`).join('');
}
$('vr').addEventListener('click', e => { const b = e.target.closest('[data-l]'); if (b) mostraLinea(b.dataset.l, 'vicino'); });
const ROMA = t => !['Astral', 'Cotral', 'Trenitalia'].includes(t.ente);
const GRUPPI = { Tutte: () => 1, Astral: t => t.ente === 'Astral', Cotral: t => t.ente === 'Cotral', ATAC: t => t.ente === 'Atac', Metro: t => t.tipo === 1, Tram: t => t.tipo === 0, Treni: t => t.tipo === 2, 'Altri bus di Roma': t => ROMA(t) && t.ente !== 'Atac' };
const pulsanti = () => { $('lf').innerHTML = Object.keys(GRUPPI).map(k => `<button type="button" data-k="${k}" aria-pressed="${k === filtro}">${L(k)}</button>`).join(''); };
$('lf').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; filtro = b.dataset.k; pulsanti(); disegnaLinee(); });
// i mezzi del gruppo scelto compaiono anche nel disegno in alto
const vetrina = () => { const m = (ente, tipo, n) => ({ bus: 1, ente, tipo, n, area: '' }); testata({ Tutte: [m('Astral', 3, '1'), m('Cotral', 3, '1'), m('Atac', 3, '1'), m('Trenitalia', 2, 'Treno'), m('Atac', 1, 'MEA')], Astral: [m('Astral', 3, '1')], Cotral: [m('Cotral', 3, '1'), m('Cotral', 2, 'Metromare')], ATAC: [m('Atac', 3, '1'), m('Atac', 0, '8'), m('Atac', 1, 'MEA')], Metro: [m('Atac', 1, 'MEA'), m('Atac', 1, 'MEB'), m('Atac', 1, 'MEC')], Tram: [m('Atac', 0, '8')], Treni: [m('Trenitalia', 2, 'Treno'), m('Trenitalia', 2, 'Leonardo Express')], 'Altri bus di Roma': [m('TROIANI', 3, '1')] }[filtro]); scenari(SCENE[filtro]); };
$('lq').addEventListener('input', disegnaLinee);
async function caricaLinee() {
  if (elenco.length) return vetrina(); $('lr').innerHTML = attesa();
  const g = giorni.find(x => { const [y, m, d] = x.split('-').map(Number), w = new Date(y, m - 1, d).getDay(); return x >= oggiG() && w > 0 && w < 6; }) || oggiG();
  const tutte = new Map(); for (const k of [...new Set([oggiG(), g])]) { const x = await chiedi({ giorno: k, cosa: 'linee' }); if (x.errore) { $('lr').innerHTML = avviso(L('Non riesco a leggere gli orari. Controlla la connessione e riprova.')); return; } for (const v of x.dati) if (!tutte.has(v.nome)) tutte.set(v.nome, { ...v, ...scomponi(v.nome, v.tipo), g: k }); }
  elenco = [...tutte.values()].map(t => ({ ...t, q: norm([linea(t), gestore(t), t.area].join(' ')) })).sort((a, b) => (a.ente !== 'Astral') - (b.ente !== 'Astral') || (a.ente !== 'Cotral') - (b.ente !== 'Cotral') || (ROMA(a) && ROMA(b) ? (a.tipo === 3) - (b.tipo === 3) || (a.ente !== 'Atac') - (b.ente !== 'Atac') : 0) || (a.area || '').localeCompare(b.area || '') || a.n.localeCompare(b.n, 'it', { numeric: true })); disegnaLinee();
}
function disegnaLinee() {
  vetrina();
  const q = norm($('lq').value).split(' ').filter(Boolean), l = elenco.filter(t => GRUPPI[filtro](t) && q.every(w => (' ' + t.q).includes(' ' + w)));
  $('lr').innerHTML = `<p class="stato" style="padding:14px 0 6px">${L('Linee: {n}', { n: l.length })}</p>` + l.slice(0, 80).map(t => `<button type="button" class="riga" data-l="${esc(t.nome)}"><span class="t" style="--ente:${colore(t)}">${esc(linea(t))}</span><strong>${esc(['Cotral', 'Trenitalia'].includes(t.ente) ? t.area : gestore(t))}</strong></button>`).join('') + (l.length > 80 ? `<p class="stato">${L('Scrivi un numero o un paese per vedere le altre.')}</p>` : '');
}
$('lr').addEventListener('click', e => { const b = e.target.closest('[data-l]'); if (b) mostraLinea(b.dataset.l, 'linee'); });
async function mostraLinea(n, da) {
  document.querySelectorAll('nav button').forEach(x => x.dataset.v === 'linee' ? x.setAttribute('aria-current', 'page') : x.removeAttribute('aria-current')); apri('linee');
  const U = $('l-una'); $('l-elenco').hidden = true; U.hidden = false; U.innerHTML = attesa();
  const t0 = elenco.find(t => t.nome === n), prove = [...new Set([oggiG(), t0?.g, ...giorni.filter(g => g >= oggiG())])].filter(Boolean); let v = [], g;
  for (g of prove) { v = (await chiedi({ giorno: g, cosa: 'linea', nome: n })).dati || []; if (v.length) break; }
  const t = { ...scomponi(n, t0?.tipo ?? 3), bus: 1 }; if (!v.length) { U.innerHTML = avviso(L('Non riesco a leggere gli orari. Controlla la connessione e riprova.')); return; }
  testata([t]); { const p = v[0].punti; scenari([p[0], p[p.length >> 1], p.at(-1)].map(x => luogoScena(...x))); } let i = 0, c = 0; const ora = g === iso(new Date()) ? adesso() : 0, prossima = () => { c = Math.max(0, v[i].corse.findIndex(x => x[0] >= ora)); }; prossima();
  U.innerHTML = `<button type="button" id="ind" style="font-weight:700;color:var(--uva);padding:0">${L('Torna indietro')}</button><h2 style="margin-top:6px"><span class="t" style="--ente:${colore(t)};font-size:22px;padding:5px 12px">${esc(linea(t))}</span></h2><p style="margin-top:8px">${esc(dett(t))}. ${L('Orari del {d}', { d: lungo(g) })}</p><p style="margin-top:6px;color:var(--soft)">${L('Tocca una fermata per sceglierla come partenza o destinazione.')}</p><div class="due"><div><label for="lv">${L('Percorso')}</label><select id="lv">${v.map((x, k) => `<option value="${k}">${nome(x.fermate[0])} → ${nome(x.fermate.at(-1))} (${L('Fermate: {n}', { n: x.fermate.length })})</option>`).join('')}</select></div><div><label for="lc">${L('Corsa in partenza alle')}</label><select id="lc"></select></div></div><ol class="ferm" id="lfm" style="--ente:${colore(t)}"></ol>`;
  const corse = () => { $('lc').innerHTML = v[i].corse.map((x, k) => `<option value="${k}"${k === c ? ' selected' : ''}>${hm(x[0])}</option>`).join(''); fm(); }, fm = () => { $('lfm').innerHTML = v[i].fermate.map((f, k) => `<li><time>${hm(v[i].corse[c][k])}</time><div><button type="button" class="fs" data-f="${k}" aria-expanded="false">${nome(f)}</button></div></li>`).join(''); };
  corse(); $('lv').onchange = e => { i = +e.target.value; prossima(); corse(); }; $('lc').onchange = e => { c = +e.target.value; fm(); };
  $('lfm').onclick = e => {
    const q = e.target.closest('[data-q]'), b = e.target.closest('[data-f]'), box = $('lfm').querySelector('.qui');
    if (q) { const k = +box.dataset.k, x = v[i].punti[k]; scegli(q.dataset.q, [testo(v[i].fermate[k]), 'Mappa', x[0], x[1]]); q.textContent = '✓ ' + q.textContent; return; }
    if (!b) return; const gia = b.nextElementSibling === box && box; box?.previousElementSibling.setAttribute('aria-expanded', 'false'); box?.remove(); if (gia) return;
    b.setAttribute('aria-expanded', 'true'); b.insertAdjacentHTML('afterend', `<div class="qui" data-k="${b.dataset.f}"><button type="button" data-q="da">${L('Parto da qui')}</button><button type="button" data-q="a">${L('Arrivo qui')}</button></div>`);
  };
  $('ind').onclick = () => { U.hidden = true; $('l-elenco').hidden = false; if (da === 'vicino') document.querySelector('nav [data-v=vicino]').click(); else { disegnaLinee(); scrollTo(0, 0); } };
}
$('ris').addEventListener('toggle', e => { if (e.target.classList?.contains('fo') && e.target.open) { const i = e.target.closest('.p').dataset.i; if (trovati[i]) testata(trovati[i].tratti), scenePercorso(trovati[i].tratti); } }, true);
// tasto indietro di Android: chiude la linea aperta, poi torna a Percorso, poi esce
window.Capacitor?.Plugins?.App?.addListener?.('backButton', () => { if ($('mappa').open) $('mappa').close(); else if (!$('l-una').hidden && !$('v-linee').hidden) $('ind')?.click(); else if ($('v-percorso').hidden) document.querySelector('nav [data-v=percorso]').click(); else window.Capacitor.Plugins.App.exitApp(); });

// mappa da toccare, disegnata con le fermate e le linee: funziona senza rete e senza servizi esterni
{
  const D = $('mappa'), T = $('tela'), X = T.getContext('2d'); let dati = null, z = 0, cx = 0, cy = 0, W = 0, H = 0, passo = 'da', punti = [], att = false; const sel = { da: null, a: null };
  const mx = lon => (lon + 180) / 360, my = lat => { const s = Math.sin(lat * Math.PI / 180); return .5 - Math.log((1 + s) / (1 - s)) / (4 * Math.PI); };
  const sx = x => (x - cx) * z + W / 2, sy = y => (y - cy) * z + H / 2, KM = 1 / 40075 / Math.cos(41.8 * Math.PI / 180);
  const dopo = () => { if (!att) { att = true; requestAnimationFrame(() => { att = false; disegna(); }); } };
  const scritta = (t, x, y, f, c) => { X.font = f; X.lineWidth = 4; X.strokeStyle = '#fffffff0'; X.lineJoin = 'round'; X.strokeText(t, x, y); X.fillStyle = c; X.fillText(t, x, y); };
  function disegna() {
    const d = devicePixelRatio || 1; W = T.clientWidth; H = T.clientHeight; if (!W) return; if (T.width !== Math.round(W * d) || T.height !== Math.round(H * d)) { T.width = Math.round(W * d); T.height = Math.round(H * d); }
    X.setTransform(d, 0, 0, d, 0, 0); X.fillStyle = '#eef1e6'; X.fillRect(0, 0, W, H); if (!dati) return;
    const km = z * KM, x0 = cx - W / 2 / z, x1 = cx + W / 2 / z, y0 = cy - H / 2 / z, y1 = cy + H / 2 / z, B = dati.bus;
    X.beginPath(); for (let i = 0; i < B.length; i += 4) { if (Math.max(B[i], B[i + 2]) < x0 || Math.min(B[i], B[i + 2]) > x1 || Math.max(B[i + 1], B[i + 3]) < y0 || Math.min(B[i + 1], B[i + 3]) > y1) continue; X.moveTo(sx(B[i]), sy(B[i + 1])); X.lineTo(sx(B[i + 2]), sy(B[i + 3])); }
    X.lineCap = X.lineJoin = 'round'; if (km > 14) { X.strokeStyle = '#c9c6b4'; X.lineWidth = km > 60 ? 7 : 4; X.stroke(); X.strokeStyle = '#fff'; X.lineWidth = km > 60 ? 5 : 2.5; X.stroke(); } else { X.strokeStyle = '#c4c2ae'; X.lineWidth = 1; X.stroke(); }
    for (const [c, l, p] of dati.ferro) { X.beginPath(); for (let i = 0; i < p.length; i += 2) X[i ? 'lineTo' : 'moveTo'](sx(p[i]), sy(p[i + 1])); X.strokeStyle = c; X.lineWidth = l; X.stroke(); }
    punti = []; const occ = [], libero = (x, y, w) => { if (occ.some(o => Math.abs(o[0] - x) < (o[2] + w) / 2 && Math.abs(o[1] - y) < 16)) return false; occ.push([x, y, w]); return true; };
    X.textAlign = 'center'; X.textBaseline = 'alphabetic';
    for (const p of dati.punti) {
      if (p.x < x0 || p.x > x1 || p.y < y0 || p.y > y1) continue; const ferro = p.t < 3; if (!ferro && km < 22) continue; if (p.t === 0 && km < 22) continue;
      const x = sx(p.x), y = sy(p.y), r = p.t === 1 || p.t === 2 ? 5.5 : km > 60 ? 5 : 3; X.beginPath(); X.arc(x, y, r, 0, 7); X.fillStyle = '#fff'; X.fill(); X.lineWidth = 2.5; X.strokeStyle = p.c; X.stroke(); p.sx = x; p.sy = y; punti.push(p);
    }
    for (const c of dati.centri) { if (c.x < x0 || c.x > x1 || c.y < y0 || c.y > y1) continue; const x = sx(c.x), y = sy(c.y); if (libero(x, y - 10, c.b.length * 8 + 10)) { X.beginPath(); X.arc(x, y, 4, 0, 7); X.fillStyle = '#7a1535'; X.fill(); scritta(c.b, x, y - 9, '700 14px Archivo, sans-serif', '#56091f'); } c.sx = x; c.sy = y; punti.push(c); }
    if (km > 26) for (const p of [...punti].sort((a, b) => (a.t ?? 9) % 3 - (b.t ?? 9) % 3)) { if (p.b || (p.t === 3 && km < 95)) continue; const n = testo(p.n); if (libero(p.sx, p.sy - 10, n.length * 6.5)) scritta(n, p.sx, p.sy - 9, '600 12px Archivo, sans-serif', '#24121a'); }
    for (const [k, c, l] of [['da', '#0b7a3b', 'A'], ['a', '#c8202f', 'B']]) { const s = sel[k]; if (!s) continue; const x = sx(mx(s[3])), y = sy(my(s[2])); X.beginPath(); X.moveTo(x, y); X.bezierCurveTo(x - 6, y - 12, x - 16, y - 18, x - 16, y - 30); X.arc(x, y - 30, 16, Math.PI, 0); X.bezierCurveTo(x + 16, y - 18, x + 6, y - 12, x, y); X.fillStyle = c; X.fill(); X.lineWidth = 2; X.strokeStyle = '#fff'; X.stroke(); X.fillStyle = '#fff'; X.font = '800 17px Archivo, sans-serif'; X.fillText(l, x, y - 24); }
  }
  const stato = () => { $('m-t').textContent = L(passo === 'da' ? 'Tocca la partenza' : 'Tocca la destinazione'); $('m-da').setAttribute('aria-pressed', passo === 'da'); $('m-aa').setAttribute('aria-pressed', passo === 'a'); $('m-da').lastElementChild.textContent = sel.da?.[0] || '…'; $('m-aa').lastElementChild.textContent = sel.a?.[0] || '…'; $('m-ok').disabled = !(sel.da && sel.a); dopo(); };
  const zoom = (f, x = W / 2, y = H / 2) => { const n = Math.min(Math.max(z * f, 1.6 / KM), 700 / KM), wx = cx + (x - W / 2) / z, wy = cy + (y - H / 2) / z; cx = wx - (x - W / 2) / n; cy = wy - (y - H / 2) / n; z = n; dopo(); };
  function tocca(x, y) {
    let m = null, dm = 34; for (const p of punti) { const d = Math.hypot(p.sx - x, p.sy - y) - (p.b ? 6 : 0); if (d < dm) { dm = d; m = p; } }
    if (!m) { const km = z * KM; zoom(km < 22 ? Math.min(3, 26 / km) : 1.8, x, y); return; }
    sel[passo] = m.b ? m.l : [testo(m.n), 'Mappa', m.lat, m.lon]; if (passo === 'da') passo = 'a'; stato();
  }
  const dita = new Map(); let mosso = 0, molte = false;
  T.addEventListener('pointerdown', e => { T.setPointerCapture(e.pointerId); if (!dita.size) { mosso = 0; molte = false; } dita.set(e.pointerId, [e.offsetX, e.offsetY]); if (dita.size > 1) molte = true; });
  T.addEventListener('pointermove', e => {
    const p = dita.get(e.pointerId); if (!p) return; const q = [e.offsetX, e.offsetY], altro = [...dita].find(x => x[0] !== e.pointerId)?.[1]; mosso += Math.hypot(q[0] - p[0], q[1] - p[1]);
    if (altro) { const a = Math.hypot(p[0] - altro[0], p[1] - altro[1]), b = Math.hypot(q[0] - altro[0], q[1] - altro[1]); if (a > 8) zoom(b / a, (q[0] + altro[0]) / 2, (q[1] + altro[1]) / 2); cx -= (q[0] - p[0]) / 2 / z; cy -= (q[1] - p[1]) / 2 / z; } else { cx -= (q[0] - p[0]) / z; cy -= (q[1] - p[1]) / z; }
    dita.set(e.pointerId, q); dopo();
  });
  const su = e => { if (dita.delete(e.pointerId) && e.type === 'pointerup' && !dita.size && !molte && mosso < 9) tocca(e.offsetX, e.offsetY); };
  T.addEventListener('pointerup', su); T.addEventListener('pointercancel', su);
  T.addEventListener('wheel', e => { e.preventDefault(); zoom(Math.exp(-e.deltaY / 400), e.offsetX, e.offsetY); }, { passive: false });
  $('z-piu').onclick = () => zoom(1.7); $('z-meno').onclick = () => zoom(1 / 1.7); $('m-x').onclick = () => D.close();
  $('m-da').onclick = () => { passo = 'da'; stato(); }; $('m-aa').onclick = () => { passo = 'a'; stato(); };
  $('m-az').onclick = () => { sel.da = sel.a = null; passo = 'da'; stato(); };
  $('m-ok').onclick = () => { scegli('da', sel.da); scegli('a', sel.a); D.close(); cerca(); };
  new ResizeObserver(dopo).observe(T);
  $('apri-m').onclick = async () => {
    sel.da = sel.a = null; passo = 'da'; D.showModal(); stato(); W = T.clientWidth; H = T.clientHeight;
    if (!z) { z = W / 34 / KM; cx = mx(12.62); cy = my(41.77); }
    if (!dati) {
      $('m-t').textContent = L('Caricamento…'); const g = giorni.find(x => { const [y, m, d] = x.split('-').map(Number), w = new Date(y, m - 1, d).getDay(); return x >= oggiG() && w > 0 && w < 6; }) || oggiG();
      const r = await chiedi({ giorno: g, cosa: 'mappa' }); if (r.errore) { $('m-t').textContent = L('Non riesco a leggere gli orari. Controlla la connessione e riprova.'); return; }
      const m = r.dati, b = m.bus; const B = new Float64Array(b.length); for (let i = 0; i < b.length; i += 2) { B[i] = mx(b[i + 1]); B[i + 1] = my(b[i]); }
      const col = (n, t) => colore({ ...scomponi(n, t), bus: 1 }).split(';')[0], ferro = m.ferro.map(([n, t, p]) => { const q = []; for (let i = 0; i < p.length; i += 2) q.push(mx(p[i + 1]), my(p[i])); return [t === 2 ? '#5a6b62' : col(n, t), t === 1 ? 5 : t === 2 ? 3 : 2, q]; }).sort((a, b) => a[1] - b[1]);
      const cc = { Astral: '#0066cc', Cotral: '#003c71' };
      dati = { bus: B, ferro, punti: m.punti.map(p => ({ n: p[0], lat: p[1], lon: p[2], x: mx(p[2]), y: my(p[1]), t: p[3], c: p[3] < 3 ? '#24121a' : cc[p[4]] || '#822433' })), centri: luoghi.filter(l => l[1] === 'Centri' && !l[4]).map(l => ({ b: l[0].split(',')[0], l, x: mx(l[3]), y: my(l[2]) })) };
    }
    stato();
  };
}

// traduce i testi fissi della pagina e ridisegna quelli variabili
const fissi = [];
{ const salta = 'script,style,svg,option,#ris,#vr,#lr,#l-una,#lf,.sug,[translate=no]', w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); for (let n; (n = w.nextNode());) { const x = n.data.trim(); if (x && !n.parentElement.closest(salta)) fissi.push([v => { n.data = n.data.replace(n.data.trim(), v); }, x]); }
  for (const a of ['placeholder', 'aria-label']) document.querySelectorAll(`[${a}]`).forEach(e => fissi.push([v => e.setAttribute(a, v), e.getAttribute(a)])); }
function lingua() {
  document.documentElement.lang = LINGUA; document.documentElement.dir = LINGUA === 'ar' ? 'rtl' : 'ltr';
  for (const [f, x] of fissi) f(L(x)); $('voli').innerHTML = voli(); filtri(); $('compra-i').innerHTML = variano() + compra(Object.keys(COMPRA)); $('taxi-i').innerHTML = `<h3>${L('Chiama un taxi')}</h3><div class="tel">${telefoni([...TEL.castelli, ...TEL.roma])}</div><h3>${L('App consigliate')}</h3><div class="tel ap">${appTaxi()}</div><p>${L('Tra Fiumicino aeroporto e il centro di Roma, dentro le Mura Aureliane, il taxi ha una tariffa fissa: {p}.', { p: euro(55) })}</p>`; pulsanti(); ultima = '';
  if (giorni.length) $('per').textContent = L('Orari disponibili fino al {d}.', { d: lungo(giorni.at(-1)) });
}
$('lingua').innerHTML = Object.entries(LINGUE).map(([k, v]) => `<option value="${k}" lang="${k}">${v}</option>`).join(''); $('lingua').value = LINGUA;
$('lingua').addEventListener('change', e => { cambiaLingua(e.target.value); mem.set('lingua', LINGUA); lingua(); const x = document.querySelector('nav [aria-current]').dataset.v; if (!$('l-una').hidden) $('ind')?.click(); if (elenco.length) disegnaLinee(); if (scelta.da && scelta.a) cerca().then(() => { if (x !== 'percorso') apri(x); }); });

// orari piu' recenti: li pubblica ogni giorno il repository; senza rete restano quelli gia' scaricati o quelli dentro l'app
const REMOTO = window.ORARI_URL || 'https://sviluppoitaliadigitale.github.io/castelli-in-bus/';
async function scegliBase() {
  const locale = await fetch('dati/giorni.json').then(r => r.json()); let base = '';
  try { const r = await fetch(REMOTO + 'dati/giorni.json', { cache: 'no-cache', signal: AbortSignal.timeout(5000) }); if (r.ok) { const g = await r.json(); if (Array.isArray(g) && g.at(-1) > locale.at(-1)) { base = REMOTO; mem.set('base', base); } } }
  catch { if (mem.get('base') && !locale.includes(iso(new Date()))) base = mem.get('base'); }
  motore.postMessage({ base }); return base;
}
leggiMeteo(); setInterval(() => { if (!document.hidden) leggiMeteo(); }, 9e5);
(async () => {
  try {
    const B = await scegliBase(), leggi = async f => { const n = B + f; let c = null; try { c = B && await caches.open('orari'); } catch {} try { const r = await fetch(n, { cache: 'no-cache' }); if (!r.ok) throw 0; if (c) await c.put(n, r.clone()); return r.json(); } catch (e) { const v = c && await c.match(n); if (v) return v.json(); throw e; } };
    const [l, g] = await Promise.all([leggi('luoghi.json'), leggi('dati/giorni.json')]);
    scioperi = await leggi('scioperi.json').catch(() => null); luoghi = l; luoghi.forEach(x => { x.n = norm(x[0]); }); giorni = g;
    const d = new Date(), oggi = iso(d); $('g').min = giorni[0]; $('g').max = giorni.at(-1);
    $('g').value = giorni.includes(oggi) ? oggi : giorni[0]; $('o').value = hm(d.getHours() * 60 + d.getMinutes());
    lingua();
    $('da').value = $('a').value = $('ris').innerHTML = ''; riposo(); // si apre sempre vuota: le ricerche fatte restano solo nei suggerimenti
  } catch { $('ris').innerHTML = avviso(L('Non riesco a leggere gli orari. Controlla la connessione e riprova.')); }
})();
}
