#!/usr/bin/env python3
"""Prezzi medi dei carburanti dal Ministero delle Imprese e del Made in Italy (licenza IODL 2.0): media nazionale del giorno. Uso: carburanti.py uscita.json"""
import collections, json, re, sys, urllib.request
try:
    t = urllib.request.urlopen(urllib.request.Request('https://www.mimit.gov.it/images/stories/carburanti/MediaRegionaleStradale.csv', headers={'User-Agent': 'muoviamoci-in-coincidenza'}), timeout=60).read().decode('latin1').splitlines()
    g = re.search(r'(\d\d)-(\d\d)-(\d{4})', t[0]); v = collections.defaultdict(list)
    for r in t[2:]:
        x = r.split(';')
        if len(x) == 4 and (x[2] == 'SELF') == (x[1] in ('Benzina', 'Gasolio')): v[x[1]].append(float(x[3]))
    p = {k: round(sum(n) / len(n), 3) for k, n in v.items()}
    if not all(.3 < p.get(k, 0) < 4 for k in ('Benzina', 'Gasolio', 'GPL', 'Metano')): raise ValueError('prezzi fuori scala')
    json.dump({'data': f'{g[3]}-{g[2]}-{g[1]}', 'prezzi': p}, open(sys.argv[1], 'w')); print(p)
except Exception as e: print('carburanti: resta il file di prima,', e)
