#!/usr/bin/env python3
"""Elenco dei luoghi cercabili: centri principali piu' fermate raggruppate per nome. Uso: luoghi.py unito.zip luoghi.json"""
import csv, io, json, re, sys, zipfile
r = {x[0]: x for x in list(csv.reader(io.TextIOWrapper(zipfile.ZipFile(sys.argv[1]).open('stops.txt'), 'utf-8')))[1:]}
C = [('Ariccia, largo Savelli','C:f3562'),('Genzano di Roma centro','A:GnzR1_SR-004'),('Albano Laziale, piazza Mazzini','A:Albn1-001'),('Castel Gandolfo centro','A:Csgf3-002'),('Marino, piazza San Barnaba','A:Mrno2-020'),('Ciampino stazione','T:08650'),('Ciampino aeroporto','R:82573'),('Frascati, piazza Roma','A:Grfr1-040'),('Grottaferrata, piazza De Gasperi','A:Grfr2-001'),('Rocca di Papa, piazza della Repubblica','A:LA3-006'),('Velletri, piazza Garibaldi','A:Vltr2-001'),('Lariano, piazza Sant’Eurosia','A:Lrno4-001'),('Lanuvio, parcheggio cimitero','A:Lnvo_Montegiove_Campus-001'),('Nemi centro','A:Nmi1_B-001'),('Monte Compatri, piazza Garibaldi','A:MtCp1-001'),('Monte Porzio Catone, piazza Borghese','A:Mprc1-001'),('Cecchina stazione','T:08732'),('Campoleone stazione','A:Arcc2-001'),('Santa Palomba stazione','A:Albn1_sc_m-002'),('Ospedale dei Castelli (NOC)','A:Albn_Noc-016'),('Tor Vergata, Policlinico','R:80762'),('Roma Termini','T:08409'),('Roma Ostiense','T:08406'),('Roma Trastevere','T:08405'),('Roma Tuscolana','T:08408'),('Roma Anagnina (metro A)','R:05019'),('Roma Laurentina (metro B)','R:05022'),('Roma Tiburtina','T:08217'),('Albano Laziale stazione','T:08704'),('Castel Gandolfo stazione','T:08703'),('Marino stazione','T:08701'),('Frascati stazione','T:08751'),('Velletri stazione','T:08734'),('Lanuvio stazione','T:08733'),('Pavona stazione','T:08731')]
def minusc(n): return re.sub(r"(^|[\s'.(/-])([a-zà-ù])", lambda k: k[1] + k[2].upper(), n.lower())
def bello(n):
    m = re.search(r'\((M[A-C][^)]*|H|FS[^)]*)\)$', n); coda = ''
    if m: coda = {'H': ', ospedale'}.get(m[1], ' (metro)' if m[1].startswith('M') else ' (FS)'); n = n[:m.start()].strip()
    n = n.lower().replace('p.za ', 'piazza ').replace('l.go ', 'largo ').replace('staz.ne ', 'stazione ')
    return ', '.join(re.sub(r"(^|[\s'./-])([a-zà-ù])", lambda k: k[1] + k[2].upper(), p.strip()) for p in n.split('/')) + coda
out = [[n, 'Centri', float(r[i][2]), float(r[i][3])] for n, i in C]; g = {}
out += [['Roma, Colosseo', 'Centri', 41.8902, 12.4922], ['Roma, San Pietro e Vaticano', 'Centri', 41.9022, 12.4577], ['Roma, piazza Venezia', 'Centri', 41.8959, 12.4826], ['Roma, piazza di Spagna', 'Centri', 41.9057, 12.4823]]
# aeroporto di Fiumicino: per le fermate delle navette il viaggio si calcola fino ai terminal, poi l'app aggiunge la navetta indicata in fondo
FCO = [41.794, 12.251]
out += [['Fiumicino aeroporto, terminal', 'Centri', *FCO]]
out += [['Fiumicino, ' + n, 'Centri', *FCO, 'Linea Parking'] for n in ['parcheggio Lunga Sosta', 'Parcheggio viola', 'Parcheggio arancione', 'Parcheggio blu', 'Parcheggio grigio', 'Parcheggio verde', 'PR19, Poste Italiane', 'uffici direzionali ADR e ITA Airways']]
out += [['Fiumicino, ' + n, 'Centri', *FCO, 'Airport Line'] for n in ['Cargo City', 'Hilton Garden Inn', 'Via Zara, Guardia di Finanza', 'PR17 e PR18, varco 5', 'Via Santoro, NPU', 'Museo delle Navi']]
# navetta gratuita interna di Ciampino, dal cartello dell'aeroporto
CIA = next(x for x in out if x[0] == 'Ciampino aeroporto')
out += [['Ciampino aeroporto, ' + n, 'Centri', CIA[2], CIA[3], 'Navetta Ciampino'] for n in ['parcheggio P6, autonoleggi', 'parcheggio P8, autonoleggi']]
# stazioni e capolinea principali del resto del Lazio
S = {x[1]: x for x in r.values() if x[0][:2] == 'T:'}
for n in ['Viterbo Porta Romana', 'Civitavecchia', 'Ladispoli-Cerveteri', 'Bracciano', 'Orte', 'Fara Sabina', 'Rieti', 'Monterotondo', 'Tivoli', 'Zagarolo', 'Colleferro-Segni-Paliano', 'Anagni-Fiuggi', 'Frosinone', 'Cassino', 'Pomezia-S.Palomba', 'Aprilia', 'Anzio', 'Nettuno', 'Latina', 'Terracina', 'Formia']:
    x = next((v for k, v in S.items() if k.lower().replace(' ', '') == ('Stazione ' + n).lower().replace(' ', '')), None) or next((v for k, v in S.items() if n.split('-')[0].lower() in k.lower()), None)
    if x: out.append([x[1].replace('Stazione ', '') + ' stazione', 'Centri', float(x[2]), float(x[3])])
    else: print('stazione non trovata', n)
import collections, glob, os
K = os.path.dirname(os.path.abspath(sys.argv[1])); fatti = {x[0].split(',')[0].split(' stazione')[0].lower() for x in out}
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
corse = collections.Counter(x[3] for x in csv.reader(io.TextIOWrapper(zipfile.ZipFile(sys.argv[1]).open('stop_times.txt'), 'utf-8')))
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
        if abs(x[0]-la) + abs(x[1]-lo) < .004: return 0
    g[n, e].append((la, lo)); return 1
for i, n, la, lo in r.values():
    la, lo = float(la), float(lo)
    if len(n.strip()) < 2 or not corse[i]: continue
    if i[0] in 'IZ': continue
    metti(i, n, la, lo)
# fermate censite dalle aziende ma senza corse nei giorni preparati (linee scolastiche o stagionali; file .ferme.json di prepara_gtfs.py): restano cercabili,
# cosi' ogni paese e ogni frazione ha le sue anche durante le vacanze. Due fermate con lo stesso nome a pochi passi contano una volta, come le altre
try: ferme = json.load(open(sys.argv[1] + '.ferme.json'))
except Exception as ex: ferme = []; print('fermate senza corse: file non letto,', ex)
nf = sum(metti(i, n, la, lo) for i, n, la, lo in ferme if len(n.strip()) >= 2 and i[0] in ENTI and i[0] not in 'IZ')
print('fermate senza corse in questi giorni:', len(ferme), 'lette,', nf, 'aggiunte alla ricerca')
for (n, e), v in sorted(g.items()): out += [[n, e, la, lo] for la, lo in v]
# citta' e paesi del resto d'Italia. Posizioni da Overture Maps Foundation e OpenStreetMap (ODbL)
out += [[n, 'Centri' if g else 'Paese', la, lo] for n, la, lo, g in json.load(open(QUI + '/italia.json'))]
open(sys.argv[2], 'w').write('[\n' + ',\n'.join(json.dumps(x, ensure_ascii=False) for x in out) + '\n]'); print(len(out))

# controllo: ogni comune del Lazio deve essere trovabile
manca = [c for c, *_ in json.load(open(QUI + '/comuni.json')) if not any(x[0].lower().replace('’', "'").startswith(c.lower()) for x in out)]
if manca: sys.exit('comuni mancanti: ' + ', '.join(manca))
