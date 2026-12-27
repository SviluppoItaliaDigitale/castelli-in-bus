#!/usr/bin/env bash
# Scarica gli orari di tutta Italia, li unisce e aggiorna www/dati, i luoghi, i carburanti, gli scioperi, i bus degli aeroporti e l'elenco dei tabelloni.
# Se qualcosa negli orari non torna si ferma e non tocca nulla.
set -euo pipefail
cd "$(dirname "$0")/.."
D=lavoro; mkdir -p "$D"
# con SENZA_SCARICO=1 si riusano i file gia' scaricati (per le prove sul proprio computer)
# prima dello scarico catalogo.py guarda se nei cataloghi pubblici ci sono fonti nuove e le aggiunge da solo (se non riesce restano quelle note)
if [ -z "${SENZA_SCARICO:-}" ]; then
  find "$D" -mindepth 1 -maxdepth 1 ! -name overture ! -name air ! -name tenuti ! -name stato -exec rm -rf {} +
  python3 strumenti/catalogo.py "$D" || echo "catalogo: non letto, restano le fonti note"
  python3 strumenti/scarica.py "$D"
fi
read -r DAL N P U < <(python3 strumenti/giorni_utili.py "$D" 8)
python3 strumenti/prepara_gtfs.py "$D" "$D/roma.zip" "$D/unito.zip" "$P" "$U"
TZ=Europe/Rome node --max-old-space-size=6000 strumenti/genera_orari.mjs "$D/unito.zip" "$D/out" "$DAL" "$N"
python3 strumenti/posti.py "$D" || echo "posti: errore imprevisto, restano i file di prima"
python3 strumenti/luoghi.py "$D/unito.zip" "$D/luoghi.json"
# resto d'Italia, una zona per volta o due insieme; se una non riesce le altre restano e l'app, li', usa solo treni e bus a lunga percorrenza
mkdir -p "$D/zone/dati"
zona() {
  local Z=$1
  if ( python3 strumenti/prepara_gtfs.py "$D" "$D/roma.zip" "$D/zona-$Z.zip" "$P" "$U" "$Z" \
    && TZ=Europe/Rome node --max-old-space-size=5000 strumenti/genera_orari.mjs "$D/zona-$Z.zip" "$D/oz-$Z" "$DAL" "$N" \
    && cp "$D/oz-$Z/f-$DAL.bin" "$D/zone/dati/$Z-fermate.bin" && for F in "$D/oz-$Z"/o-*.bin; do cp "$F" "$D/zone/dati/$Z-$(basename "$F")"; done \
    && for F in "$D/zona-$Z.zip.tracciati"-*.json; do [ -e "$F" ] && cp "$F" "$D/zone/dati/$Z-tracciati-${F##*-}" || true; done ) > "$D/zona-$Z.log" 2>&1
  then echo "zona $Z pronta"; else echo "zona $Z saltata"; tail -n 5 "$D/zona-$Z.log" || true; rm -f "$D/zona-$Z.zip" "$D/zone/dati/$Z-"*; fi
}
if [ -z "${SOLO_LAZIO:-}" ]; then
  read -r -a ZZ < <(python3 strumenti/fonti.py)
  # due alla volta solo se c'e' memoria per farlo (almeno 12 GB), altrimenti una dopo l'altra
  if [ "$(awk '/MemTotal/{print int($2/1048576)}' /proc/meminfo)" -ge 12 ]; then
    ( for ((i = 0; i < ${#ZZ[@]}; i += 2)); do zona "${ZZ[i]}"; done ) & ( for ((i = 1; i < ${#ZZ[@]}; i += 2)); do zona "${ZZ[i]}"; done ) & wait
  else for Z in "${ZZ[@]}"; do zona "$Z"; done; fi
fi
python3 strumenti/zone.py "$D" "$D/zone"
# novita' sui percorsi (confronto con le notti prima) e stato delle fonti (orari finiti, copie tenute, fonti nuove):
# se uno dei due non riesce l'app resta senza quell'informazione e gli orari si aggiornano lo stesso
python3 strumenti/novita.py "$D" && cp "$D/novita.json" "$D/zone/dati/novita.json" || echo "novita': errore imprevisto, per stanotte niente confronto dei percorsi"
python3 strumenti/stato.py "$D" "$D/zone/dati/stato.json" || echo "stato delle fonti: errore imprevisto"
# dati di contorno: se uno di questi non riesce resta il file di prima e gli orari si aggiornano lo stesso
python3 strumenti/tabelloni.py "$D" www/rfi.json || echo "tabelloni: errore imprevisto, resta il file di prima"
python3 strumenti/carburanti.py www/carburanti.json || echo "carburanti: errore imprevisto, resta il file di prima"
python3 strumenti/aeroporti.py www/aeroporti.json || echo "aeroporti: errore imprevisto, resta il file di prima"
python3 strumenti/scioperi.py www/scioperi.json || echo "scioperi: errore imprevisto, resta il file di prima"
for F in www/rfi.json www/carburanti.json www/aeroporti.json www/scioperi.json; do python3 -c 'import json,sys; json.load(open(sys.argv[1], encoding="utf8"))' "$F"; done
[ "$(stat -c %s "$D/luoghi.json")" -gt 500000 ]
grep -q "Lunga Sosta" "$D/luoghi.json"; grep -q "Cargo City" "$D/luoghi.json"; grep -q "Cassino" "$D/luoghi.json"
cp "$D/out/f-$DAL.bin" "$D/out/fermate.bin"; rm "$D"/out/f-*.bin
# tracciati delle linee per la cartina (se mancano l'app unisce le fermate)
for F in "$D/unito.zip.tracciati"-*.json; do [ -e "$F" ] && cp "$F" "$D/out/tracciati-${F##*-}" || true; done
rm -rf www/dati; mkdir www/dati; cp "$D"/out/* www/dati/; cp "$D/luoghi.json" www/luoghi.json; cp "$D"/zone/dati/* www/dati/; rm -f www/luoghi-??.json; cp "$D"/zone/luoghi-*.json www/ 2>/dev/null || true
printf '{"giorno":"%s","ora":"%s"}' "$(TZ=Europe/Rome date +%F)" "$(TZ=Europe/Rome date +%H:%M)" > www/dati/aggiornato.json
echo "Orari pronti dal $DAL per $N giorni"
