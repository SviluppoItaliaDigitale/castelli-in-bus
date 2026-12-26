#!/usr/bin/env python3
"""Scarica gli orari pubblici: UdR Astral (pagine ufficiali), Roma Servizi per la Mobilita', Cotral e Trenitalia (BusOne via Transitous).
Uso: scarica.py cartella"""
import json, os, re, sys, time, urllib.request
D = sys.argv[1]; os.makedirs(D, exist_ok=True); UA = {'User-Agent': 'castelli-in-bus (aggiornamento orari, uso non commerciale)'}
def prendi(u):
    for i in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=180).read()
        except Exception as e:
            if i == 2: raise
            time.sleep(10)
buone = 0
for n in range(1, 12):
    try: h = prendi(f'https://udr{n}.astralspa.it/').decode('utf8')
    except Exception as e: print('UdR', n, 'senza portale:', e); continue
    m = re.search(r'(?:const|let|var) (ORARI|D) ?= ?(?=\[?\{"agenzia)', h)
    if not m: print('UdR', n, 'formato non riconosciuto'); continue
    o = json.JSONDecoder().raw_decode(h[m.end():])[0]
    if isinstance(o, dict): o['periodo'] = o.get('periodo') or o['feed']; o = [o]
    json.dump(o, open(f'{D}/udr-{n}.json', 'w'), ensure_ascii=False); buone += 1; print('UdR', n, len(o[-1]['linee']), 'linee')
if buone < 7: sys.exit('Troppo poche UdR lette: mi fermo e resta online la versione di prima.')
for nome, u in {'roma.zip': 'https://romamobilita.it/sites/default/files/rome_static_gtfs.zip', **{f'it_{x}.zip': f'https://api.transitous.org/gtfs/it_{x}.gtfs.zip' for x in ('Lazio-Cotral', 'Lazio-Cotral-Ferrovie', 'trenitalia')}}.items():
    b = prendi(u)
    if b[:2] != b'PK': sys.exit(nome + ': il file ricevuto non e\' uno zip')
    open(f'{D}/{nome}', 'wb').write(b); print(nome, len(b))
