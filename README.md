# Castelli in bus

App gratuita che consiglia come spostarsi con i mezzi pubblici tra Castelli Romani, Roma, aeroporti e Lazio.

È un progetto indipendente, senza pubblicità e senza scopo commerciale, non collegato ad Astral, Cotral, ATAC, Trenitalia o Aeroporti di Roma.

## Cosa c'è

- `www/`: l'app (pagina web, usata anche dentro l'app Android)
- `strumenti/`: scaricano gli orari pubblici e li preparano per l'app
- `android/`: configurazione dell'app Android (Capacitor)
- `.github/workflows/orari.yml`: ogni notte aggiorna gli orari e li mette online

## Come si aggiornano gli orari

Il lavoro parte da solo ogni notte. Per avviarlo a mano: Actions, «Aggiorna orari», Run workflow.

Se un file scaricato è incompleto, il lavoro si ferma e resta online la versione di prima.

Per provarlo sul computer servono Node 22 o successivo e Python 3.10 o successivo:

```
npm ci
bash strumenti/aggiorna.sh
```

## Da aggiornare a mano

- Le fasce garantite degli scioperi, in `www/scioperi.json` (le date arrivano da sole dal Ministero dei Trasporti)
- I prezzi dei biglietti e l'elenco dei terminal, in `www/app.js`
- Frequenze e fermate delle navette, in `www/index.html`

## Fonti e licenze

- Linee UdR: pagine pubbliche di Astral
- Roma: Roma Servizi per la Mobilità, licenza Creative Commons Attribuzione
- Cotral e Trenitalia: BusOne, tramite Transitous, solo per uso non commerciale e con attribuzione
- Calcolo dei percorsi: minotor, licenza MIT
- Carattere Archivo: licenza SIL Open Font License

## Responsabilità

Orari, percorsi e prezzi possono contenere errori o cambiare senza preavviso. Non siamo responsabili di errori di alcun genere, nei limiti consentiti dalla legge. Controlla sempre i canali ufficiali.
