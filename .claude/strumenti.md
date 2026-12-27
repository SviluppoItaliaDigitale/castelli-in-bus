# Registro degli strumenti

Cosa c'è in questo progetto, a cosa serve e da dove viene. Si aggiorna ogni volta che si aggiunge o si toglie qualcosa.

## Scritti per il progetto

Sono tutti in `strumenti/` e li avvia `strumenti/aggiorna.sh`, ogni notte, da GitHub Actions.

| Strumento | A cosa serve |
|---|---|
| `aggiorna.sh` | Mette in fila tutti i passi dell'aggiornamento notturno; se gli orari non tornano si ferma e resta online la versione di prima |
| `scarica.py` | Scarica gli orari pubblici (Astral, Roma, Cotral, Trenitalia, Italo, FlixBus, BlaBlaCar Bus, navi, aziende delle altre città, Punto di accesso nazionale) e tiene l'ultima copia buona di ogni fonte: se una notte una fonte non risponde o il file nuovo non vale ancora, resta quella |
| `fonti.py` | Dà agli altri script l'elenco delle fonti: `fonti.json` più quelle trovate da `catalogo.py` nella notte |
| `catalogo.py` | Legge il catalogo del Punto di accesso nazionale e l'elenco italiano di Transitous e aggiunge da solo le fonti nuove (solo aziende che non abbiamo già; da Transitous solo con licenza aperta scritta) |
| `catalogo_visti.json` | Fonti dei due cataloghi già guardate una per una il 26/12/2026: `catalogo.py` non le aggiunge da solo |
| `proroga.py` | Quando un orario pubblicato finisce sceglie, per ogni giorno successivo, un giorno di riferimento dello stesso tipo dentro l'ultimo orario: le linee restano e l'app avvisa |
| `novita.py` | Confronta le linee di stanotte con quelle delle notti prima e trova linee nuove, tornate o senza corse, fermate aggiunte o non più servite |
| `stato.py` | Riassume per l'app e per la pagina del lavoro su GitHub: orari finiti e tenuti online, fonti rimaste con la copia di prima, fonti nuove, novità |
| `netex.py` | Converte in GTFS i file NeTEx (profilo italiano, livello 1) del Punto di accesso nazionale: fermate, linee, corse e giorni di servizio |
| `air_campania.py` | Corregge i giorni di servizio di AIR Campania con i quadri orari PDF dell'azienda (corse scolastiche, vacanze, vigilie) |
| `calendario_campania.json` | Calendario scolastico della Campania, feste e riduzioni serali di AIR: da aggiornare a mano |
| `tracciati.py` | Prepara i tracciati delle linee per la cartina dai file delle aziende, alleggeriti e divisi in otto file per zona |
| `fonti.json` | Elenco delle fonti degli orari locali, zona per zona: da dove si scaricano, in che ordine si leggono, come si chiamano nell'app |
| `giorni_utili.py` | Dice da quale giorno e per quanti giorni gli orari sono completi |
| `prepara_gtfs.py` | Unisce gli orari in un archivio solo: il Lazio, oppure una delle dieci zone d'Italia; toglie le corse che due fonti pubblicano uguali; raccoglie i tracciati delle linee |
| `genera_orari.mjs` | Trasforma l'archivio nei file compatti che l'app legge (usa minotor) |
| `posti.py` | Rilegge scuole, luoghi pubblici, frazioni e città da OpenStreetMap e Overture Maps |
| `luoghi.py` | Prepara l'elenco dei luoghi che si possono cercare nell'app |
| `zone.py` | Prepara le fermate di ogni zona d'Italia, segna le stazioni dei treni e scrive la griglia che dice quale zona serve un punto: celle di un quarto di grado, più le celle piccole dei confini fra regioni; vince la zona con più passaggi alle fermate |
| `tabelloni.py` | Collega ogni stazione al suo tabellone ufficiale di RFI (legge solo l'elenco delle stazioni) |
| `carburanti.py` | Legge i prezzi medi dei carburanti dal Ministero delle Imprese e del Made in Italy |
| `aeroporti.py` | Rilegge le partenze dei bus per Roma dai siti di Rome Airport Bus e SIT Bus Shuttle |
| `scioperi.py` | Legge gli scioperi dal sito del Ministero dei Trasporti |

## Presi da fuori

| Strumento | A cosa serve | Fonte | Licenza | Versione |
|---|---|---|---|---|
| minotor | Calcolo dei percorsi, nell'app e nella preparazione degli orari | npm, github.com/aubryio/minotor | MIT | 13.0.5 |
| Capacitor (core, android, cli) | App Android | npm, capacitorjs.com | MIT | 8.5.3 |
| @capacitor/app | Tasto indietro nell'app Android | npm | MIT | 8.1.3 |
| overturemaps | Scarica i luoghi di Overture Maps | pip, overturemaps.org | MIT | 2.2.0 |
| shapely | Dice in quale comune cade un punto; alleggerisce i tracciati delle linee | pip | BSD 3-Clause | 2.2.0 |
| pdfplumber | Legge i quadri orari PDF di AIR Campania | pip, github.com/jsvine/pdfplumber | MIT | 0.11.11 |
| Leaflet | Cartina del percorso delle linee, nell'app | npm, leafletjs.com | BSD 2-Clause | 1.9.4, file in `www/vendor` |
| Archivo | Carattere dell'app | github.com/Omnibus-Type/Archivo | SIL Open Font License 1.1 | file in `www/vendor` |
| actions/checkout, setup-node, cache, upload-pages-artifact, deploy-pages | Passi del lavoro notturno su GitHub | github.com/actions | MIT | fissate allo SHA in `orari.yml` |

Sono installati solo nel progetto, con la versione esatta, senza aggiornamento automatico.

## Servizi che l'app interroga mentre la usi

| Servizio | Per cosa | Condizioni |
|---|---|---|
| GitHub Pages (questo repository) | Orari e dati aggiornati; `versione.json` dice all'app Android se ne esiste una più nuova | file uguali per tutti |
| Open-Meteo | Meteo nel disegno e avviso di maltempo | CC BY 4.0, sempre le stesse zone |
| BusOne, `proxy.busone.app/trenitalia/siri-et.xml` | Binario e ritardo dei treni Trenitalia, nei percorsi e nel tabellone delle stazioni | gratis per privati ed enti senza scopo di lucro, solo usi non commerciali, con attribuzione; le altre organizzazioni devono chiedere il consenso scritto |
| routing.openstreetmap.de (FOSSGIS) | Strada in auto, solo se la chiedi | partenza e arrivo vengono inviati al servizio |
| tile.openstreetmap.org | Sfondo della cartina delle linee, solo quando la apri | © OpenStreetMap contributors (ODbL); regole d'uso delle tessere: indirizzo unico, attribuzione visibile, niente tessere scaricate in anticipo o tenute da parte; l'app Android si presenta come «ItaliaMobilita» |
| RFI, Viaggiatreno, siti degli aeroporti e delle compagnie, Google Voli | Si aprono come collegamenti | l'app non copia i loro dati |

## Siti che il lavoro notturno legge

| Sito | Per cosa | Come |
|---|---|---|
| Punto di accesso nazionale, `www.cciss.it/nap` | Orari NeTEx di Regioni e aziende (elenco in `fonti.json`, voce `nap`) | un file al secondo; dopo quattro errori di fila restano le copie tenute; il catalogo si legge una volta per notte (tre richieste) |
| `aircampania.it/linee-e-orari` | Quadri orari PDF di AIR Campania, per correggere il calendario | la pagina una volta per notte; i PDF una volta sola, uno al secondo |

## Attività programmate

Non stanno in questo repository: sono attività di Claude nell'account di Alessandro. Si fermano dalle impostazioni dell'attività.

| Attività | A cosa serve | Quando | Limiti | Origine |
|---|---|---|---|---|
| «Italia mobilità: controllo settimanale del lavoro notturno» | Legge com'è andato il lavoro notturno nella settimana (notti riuscite e fallite, `dati/stato.json`), sistema ciò che si rompe negli script di `strumenti/` e scrive una riga nel registro del progetto | Ogni lunedì alle 9:37, ora italiana | Non cambia l'app (`www/`), non costruisce file Android, non aggiunge fonti senza licenza aperta scritta; se una correzione non riesce in due tentativi la annulla | Creata il 27/12/2026 con il sì di Alessandro |

