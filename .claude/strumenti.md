# Registro degli strumenti

Cosa c'è in questo progetto, a cosa serve e da dove viene. Si aggiorna ogni volta che si aggiunge o si toglie qualcosa.

## Scritti per il progetto

Sono tutti in `strumenti/` e li avvia `strumenti/aggiorna.sh`, ogni notte, da GitHub Actions.

| Strumento | A cosa serve |
|---|---|
| `aggiorna.sh` | Mette in fila tutti i passi dell'aggiornamento notturno; se gli orari non tornano si ferma e resta online la versione di prima |
| `scarica.py` | Scarica gli orari pubblici (Astral, Roma, Cotral, Trenitalia, Italo, FlixBus, BlaBlaCar Bus, navi, aziende delle altre città, Punto di accesso nazionale) e tiene l'ultima copia buona di ogni fonte: se una notte una fonte non risponde o il file nuovo non vale ancora, resta quella |
| `guardia.py` | Il guardiano delle fonti: ferma i file che da una notte all'altra hanno perso più di metà delle corse o delle fermate, quelli vuoti e quelli con le fermate fuori posto; resta la copia buona e la fonte va «in verifica». Un cambio che si ripete uguale per tre notti è vero e passa da solo; i file vuoti o fuori posto no. Si prova con `guardia.py --autotest` |
| `tieni_zona.py` | Se una zona non si riesce a preparare nemmeno al secondo tentativo, riprende dal sito la copia pubblicata la notte prima: la zona non sparisce dall'app |
| `fonti.py` | Dà agli altri script l'elenco delle fonti (`fonti.json` più quelle trovate da `catalogo.py` nella notte) e l'indirizzo da cui scaricare ogni archivio: di solito uno; per le fonti dell'elenco «indirizzi» quello di chi le pubblica, con la versione più recente letta dalla sua pagina, e l'archivio di Transitous come ripiego |
| `catalogo.py` | Legge il catalogo del Punto di accesso nazionale e l'elenco italiano di Transitous e aggiunge da solo le fonti nuove (solo aziende che non abbiamo già; da Transitous solo con licenza aperta scritta). Riconosce dall'indirizzo gli archivi di BusOne che abbiamo già con un altro nome e segnala le fonti nostre che Transitous non elenca più |
| `catalogo_visti.json` | Fonti dei due cataloghi già guardate una per una il 26/12/2026 (e il 28/12/2026 per gli archivi di BusOne entrati nell'elenco di Transitous): `catalogo.py` non le aggiunge da solo |
| `proroga.py` | Quando un orario pubblicato finisce sceglie, per ogni giorno successivo, un giorno di riferimento dello stesso tipo dentro l'ultimo orario: le linee restano e l'app avvisa. Dal 28/12/2026 fa lo stesso al contrario quando un'azienda ha pubblicato solo l'orario che parte più avanti: le linee ci sono già e l'app avvisa che l'orario è in vigore da quel giorno |
| `novita.py` | Confronta le linee di stanotte con quelle delle notti prima e trova linee nuove, tornate o senza corse, fermate aggiunte o non più servite |
| `stato.py` | Riassume per l'app e per la pagina del lavoro su GitHub: orari finiti e tenuti online, fonti rimaste con la copia di prima, fonti in verifica, fonti nuove, zone non preparate, novità, cose che gli script non sanno trattare. Scrive anche l'elenco pubblico delle fonti con le condizioni d'uso dichiarate (`dati/fonti.json` e `dati/fonti.html`) |
| `netex.py` | Converte in GTFS i file NeTEx (profilo italiano, livello 1) del Punto di accesso nazionale: fermate, linee, corse e giorni di servizio |
| `air_campania.py` | Corregge i giorni di servizio di AIR Campania con i quadri orari PDF dell'azienda (corse scolastiche, vacanze, vigilie) |
| `calendario_campania.json` | Calendario scolastico della Campania, feste e riduzioni serali di AIR: da aggiornare a mano |
| `tracciati.py` | Prepara i tracciati delle linee per la cartina dai file delle aziende, alleggeriti e divisi in otto file per zona |
| `fonti.json` | Elenco delle fonti degli orari locali, zona per zona: da dove si scaricano, in che ordine si leggono, come si chiamano nell'app. La voce «indirizzi» elenca le fonti prese da chi le pubblica invece che da Transitous (Tper, GrandaBus, autobus della Regione Piemonte) |
| `giorni_utili.py` | Dice da quale giorno e per quanti giorni gli orari di Roma (autobus e tram) sono validi; se mancano oggi ferma l'aggiornamento |
| `metro.py` | La metro di Roma senza orari validi: toglie le corse di quei giorni, tiene le stazioni con gli orari «non garantiti», anche una sola sparita mentre la linea c'è, e segna lo stato «degradato» |
| `metro_roma.json` | Le 154 banchine della metro di Roma: nome, posizione, linee e giorno in cui sono state verificate |
| `prepara_gtfs.py` | Unisce gli orari in un archivio solo: il Lazio, oppure una delle dieci zone d'Italia; toglie le corse che due fonti pubblicano uguali; raccoglie i tracciati delle linee; scrive a parte (`.ferme.json`) le fermate pubblicate dalle aziende ma senza corse nei giorni preparati, perché restino cercabili |
| `genera_orari.mjs` | Trasforma l'archivio nei file compatti che l'app legge (usa minotor) |
| `posti.py` | Rilegge scuole, luoghi pubblici, frazioni e città da OpenStreetMap e Overture Maps; scrive per l'app `www/frazioni.json`, con le frazioni e i quartieri del resto d'Italia |
| `luoghi.py` | Prepara l'elenco dei luoghi che si possono cercare nell'app, comprese le fermate senza corse nei giorni preparati |
| `zone.py` | Prepara le fermate di ogni zona d'Italia (anche quelle senza corse nei giorni preparati), segna le stazioni dei treni e scrive la griglia che dice quale zona serve un punto: celle di un quarto di grado, più le celle piccole dei confini fra regioni; vince la zona con più passaggi alle fermate |
| `fermate.py` | Il catalogo delle fermate: per ogni fermata la fonte, i giorni che il suo orario copre e quelli in cui passa almeno una corsa (`dati/calendari.json`, `dati/ZONA-calendari.json`); la posizione dei centri principali quando la loro fermata manca; la memoria delle fermate di una fonte che una notte non c'è. Con `fermate.py www` controlla che elenco e calendario vadano d'accordo prima di pubblicare |
| `centri.json` | I 35 centri principali: fermata fissa, ente, posizione e giorno in cui è stata verificata |
| `tabelloni.py` | Collega ogni stazione al suo tabellone ufficiale di RFI (legge solo l'elenco delle stazioni) |
| `carburanti.py` | Legge i prezzi medi dei carburanti dal Ministero delle Imprese e del Made in Italy |
| `aeroporti.py` | Rilegge le partenze dei bus per Roma dai siti di Rome Airport Bus e SIT Bus Shuttle |
| `scioperi.py` | Legge gli scioperi dal sito del Ministero dei Trasporti |

## Prove

| Cosa | Dove | A cosa serve |
|---|---|---|
| Prove degli script | `prove/test_fermate.py`, `finti.py`, `stato_js.py` | Fanno girare gli script veri su dati finti piccoli: Capodanno, codici che mancano, feriale, orario finito, fonte assente, altre zone. Solo Python 3 e Node |
| Prove degli stati | `prove/stati.test.mjs` | Regole di `www/stati.js` e testi in tutte le lingue |
| Prova nel browser | `prove/browser.cjs` | L'app in Chromium a 375 e 1280 punti, con i dati veri; serve Playwright, non entra nell'app e su GitHub non gira |
| Lavoro di controllo | `.github/workflows/prove.yml` | Le prime due, più il guardiano, a ogni proposta di modifica; sola lettura, nessun segreto |

## Disegni

| Cosa | Dove | A cosa serve |
|---|---|---|
| Scene d'Italia | `www/scene.js` | 54 scene per il disegno in alto (monumenti e paesaggi fuori dal Lazio), l'elenco dei luoghi dove vale ogni scena, le scene di ogni zona, il giro d'Italia che scorre ad app vuota e, in fondo, i luoghi chiesti al meteo. Disegni originali di Claude, fatti il 27/12/2026 per quest'app. File generato: non si ritocca a mano |
| Disegni delle scene | `strumenti/scene/disegni.py`, `attrezzi.py` | I disegni, una funzione per scena, e le forme di base con cui sono fatti. Scritti da Claude il 27/12/2026, senza codice di altri. I colori delle finestre (`FINESTRE`) sono quelli che di notte l'app accende: non vanno usati per tetti, scafi o altro |
| Luoghi delle scene e del meteo | `strumenti/scene/dove.py` | Dove vale ogni scena (370 luoghi), le scene di ogni zona, l'ordine del giro d'Italia, il luogo di ogni scena e i 43 luoghi in più chiesti al meteo |
| Generatore | `strumenti/scene/genera.py` | Scrive `www/scene.js` dai due file sopra e si ferma se in una scena trova qualcosa che non è una forma (script, collegamenti, immagini). Basta Python 3. Uso: `python3 strumenti/scene/genera.py` |
| Anteprime | `strumenti/scene/anteprima.py`, `foglio.py` | Immagini di prova delle scene, di giorno e di notte, e il foglio con tutte le scene e i nomi. Prendono stile e scene del Lazio da `www/index.html`. Serve Playwright con Chromium (Apache 2.0), solo sul computer di chi disegna |
| Copertura del meteo | `strumenti/scene/copertura.py` | Dice quante fermate hanno un luogo del meteo entro 45 km e, con `--proponi`, quali luoghi aggiungere. Il 28/12/2026: 109 luoghi, resta fuori lo 0,78% delle fermate |
| Icone | `strumenti/icone/genera.py` | Disegna l'icona dell'app (autobus blu e verde con l'ombra, fondo blu notte e tricolore alla base: disegno originale di Claude, scelto da Alessandro il 28/12/2026 fra tre proposte) e ne scrive tutte le misure: `www/icona*` per browser e iPhone, `android/res/` per Android (icona adattiva, icona a tema, vecchie icone, schermata di avvio, stile), `android/grafica/icona-512.png` per Google Play. Scritto da Claude il 28/12/2026, senza codice di altri. Trasforma i disegni in immagini con `rsvg-convert` (librsvg, licenza LGPL): è un programma del computer di chi disegna, usato da riga di comando; non entra nell'app né nel repository |

## Difetti noti nei programmi usati

Un «difetto noto» è un errore di sicurezza già pubblicato in un programma di altri che usiamo. Si controllano ogni lunedì (attività programmata: `controllo-settimanale.md`) e prima di costruire l'app. Nessun programma si aggiorna da solo: un aggiornamento si fa con il proprietario del progetto, con tutte le prove dell'app.

Come si controlla:

- npm: `npm audit --package-lock-only` nella cartella principale (minotor, che entra nell'app) e in `android/` (Capacitor: nell'app entrano `core`, `android` e `app`; il resto sono attrezzi di costruzione).
- Python del lavoro notturno: i pacchetti scritti in `.github/workflows/orari.yml`, installati uguali in una cartella di prova (`python3 -m venv`). Per ognuno, e per quelli che si portano dietro (`pip list --format=json`), si legge `https://pypi.org/pypi/NOME/VERSIONE/json`: il campo `vulnerabilities` elenca i difetti noti, `fixed_in` la versione che li corregge.
- Avvisi di GitHub (Dependabot): accesi il 28/12/2026 dalle impostazioni del repository, voce «Advanced Security», nel browser del proprietario e su sua richiesta («Dependabot alerts», con il grafo delle dipendenze che GitHub richiede; la ricerca delle chiavi nel codice e il blocco delle chiavi all'invio erano già attivi). GitHub avvisa il proprietario per email e nella scheda «Security». Da questo ambiente non si leggono: `gh api "repos/SviluppoItaliaDigitale/castelli-in-bus/dependabot/alerts?state=open"` risponde «Resource not accessible by integration», quindi per il controllo del lunedì valgono i due controlli qui sopra. Restano spenti di proposito gli aggiornamenti automatici («Dependabot security updates», «version updates») e «Code scanning»: nessun programma si aggiorna da solo.

Ultimo controllo: 28/12/2026.

| Dove | Che cosa si è trovato |
|---|---|
| npm, cartella principale | Nessun difetto noto |
| npm, `android/` | Nessun difetto noto, dopo l'aggiornamento di `@capacitor/cli` alla 8.7.2 |
| Python del lavoro notturno (18 pacchetti) | Uno: Pillow 13.0.0, GHSA-rr9w-vmjp-9cg9 (CVE-2026-137940). Una funzione di calcolo sulle immagini (`ImageMath`, divisione e resto) può far fermare il programma con un'immagine fatta apposta. Pillow arriva insieme a pdfplumber, che `strumenti/air_campania.py` usa solo per leggere testo e tabelle dei PDF: né i nostri script né pdfplumber chiamano `ImageMath`, quindi il difetto non ci tocca. Il 28/12/2026 non esisteva una versione corretta (la 13.0.0 era l'ultima). Non entra nell'app. Da fare: niente, finché non esce la versione corretta |
| Avvisi di GitHub | Accesi il 28/12/2026. Li riceve il proprietario (email e scheda «Security»); da questo ambiente non si leggono |

## Sicurezza

| Cosa | Dove | A cosa serve |
|---|---|---|
| Regola di sicurezza del browser (CSP) | `www/index.html`, prima riga dell'intestazione | Gira solo il codice dell'app: niente script scritti nella pagina o presi da altri siti; la rete è permessa solo verso i servizi elencati nel registro. Nell'artefatto dentro Claude la riga si toglie, perché lì la regola la mette Claude |
| Dati sempre come testo | `www/app.js` | Nomi di fermate e linee, scioperi, ritardi, novità e ogni altro testo che arriva da fuori passano da `esc()`; i numeri passano da funzioni che li rendono numeri; date, sigle di zona, orari e prezzi valgono solo se sono fatti come devono |
| Prova di attacco | fuori dal repository (prove di Claude) | Dà all'app dati manomessi apposta, con codice dentro, in tre giri (testi, file di struttura, numeri diventati testo) e controlla che nulla venga eseguito o entri nella pagina. Da ripetere a ogni modifica che mostra dati nuovi |
| Guardiano delle fonti | `strumenti/guardia.py` | Vedi sopra: un file strano non arriva nell'app |
| Lavoro notturno | `.github/workflows/orari.yml` | Permessi minimi, azioni fissate allo SHA, `npm ci --ignore-scripts`, pacchetti pip con la versione esatta, nessun segreto |
| App Android | `android/` | Niente backup dei dati, niente traffico in chiaro, ispezione e registro spenti; chiave di firma fuori dal repository |

## Presi da fuori

| Strumento | A cosa serve | Fonte | Licenza | Versione |
|---|---|---|---|---|
| minotor | Calcolo dei percorsi, nell'app e nella preparazione degli orari | npm, github.com/aubryio/minotor | MIT | 13.0.5 |
| Capacitor (core, android) | App Android: la parte che finisce nell'app | npm, capacitorjs.com | MIT | 8.5.3 |
| Capacitor (cli) | Attrezzo che costruisce l'app Android: resta sul computer di chi la costruisce, non entra nell'app | npm, capacitorjs.com | MIT | 8.7.2 (dal 28/12/2026: la 8.5.3 si portava dietro programmi con difetti noti, `tar` e `uuid`) |
| @capacitor/app | Tasto indietro nell'app Android | npm | MIT | 8.1.3 |
| overturemaps | Scarica i luoghi di Overture Maps | pip, overturemaps.org | MIT | 2.2.0 |
| shapely | Dice in quale comune cade un punto; alleggerisce i tracciati delle linee | pip | BSD 3-Clause | 2.2.0 |
| pdfplumber | Legge i quadri orari PDF di AIR Campania | pip, github.com/jsvine/pdfplumber | MIT | 0.11.11 |
| Leaflet | Cartina del percorso delle linee, nell'app | npm, leafletjs.com | BSD 2-Clause | 1.9.4, file in `www/vendor` |
| Archivo | Carattere dell'app | github.com/Omnibus-Type/Archivo | SIL Open Font License 1.1 | file in `www/vendor` |
| actions/checkout, setup-node, cache, upload-pages-artifact, deploy-pages | Passi del lavoro notturno su GitHub | github.com/actions | MIT | fissate allo SHA in `orari.yml` |

Sono installati solo nel progetto, con la versione esatta, senza aggiornamento automatico.

Le versioni esatte di tutto ciò che serve per costruire l'app Android, comprese quelle dei programmi che Capacitor si porta dietro, sono in `android/package-lock.json`. Controllo dei difetti noti: vedi la sezione «Difetti noti nei programmi usati».

## Servizi che l'app interroga mentre la usi

| Servizio | Per cosa | Condizioni |
|---|---|---|
| GitHub Pages (questo repository) | Orari e dati aggiornati; `versione.json` dice all'app Android se ne esiste una più nuova | file uguali per tutti |
| Open-Meteo | Meteo nel disegno e avviso di maltempo, in tutta Italia | dati CC BY 4.0; servizio gratuito solo per usi non commerciali, meno di 10.000 richieste al giorno, 5.000 l'ora e 600 al minuto per indirizzo di rete; l'app chiede sempre lo stesso elenco di 109 luoghi, all'avvio e ogni mezz'ora, e dopo un «troppe richieste» aspetta due ore |
| BusOne, `proxy.busone.app/trenitalia/siri-et.xml` | Binario e ritardo dei treni Trenitalia, nei percorsi e nel tabellone delle stazioni | gratis per privati ed enti senza scopo di lucro, solo usi non commerciali, con attribuzione; le altre organizzazioni devono chiedere il consenso scritto |
| routing.openstreetmap.de (FOSSGIS) | Strada in auto, solo se la chiedi | partenza e arrivo vengono inviati al servizio |
| tile.openstreetmap.org | Sfondo della cartina delle linee, solo quando la apri | © OpenStreetMap contributors (ODbL); regole d'uso delle tessere: indirizzo unico, attribuzione visibile, niente tessere scaricate in anticipo o tenute da parte; l'app Android si presenta come «ItaliaMobilita» |
| RFI, Viaggiatreno, siti degli aeroporti e delle compagnie, Google Voli | Si aprono come collegamenti | l'app non copia i loro dati |

## Siti che il lavoro notturno legge

| Sito | Per cosa | Come |
|---|---|---|
| Punto di accesso nazionale, `www.cciss.it/nap` | Orari NeTEx di Regioni e aziende (elenco in `fonti.json`, voce `nap`) | un file al secondo; dopo quattro errori di fila restano le copie tenute; il catalogo si legge una volta per notte (tre richieste) |
| `aircampania.it/linee-e-orari` | Quadri orari PDF di AIR Campania, per correggere il calendario | la pagina una volta per notte; i PDF una volta sola, uno al secondo |
| Tper, `solweb.tper.it` (dati aperti, CC BY 3.0 IT) | Orari GTFS di Bologna, Ferrara e Marconi Express, dal 28/12/2026 | la pagina dei dati aperti una volta per notte, per leggere la versione più recente; poi un file per archivio (tre) |
| Regione Piemonte, `api.smartdatanet.it` | Orari GTFS degli autobus del Piemonte, dal 28/12/2026 | un file per notte; se non risponde resta la copia tenuta (da questo ambiente di prova non risponde: da verificare nel riepilogo della notte) |

## Attività programmate

Non stanno in questo repository: sono attività di Claude nell'account di Alessandro. Si fermano dalle impostazioni dell'attività.

| Attività | A cosa serve | Quando | Limiti | Origine |
|---|---|---|---|---|
| «Italia mobilità: controllo settimanale del lavoro notturno» | Legge com'è andato il lavoro notturno nella settimana (notti riuscite e fallite, `dati/stato.json`, zone mancanti), guarda le fonti fermate dal guardiano, cerca sul web la conferma degli orari usati in anticipo (`futuri`), riaccende il lavoro se GitHub lo ha spento, sistema ciò che si rompe negli script di `strumenti/` e scrive una riga nel registro del progetto. Le sue istruzioni sono copiate in `.claude/controllo-settimanale.md` | Ogni lunedì alle 9:37, ora italiana | Non cambia l'app (`www/`), non costruisce file Android, non aggiunge fonti senza licenza aperta scritta, non spegne il guardiano e non ne cambia le soglie; se una correzione non riesce in due tentativi la annulla | Creata il 27/12/2026 con il sì di Alessandro; il 28/12/2026 aggiunti la conferma sul web degli orari usati in anticipo e gli avvisi di sicurezza di GitHub, ora accesi |

