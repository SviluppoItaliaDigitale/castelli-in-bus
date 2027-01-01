#!/usr/bin/env python3
"""La metro di Roma quando nel file di Roma i suoi orari mancano (deciso da Alessandro il 1° gennaio 2027): il resto si pubblica lo stesso, le stazioni
restano nel catalogo con gli orari «non garantiti» e nessuna corsa di metro si inventa. Si guarda linea per linea e giorno per giorno, cosi' il ritorno e'
automatico: appena il file ha di nuovo gli orari di una linea, quella linea torna come prima.
Un giorno vale per una linea se ha almeno un quarto delle corse di un giorno dello stesso tipo (a Natale, il giorno con meno corse, ne ha piu' di un terzo).
Le stazioni di una linea sparita dal file vengono dall'ultima copia verificata: quella delle notti prima (stato/metro.json) o metro_roma.json."""
import collections, json, os
import fermate
QUI = os.path.dirname(os.path.abspath(__file__)); SOGLIA = .25
LINEE = ('A', 'B', 'B1', 'C')
iso = lambda g: f'{g[:4]}-{g[4:6]}-{g[6:]}' if g else ''

def linea(r):
    """La linea di metro di una riga di routes.txt ('' se non e' metro)."""
    if r['route_type'] != '1': return ''
    n = (r['route_short_name'] or r['route_id']).strip(); return n[2:] if n.startswith('ME') else n

def corse(leggi):
    """Quante corse ha ogni servizio: {linea: {service_id: n}}; sotto '' autobus e tram."""
    L = {r['route_id']: linea(r) for r in leggi('routes.txt')}; out = collections.defaultdict(collections.Counter); out['']
    for t in leggi('trips.txt'): out[L.get(t['route_id'], '')][t['service_id']] += 1
    return out

def mancanti(leggi, nomi, giorni, c=None):
    """{linea: {al, giorni}}: i giorni, fra quelli chiesti, senza orari validi, e l'ultimo giorno che il file ha per quella linea."""
    c = c or corse(leggi); v = {k: n for k, n in c.items() if k}; out = {}
    cop = fermate.copertura(leggi, nomi, v, giorni, soglia=SOGLIA, sempre=True) if v else {}
    for l in sorted(set(LINEE) | set(v)):
        dal, al, buchi = cop.get(l, ('', '', [])); m = [g for g in giorni if not (dal and dal <= g <= al) or g in buchi]; out[l] = dict(dal=dal, al=al, giorni=m)
    return out

def superficie(leggi, nomi, giorni, c=None):
    """I primi giorni di fila in cui gli orari di autobus e tram di Roma sono validi. Se non c'e' nemmeno oggi il file di Roma e' guasto: ci si ferma."""
    c = c or corse(leggi); dal, al, buchi = fermate.copertura(leggi, nomi, {'': c['']}, giorni, sempre=True)['']; n = 0
    while n < len(giorni) and dal and dal <= giorni[n] <= al and giorni[n] not in buchi: n += 1
    return giorni[:n]

def catalogo(memoria, viste, data):
    """Le stazioni di ogni linea: {linea: {verificata, fermate: {codice: [nome, lat, lon]}}}. «viste» sono quelle del file di stanotte; per le linee che non ci sono
    vale la copia verificata piu' recente. Le linee viste si ricordano per le notti dopo."""
    s = json.load(open(os.path.join(QUI, 'metro_roma.json'), encoding='utf8')); out = {}
    for i, n, la, lo, ll in s['fermate']:
        for l in ll: out.setdefault(l, dict(verificata=s['verificata'], fermate={}))['fermate'][i] = [n, la, lo]
    try: mem = json.load(open(memoria, encoding='utf8')); mem = {l: v for l, v in mem.items() if v.get('verificata') and v.get('fermate')}
    except Exception: mem = {}
    for l, v in mem.items():
        if l not in out or v['verificata'] >= out[l]['verificata']: out[l] = v
    for l, v in viste.items():
        if v: out[l] = mem[l] = dict(verificata=data, fermate=v)
    os.makedirs(os.path.dirname(memoria), exist_ok=True); fermate.scrivi(memoria, mem, sort_keys=True); return out

def nome(n, linee):
    """«Termini, metro A»: la linea nel nome distingue la stazione dalla fermata dei bus che si chiama allo stesso modo."""
    return f"{n}, metro {'/'.join(l for l in sorted(linee) if not (l == 'B1' and 'B' in linee))}"
