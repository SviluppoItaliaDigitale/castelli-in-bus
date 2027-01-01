#!/usr/bin/env python3
"""Elenco dei luoghi cercabili: centri principali piu' fermate raggruppate per nome. Accanto scrive il calendario delle fermate (calendari.json, vedi fermate.py)
e, in centri-tenuti.json, i centri rimasti con l'ultima posizione verificata. Uso: luoghi.py unito.zip luoghi.json"""
import csv, io, json, os, re, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import fermate
r = {x[0]: x for x in list(csv.reader(io.TextIOWrapper(zipfile.ZipFile(sys.argv[1]).open('stops.txt'), 'utf-8')))[1:]}
# fermate censite dalle aziende ma senza corse nei giorni preparati (linee scolastiche o stagionali, festivi; file .ferme.json di prepara_gtfs.py).
# Senza questo elenco il catalogo non sarebbe completo: se manca ci si ferma
FERME = json.load(open(sys.argv[1] + '.ferme.json', encoding='utf8')); CAL = fermate.Calendari(sys.argv[1]); K = os.path.dirname(os.path.abspath(sys.argv[1]))
# i centri principali hanno una fermata fissa (centri.json): se stanotte non c'e' vale l'ultima posizione verificata, e si dice
CENTRI, TENUTI = fermate.centri({k: x[1:] for k, x in r.items()}, {x[0]: x[1:] for x in FERME}, K + '/stato/centri.json', fermate.time.strftime('%Y-%m-%d'))
def minusc(n): return re.sub(r"(^|[\s'.(/-])([a-zà-ù])", lambda k: k[1] + k[2].upper(), n.lower())
def bello(n):
    m = re.search(r'\((M[A-C][^)]*|H|FS[^)]*)\)$', n); coda = ''
    if m: coda = {'H': ', ospedale'}.get(m[1], ' (metro)' if m[1].startswith('M') else ' (FS)'); n = n[:m.start()].strip()
    n = n.lower().replace('p.za ', 'piazza ').replace('l.go ', 'largo ').replace('staz.ne ', 'stazione ')
    return ', '.join(re.sub(r"(^|[\s'./-])([a-zà-ù])", lambda k: k[1] + k[2].upper(), p.strip()) for p in n.split('/')) + coda
out = [[n, 'Centri', la, lo] for n, la, lo in CENTRI]; g = {}
out += [['Roma, Colosseo', 'Centri', 41.8902, 12.4922], ['Roma, San Pietro e Vaticano', 'Centri', 41.9022, 12.4577], ['Roma, piazza Venezia', 'Centri', 41.8959, 12.4826], ['Roma, piazza di Spagna', 'Centri', 41.9057, 12.4823]]
# aeroporto di Fiumicino: per le fermate delle navette il viaggio si calcola fino ai terminal, poi l'app aggiunge la navetta indicata in fondo
FCO = [41.794, 12.251]
out += [['Fiumicino aeroporto, terminal', 'Centri', *FCO]]
out += [['Fiumicino, ' + n, 'Centri', *FCO, 'Linea Parking'] for n in ['parcheggio Lunga Sosta', 'Parcheggio viola', 'Parcheggio arancione', 'Parcheggio blu', 'Parcheggio grigio', 'Parcheggio verde', 'PR19, Poste Italiane', 'uffici direzionali ADR e ITA Airways']]
out += [['Fiumicino, ' + n, 'Centri', *FCO, 'Airport Line'] for n in ['Cargo City', 'Hilton Garden Inn', 'Via Zara, Guardia di Finanza', 'PR17 e PR18, varco 5', 'Via Santoro, NPU', 'Museo delle Navi']]
# navetta gratuita interna di Ciampino, dal cartello dell'aeroporto
CIA = next((x for x in out if x[0] == 'Ciampino aeroporto'), None)
if CIA: out += [['Ciampino aeroporto, ' + n, 'Centri', CIA[2], CIA[3], 'Navetta Ciampino'] for n in ['parcheggio P6, autonoleggi', 'parcheggio P8, autonoleggi']]
# stazioni e capolinea principali del resto del Lazio
S = {x[1]: x for x in [*FERME, *r.values()] if x[0][:2] == 'T:'}   # anche le stazioni senza treni in questi giorni
for n in ['Viterbo Porta Romana', 'Civitavecchia', 'Ladispoli-Cerveteri', 'Bracciano', 'Orte', 'Fara Sabina', 'Rieti', 'Monterotondo', 'Tivoli', 'Zagarolo', 'Colleferro-Segni-Paliano', 'Anagni-Fiuggi', 'Frosinone', 'Cassino', 'Pomezia-S.Palomba', 'Aprilia', 'Anzio', 'Nettuno', 'Latina', 'Terracina', 'Formia']:
    x = next((v for k, v in S.items() if k.lower().replace(' ', '') == ('Stazione ' + n).lower().replace(' ', '')), None) or next((v for k, v in S.items() if n.split('-')[0].lower() in k.lower()), None)
    if x: out.append([x[1].replace('Stazione ', '') + ' stazione', 'Centri', float(x[2]), float(x[3])])
    else: print('stazione non trovata', n)
import collections, glob
fatti = {x[0].split(',')[0].split(' stazione')[0].lower() for x in out}
for f in sorted(glob.glob(K + '/udr-*.json')):
    if f.endswith('udr-4.json'): continue
    x = json.load(open(f))[-1]; c = collections.Counter(); aree = {l['area'] for l in x['linee']}
    for l in x['linee']:
        for t in l['tab']:
            for k, q in enumerate(t['fermate']): c[q] += sum(1 for v in t['corse'] if v['o'][k] is not None)
    m = collections.defaultdict(list)
    for q, n in c.items(): F = x['fermate'][q]; m[(F[2] or '').strip()].append((n * (2 if re.search(r'piazza|p\.zza|largo|centro|municipio', F[1], re.I) else 1), F))
    for a, v in sorted(m.items()):
        if not a or a.startswith('Roma') or (a not in aree and len(v) < 12): continue
        F = max(v, key=lambda y: y[0])[1]; n = re.sub(r'\s+', ' ', F[1]).strip(' ,'); n = minusc(n) if n == n.upper() else n
        out.append([a if n.lower() == a.lower() else f'{a}, {n}', 'Centri', F[3], F[4]])
# un luogo principale per ogni comune del Lazio: la fermata piu' servita vicino al centro. Posizioni da OpenStreetMap (ODbL), in comuni.json
from math import cos, radians, hypot
QUI = os.path.dirname(os.path.abspath(__file__)); km = lambda a, b, c, d: hypot(a - c, (b - d) * cos(radians(a))) * 111.2
corse = CAL.passaggi
P = [(q, x[1], float(x[2]), float(x[3])) for q, x in r.items() if corse[q]]; fatti = {re.sub(r' centro$', '', x[0].split(',')[0]).lower().replace('’', "'") for x in out if len(x) < 5}; vuoti = []
for c, la, lo in json.load(open(QUI + '/comuni.json')):
    if c.lower() in fatti: continue
    v = [(km(la, lo, x[2], x[3]), x) for x in P if abs(x[2] - la) < .06 and abs(x[3] - lo) < .08]; v = [y for y in v if y[0] < 6]
    if not v: vuoti.append(c); out.append([c, 'Centri', la, lo]); continue
    d0 = min(y[0] for y in v)
    x = max((y for y in v if y[0] <= max(d0 + .3, .9)), key=lambda y: (corse[y[1][0]] ** .5) * (1.6 if re.search(r'piazza|p\.?z?za|largo|centro|municipio|comune', y[1][1], re.I) else .3 if re.search(r'\bist|scuol|cimit|liceo|curva|bivio', y[1][1], re.I) else 1) / (1 + 2 * y[0]))[1]
    n = re.sub(r'\s+', ' ', x[1]).strip(' ,'); n = bello(n) if x[0][0] == 'R' and n == n.upper() else re.sub(r'\s*\(' + re.escape(c) + r'\)$', '', n, flags=re.I); n = minusc(n) if n == n.upper() else n
    n = re.sub(r'^' + re.escape(c) + r'\s*[|,-]\s*', '', n, flags=re.I).strip()
    n = '' if n.lower() == c.lower() else n; out.append([c + (', ' + n if n else ''), 'Centri', x[2], x[3]])
if vuoti: print('comuni senza fermate vicine:', ', '.join(vuoti))
# ospedali, universita', monumenti, centri commerciali e altri luoghi molto cercati. Posizioni da OpenStreetMap (ODbL)
out += [[n, t, la, lo] for n, la, lo, t in json.load(open(QUI + '/posti.json'))]
ENTI = {'A': 'Astral', 'R': 'Roma', 'C': 'Cotral', 'F': 'Treno', 'T': 'Treno', 'X': 'FlixBus', 'B': 'BlaBlaCar Bus', 'M': 'Porto'}
def metti(i, n, la, lo):
    e = ENTI[i[0]]; n = n if e != 'Roma' or n != n.upper() else bello(n)
    for x in g.setdefault((n, e), []):
        if abs(x[0]-la) + abs(x[1]-lo) < .004: x[2].append(i); return 0
    g[n, e].append((la, lo, [i])); return 1
for i, n, la, lo in r.values():
    la, lo = float(la), float(lo)
    if len(n.strip()) < 2 or not corse[i]: continue
    if i[0] in 'IZ': continue
    metti(i, n, la, lo)
# quelle senza corse restano cercabili, cosi' ogni paese e ogni frazione ha le sue anche durante le vacanze.
# Due fermate con lo stesso nome a pochi passi contano una volta, come le altre
nf = sum(metti(i, n, la, lo) for i, n, la, lo in FERME if len(n.strip()) >= 2 and i[0] in ENTI and i[0] not in 'IZ')
print('fermate senza corse in questi giorni:', len(FERME), 'lette,', nf, 'aggiunte alla ricerca')
VOCI = [()] * len(out)
for (n, e), v in sorted(g.items()): out += [[n, e, la, lo] for la, lo, _ in v]; VOCI += [CAL.voce(c) for _, _, c in v]
# citta' e paesi del resto d'Italia. Posizioni da Overture Maps Foundation e OpenStreetMap (ODbL)
out += [[n, 'Centri' if g else 'Paese', la, lo] for n, la, lo, g in json.load(open(QUI + '/italia.json'))]
open(sys.argv[2], 'w').write('[\n' + ',\n'.join(json.dumps(x, ensure_ascii=False) for x in out) + '\n]'); print(len(out))
CAL.scrivi(K + '/calendari.json', out, VOCI + [()] * (len(out) - len(VOCI)), {n: v['verificata'] for n, v in TENUTI.items()})
fermate.scrivi(K + '/centri-tenuti.json', TENUTI)

# controllo: ogni comune del Lazio deve essere trovabile
manca = [c for c, *_ in json.load(open(QUI + '/comuni.json')) if not any(x[0].lower().replace('’', "'").startswith(c.lower()) for x in out)]
if manca: sys.exit('comuni mancanti: ' + ', '.join(manca))
