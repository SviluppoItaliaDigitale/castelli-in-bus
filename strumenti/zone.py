#!/usr/bin/env python3
"""Per ogni zona d'Italia prepara l'elenco delle fermate locali (luoghi-ZONA.json) e la griglia che dice quale zona serve un punto (zone.json).
Ogni fermata e' [nome, azienda, latitudine, longitudine]; un quinto valore, 1, segna le stazioni dove fermano i treni.
Uso: zone.py cartella_di_lavoro cartella_di_uscita"""
import collections, csv, io, json, os, sys, zipfile
D, U = sys.argv[1:3]; celle = collections.defaultdict(collections.Counter); cella = lambda la, lo: f'{round(la * 4)},{round(lo * 4)}'
def fermate(f, ok):
    z = zipfile.ZipFile(f); L = lambda n: csv.reader(io.TextIOWrapper(z.open(n), 'utf-8'))
    treni = {r[0] for r in list(L('routes.txt'))[1:] if r[4] == '2'}; corse = {t[2] for t in L('trips.txt') if t[0] in treni}; usate, ferro = set(), set()
    for x in L('stop_times.txt'):
        if ok(x[3]):
            usate.add(x[3])
            if x[0] in corse: ferro.add(x[3])
    return sorted((x for x in list(L('stops.txt'))[1:] if x[0] in usate), key=lambda x: x[0] not in ferro), ferro
for x in fermate(f'{D}/unito.zip', lambda i: i[0] in 'ARCF')[0]: celle[cella(float(x[2]), float(x[3]))][''] += 1
for k in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonti.json'), encoding='utf8'))['zone']:
    f = f'{D}/zona-{k}.zip'
    if not os.path.exists(f): continue
    E = json.load(open(f + '.etichette.json')); g = {}; out = []
    tutte, ferro = fermate(f, lambda i: i[0] == 'Z')
    for i, n, la, lo in tutte:
        la, lo = float(la), float(lo); celle[cella(la, lo)][k] += 1; e = E.get(i.split(':')[0] + ':') or 'bus'; n = ' '.join(n.split())
        if len(n) < 2 or any(abs(a - la) + abs(b - lo) < .004 for a, b in g.get((n, e), [])): continue
        g.setdefault((n, e), []).append((la, lo)); out.append([n, e, round(la, 5), round(lo, 5)] + ([1] if i in ferro else []))
    json.dump(out, open(f'{U}/luoghi-{k}.json', 'w'), ensure_ascii=False, separators=(',', ':')); print(k, len(out), 'fermate,', sum(len(x) > 4 for x in out), 'stazioni')
json.dump({c: v.most_common(1)[0][0] for c, v in celle.items() if v.most_common(1)[0][0]}, open(f'{U}/dati/zone.json', 'w'), separators=(',', ':'))
