#!/usr/bin/env python3
"""Per ogni zona d'Italia prepara l'elenco delle fermate locali (luoghi-ZONA.json) e la griglia che dice quale zona serve un punto (zone.json).
Ogni fermata e' [nome, azienda, latitudine, longitudine]; un quinto valore, 1, segna le stazioni dove fermano i treni.
Accanto scrive dati/ZONA-calendari.json: di che fonte e' ogni fermata, che giorni copre e in quali passa almeno una corsa (fermate.py).
La griglia ha celle di un quarto di grado: vince la zona con piu' passaggi alle fermate (contare le fermate non basta:
a Isernia quelle di una linea che arriva da Napoli sono piu' numerose di quelle dei bus del Molise). Sui confini fra regioni una cella cosi' grande toglie
i mezzi locali alla citta' che ha meno fermate (Isernia, Carrara): sotto la chiave "+" ci sono le celle di un ventesimo di grado
che vanno a una zona diversa da quella della cella grande. L'app guarda prima queste, poi la cella grande.
Di ogni zona ricorda dove passano i suoi mezzi (stato/celle-ZONA.json): se una notte la zona non si riesce a preparare e resta la copia
pubblicata la notte prima (tieni_zona.py), la griglia si fa con quei conti e la zona non perde le sue citta'.
Uso: zone.py cartella_di_lavoro cartella_di_uscita"""
import collections, csv, io, json, math, os, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import fermate as catalogo
D, U = sys.argv[1:3]; celle = collections.defaultdict(collections.Counter); fini = collections.defaultdict(collections.Counter)
giu = lambda v: math.floor(v + .5)  # come Math.round di JavaScript
cella = lambda la, lo: f'{giu(la * 4)},{giu(lo * 4)}'
MIE = collections.defaultdict(lambda: [collections.Counter(), collections.Counter()])   # per zona: passaggi nelle celle grandi e in quelle piccole
def conta(la, lo, k, n): celle[cella(la, lo)][k] += n; fini[giu(la * 20), giu(lo * 20)][k] += n; MIE[k][0][cella(la, lo)] += n; MIE[k][1][f'{giu(la * 20)},{giu(lo * 20)}'] += n
MEM = f'{D}/stato'; os.makedirs(MEM, exist_ok=True)
def fermate(f, ok):
    z = zipfile.ZipFile(f); L = lambda n: csv.reader(io.TextIOWrapper(z.open(n), 'utf-8'))
    treni = {r[0] for r in list(L('routes.txt'))[1:] if r[4] == '2'}; corse = {t[2] for t in L('trips.txt') if t[0] in treni}; usate, ferro = collections.Counter(), set()
    for x in L('stop_times.txt'):
        if ok(x[3]):
            usate[x[3]] += 1
            if x[0] in corse: ferro.add(x[3])
    return sorted((x for x in list(L('stops.txt'))[1:] if x[0] in usate), key=lambda x: x[0] not in ferro), ferro, usate
tutte, _, passaggi = fermate(f'{D}/unito.zip', lambda i: i[0] in 'ARCF')
for x in tutte: conta(float(x[2]), float(x[3]), '', passaggi[x[0]])
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import fonti
for k in fonti.leggi()['zone']:
    f = f'{D}/zona-{k}.zip'
    if not os.path.exists(f):
        # zona non preparata stanotte: se c'e' la copia tenuta (tieni_zona.py) entra nella griglia con i conti dell'ultima notte riuscita
        try:
            if not os.path.exists(f'{U}/dati/{k}-fermate.bin'): continue
            g, p = json.load(open(f'{MEM}/celle-{k}.json'))
            for c, n in g.items(): celle[c][k] += n
            for c, n in p.items(): i, j = map(int, c.split(',')); fini[i, j][k] += n
            print(k, 'tenuta la copia della notte prima:', len(g), 'celle')
        except Exception as e: print(k, 'copia tenuta ma senza i conti delle celle: per stanotte resta fuori dalla griglia', str(e)[:80])
        continue
    E = json.load(open(f + '.etichette.json')); g = {}; out = []; voci = []; CAL = catalogo.Calendari(f)
    def gia(n, e, la, lo, i):   # due fermate con lo stesso nome a pochi passi sono una voce sola: la seconda aggiunge le sue corse alla prima
        for a, b, c in g.get((n, e), []):
            if abs(a - la) + abs(b - lo) < .004: c.append(i); return True
        c = [i]; g.setdefault((n, e), []).append((la, lo, c)); voci.append(c); return False
    tutte, ferro, passaggi = fermate(f, lambda i: i[0] == 'Z')
    for i, n, la, lo in tutte:
        la, lo = float(la), float(lo); conta(la, lo, k, passaggi[i]); e = E.get(i.split(':')[0] + ':') or 'bus'; n = ' '.join(n.split())
        if len(n) < 2 or gia(n, e, la, lo, i): continue
        out.append([n, e, round(la, 5), round(lo, 5)] + ([1] if i in ferro else []))
    # fermate censite dalle aziende ma senza corse nei giorni preparati (linee scolastiche o stagionali; file .ferme.json di prepara_gtfs.py): restano cercabili,
    # cosi' ogni paese e ogni frazione ha le sue anche durante le vacanze. Non contano per la griglia delle zone
    nf = 0
    for i, n, la, lo in json.load(open(f + '.ferme.json', encoding='utf8')):
        if i[0] != 'Z': continue
        e = E.get(i.split(':')[0] + ':') or 'bus'; n = ' '.join(n.split())
        if len(n) < 2 or gia(n, e, la, lo, i): continue
        out.append([n, e, round(la, 5), round(lo, 5)]); nf += 1
    CAL.scrivi(f'{U}/dati/{k}-calendari.json', out, [CAL.voce(c) for c in voci])
    json.dump(out, open(f'{U}/luoghi-{k}.json', 'w'), ensure_ascii=False, separators=(',', ':')); print(k, len(out), 'fermate,', sum(len(x) > 4 for x in out), 'stazioni,', nf, 'senza corse in questi giorni')
    json.dump(MIE[k], open(f'{MEM}/celle-{k}.json.tmp', 'w'), separators=(',', ':')); os.replace(f'{MEM}/celle-{k}.json.tmp', f'{MEM}/celle-{k}.json')
G = {c: v.most_common(1)[0][0] for c, v in celle.items()}; piu = {}
# una cella piccola si scrive solo se la sua zona non e' quella di tutte le celle grandi che tocca
serve = lambda i, j, w: any(G.get(cella(i / 20 + a, j / 20 + b), '') != w for a in (-.0245, 0, .0245) for b in (-.0245, 0, .0245))
vicine = collections.defaultdict(collections.Counter)
for (i, j), v in fini.items():
    w = v.most_common(1)[0][0]
    if serve(i, j, w): piu[f'{i},{j}'] = w
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            if (i + a, j + b) not in fini: vicine[i + a, j + b].update(v)
# le celle piccole senza fermate prendono la zona delle celle accanto
for (i, j), v in vicine.items():
    w = v.most_common(1)[0][0]
    if serve(i, j, w): piu[f'{i},{j}'] = w
griglia = {c: w for c, w in G.items() if w}; print('griglia:', len(griglia), 'celle grandi,', len(piu), 'celle piccole di confine'); griglia['+'] = piu
json.dump(griglia, open(f'{U}/dati/zone.json', 'w'), separators=(',', ':'))
