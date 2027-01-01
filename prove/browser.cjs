/* Prova nel browser vero (Chromium, con Playwright gia' installato): node prove/browser.cjs cartella_del_sito [cartella_delle_immagini]
   Il sito e' una copia di www/ con i dati dentro; l'orologio e' fermo al 1° gennaio 2027, alle 10, e la rete verso l'esterno e' chiusa.
   Servono dati con almeno il 1° e il 4 gennaio 2027. */
const http = require('http'), fs = require('fs'), path = require('path'), { chromium } = require('playwright');
const [, , SITO, IMG] = process.argv, TIPI = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.css': 'text/css', '.svg': 'image/svg+xml', '.woff2': 'font/woff2' };
const esiti = [], vero = (c, t) => { esiti.push(!!c); console.log((c ? 'bene ' : 'MALE ') + t); };
const server = http.createServer((q, r) => { const f = path.join(SITO, decodeURIComponent(q.url.split('?')[0]).replace(/\/$/, '/index.html')); fs.readFile(f, (e, b) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': TIPI[path.extname(f)] || 'application/octet-stream' }); r.end(b); }); });
(async () => {
  await new Promise(r => server.listen(0, '127.0.0.1', r)); const U = `http://127.0.0.1:${server.address().port}/`, B = await chromium.launch();
  const giro = async (largo, alto) => {
    const C = await B.newContext({ viewport: { width: largo, height: alto }, deviceScaleFactor: 2, locale: 'it-IT', timezoneId: 'Europe/Rome' }), P = await C.newPage(), errori = []; P.on('pageerror', e => errori.push(e.message));
    await P.clock.install({ time: new Date('2027-01-01T10:00:00+01:00') }); await C.route(u => !u.href.startsWith(U) && !u.href.startsWith('blob:') && !u.href.startsWith('data:'), r => r.abort());
    const foto = async (n, su) => { if (su) await P.evaluate(x => { const e = document.querySelector(x); scrollTo(0, e.getBoundingClientRect().top + scrollY - 20); }, su); if (IMG) await P.screenshot({ path: path.join(IMG, `${largo}-${n}.png`) }); }, T = s => P.locator(s).innerText(), D = t => vero(t[0], `${largo}px ${t[1]}`);
    await P.goto(U); await P.waitForFunction(() => document.getElementById('g').value && !document.getElementById('ris').textContent);
    D([await P.inputValue('#g') === '2027-01-01', 'si apre sul giorno di oggi']);
    const scegli = async (k, scritto, nome) => { await P.fill('#' + k, scritto); const b = P.locator(`#s-${k} button`, { hasText: nome }).first(); await b.waitFor({ timeout: 20000 }); const t = await b.innerText(); if (k === 'da') await foto('elenco-' + scritto.replace(/\W+/g, '-')); await b.click(); await new Promise(r => setTimeout(r, 300)); return t; };   // l'elenco si chiude un attimo dopo la scelta
    const cerca = async () => { await P.click('#vai'); await finito(); }, finito = () => P.waitForFunction(() => { const r = document.getElementById('ris'); return r.textContent && !/^Caricamento/.test(r.textContent.trim()); }, null, { timeout: 40000 });
    const giorno = async g => { await P.fill('#g', g); await P.clock.runFor(700); await finito(); };
    // 1. festivo: la fermata di Genzano c'e', si sceglie e dice che non passa niente
    let t = await scegli('da', 'gramsci frasconi genzano', 'Frasconi'); D([/Nessuna corsa prevista per venerdì 1 gennaio 2027/.test(t), 'elenco, 1° gennaio, fermata di Genzano: ' + t.replace(/\n/g, ' | ')]);
    t = await scegli('a', 'roma termini', 'Roma Termini'); await cerca(); let r = await T('#ris');
    D([/Frasconi[^\n]*: ⊘ Nessuna corsa prevista per venerdì 1 gennaio 2027/.test(r), 'percorsi, 1° gennaio: lo stato della partenza e\' scritto']); D([!/Frasconi[^\n]*Orari non garantiti/.test(r), 'nessuna corsa non diventa «non garantito»']); await foto('percorsi-1-gennaio', '#ris');
    // 2. cambia il giorno: lo stato e i percorsi si rifanno da soli
    await giorno('2027-01-04'); r = await T('#ris'); D([/Corse previste per lunedì 4 gennaio 2027/.test(r) && !/venerdì 1 gennaio 2027/.test(r), 'lunedì 4 gennaio: stati e percorsi rifatti, niente del giorno di prima']);
    D([await P.locator('#ris article .sta').count() > 0, 'ogni percorso dice che le corse sono previste']); await foto('percorsi-4-gennaio', '#ris');
    // 3. giorno senza orari: niente percorsi, si dice chi e di quando
    await giorno('2027-01-25'); r = await T('#ris'); D([/Orari non garantiti per lunedì 25 gennaio 2027 – verifica con il gestore/.test(r) && /Fonte: Astral UdR 4, ultimo aggiornamento 1 gennaio 2027/.test(r), 'giorno non preparato: ' + r.slice(0, 260).replace(/\n/g, ' ')]);
    D([await P.locator('#ris article').count() === 0, 'giorno non preparato: nessun percorso']); await foto('percorsi-25-gennaio', '#ris'); await giorno('2027-01-01');
    // 4. orario finito (Toremar fino al 31 dicembre): le corse restano, ma non garantite
    t = await scegli('da', 'porto di piombino', 'Piombino'); D([/Orari non garantiti per venerdì 1 gennaio 2027 – verifica con il gestore/.test(t), 'elenco, orario finito: ' + t.replace(/\n/g, ' | ')]);
    await scegli('a', 'portoferraio elba', 'Isola d'); await P.fill('#o', '09:00'); await cerca(); r = await T('#ris'); if (process.env.MOSTRA) console.log(r.slice(0, 2500));
    D([/Orari non garantiti per venerdì 1 gennaio 2027/.test(r) && /Fonte: Toremar, ultimo aggiornamento/.test(r), 'percorsi con l\'orario finito: detto con fonte e data']); D([!/Corse previste per/.test(await P.locator('#ris article').first().innerText()), 'orario finito: mai «corse previste»']); await foto('orario-finito', '#ris');
    // 5. Ciampino e gli altri centri
    for (const [s, n] of [['ciampino aeroporto', 'Ciampino aeroporto'], ['ciampino stazione', 'Ciampino stazione'], ['genzano di roma', 'Genzano di Roma centro'], ['nemi', 'Nemi centro'], ['anagnina', 'Anagnina']]) { t = await scegli('da', s, n); D([/(Corse previste|Nessuna corsa prevista|Orari non garantiti) per/.test(t), `«${s}» si trova: ` + t.replace(/\n/g, ' | ')]); }
    // 6. mappa: tutte le fermate, con legenda a parole e stato della fermata toccata
    await P.click('#azzera'); await P.click('#apri-m'); await P.waitForFunction(() => /Tocca/.test(document.getElementById('m-t').textContent), null, { timeout: 40000 }); await P.clock.runFor(300);
    for (let i = 0; i < 3; i++) { await P.click('#z-piu'); await P.clock.runFor(100); } D([/Corse previste[\s\S]*Nessuna corsa prevista[\s\S]*Orari non garantiti/.test(await T('#m-leg')), 'mappa: legenda a parole']); await foto('mappa');
    const q = await P.locator('#tela').boundingBox(); let trovato = ''; for (let i = 0; i < 60 && !/Nessuna corsa/.test(trovato); i++) { await P.mouse.click(q.x + q.width * (.2 + .6 * ((i * 7) % 10) / 10), q.y + q.height * (.3 + .45 * Math.floor(i / 10) / 6)); await P.clock.runFor(60); trovato = await P.locator('#m-st').isVisible() ? await T('#m-st') : ''; }
    D([/: ⊘ Nessuna corsa prevista per venerdì 1 gennaio 2027/.test(trovato), 'mappa: fermata senza corse, toccata e scelta: ' + trovato]); await foto('mappa-toccata'); await P.click('#m-x');
    // 7. vicino e linee
    await P.click('nav [data-v=vicino]'); await P.fill('#vq', 'genzano di roma'); await P.locator('#s-vq button', { hasText: 'Genzano di Roma centro' }).first().click(); await P.waitForFunction(() => /Altre fermate entro 1 km/.test(document.getElementById('vr').textContent), null, { timeout: 30000 }); D([/Nessuna corsa prevista per venerdì 1 gennaio 2027/.test(await T('#vr')), 'vicino: ci sono anche le fermate senza corse, con lo stato']); await foto('vicino', '#vr h3:nth-of-type(3), #vr .riga:nth-last-of-type(6)');
    await P.click('nav [data-v=linee]'); await P.waitForSelector('#lr .riga', { timeout: 40000 }); await P.waitForFunction(() => document.querySelector('#lr .st')); await P.fill('#lq', 'genzano'); t = await T('#lr'); D([/Nessuna corsa prevista per venerdì 1 gennaio 2027/.test(t), 'linee: quelle che oggi non passano lo dicono']); await foto('linee', '#lr');
    await P.locator('#lr .riga', { hasText: 'Nessuna corsa' }).first().click(); await P.waitForSelector('#l-una h2', { timeout: 40000 }); t = await T('#l-una'); D([/Nessuna corsa prevista per venerdì 1/.test(t) && /Corse previste per/.test(t), 'pagina di una linea che oggi non passa: stato di oggi e del giorno mostrato']); await foto('linea', '#l-una');
    D([await P.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'niente esce di lato']); D([!errori.length, 'nessun errore nella pagina ' + errori.join(' | ')]); await C.close();
  };
  // telefono rimasto indietro: e' il 20 gennaio e gli orari arrivano al 4. E un centro rimasto con l'ultima posizione verificata
  const indietro = async () => {
    const C = await B.newContext({ viewport: { width: 375, height: 812 }, locale: 'it-IT', timezoneId: 'Europe/Rome' }), P = await C.newPage(); await P.clock.install({ time: new Date('2027-01-20T10:00:00+01:00') });
    await C.route(u => !u.href.startsWith(U) && !u.href.startsWith('blob:'), r => r.abort()); await C.route('**/dati/calendari.json', async r => { const x = await r.fetch(), j = await x.json(); j.centri = { 'Genzano di Roma centro': '2026-12-31' }; await r.fulfill({ json: j }); });
    await P.goto(U); await P.waitForFunction(() => document.getElementById('g').value && !document.getElementById('ris').textContent); vero(await P.inputValue('#g') === '2027-01-20', 'orari vecchi: il giorno proposto e\' quello vero');
    const scegli = async (k, t, n) => { await P.fill('#' + k, t); await P.locator(`#s-${k} button`, { hasText: n }).first().click({ timeout: 20000 }); await new Promise(r => setTimeout(r, 300)); }, fine = () => P.waitForFunction(() => { const r = document.getElementById('ris').textContent.trim(); return r && !/^Caricamento/.test(r); }, null, { timeout: 40000 });
    await scegli('da', 'genzano di roma', 'Genzano di Roma centro'); await scegli('a', 'roma termini', 'Roma Termini'); await P.click('#vai'); await fine(); vero(/^⚠ Orari non garantiti per mercoledì 20 gennaio 2027/.test((await P.innerText('#ris')).trim()) && !await P.locator('#ris article').count(), 'orari vecchi: nessun percorso di un altro giorno');
    await P.fill('#g', '2027-01-04'); await P.clock.runFor(700); await fine(); vero(/Genzano di Roma centro: posizione dall’ultima copia verificata il 31 dicembre 2026/.test(await P.innerText('#ris')), 'centro con l\'ultima posizione verificata: lo dice');
    await P.click('nav [data-v=vicino]'); await P.fill('#vq', 'roma termini'); await P.locator('#s-vq button').first().click(); await P.waitForFunction(() => /Orari non garantiti per mercoledì 20/.test(document.getElementById('vr').textContent), null, { timeout: 30000 }); vero(!/Corse previste/.test(await P.innerText('#vr')), 'orari vecchi, vicino: niente corse date per previste'); await C.close();
  };
  if (!process.env.LARGO || process.env.LARGO === 'indietro') await indietro();
  // casi negativi, a 375 e 1280: calendario che manca o di un'altra notte, zona rimasta con la copia di prima, stato delle fonti che manca.
  // Le fermate restano tutte cercabili, selezionabili, sulla mappa e in «Vicino», con «Orari non garantiti»; nessuna prende lo stato di un'altra
  const ZONA_Z = 'er', FERMATE_Z = [['Piazza Prova Uno', 'TPER', 44.4941, 11.3431], ['Piazza Prova Due', 'bus', 44.4961, 11.3461], ['Stazione Prova', 'Trenord', 44.4980, 11.3461, 1]];
  const negativi = async (largo, alto, caso) => {
    const C = await B.newContext({ viewport: { width: largo, height: alto }, deviceScaleFactor: 2, locale: 'it-IT', timezoneId: 'Europe/Rome' }), P = await C.newPage(), errori = [], D = (c, t) => vero(c, `${largo}px, ${caso}: ${t}`); P.on('pageerror', e => errori.push(e.message));
    await P.clock.install({ time: new Date('2027-01-01T10:00:00+01:00') }); await C.route(u => !u.href.startsWith(U) && !u.href.startsWith('blob:') && !u.href.startsWith('data:'), r => r.abort());
    const no = r => r.fulfill({ status: 404, body: '' }), cambia = f => async r => { const x = await r.fetch(), j = await x.json(); f(j); await r.fulfill({ json: j }); };
    if (caso === 'calendario assente') await C.route('**/dati/calendari.json', no);
    if (caso === 'firma diversa') await C.route('**/dati/calendari.json', cambia(j => { j.firma++; }));
    if (caso === 'numero diverso') await C.route('**/dati/calendari.json', cambia(j => { j.n--; }));
    if (caso === 'stato assente') await C.route('**/dati/stato.json', no);
    if (caso === 'zona tenuta') { await C.route(`**/luoghi-${ZONA_Z}.json`, r => r.fulfill({ json: FERMATE_Z })); await C.route(`**/dati/${ZONA_Z}-calendari.json`, no); await C.route('**/dati/stato.json', cambia(j => { j.zone_tenute = [ZONA_Z]; })); }
    await P.goto(U); await P.waitForFunction(() => document.getElementById('g').value && !document.getElementById('ris').textContent);
    const voce = async (k, t, n) => { await P.fill('#' + k, t); const b = P.locator(`#s-${k} button`, { hasText: n }).first(); await b.waitFor({ timeout: 20000 }); const x = await b.innerText(); if (IMG && k === 'da') await P.screenshot({ path: path.join(IMG, `${largo}-no-${caso.replace(/ /g, '-')}.png`) }); await b.click(); await new Promise(r => setTimeout(r, 300)); return x; };
    const fine = () => P.waitForFunction(() => { const r = document.getElementById('ris').textContent.trim(); return r && !/^Caricamento/.test(r); }, null, { timeout: 40000 }), NG = /Orari non garantiti per venerdì 1 gennaio 2027 – verifica con il gestore/;
    let t;
    if (caso === 'zona tenuta') {
      await P.fill('#da', 'bologna'); await P.waitForResponse(r => r.url().includes('er-calendari'), { timeout: 20000 }).catch(() => {});
      for (const [n, ente] of FERMATE_Z) { t = await voce('da', n, n); D(NG.test(t), 'ricerca: ' + t.replace(/\n/g, ' | ')); D(!/ultimo aggiornamento/.test(t), 'nessuna data inventata'); }
      await voce('da', 'Piazza Prova Uno', 'Piazza Prova Uno'); await voce('a', 'Piazza Prova Due', 'Piazza Prova Due'); await P.click('#vai'); await fine(); t = await P.innerText('#ris'); D(/Piazza Prova Uno: ⚠ Orari non garantiti[^\n]*Fonte: TPER\./.test(t) && /Piazza Prova Due: ⚠ Orari non garantiti/.test(t) && !/Piazza Prova Due:[^\n]*Fonte/.test(t), 'percorsi: avviso con la fonte solo se nota');
      await P.click('nav [data-v=vicino]'); await P.fill('#vq', 'Piazza Prova Uno'); await P.locator('#s-vq button').first().click(); await P.waitForFunction(() => /Altre fermate entro 1 km/.test(document.getElementById('vr').textContent), null, { timeout: 30000 }); t = await P.innerText('#vr'); D(FERMATE_Z.every(x => t.includes(x[0])) && NG.test(t), 'vicino: ci sono tutte');
    } else {
      t = await voce('da', 'gramsci frasconi genzano', 'Frasconi'); const senzaC = caso !== 'stato assente'; D(senzaC ? NG.test(t) : /Nessuna corsa prevista/.test(t), 'ricerca: ' + t.replace(/\n/g, ' | '));
      if (senzaC) { for (const [s, n] of [['anagnina metro', 'Anagnina'], ['colabona genzano', 'Colabona'], ['stazione velletri', 'Velletri'], ['ciampino aeroporto', 'Ciampino aeroporto'], ['porto di ponza', 'Porto di Ponza'], ['roma ostiense', /^Roma Ostiense/], ['roma ostiense', /^Stazione Roma Ostiense/], ['colosseo', /^Roma, Colosseo/], ['colosseo metro b', /^Colosseo, metro B/], ['roma tuscolana', /^Roma Tuscolana/]]) { const x = await voce('a', s, n); D(NG.test(x) && !/Corse previste|Nessuna corsa/.test(x), `«${s}» si sceglie: ` + x.replace(/\n/g, ' | ')); } }
      await voce('a', 'roma termini', 'Roma Termini'); await P.click('#vai'); await fine(); t = await P.innerText('#ris');
      D(!/Corse previste/.test(await P.locator('#ris article').allInnerTexts().then(x => x.join(' '))) && await P.locator('#ris article').count() > 0, 'percorsi: nessuno dato per previsto'); if (senzaC) D(/Frasconi[^\n]*: ⚠ Orari non garantiti[^\n]*Fonte: Astral\./.test(t) && !/Frasconi[^\n]*ultimo aggiornamento/.test(t), 'percorsi: fonte nota, data no'); else D(/Non riesco a controllare se questi orari sono ancora in vigore/.test(t), 'percorsi: dice che non riesce a controllare');
      await P.click('nav [data-v=vicino]'); await P.fill('#vq', 'genzano di roma'); await P.locator('#s-vq button', { hasText: 'Genzano di Roma centro' }).first().click(); await P.waitForFunction(() => /Altre fermate entro 1 km/.test(document.getElementById('vr').textContent), null, { timeout: 30000 }); t = await P.innerText('#vr'); D(/Frasconi/.test(t) && !/Corse previste/.test(t), 'vicino: la fermata c\'e\' e niente e\' dato per previsto');
      await P.click('nav [data-v=linee]'); await P.waitForSelector('#lr .riga', { timeout: 40000 }); await P.waitForFunction(() => document.querySelector('#lr .riga .st')); t = await P.innerText('#lr'); D(/Orari non garantiti/.test(t) && !/Corse previste/.test(t), 'linee: nessuna data per prevista');
      await P.click('nav [data-v=percorso]'); await P.click('#azzera'); await P.click('#apri-m'); await P.waitForFunction(() => /Tocca/.test(document.getElementById('m-t').textContent), null, { timeout: 40000 }); for (let i = 0; i < 3; i++) { await P.click('#z-piu'); await P.clock.runFor(100); }
      if (IMG) await P.screenshot({ path: path.join(IMG, `${largo}-no-mappa-${caso.replace(/ /g, '-')}.png`) }); const q = await P.locator('#tela').boundingBox(), visti = []; for (let i = 0; i < 24; i++) { await P.mouse.click(q.x + q.width * (.2 + .6 * ((i * 7) % 10) / 10), q.y + q.height * (.3 + .45 * Math.floor(i / 10) / 3)); await P.clock.runFor(60); if (await P.locator('#m-st').isVisible()) visti.push(await P.innerText('#m-st')); }
      D(visti.length > 2 && (!senzaC || visti.every(x => NG.test(x))), `mappa: ${visti.length} tocchi su fermate, es. ${visti[0]}`);
    }
    D(!errori.length, 'nessun errore ' + errori.join(' | ')); await C.close();
  };
  for (const [l, a] of [[375, 812], [1280, 900]]) if (!process.env.LARGO || process.env.LARGO === 'no' + l) for (const c of ['calendario assente', 'firma diversa', 'numero diverso', 'zona tenuta', 'stato assente']) await negativi(l, a, c);
  // la metro di Roma senza orari, con gli altri mezzi validi (stato.json «degradato»)
  const metro = async (largo, alto) => {
    const C = await B.newContext({ viewport: { width: largo, height: alto }, deviceScaleFactor: 2, locale: 'it-IT', timezoneId: 'Europe/Rome' }), P = await C.newPage(), D = (c, t) => vero(c, `${largo}px, metro: ${t}`); await P.clock.install({ time: new Date('2027-01-01T10:00:00+01:00') }); await C.route(u => !u.href.startsWith(U) && !u.href.startsWith('blob:'), r => r.abort());
    await P.goto(U); await P.waitForFunction(() => document.getElementById('g').value && !document.getElementById('ris').textContent); await P.fill('#g', '2027-01-04');
    const voce = async (k, t, n) => { await P.fill('#' + k, t); const b = P.locator(`#s-${k} button`, { hasText: n }).first(); await b.waitFor({ timeout: 20000 }); const x = await b.innerText(); await b.click(); await new Promise(r => setTimeout(r, 300)); return x; };
    let t = await voce('da', 'anagnina metro a', 'Anagnina, metro A'); D(/⚠ Orari non garantiti per lunedì 4 gennaio 2027/.test(t), 'stazione nella ricerca: ' + t.replace(/\n/g, ' | ')); t = await voce('a', 'ottaviano metro', 'Ottaviano, metro A');
    await P.click('#vai'); await P.waitForFunction(() => { const r = document.getElementById('ris').textContent.trim(); return r && !/^Caricamento/.test(r); }, null, { timeout: 40000 }); t = await P.innerText('#ris');
    D(/Metro di Roma, linee A, B, B1, C: ⚠ Orari non garantiti per lunedì 4 gennaio 2027[^\n]*la metro non è nei percorsi[^\n]*Roma Mobilità, ultimo aggiornamento/.test(t), 'avviso con linee, fonte e data'); D(await P.locator('#ris article .ln').count() > 0 && !(await P.locator('#ris .ln .t').allInnerTexts()).some(x => /^Metro/.test(x)), 'percorsi con gli altri mezzi, nessuna metro');
    if (IMG) { await P.evaluate(() => scrollTo(0, document.getElementById('ris').getBoundingClientRect().top + scrollY - 20)); await P.screenshot({ path: path.join(IMG, `${largo}-metro.png`) }); } await C.close();
  };
  for (const [l, a] of [[375, 812], [1280, 900]]) if (!process.env.LARGO || process.env.LARGO === 'metro' + l) await metro(l, a);
  /* LARGO=sparita375 o sparita1280, con dati fatti apposta: la linea A ha i suoi orari ma nel file manca Ottaviano (metro.py). La stazione resta ovunque, «non garantita»,
     e le altre della linea hanno corse vere */
  const sparita = async (largo, alto) => {
    const C = await B.newContext({ viewport: { width: largo, height: alto }, deviceScaleFactor: 2, locale: 'it-IT', timezoneId: 'Europe/Rome' }), P = await C.newPage(), D = (c, t) => vero(c, `${largo}px, fermata sparita: ${t}`); await P.clock.install({ time: new Date('2027-01-01T10:00:00+01:00') }); await C.route(u => !u.href.startsWith(U) && !u.href.startsWith('blob:'), r => r.abort());
    await C.route('**/app.js*', async r => { const x = await r.fetch(), a = await x.text(), q = 'let dati = null, rete'; if (!a.includes(q)) throw new Error('app.js: non trovo i punti della mappa'); await r.fulfill({ response: x, body: a.replace(q, "Object.defineProperty(window, '__dati', { get: () => dati }); " + q) }); });   // per guardare i punti disegnati
    await P.goto(U); await P.waitForFunction(() => document.getElementById('g').value && !document.getElementById('ris').textContent); await P.fill('#g', '2027-01-04');
    const NG = /⚠ Orari non garantiti per lunedì 4 gennaio 2027/, riga = t => t.replace(/\n+/g, ' | ').slice(0, 260), foto = n => IMG && P.screenshot({ path: path.join(IMG, `${largo}-sparita-${n}.png`) });
    const voce = async (k, t, n) => { await P.fill('#' + k, t); const b = P.locator(`#s-${k} button`, { hasText: n }).first(); await b.waitFor({ timeout: 20000 }); const x = await b.innerText(); if (k === 'da') await foto('ricerca-' + n.split(',')[0]); await b.click(); await new Promise(r => setTimeout(r, 300)); return x; };
    const cerca = async () => { await P.click('#vai'); await P.waitForFunction(() => { const r = document.getElementById('ris').textContent.trim(); return r && !/^Caricamento/.test(r); }, null, { timeout: 40000 }); return P.innerText('#ris'); };
    let t = await voce('da', 'anagnina metro a', 'Anagnina, metro A'); D(/Corse previste per lunedì 4/.test(t), 'Anagnina ha le sue corse: ' + riga(t)); t = await voce('a', 'lepanto metro a', 'Lepanto, metro A'); D(/Corse previste per lunedì 4/.test(t), 'Lepanto ha le sue corse: ' + riga(t));
    t = await cerca(); D((await P.locator('#ris .ln .t').allInnerTexts()).some(x => /^Metro/.test(x)), 'Anagnina-Lepanto: la metro A c\'e\' nei percorsi');
    t = await voce('da', 'ottaviano metro', 'Ottaviano, metro A'); D(NG.test(t) && !/Corse previste|Nessuna corsa/.test(t), 'Ottaviano nella ricerca: ' + riga(t));
    await voce('a', 'anagnina metro a', 'Anagnina, metro A'); t = await cerca(); D(/Ottaviano, metro A: ⚠ Orari non garantiti[^\n]*Fonte: Roma Mobilità, metro A, ultimo aggiornamento 31 dicembre 2026/.test(t), 'percorsi: avviso con fonte e data di quella fermata: ' + riga(t));
    D(!(await P.locator('#ris article').allInnerTexts()).some(x => /Ottaviano, metro A/.test(x.replace(/A piedi[^\n]*/g, '')) && /Metro A[^]*da Ottaviano/i.test(x)), 'percorsi: nessuna corsa di metro da Ottaviano'); await foto('percorsi');
    await P.click('nav [data-v=vicino]'); await P.fill('#vq', 'ottaviano metro'); await P.locator('#s-vq button', { hasText: 'Ottaviano, metro A' }).first().click(); await P.waitForFunction(() => /Altre fermate entro 1 km/.test(document.getElementById('vr').textContent), null, { timeout: 30000 }); t = await P.innerText('#vr'); D(/Ottaviano, metro A\n[^\n]*\n⚠ Orari non garantiti per venerdì 1 gennaio 2027/.test(t.replace(/\n+/g, '\n')), 'vicino (sempre il giorno di oggi): ' + riga(t.slice(Math.max(0, t.indexOf('Ottaviano, metro A') - 20)))); await foto('vicino');
    await P.click('nav [data-v=percorso]'); await P.click('#apri-m'); await P.waitForFunction(() => /Tocca/.test(document.getElementById('m-t').textContent) && window.__dati?.punti.length > 1000, null, { timeout: 40000 });
    t = await P.evaluate(() => ['Ottaviano, metro A', 'Lepanto, metro A'].map(n => __dati.punti.filter(p => p.l?.[0] === n || p.n === n).map(p => p.q.s).join())); D(t[0].includes('ignoto') && !t[0].includes('previsto') && t[1].includes('previsto'), 'mappa: Ottaviano ' + t[0] + ', Lepanto ' + t[1]); await P.clock.runFor(200); await foto('mappa'); await C.close();
  };
  if (/^sparita/.test(process.env.LARGO || '')) await sparita(...(process.env.LARGO === 'sparita375' ? [375, 812] : [1280, 900]));
  const solo = process.env.LARGO; for (const [l, a] of [[375, 812], [1280, 900]]) if (!solo || +solo === l) await giro(l, a);
  await B.close(); server.close(); console.log(`${esiti.filter(Boolean).length} prove riuscite su ${esiti.length}`); process.exit(esiti.every(Boolean) ? 0 : 1);
})().catch(e => { console.error('MALE', e.message.slice(0, 1500)); process.exit(1); });
