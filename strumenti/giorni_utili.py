#!/usr/bin/env python3
"""Dice da quale giorno e per quanti giorni si preparano gli orari: quelli in cui il file di Roma e' valido per autobus e tram. Uso: giorni_utili.py cartella [massimo]
Se mancano anche quelli il file di Roma e' guasto: ci si ferma e resta online la versione di prima. Se manca solo la metro, tutta o qualche linea, si va avanti:
le sue stazioni restano con gli orari «non garantiti» e lo stato e' «degradato» (metro.py)."""
import csv, datetime as dt, io, os, sys, zipfile
from zoneinfo import ZoneInfo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import metro
z = zipfile.ZipFile(sys.argv[1] + '/roma.zip'); L = lambda n: csv.DictReader(io.TextIOWrapper(z.open(n), 'utf-8-sig')); MAX = int(sys.argv[2]) if len(sys.argv) > 2 else 8
oggi = dt.date.fromisoformat(os.environ['PROVA_OGGI']) if os.environ.get('PROVA_OGGI') else dt.datetime.now(ZoneInfo('Europe/Rome')).date()   # PROVA_OGGI: solo per le prove
c = metro.corse(L); g = metro.superficie(L, z.namelist(), [(oggi + dt.timedelta(i)).strftime('%Y%m%d') for i in range(MAX)], c)
if not g: sys.exit('Oggi mancano gli autobus e i tram nel file di Roma: mi fermo.')
for l, v in metro.mancanti(L, z.namelist(), g, c).items():
    if v['giorni']: print(f'ATTENZIONE, metro {l}: orari non validi per {len(v["giorni"])} giorni su {len(g)} (ultimo giorno nel file: {v["al"] or "nessuno"})', file=sys.stderr)
print(oggi.isoformat(), len(g), g[0], g[-1])
