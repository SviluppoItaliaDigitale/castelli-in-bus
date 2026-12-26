#!/usr/bin/env python3
"""Dice da quale giorno e per quanti giorni gli orari sono completi (metro di Roma compresa). Uso: giorni_utili.py cartella [massimo]"""
import collections, csv, datetime as dt, io, sys, zipfile
from zoneinfo import ZoneInfo
z = zipfile.ZipFile(sys.argv[1] + '/roma.zip'); L = lambda n: csv.DictReader(io.TextIOWrapper(z.open(n), 'utf-8-sig')); MAX = int(sys.argv[2]) if len(sys.argv) > 2 else 8
metro = {r['route_id'] for r in L('routes.txt') if r['route_type'] == '1'}; serv = {t['service_id']: 1 for t in L('trips.txt') if t['route_id'] in metro}
g = collections.Counter(c['date'] for c in L('calendar_dates.txt') if c['service_id'] in serv and c['exception_type'] == '1'); oggi = dt.datetime.now(ZoneInfo('Europe/Rome')).date(); n = 0
while n < MAX and g[(oggi + dt.timedelta(n)).strftime('%Y%m%d')]: n += 1
if not n: sys.exit('Oggi manca la metro nel file di Roma: mi fermo.')
print(oggi.isoformat(), n, oggi.strftime('%Y%m%d'), (oggi + dt.timedelta(n - 1)).strftime('%Y%m%d'))
