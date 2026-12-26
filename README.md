# Muoviamoci in coincidenza

App gratuita che consiglia come spostarsi in auto, bus, treno, metro e nave, con i cambi giusti.

- **Lazio**: bus Astral, Cotral e ATAC, metro, tram, treni, navette e bus degli aeroporti di Fiumicino e Ciampino, navi per Ponza e Ventotene.
- **Resto d'Italia**: treni Trenitalia e Italo, FlixBus e BlaBlaCar Bus, e i mezzi locali delle città che pubblicano gli orari (Milano, Torino, Genova, Venezia, Verona, Bologna, Firenze, Napoli, Bari, Palermo, Catania, Cagliari e altre).

È un progetto indipendente, senza pubblicità e senza scopo commerciale, non collegato alle aziende di trasporto o agli aeroporti citati.

L'app si apre qui: https://sviluppoitaliadigitale.github.io/castelli-in-bus/

## Cosa c'è

- `www/`: l'app (pagina web, usata anche dentro l'app Android)
- `strumenti/`: scaricano i dati pubblici e li preparano per l'app
- `android/`: configurazione dell'app Android (Capacitor)
- `.github/workflows/orari.yml`: ogni notte aggiorna i dati e li mette online
- `.claude/strumenti.md`: registro di script e programmi usati, con fonte e licenza

## Cosa si aggiorna da solo

Il lavoro parte ogni notte, due volte: la seconda serve solo se la prima non è riuscita. Rilegge:

- gli orari di tutta Italia, per i prossimi giorni
- i luoghi che si possono cercare (comuni, scuole, ospedali, luoghi pubblici)
- i prezzi medi dei carburanti
- gli scioperi nazionali, quelli di Roma e del Lazio e quelli delle aziende delle altre città
- le partenze dei bus Rome Airport Bus e SIT tra gli aeroporti e Roma
- l'elenco delle stazioni con il tabellone ufficiale di RFI

Se gli orari scaricati sono incompleti il lavoro si ferma e resta online la versione di prima. Se non riesce uno dei dati di contorno (carburanti, scioperi, aeroporti, tabelloni), resta il file di prima e il resto si aggiorna lo stesso.

Per avviarlo a mano: Actions, «Aggiorna orari», Run workflow.

Per provarlo sul computer servono Node 22 o successivo e Python 3.10 o successivo:

```
npm ci
pip install overturemaps==2.2.0 shapely==2.2.0
bash strumenti/aggiorna.sh
```

Con `SOLO_LAZIO=1` davanti al comando si saltano i mezzi locali delle altre città e si fa prima.

## Binari e ritardi

Per i treni Trenitalia l'app mostra binario e ritardo poco prima della partenza. I dati arrivano da BusOne (https://busone.app), che li offre gratis a privati ed enti senza scopo di lucro, solo per usi non commerciali e citando la fonte. Chi vuole ripubblicare l'app come azienda o altra organizzazione deve prima chiedere il consenso scritto a BusOne.

L'app non copia i dati del sito di RFI: per ogni stazione apre il tabellone ufficiale.

## Da aggiornare a mano

- Le fasce garantite degli scioperi, in `www/scioperi.json` (date, orari e aziende arrivano da soli)
- Le tabelle dei prezzi dei biglietti, in `www/app.js` e `www/index.html`
- Frequenze e fermate delle navette degli aeroporti, in `www/index.html` e `strumenti/luoghi.py`
- Gli orari di Terravision e T.A.M. e l'elenco degli stalli dei bus, in `www/app.js`: il tabellone di adr.it non si può leggere in automatico
- Le rotte delle grandi navi per Sardegna e Sicilia, in `www/app.js`: le compagnie non pubblicano orari aperti

## Fonti e licenze

- Linee UdR: pagine pubbliche di Astral
- Roma: Roma Servizi per la Mobilità, licenza Creative Commons Attribuzione
- Cotral, Trenitalia e le aziende delle altre città: BusOne e dati aperti delle aziende, distribuiti da Transitous; BusOne solo per uso non commerciale e con attribuzione
- Italo: orari del Punto di accesso nazionale convertiti da Clément Desouche, licenza CC BY 4.0
- FlixBus, BlaBlaCar Bus (ODbL), Toremar, Delcomar: tramite Transitous
- Navi per Ponza e Ventotene: prossime corse pubblicate da laziomar.it
- Comuni, scuole e luoghi pubblici: OpenStreetMap (ODbL) e Overture Maps Foundation
- Prezzi dei carburanti: Ministero delle Imprese e del Made in Italy, licenza IODL 2.0
- Scioperi: Ministero delle Infrastrutture e dei Trasporti
- Strada in auto: routing.openstreetmap.de (FOSSGIS, OSRM), dati OpenStreetMap
- Meteo: Open-Meteo, licenza CC BY 4.0
- Treni in tempo reale: BusOne (https://busone.app) e Trenitalia
- Calcolo dei percorsi: minotor, licenza MIT
- Carattere Archivo: licenza SIL Open Font License

## Privacy

Il percorso si calcola sul telefono: partenza e destinazione non vengono inviate a nessuno. Orari, meteo, binari e ritardi si scaricano come file uguali per tutti. Solo se chiedi la strada in auto, partenza e arrivo vanno al servizio di OpenStreetMap. Ultime ricerche, Casa, Lavoro e carburante restano sul dispositivo e si azzerano dalla scheda Info.

## Responsabilità

Orari, percorsi e prezzi possono contenere errori o cambiare senza preavviso. Non siamo responsabili di errori di alcun genere, nei limiti consentiti dalla legge. Controlla sempre i canali ufficiali.
