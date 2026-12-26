#!/usr/bin/env python3
"""Collega le stazioni dei treni al tabellone ufficiale di RFI («Monitor Arrivi & Partenze live»), dove si leggono binario e ritardo.
L'app non copia quei dati: apre la pagina ufficiale della stazione giusta. Qui si legge, una volta al giorno, solo l'elenco delle
stazioni (nome e numero). Se il sito non risponde o i numeri non tornano resta il file di prima.
Uso: tabelloni.py cartella_di_lavoro uscita.json"""
import csv, html, io, json, os, re, sys, unicodedata, urllib.request, zipfile
D, OUT = sys.argv[1], sys.argv[2]
def fermo(m): print('tabelloni: resta il file di prima,', m); sys.exit(0)
def nn(s): return re.sub(r'[^a-z0-9]+', ' ', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode()).strip()
def chiave(s):
    # stesso nome scritto in modi diversi: «S.Maria», «Santa Maria», «Stazione ...», note tra parentesi
    s = re.sub(r'\(.*?\)|\bBinario \d.*$|\bCc\d+$', ' ', re.sub(r'^Stazione\s+', '', s, flags=re.I))
    return ' '.join('s' if w in ('santa', 'santo', 'san', 'sant', 'ss') else w for w in nn(s).split() if w not in ('di', 'del', 'della', 'dei', 'd', 'de'))
try:
    r = urllib.request.Request('https://iechub.rfi.it/ArriviPartenze/', headers={'User-Agent': 'Mozilla/5.0 (compatible; muoviamoci-in-coincidenza; elenco stazioni, una volta al giorno)'})
    h = urllib.request.urlopen(r, timeout=60).read().decode('utf8', 'replace')
except Exception as e: fermo(e)
R = {}
for i, n in re.findall(r'<option value="(\d+)"[^>]*>\s*([^<]+?)\s*</option>', h): R.setdefault(chiave(html.unescape(n)), int(i))
if len(R) < 2000: fermo(f'solo {len(R)} stazioni nell\'elenco')
# nomi abbreviati negli orari: scritti a mano, controllati il 26 dicembre 2026
ALIAS = {'Bologna C.Le': 'BOLOGNA CENTRALE', 'Torino Reb.Foss.': 'TORINO REBAUDENGO FOSSATA', 'Torino Grosseto': 'TORINO CORSO GROSSETO', 'Catania Aer.Font': 'CATANIA AEROPORTO FONTANAROSSA',
         'Pisa San Rossore': 'PISA/BINARI PISA S.ROSSORE', 'Rho Fiera Milano': 'RHO FIERA', 'Palermo Cardillo-Zen': 'PALERMO CARDILLO', 'Firenze S.M.Novella': 'FIRENZE SANTA MARIA NOVELLA',
         'Na Afragola Pes': 'NAPOLI AFRAGOLA PES', 'Piazza Amedeo': 'NAPOLI PIAZZA AMEDEO', 'Piazza Cavour': 'NAPOLI PIAZZA CAVOUR', 'Trieste Aeroporto': 'TRIESTE AIRPORT',
         'Palermo Lolli': 'LOLLI', 'Palermo Palazzo Reale-Orleans': 'PALAZZO REALE-ORLEANS'}
ALIAS = {chiave(a): chiave(b) for a, b in ALIAS.items()}
SENZA = {}
for k in R: SENZA.setdefault(k.replace(' ', ''), []).append(k)
def cerca(nome, largo):
    k = chiave(nome); k = ALIAS.get(k, k)
    if k in R: return R[k]
    if not largo: return None
    v = SENZA.get(k.replace(' ', ''), [])                      # «Sette Bagni» e «Settebagni»
    if len(v) == 1: return R[v[0]]
    v = [x for x in R if x.startswith(k + ' ')] if len(k) > 4 else []   # «Monterotondo» e «Monterotondo-Mentana»: solo se e' l'unica
    return R[v[0]] if len(v) == 1 else None
def fermate(z, scegli):
    with zipfile.ZipFile(z) as Z:
        for x in csv.DictReader(io.TextIOWrapper(Z.open('stops.txt'), 'utf8')):
            if scegli(x['stop_id'].split(':')[0]): yield x['stop_name']
out = {}
# sulla rete RFI viaggiano Trenitalia e Italo; Trenord anche su binari suoi, quindi per lei vale solo il nome identico
for n in fermate(f'{D}/unito.zip', lambda p: p in ('T', 'I')):
    i = cerca(n, True)
    if i: out[n] = i
z = f'{D}/zona-no.zip'
if os.path.exists(z):
    with zipfile.ZipFile(z) as Z: pre = {x['route_id'].split(':')[0] for x in csv.DictReader(io.TextIOWrapper(Z.open('routes.txt'), 'utf8')) if x['route_short_name'].startswith('Trenord|')}
    for n in fermate(z, lambda p: p in pre):
        i = cerca(n, False)
        if i: out.setdefault(n, i)
if len(out) < 1500: fermo(f'solo {len(out)} stazioni abbinate')
json.dump(dict(sorted(out.items())), open(OUT, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print('tabelloni', len(out), 'stazioni su', len(R), 'di RFI')
