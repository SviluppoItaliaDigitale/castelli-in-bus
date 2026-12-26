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
        out.append([f'{a}, {n}', 'Centri', F[3], F[4]])
for i, n, la, lo in r.values():
    la, lo = float(la), float(lo)
    if not (41 < la < 43) or len(n.strip()) < 2: continue
    e = {'A': 'Astral', 'R': 'Roma', 'C': 'Cotral', 'F': 'Treno', 'T': 'Treno'}[i[0]]; n = n if e != 'Roma' or n != n.upper() else bello(n)
    for x in g.setdefault((n, e), []):
        if abs(x[0]-la) + abs(x[1]-lo) < .004: break
    else: g[n, e].append((la, lo))
for (n, e), v in sorted(g.items()): out += [[n, e, la, lo] for la, lo in v]
open(sys.argv[2], 'w').write('[\n' + ',\n'.join(json.dumps(x, ensure_ascii=False) for x in out) + '\n]'); print(len(out))
