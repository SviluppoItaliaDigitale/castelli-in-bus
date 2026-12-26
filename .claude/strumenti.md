# Registro degli strumenti

Cosa c'è in questo progetto, a cosa serve e da dove viene. Si aggiorna ogni volta che si aggiunge o si toglie qualcosa.

## Scritti per il progetto

Sono tutti in `strumenti/` e li avvia `strumenti/aggiorna.sh`, ogni notte, da GitHub Actions.

| Strumento | A cosa serve |
|---|---|
| `aggiorna.sh` | Mette in fila tutti i passi dell'aggiornamento notturno; se gli orari non tornano si ferma e resta online la versione di prima |
| `scarica.py` | Scarica gli orari pubblici (Astral, Roma, Cotral, Trenitalia, Italo, FlixBus, BlaBlaCar Bus, navi, aziende delle altre città) |
| `fonti.json` | Elenco delle fonti degli orari locali, zona per zona: da dove si scaricano, in che ordine si leggono, come si chiamano nell'app |
| `giorni_utili.py` | Dice da quale giorno e per quanti giorni gli orari sono completi |
| `prepara_gtfs.py` | Unisce gli orari in un archivio solo: il Lazio, oppure una delle nove zone d'Italia; toglie le corse che due fonti pubblicano uguali |
| `genera_orari.mjs` | Trasforma l'archivio nei file compatti che l'app legge (usa minotor) |
| `posti.py` | Rilegge scuole, luoghi pubblici, frazioni e città da OpenStreetMap e Overture Maps |
| `luoghi.py` | Prepara l'elenco dei luoghi che si possono cercare nell'app |
| `zone.py` | Prepara le fermate di ogni zona d'Italia, segna le stazioni dei treni e scrive la griglia che dice quale zona serve un punto |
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
| shapely | Dice in quale comune cade un punto | pip | BSD 3-Clause | 2.2.0 |
| Archivo | Carattere dell'app | github.com/Omnibus-Type/Archivo | SIL Open Font License 1.1 | file in `www/vendor` |
| actions/checkout, setup-node, cache, upload-pages-artifact, deploy-pages | Passi del lavoro notturno su GitHub | github.com/actions | MIT | fissate allo SHA in `orari.yml` |

Sono installati solo nel progetto, con la versione esatta, senza aggiornamento automatico.

## Servizi che l'app interroga mentre la usi

| Servizio | Per cosa | Condizioni |
|---|---|---|
| GitHub Pages (questo repository) | Orari e dati aggiornati | file uguali per tutti |
| Open-Meteo | Meteo nel disegno e avviso di maltempo | CC BY 4.0, sempre le stesse zone |
| BusOne, `proxy.busone.app/trenitalia/siri-et.xml` | Binario e ritardo dei treni Trenitalia, nei percorsi e nel tabellone delle stazioni | gratis per privati ed enti senza scopo di lucro, solo usi non commerciali, con attribuzione; le altre organizzazioni devono chiedere il consenso scritto |
| routing.openstreetmap.de (FOSSGIS) | Strada in auto, solo se la chiedi | partenza e arrivo vengono inviati al servizio |
| RFI, Viaggiatreno, siti degli aeroporti e delle compagnie, Google Voli | Si aprono come collegamenti | l'app non copia i loro dati |
