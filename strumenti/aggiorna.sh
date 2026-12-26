#!/usr/bin/env bash
# Scarica gli orari, li unisce e aggiorna www/dati e www/luoghi.json. Se qualcosa non torna si ferma e non tocca nulla.
set -euo pipefail
cd "$(dirname "$0")/.."
D=lavoro; rm -rf "$D"; mkdir -p "$D"
python3 strumenti/scarica.py "$D"
read -r DAL N P U < <(python3 strumenti/giorni_utili.py "$D" 8)
python3 strumenti/prepara_gtfs.py "$D" "$D/roma.zip" "$D/unito.zip" "$P" "$U"
TZ=Europe/Rome node --max-old-space-size=6000 strumenti/genera_orari.mjs "$D/unito.zip" "$D/out" "$DAL" "$N"
python3 strumenti/luoghi.py "$D/unito.zip" "$D/luoghi.json"
python3 strumenti/scioperi.py www/scioperi.json
[ "$(stat -c %s "$D/luoghi.json")" -gt 500000 ]
grep -q "Lunga Sosta" "$D/luoghi.json"; grep -q "Cargo City" "$D/luoghi.json"; grep -q "Cassino" "$D/luoghi.json"
cp "$D/out/f-$DAL.bin" "$D/out/fermate.bin"; rm "$D"/out/f-*.bin
rm -rf www/dati; mkdir www/dati; cp "$D"/out/* www/dati/; cp "$D/luoghi.json" www/luoghi.json
echo "Orari pronti dal $DAL per $N giorni"
