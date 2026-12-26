#!/usr/bin/env python3
"""Rilegge ogni giorno le partenze dei bus per Roma dai siti delle compagnie che le pubblicano in chiaro (Rome Airport Bus, SIT Bus Shuttle).
Se una pagina cambia forma o i numeri non tornano, per quella compagnia restano gli orari di prima. Uso: aeroporti.py uscita.json"""
import datetime as dt, html, json, os, re, sys, urllib.request
U = sys.argv[1]; prima = json.load(open(U)) if os.path.exists(U) else {'ore': {}, 'letto': {}}
def pagina(u):
    h = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'muoviamoci-in-coincidenza (aggiornamento orari, uso non commerciale)'}), timeout=40).read().decode('utf8', 'ignore')
    h = re.sub(r'(?s)<(script|style)[^>]*>.*?</\1>', ' ', h); h = re.sub(r'<(br|/p|/div|/tr|/h\d|/li|/td|/th)[^>]*>', '\n', h)
    return [re.sub(r'\s+', ' ', x).strip() for x in html.unescape(re.sub(r'<[^>]+>', ' ', h)).split('\n') if x.strip()]
ora = lambda x: (lambda m: f'{int(m[1]):02d}:{m[2]}' if m and int(m[1]) < 24 and int(m[2]) < 60 else None)(re.fullmatch(r'(\d{1,2})[.:\-](\d\d)', x.strip()))
def rab(righe, inizio):  # una riga sola: «Fiumicino – Roma Termini: 6.00 – 6.20 – …»
    r = next(x for x in righe if re.match(inizio + r'\s*:', x)); return [ora(t) for t in re.split(r'\s+[–-]\s+', r.split(':', 1)[1])]
def sit(righe, fermata):  # tabella: il nome della fermata e sotto un orario per riga
    i = next(k for k, x in enumerate(righe) if re.match(fermata, x) and k + 1 < len(righe) and ora(righe[k + 1])); v = []
    for x in righe[i + 1:]:
        if not ora(x): break
        v.append(ora(x))
    return v
FONTI = {'rab': ('https://romeairportbus.it/', lambda r: rab(r, r'Fiumicino\s*[–-]\s*Roma Termini')), 'rabc': ('https://romeairportbus.it/', lambda r: rab(r, r'Ciampino\s*[–-]\s*Roma Termini')),
         'sit': ('https://www.sitbusshuttle.com/fermate-e-orari/orari-fiumicino-roma/', lambda r: sit(r, r'Fiumicino Aeroporto'))}
ATTESI = {'rab': 29, 'rabc': 26, 'sit': 53}; oggi = dt.date.today().isoformat(); pagine = {}
for k, (u, leggi) in FONTI.items():
    try:
        if u not in pagine: pagine[u] = pagina(u)
        v = leggi(pagine[u]); n = len(prima['ore'].get(k, '').split()) or ATTESI[k]
        if None in v or not .6 * n <= len(v) <= 2 * n: raise ValueError(f'{len(v)} orari, prima {n}')
        prima['ore'][k] = ' '.join(sorted(set(v))); prima['letto'][k] = oggi; print(k, len(v), 'orari')
    except Exception as e: print(k, 'restano gli orari di prima:', e)
json.dump(prima, open(U, 'w'), separators=(',', ':'))
