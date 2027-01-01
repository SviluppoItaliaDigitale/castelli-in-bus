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
    D([/Frasconi[^\n]*: ⊘ Nessuna corsa prevista per venerdì 1 gennaio 2027/.test(r), 'percorsi, 1° gennaio: lo stato della partenza e\' scritto']); D([!/Orari non garantiti per venerdì 1/.test(r), 'nessuna corsa non diventa «non garantito»']); await foto('percorsi-1-gennaio', '#ris');
    // 2. cambia il giorno: lo stato e i percorsi si rifanno da soli
    await giorno('2027-01-04'); r = await T('#ris'); D([/Corse previste per lunedì 4 gennaio 2027/.test(r) && !/1 gennaio 2027/.test(r), 'lunedì 4 gennaio: stati e percorsi rifatti, niente del giorno di prima']);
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
  const solo = process.env.LARGO; for (const [l, a] of [[375, 812], [1280, 900]]) if (!solo || +solo === l) await giro(l, a);
  await B.close(); server.close(); console.log(`${esiti.filter(Boolean).length} prove riuscite su ${esiti.length}`); process.exit(esiti.every(Boolean) ? 0 : 1);
})().catch(e => { console.error('MALE', e.message.slice(0, 1500)); process.exit(1); });
