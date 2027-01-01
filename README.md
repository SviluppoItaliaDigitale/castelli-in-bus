# Italia mobilità

App gratuita che consiglia come spostarsi in auto, bus, treno, metro e nave, con i cambi giusti.

- **Lazio**: bus Astral, Cotral e ATAC, metro, tram, treni, navette e bus degli aeroporti di Fiumicino e Ciampino, navi per Ponza e Ventotene.
- **Resto d'Italia**: treni Trenitalia e Italo, FlixBus e BlaBlaCar Bus, e i mezzi locali dove le aziende pubblicano orari aperti, in dieci zone (Piemonte, Valle d'Aosta e Liguria; Lombardia; Trentino-Alto Adige e Veneto; Friuli-Venezia Giulia; Emilia-Romagna; Toscana e Marche; Abruzzo e Molise; Campania, Puglia, Basilicata e Calabria; Sicilia; Sardegna). Manca ancora l'Umbria; Marche e Basilicata ci sono solo in parte.
- **Cartina delle linee**: per ogni linea il percorso disegnato sulla mappa, con le fermate in ordine e la propria posizione. Il tracciato è quello pubblicato dall'azienda; dove manca, le fermate sono unite in linea retta. È sempre indicativo: fa fede il percorso indicato dall'azienda.
- **Aeroporti e stazioni**: tutti gli aeroporti italiani con voli di linea, con il collegamento alle pagine ufficiali dei voli e i mezzi che partono lì vicino; le stazioni con i treni in partenza e in arrivo, binario e ritardo quando sono disponibili.

È un progetto indipendente, senza pubblicità e senza scopo commerciale, non collegato alle aziende di trasporto o agli aeroporti citati.

L'app si apre qui: https://sviluppoitaliadigitale.github.io/castelli-in-bus/

## Cosa c'è

- `www/`: l'app (pagina web, usata anche dentro l'app Android)
- `www/scene.js`: le scene d'Italia del disegno in alto (vedi «Il disegno in alto»)
- `strumenti/`: scaricano i dati pubblici e li preparano per l'app; `strumenti/fonti.json` è l'elenco delle fonti degli orari locali, zona per zona
- `android/`: configurazione dell'app Android (Capacitor)
- `.github/workflows/orari.yml`: ogni notte aggiorna i dati e li mette online
- `.claude/strumenti.md`: registro di script e programmi usati, con fonte e licenza

## Cosa si aggiorna da solo

Il lavoro parte ogni notte, due volte: la seconda serve solo se la prima non è riuscita. GitHub conta in ora universale, quindi in Italia sono le 2:20 e le 6:20 con l'ora solare, le 3:20 e le 7:20 con l'ora legale; il giorno dei dati è sempre quello italiano. Il lavoro parte anche a ogni modifica del codice: se parte prima di mezzanotte e finisce dopo, gli orari pubblicati cominciano dal giorno prima, e il giro della notte se ne accorge (guarda il primo giorno degli orari, `dati/giorni.json`) e li rifà. Rilegge:

- gli orari di tutta Italia, per i prossimi giorni, compresi i file del Punto di accesso nazionale (vedi sotto)
- l'elenco stesso delle fonti: se nei cataloghi pubblici compare una fonte nuova la aggiunge da solo (vedi «Si tiene aggiornata da sola»)
- le novità sui percorsi: linee nuove, linee tornate, linee senza corse, fermate aggiunte o non più servite
- i tracciati delle linee per la cartina
- i luoghi che si possono cercare (comuni, frazioni e quartieri, scuole, ospedali, luoghi pubblici) e tutte le fermate pubblicate dalle aziende (vedi «Luoghi e fermate nella ricerca»)
- i prezzi medi dei carburanti
- gli scioperi nazionali, quelli di Roma e del Lazio e quelli delle aziende delle altre città
- le partenze dei bus Rome Airport Bus e SIT tra gli aeroporti e Roma
- l'elenco delle stazioni con il tabellone ufficiale di RFI

Se gli orari scaricati sono incompleti il lavoro si ferma e resta online la versione di prima. Se non riesce uno dei dati di contorno (carburanti, scioperi, aeroporti, tabelloni), resta il file di prima e il resto si aggiorna lo stesso.

Per avviarlo a mano: Actions, «Aggiorna orari», Run workflow.

Per provarlo sul computer servono Node 22 o successivo e Python 3.10 o successivo:

```
npm ci
pip install overturemaps==2.2.0 shapely==2.2.0 pdfplumber==0.11.11
bash strumenti/aggiorna.sh
```

Con `SOLO_LAZIO=1` davanti al comando si saltano i mezzi locali delle altre città e si fa prima. Con `SENZA_SCARICO=1` si riusano i file già scaricati nella cartella `lavoro`.

## Luoghi e fermate nella ricerca

Quello che si può scrivere nei campi «Partenza» e «Destinazione» sta in tre gruppi di file:

- `www/luoghi.json`: Lazio e linee nazionali (comuni, frazioni, luoghi pubblici, stazioni, fermate). Si legge all'avvio
- `www/luoghi-ZONA.json`: le fermate locali di una zona d'Italia. Si legge quando serve: quando si scrive il nome di una città o di un paese di quella zona, oppure quando partenza, destinazione o «Vicino» sono già lì
- `www/frazioni.json`: frazioni e quartieri del resto d'Italia, più di cinquantamila (per esempio «Nansignano, Frasso Telesino» o «Vomero, Napoli»). Lo prepara `strumenti/posti.py` dai dati di Overture Maps Foundation e OpenStreetMap; l'app lo legge solo quando si tocca per la prima volta un campo di ricerca. Nei suggerimenti una frazione viene dopo i comuni con lo stesso nome e, se la si trova solo per il nome del suo comune, dopo le fermate

Le fermate ci sono tutte, anche quelle dove nei giorni preparati non passa nessuna corsa (festivi, linee scolastiche durante le vacanze, linee stagionali): `strumenti/prepara_gtfs.py` le scrive nel file `.ferme.json` accanto agli orari e `luoghi.py` e `zone.py` le aggiungono alla ricerca e alla mappa. Queste fermate non entrano negli orari: se se ne sceglie una, l'app dice il suo stato e il percorso usa la fermata servita più vicina.

Se una notte il file di una fonte manca del tutto, e non c'è nemmeno la copia tenuta, le sue fermate restano lo stesso (`lavoro/stato/fermate`), con gli orari «non garantiti».

Restano fuori le fermate che un'azienda non pubblica in un file aperto: quelle l'app non può conoscerle.

### Lo stato di una fermata nel giorno scelto

Per ogni fermata e per ogni giorno l'app dice una di tre cose, sempre a parole e con un segno, mai solo con un colore:

| Stato | Quando | Che cosa scrive l'app |
|---|---|---|
| Corse previste | l'orario della fonte copre quel giorno e alla fermata passa almeno una corsa | «Corse previste per [giorno]» |
| Nessuna corsa | l'orario della fonte copre quel giorno e alla fermata non passa niente | «Nessuna corsa prevista per [giorno]» |
| Non si sa | per quel giorno l'orario manca, è finito, non è ancora partito o è quasi vuoto | «Orari non garantiti per [giorno] – verifica con il gestore», con la fonte e la data dell'ultimo aggiornamento |

- Si legge nell'elenco mentre si scrive, sulla mappa (legenda, segno sulla fermata, riga della fermata toccata), nei percorsi, in «Vicino», nell'elenco delle linee, nella pagina di una linea e nelle stazioni. Cambiando giorno stati e percorsi si rifanno da soli.
- Un giorno per cui l'app non ha preparato gli orari si può scegliere: l'app dice che non sono garantiti e non mostra nessun percorso.
- Le corse tenute con l'ultimo orario noto (`proroga.py`) restano visibili, ma il percorso porta scritto «Orari non garantiti»: non passano mai per confermate.
- Un orario «quasi vuoto» ha, in un giorno feriale o di sabato, meno di un decimo delle corse di un giorno dello stesso tipo: capita in fondo ai file pubblicati a pezzi (`buchi` in `strumenti/fermate.py`). Domeniche e festivi non contano, e nelle vacanze nemmeno lo zero.
- I dati stanno in `www/dati/calendari.json` e `www/dati/ZONA-calendari.json`, scritti da `strumenti/fermate.py`: per ogni riga del file dei luoghi la fonte, i giorni che copre e quelli in cui passa almeno una corsa. I due file portano un'impronta. Se il calendario manca o viene da un'altra notte (succede con una zona rimasta con la copia di prima) le fermate restano tutte, in ricerca, sulla mappa e in «Vicino», con «Orari non garantiti»: la fonte si scrive se si conosce, la data no. Nessuna fermata prende lo stato di un'altra vicina.
- Se manca `stato.json`, che dice quali orari sono finiti, nessuna corsa è data per prevista e l'app scrive che non riesce a controllare.
- Le regole sono in `www/stati.js`.

### Quando manca la metro di Roma

Decisione di Alessandro del 1° gennaio 2027: se nel file di Roma mancano gli orari della metro, il resto si pubblica lo stesso (`strumenti/metro.py`).

- Si guarda linea per linea e giorno per giorno. Un giorno vale se la linea ha almeno un quarto delle corse di un giorno dello stesso tipo; altrimenti quel giorno la linea non ha corse nell'app, nemmeno le poche rimaste nel file.
- Le stazioni restano nella ricerca, sulla mappa e in «Vicino» con «Orari non garantiti», la fonte e la data. Se la linea o anche una sola fermata sparisce dal file, nome e posizione vengono dall'ultima copia verificata (`lavoro/stato/metro.json` o `strumenti/metro_roma.json`): quella fermata resta «non garantita» anche quando il resto della linea ha orari validi. Si toglie solo a mano, scrivendola in `metro_roma.json` fra le `cessate` con il giorno e la fonte ufficiale: `"cessate": {"CODICE": {"data": "AAAA-MM-GG", "fonte": "indirizzo dell'avviso"}}`. Si chiamano «Termini, metro A», per non confonderle con le fermate dei bus.
- L'app avvisa nei percorsi e nell'elenco delle linee che la metro quel giorno non c'è.
- Lo stato «degradato» è in `stato.json`, nel riepilogo della notte e in `aggiornato.json`: finché oggi manca la metro il secondo giro della notte riprova.
- Il ritorno è automatico: appena il file ha di nuovo orari validi la linea torna come prima.
- Gli altri controlli non cambiano. Se nel file di Roma mancano autobus e tram di oggi, l'aggiornamento si ferma e resta online la versione di prima.

### I centri principali

Ogni centro principale del Lazio (Genzano, Ciampino, Nemi…) ha una fermata fissa, scritta in `strumenti/centri.json`. Se stanotte quella fermata non ha corse vale la posizione pubblicata dall'azienda. Se non è più in nessun orario l'aggiornamento non si ferma: resta l'ultima posizione verificata, con nome, ente e data (`lavoro/stato/centri.json`, che si aggiorna ogni notte, oppure `centri.json`). Lo dicono il registro, il riepilogo della notte (`centri_tenuti` in `stato.json`) e l'app quando si sceglie quel centro. Una posizione non si inventa mai. Se un centro resta a lungo in quell'elenco, la sua fermata ha cambiato codice: si corregge in `centri.json`.

Nell'elenco delle fermate di una linea il pallino pieno segna la fermata che interessa: quella vicina da cui si è aperta la linea (scheda «Vicino» e mezzi di aeroporti e stazioni), quella toccata e quelle scelte come partenza o destinazione. Lo stesso pallino pieno compare sulla cartina. Se una corsa ad anello passa due volte dalla stessa fermata, il pallino pieno segna un passaggio solo: quello con l'orario della riga da cui si è aperta la linea. A ogni fermata l'ora è quella in cui il mezzo riparte, all'ultima quella in cui arriva.

I campi dei luoghi si aprono vuoti: l'app non ci scrive niente da sola. Vale anche per «Dove sei» nella scheda «Vicino», che non prende né il primo luogo dell'elenco né la partenza scritta nella scheda «Percorso»: si riempie quando si sceglie un luogo o si tocca «Usa la mia posizione», e torna vuota con «Azzera» o cancellando il testo.

Un campo vuoto non propone niente: l'elenco dei luoghi compare solo quando si scrive. Le ricerche fatte non si salvano sul dispositivo; se ne era rimasto l'elenco da una versione di prima, l'app lo toglie all'avvio. Per le stazioni, nella scheda «Voli e treni», resta il menu «Stazioni principali».

L'avviso di sciopero compare solo se il giorno scelto per il viaggio è un giorno di sciopero, e nel titolo porta quel giorno. Gli scioperi dei giorni dopo non si mostrano: compaiono quando si sceglie quel giorno, tra i giorni per cui l'app ha gli orari.

## Prove

Girano da sole a ogni proposta di modifica (`.github/workflows/prove.yml`), su dati finti piccoli e senza rete:

```
python3 -W ignore::ResourceWarning -m unittest discover -s prove
node --test prove/stati.test.mjs
python3 strumenti/guardia.py --autotest
```

`node prove/browser.cjs cartella_del_sito cartella_delle_immagini` prova l'app in Chromium a 375 e 1280 punti di larghezza, con l'orologio fermo al 1° gennaio 2027. Serve Playwright e una copia di `www/` con i dati dentro: si fa a mano, non su GitHub.

## Si tiene aggiornata da sola

L'app deve restare utile senza che nessuno la segua ogni giorno. Per questo il lavoro della notte fa sette cose in più oltre a scaricare gli orari.

- **Le linee non spariscono quando l'orario scade.** Se un'azienda ha pubblicato gli orari fino a un certo giorno e non ha ancora caricato quelli nuovi, `strumenti/proroga.py` sceglie per ogni giorno successivo un giorno di riferimento dentro l'ultimo orario: stesso giorno della settimana (o sabato, o festivo) e, se c'è, stesso periodo (scuola, vacanze, estate). L'app lo dice a chi cerca un viaggio: «Orario pubblicato fino al…: verifica con l'azienda». Due limiti voluti: un orario finito da più di 400 giorni non si tiene, e nemmeno uno pubblicato per meno di 45 giorni e finito da più di tre settimane (linee stagionali, orari provvisori).
- **Le linee ci sono già quando l'orario parte più avanti.** Al cambio d'orario capita che un'azienda sostituisca il file vecchio con quello nuovo prima che parta: per qualche giorno l'unico orario pubblicato comincia più avanti. Se delle notti prima c'è la copia dell'orario vecchio, resta quella fino al giorno di partenza del nuovo (`strumenti/scarica.py`). Se non c'è (è la prima volta che si legge quell'azienda), `strumenti/proroga.py` fa lo stesso lavoro al contrario: per ogni giorno che viene prima sceglie un giorno di riferimento dall'inizio dell'orario nuovo, dello stesso tipo e, se c'è, dello stesso periodo. L'app lo dice a chi cerca un viaggio: «Orario in vigore dal…: per questo giorno vale già l'orario nuovo. Verifica con l'azienda». Dal giorno di partenza l'orario vale normalmente e l'avviso non c'è più. Limiti voluti: l'orario deve partire entro 60 giorni (entro tre settimane se è pubblicato per meno di 45 giorni), e vale in anticipo solo per le aziende che nessun'altra fonte pubblica per quei giorni. Ogni notte il file si riscarica e il catalogo si rilegge: se l'azienda carica l'orario di questi giorni, quello prende subito il suo posto. Il riepilogo della notte elenca le aziende con l'orario usato in anticipo (`futuri` in `dati/stato.json`). Ogni lunedì il controllo settimanale ne cerca la conferma sul sito dell'azienda e la riferisce. Per i file del Punto di accesso nazionale `strumenti/netex.py` legge due settimane intere dal primo giorno dell'orario, così c'è un riferimento per ogni giorno della settimana.
- **Se una fonte non risponde resta la copia di prima.** `strumenti/scarica.py` tiene l'ultima copia buona di ogni fonte nella cartella `lavoro/tenuti`, che GitHub conserva fra una notte e l'altra. La usa se il file non arriva, arriva rotto, oppure se il file nuovo vale solo da un giorno futuro: fino a quel giorno resta l'orario di prima.
- **Trova da solo le fonti nuove.** `strumenti/catalogo.py` legge ogni notte il catalogo del Punto di accesso nazionale e l'elenco italiano di Transitous. Un file NeTEx di livello 1 mai visto entra nella zona della sua Regione, solo per le aziende che non abbiamo già. Una fonte di Transitous entra solo se ha una licenza aperta scritta (CC BY, CC0, IODL); le altre finiscono nell'elenco «da valutare a mano». I file già guardati uno per uno sono in `strumenti/catalogo_visti.json` e non si aggiungono da soli. Non è una fonte nuova un archivio di BusOne che Transitous mette in elenco con un altro nome, se lo scarichiamo già da BusOne: lo riconosce dall'indirizzo.
- **Si accorge se una fonte sparisce dal catalogo.** Alcune fonti le prendiamo dall'archivio di Transitous. Se Transitous toglie una di queste dal suo elenco, quell'archivio non si aggiorna più: `catalogo.py` lo segnala fra le cose «da guardare» del riepilogo, perché serve un altro indirizzo. Intanto resta l'ultima copia buona.
- **Prende gli orari da chi li pubblica, quando serve.** L'elenco «indirizzi» di `strumenti/fonti.json` dice quali fonti si scaricano dal sito di chi le pubblica invece che da Transitous: Tper (Bologna, Ferrara e Marconi Express), GrandaBus e gli autobus della Regione Piemonte. Per Tper l'indirizzo cambia a ogni versione: la versione più recente si legge ogni notte dalla pagina dei dati aperti di Tper. Se il sito non risponde resta la copia tenuta; l'archivio di Transitous fa da ripiego solo se manca anche quella.
- **Trova le modifiche ai percorsi.** `strumenti/novita.py` confronta le linee di stanotte con quelle delle notti prima (cartella `lavoro/stato`, conservata anche lei) e scrive `www/dati/novita.json`, che l'app mostra nella scheda Linee. Per non dare falsi allarmi una fermata è «aggiunta» solo se la linea non l'ha mai servita negli ultimi 120 giorni, è «non più servita» dopo 14 notti senza corse, e una linea è «senza corse» dopo 21 notti. Sono confronti fra orari pubblicati, non avvisi ufficiali.
- **Non pubblica un file che non convince.** Gli orari cambiano poco da una notte all'altra. `strumenti/guardia.py` confronta ogni fonte appena scaricata con la sua ultima copia buona: se ha perso più di metà delle corse o delle fermate, è vuota o ha le fermate fuori dall'Italia (dall'Europa per treni e bus internazionali), il file non entra negli orari, resta la copia buona e la fonte va «in verifica». Se lo stesso cambio si ripresenta per tre notti di fila è un cambio vero (orario estivo, linee tagliate) e passa da solo; un file vuoto o con le fermate fuori posto non passa mai da solo. Nessuno deve distinguere a occhio i dati buoni da quelli sbagliati.
- **Una zona che non riesce non sparisce.** Ogni zona d'Italia si prepara per conto suo, con due tentativi. Se non riesce, `strumenti/tieni_zona.py` riprende dal sito la copia pubblicata la notte prima e la zona resta nell'app; il secondo giro della notte ci riprova (il file `dati/aggiornato.json` elenca le zone che mancano).
- **Rispetta salita e discesa.** Dove un treno o un bus fa solo scendere o solo salire (`pickup_type`, `drop_off_type`, e nei file NeTEx `ForBoarding`, `ForAlighting`), l'app non propone di salirci o di scenderne. Le corse «a frequenza» e le coincidenze vietate fra due fermate, che oggi nessuna fonte usa, verrebbero lasciate fuori e segnalate nel riepilogo.

`strumenti/stato.py` riassume tutto in `www/dati/stato.json` e nella pagina del lavoro su GitHub (Actions, «Aggiorna orari», riepilogo): orari finiti e tenuti online, fonti rimaste con la copia di prima, fonti in verifica, zone non preparate, fonti nuove aggiunte o da valutare, novità trovate. Scrive anche l'elenco di tutte le fonti degli orari locali con le condizioni d'uso che ciascuna dichiara: https://sviluppoitaliadigitale.github.io/castelli-in-bus/dati/fonti.html.

Una volta alla settimana, il lunedì mattina, un'attività programmata di Claude legge questo riepilogo e sistema ciò che si è rotto negli script (per esempio quando un'azienda cambia indirizzo o formato dei suoi dati). Non tocca l'app. È annotata in `.claude/strumenti.md`.

Che cosa non può fare da sola è scritto più sotto, in «Da aggiornare a mano».

## Ora legale e ora solare

- L'app usa sempre il giorno e l'ora italiani, anche se il telefono è impostato su un altro fuso: il passaggio fra ora solare e ora legale lo conosce il sistema (`oraItalia` e `scartoIT` in `www/app.js`).
- FlixBus scrive gli orari in ora universale: `strumenti/prepara_gtfs.py` li porta all'ora italiana con lo scarto del giorno della corsa, 60 minuti con l'ora solare e 120 con l'ora legale. Se nei giorni preparati cade il cambio dell'ora la fonte si legge due volte, una per scarto.
- Nella notte del cambio (ultima domenica di marzo e di ottobre) un'ora non esiste o si ripete: per i viaggi fra l'1 e le 4 l'app avvisa che gli orari fra le 2 e le 3 possono non valere.
- Gli script della notte calcolano il giorno con il fuso `Europe/Rome`; i giorni si contano sul calendario, mai sommando 24 ore.

## Icone

L'icona è un autobus blu e verde con la sua ombra, su fondo blu notte, con il tricolore alla base: un disegno originale, fatto per quest'app. Tutte le misure nascono da un solo disegno: `python3 strumenti/icone/genera.py` (servono Python 3 e `rsvg-convert`).

- Browser: `www/icona.svg` e `www/icona-192.png`, dichiarate in `index.html` e in `privacy.html` insieme al colore della barra (`theme-color`).
- iPhone e iPad, quando si aggiunge la pagina alla schermata Home: `www/icona-180.png`.
- Android: icona adattiva (sfondo blu con il tricolore, autobus davanti e versione in una tinta sola per le icone «a tema» di Android 13 e successivi), icone quadrate e tonde per i vecchi Android, immagine della schermata di avvio. Stanno in `android/res/`. Lo script controlla da sé che l'autobus stia tutto nel cerchio che nessun telefono taglia.
- Google Play: `android/grafica/icona-512.png`, l'icona della scheda. Immagine di copertina (1024 × 500) e schermate si preparano al momento della pubblicazione.
- Niente manifest e niente service worker: le icone si dichiarano solo con le righe `<link>` della pagina.

## Colori

L'app è blu e verde, come l'icona: colori suoi, che non sono quelli di nessuna azienda di trasporto.

- I colori stanno in cima allo stile di `www/index.html`, una volta per il tema chiaro e una per il tema scuro (l'app segue l'impostazione del telefono): `--testa` e `--testa2` per l'intestazione, `--pieno` per i tasti pieni, `--tinta` per collegamenti, titoli e bordi, `--azione` per il tasto principale e l'anello del fuoco, `--avviso` per gli avvisi gialli. `privacy.html` ha i suoi, uguali.
- Le etichette delle linee hanno il colore pubblicato dall'azienda (`COL` in `www/app.js`). Le aziende di cui non abbiamo un colore pubblicato hanno un grigio-blu neutro (`altro`), mai il colore di un'altra azienda.
- Rosso e verde di ritardi, scioperi e puntualità e il giallo degli avvisi dicono una cosa precisa: non si usano come decorazione.
- Ogni testo deve restare leggibile sul suo fondo nei due temi (contrasto almeno 4,5, oppure 3 per i testi grandi): dopo un cambio di colori si ricontrolla in ogni schermata.

## App Android

L'app Android è la stessa pagina web, messa dentro Capacitor (cartella `android/`). Contiene la base dell'app; regioni e orari freschi li prende dalla copia online.

- Le funzioni nuove arrivano con una versione nuova dell'app. L'app non apre mai il sito al posto della propria copia: l'opzione `server.url` di Capacitor non è fatta per le app pubblicate.
- `www/versione.json` dice all'app se ne esiste una più nuova. `n` è il numero della versione pubblicata, `store` l'indirizzo della scheda su Google Play. L'app confronta il proprio numero con quello online: se è più basso mostra «È disponibile una versione più nuova dell’app». Finché `store` è vuoto non mostra nulla. A ogni versione pubblicata si aumenta `n`.
- Gli orari arrivano dalla copia online quando è più recente di quella dentro l'app: si confrontano giorno e ora di `dati/aggiornato.json`, così arriva anche una correzione fatta nello stesso giorno. Fermate e orari si usano solo se vengono dalla stessa pubblicazione; se non è così l'app li riscarica, e senza rete dice che non riesce a leggere gli orari invece di mostrare fermate sbagliate.
- Uno scarico non resta appeso e non viene buttato via perché è lento: l'app aspetta qualche secondo che il sito cominci a rispondere (8 se ha già una copia sul telefono, 25 se non ce l'ha), poi lascia finire anche con poco campo, e rinuncia solo se per 40 secondi non arriva più nulla. In quel caso usa la copia che ha già, se c'è.
- Se sul telefono non ci sono gli orari di oggi (app senza rete da giorni) lo dice in cima. Se resta aperta e cambia giorno, quando torna in primo piano si ricarica.
- Il tasto indietro di Android chiude la cartina o la pagina aperta, poi torna alla prima scheda, poi esce.
- Se la pagina non riesce a partire, per esempio su un telefono con «Android System WebView» troppo vecchio, in alto compare un avviso che dice che cosa aggiornare.
- I dati salvati dall'app restano fuori dal backup di Android (`allowBackup="false"`). Registro e ispezione della pagina sono spenti (`android/capacitor.config.json`).
- Barra di stato (ora, batteria): sui telefoni dove la pagina arriva fin sotto la barra, cioè Android 15 e successivi, lì sotto resta sempre il blu dell'intestazione (`body::before` in `www/index.html`) e l'app chiede a Capacitor le icone chiare (`SystemBars`, in `www/app.js`). Sugli altri telefoni non cambia niente. Controllato sul codice di Capacitor e con un telefono finto, non su un telefono vero.
- Icone, schermata di avvio e stile sono in `android/res/`: si copiano sopra `android/app/src/main/res/` del progetto creato da Capacitor, dopo aver tolto da lì i file del modello che non servono più (tutti gli `splash.png`, `drawable/ic_launcher_background.xml` e `drawable-v24/ic_launcher_foreground.xml`). All'avvio si vede il fondo blu con l'autobus su tutte le versioni di Android; senza le due righe aggiunte allo stile, Android 12 e successivi mostrerebbero un'icona generica.
- `android/package.json` e `android/package-lock.json` dicono con quali programmi si costruisce l'app, ognuno con la versione esatta e la sua impronta. Nell'app finiscono solo `@capacitor/core`, `@capacitor/android` e `@capacitor/app`; gli altri sono attrezzi di costruzione. Prima di costruire: `npm ci --ignore-scripts` e `npm audit`, che non deve trovare difetti noti. Il file dell'app si costruisce da zero (`./gradlew clean assembleDebug`): senza `clean` dentro resta lo spazio delle costruzioni precedenti e il file pesa di più.

## Punto di accesso nazionale

Molte Regioni e aziende caricano i loro orari sul [Punto di accesso nazionale](https://www.cciss.it/nap/mmtis/public/static/multimodal) del Ministero delle Infrastrutture e dei Trasporti, in formato NeTEx. `strumenti/netex.py` li converte e li unisce agli altri: AIR Campania, SITA Sud, Busitalia Campania, Alilauro, TUA Abruzzo, Regione Molise, AMT Genova, Riviera Trasporti, ATC La Spezia, ATVO, APAM Mantova, ATB e Bergamo Trasporti, Lecco Trasporti, STPS Sondrio, Navigazione Laghi e altre aziende di Lombardia, Piemonte e Puglia. L'elenco è in `strumenti/fonti.json`, alla voce `nap`.

- Un file scaduto resta con il suo ultimo orario, segnalato. Un file che parte più avanti vale già per i giorni che vengono prima, segnalato anche lui. Un file vuoto o che non arriva si sostituisce con la copia tenuta dalle notti prima; se non c'è nemmeno quella si salta, e torna da solo quando viene caricato il file nuovo.
- Nei file della Regione Marche le corse indicano il calendario e non i singoli giorni: `netex.py` unisce i giorni di quel calendario.
- Si scarica un file al secondo. Se il sito non risponde per quattro volte di fila, per quella notte restano le copie tenute.
- **AIR Campania**: il file ufficiale lascia attive nelle vacanze le corse scolastiche. `strumenti/air_campania.py` rilegge i quadri orari PDF dell'azienda, riconosce ogni corsa e toglie i giorni in cui non si fa, usando `strumenti/calendario_campania.json`. Le corse che non riconosce restano come nel file ufficiale. I PDF si scaricano una volta sola: dopo, solo quelli nuovi.

## Cartina delle linee

`strumenti/tracciati.py` prende i tracciati pubblicati dalle aziende (`shapes.txt` degli orari, pagine Astral), li alleggerisce e li scrive in otto file per zona (`www/dati/tracciati-N.json`, `www/dati/ZONA-tracciati-N.json`). L'app legge solo il file dove sta la linea aperta.

La cartina usa Leaflet e lo sfondo di OpenStreetMap, con l'indirizzo e l'attribuzione chiesti dalle sue regole d'uso: nessuna tessera viene scaricata in anticipo o tenuta da parte. Senza rete si vedono solo la linea e le fermate.

## Il disegno in alto

In cima all'app c'è un disegno che cambia con il luogo: i paesaggi del Lazio (dentro `www/index.html`) e 54 scene del resto d'Italia (`www/scene.js`), dal Cervino ai nuraghi, con i monumenti di città come Milano, Venezia, Firenze, Napoli, Bari, Palermo e Cagliari. Sono disegni originali, fatti apposta per l'app: non sono copie di fotografie o di immagini di altri.

- Con un percorso il disegno mostra i luoghi del viaggio: partenza, cambi, arrivo. Fuori dal Lazio vale la scena del luogo più vicino fra quelli elencati in `www/scene.js`; nel Lazio resta la regola scritta in `www/app.js`.
- Ad app vuota scorre un giro d'Italia, da nord a sud come un viaggio: si apre su Roma e poi riparte da un punto ogni volta diverso.
- Nella scheda Linee, scelta una zona, scorrono le scene di quella zona.
- Di notte le finestre si accendono; pioggia, neve, nebbia e vento seguono il meteo del luogo mostrato, in tutta Italia. Accanto ai gradi c'è il nome del luogo a cui si riferiscono (per esempio «Milano 3 °C»).
- Il meteo si chiede a Open-Meteo per un elenco fisso di 109 luoghi (12 del Lazio in `www/app.js`, gli altri in fondo a `www/scene.js`), uguale per tutti: all'avvio e poi ogni mezz'ora. Vale il luogo più vicino entro 45 km; se non ce n'è, il disegno resta senza meteo. Se la richiesta non riesce resta il meteo di prima, per due ore al massimo; se Open-Meteo risponde «troppe richieste», l'app aspetta due ore prima di riprovare.
- L'avviso «Maltempo in zona: possibili ritardi» vale ovunque: guarda il meteo del luogo di partenza, per i viaggi di oggi entro tre ore.
- Le scene d'Italia entrano nella pagina solo quando servono ed escono quando non si vedono più. Dentro ci sono solo forme: niente script, collegamenti o immagini.

`www/scene.js` non si ritocca a mano: lo scrivono gli script di `strumenti/scene/`.

- `disegni.py` contiene i disegni, una funzione per scena; `attrezzi.py` le forme di base (case, torri, cupole, alberi, monti, mare).
- `dove.py` dice dove vale ogni scena, quali scene scorrono in ogni zona, l'ordine del giro d'Italia e i luoghi chiesti al meteo.
- `python3 strumenti/scene/genera.py` riscrive `www/scene.js` e si ferma se in una scena trova qualcosa che non è una forma.
- `anteprima.py` e `foglio.py` fanno le immagini di prova, di giorno e di notte (serve Playwright con Chromium); `copertura.py` dice quante fermate hanno un luogo del meteo entro 45 km.

## Binari e ritardi

Per i treni Trenitalia l'app mostra binario e ritardo poco prima della partenza. I dati arrivano da BusOne (https://busone.app), che li offre gratis a privati ed enti senza scopo di lucro, solo per usi non commerciali e citando la fonte. Chi vuole ripubblicare l'app come azienda o altra organizzazione deve prima chiedere il consenso scritto a BusOne.

L'app non copia i dati del sito di RFI: per ogni stazione apre il tabellone ufficiale.

## Da aggiornare a mano

- Le fasce garantite degli scioperi, in `www/scioperi.json` (date, orari e aziende arrivano da soli)
- Le tabelle dei prezzi dei biglietti, in `www/app.js` e `www/index.html`
- Frequenze e fermate delle navette degli aeroporti, in `www/index.html` e `strumenti/luoghi.py`
- Gli orari di Terravision e T.A.M. e l'elenco degli stalli dei bus, in `www/app.js`: il tabellone di adr.it non si può leggere in automatico
- Le rotte delle grandi navi per Sardegna e Sicilia, in `www/app.js`: le compagnie non pubblicano orari aperti validi
- L'elenco degli aeroporti con le pagine ufficiali dei voli, in `www/app.js` (`AEROPORTI`): controllato a mano il 27 dicembre 2026
- Aziende, uffici ed edifici dentro gli aeroporti, in `www/app.js` (`AZIENDE`, `EDIFICI`, `ZONA`): si aggiunge solo ciò che ha una fonte (adr.it, ENAC, siti delle aziende, OpenStreetMap, Overture Maps) o che conosce chi lavora in aeroporto. I nomi di Google Maps non si copiano, perché le sue condizioni lo vietano: quando un nome non è in elenco l'app apre Google Maps con quel nome
- Il calendario della Campania, in `strumenti/calendario_campania.json`: una volta l'anno il calendario scolastico della Regione e le feste; a ogni avviso di AIR Campania le riduzioni serali delle vigilie
- L'elenco delle fonti degli orari locali, in `strumenti/fonti.json`: le fonti nuove del catalogo nazionale entrano da sole, ma restano da valutare a mano quelle senza licenza scritta e quelle che il lavoro della notte segnala come «da valutare». Quando una fonte aggiunta da sola è stata guardata, va scritta in `fonti.json` e in `catalogo_visti.json`
- Le fonti che non hanno un file pubblico (per esempio l'Umbria): finché l'azienda non pubblica orari aperti l'app non può trovarle

## Fonti e licenze

- Linee UdR: pagine pubbliche di Astral
- Roma: Roma Servizi per la Mobilità, licenza Creative Commons Attribuzione
- Cotral, Trenitalia e le aziende delle altre città: BusOne (https://busone.app) e dati aperti delle aziende, in parte distribuiti da Transitous; BusOne solo per uso non commerciale e con attribuzione
- Tper (Bologna, Ferrara, Marconi Express): dati aperti di Tper, https://solweb.tper.it/web/tools/open-data/open-data.aspx, licenza CC BY 3.0 IT
- Alilaguna (Venezia): orari pubblicati dall'azienda; Cerignola: Comune di Cerignola, licenza CC BY 4.0
- Aeroporti: siti ufficiali, OurAirports (pubblico dominio) e OpenStreetMap per la posizione dei terminal
- Aziende ed edifici degli aeroporti: Aeroporti di Roma, ENAC, siti delle aziende, OpenStreetMap (ODbL), Overture Maps Foundation (CDLA Permissive 2.0, Apache 2.0)
- Italo: orari del Punto di accesso nazionale convertiti da Clément Desouche, licenza CC BY 4.0
- FlixBus, BlaBlaCar Bus (ODbL), Toremar, Delcomar: tramite Transitous
- Navi per Ponza e Ventotene: prossime corse pubblicate da laziomar.it
- Comuni, frazioni, quartieri, scuole e luoghi pubblici: OpenStreetMap (ODbL) e Overture Maps Foundation
- Prezzi dei carburanti: Ministero delle Imprese e del Made in Italy, licenza IODL 2.0
- Scioperi: Ministero delle Infrastrutture e dei Trasporti
- Strada in auto: routing.openstreetmap.de (FOSSGIS, OSRM), dati OpenStreetMap
- Meteo: Open-Meteo (https://open-meteo.com), dati con licenza CC BY 4.0. Il servizio gratuito vale solo per usi non commerciali e ha un tetto di richieste per indirizzo di rete: chi ripubblica l'app a scopo commerciale deve prendere un abbonamento di Open-Meteo
- Treni in tempo reale: BusOne (https://busone.app) e Trenitalia
- Calcolo dei percorsi: minotor, licenza MIT
- Carattere Archivo: licenza SIL Open Font License

## Privacy

Informativa completa, in italiano e in inglese: https://sviluppoitaliadigitale.github.io/castelli-in-bus/privacy.html (file `www/privacy.html`).

Il percorso si calcola sul telefono: partenza e destinazione non vengono inviate a nessuno. Orari, binari e ritardi si scaricano come file uguali per tutti. Anche il meteo si chiede uguale per tutti, sempre per lo stesso elenco di luoghi d'Italia: chi lo fornisce non sa dove sei né dove vai. Solo se chiedi la strada in auto, partenza e arrivo vanno al servizio di OpenStreetMap. Le ricerche non vengono salvate. Casa, Lavoro, carburante, lingua e orari scaricati restano sul dispositivo e si cancellano tutti dalla scheda Info. Se tocchi «Io sono qui» la cartina scarica da OpenStreetMap le immagini della zona in cui ti trovi; se apri il navigatore o Google Maps, i luoghi passano a Google.

## Sicurezza

- L'app non ha account, password, pagamenti né server propri: non c'è nulla da rubare su un server. Quello che salva resta sul dispositivo e si cancella dalla scheda Info.
- Gira solo il codice dell'app: una regola del browser (CSP, in `www/index.html`) blocca script scritti nella pagina o presi da altri siti e permette la rete solo verso i servizi elencati in «Fonti e licenze».
- Tutto ciò che arriva da fuori (nomi di fermate e linee, scioperi, ritardi, novità) viene mostrato solo come testo. Una prova di attacco, con dati manomessi apposta, lo controlla su tutte le schede.
- Gli orari arrivano solo da fonti ufficiali o da cataloghi pubblici, su collegamento protetto. Ogni notte un guardiano (`strumenti/guardia.py`) confronta ogni fonte con la notte prima: se ha perso più di metà delle corse o delle fermate, è vuota o ha le fermate fuori posto, non viene pubblicata, resta l'ultima copia buona e la fonte va «in verifica» (si vede nel riepilogo della notte e in `dati/stato.json`).
- Il lavoro notturno su GitHub ha permessi minimi, azioni fissate alla versione esatta e nessun segreto.
- Difetti noti nei programmi usati (errori di sicurezza già pubblicati in programmi di altri): si controllano ogni lunedì e prima di costruire l'app, per i programmi npm e per quelli Python del lavoro notturno. Come si fa e che cosa si è trovato l'ultima volta è scritto in `.claude/strumenti.md`. Nessun programma si aggiorna da solo. Gli avvisi automatici di GitHub (Dependabot e ricerca di chiavi dimenticate nel codice) si accendono dalle impostazioni del repository, alla voce «Advanced Security».
- Segnalazioni di sicurezza: dalle Issue del repository, senza pubblicare dettagli che permettano di ripetere il problema.

## Responsabilità

Non è un'app ufficiale e non è collegata a Stato, Regioni, Comuni, altri enti pubblici o aziende di trasporto.

Orari, percorsi e prezzi possono contenere errori o cambiare senza preavviso. Non siamo responsabili di errori di alcun genere, nei limiti consentiti dalla legge. Controlla sempre i canali ufficiali.
