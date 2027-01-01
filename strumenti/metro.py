#!/usr/bin/env python3
"""La metro di Roma quando nel file di Roma i suoi orari mancano (deciso da Alessandro il 1° gennaio 2027): il resto si pubblica lo stesso, le stazioni
restano nel catalogo con gli orari «non garantiti» e nessuna corsa di metro si inventa. Si guarda linea per linea e giorno per giorno, cosi' il ritorno e'
automatico: appena il file ha di nuovo gli orari di una linea, quella linea torna come prima.
Un giorno vale per una linea se ha almeno un quarto delle corse di un giorno dello stesso tipo (a Natale, il giorno con meno corse, ne ha piu' di un terzo).
Le stazioni sparite dal file, una sola o tutta la linea, vengono dall'ultima copia verificata: quella delle notti prima (stato/metro.json) o metro_roma.json."""
import collections, datetime as dt, json, os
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

def catalogo(memoria, viste, data, base=None):
    """Le stazioni di ogni linea: {linea: {codice: [nome, lat, lon, verificata]}}, dove «verificata» e' l'ultimo giorno in cui la fermata era nel file.
    E' un inventario che si somma: metro_roma.json, le notti prima e il file di stanotte («viste»); di ogni fermata vale la copia piu' recente. Una fermata che
    manca resta con la sua data, anche se il resto della linea c'e'. Si toglie solo se e' scritta fra le «cessate» di metro_roma.json, con il giorno e la fonte
    ufficiale che dice che ha chiuso o che ha cambiato codice; se poi torna nel file dopo quel giorno, vale il file."""
    s = base or json.load(open(os.path.join(QUI, 'metro_roma.json'), encoding='utf8')); out = {}
    def segna(l, i, f):
        v = out.setdefault(l, {}); v[i] = f if i not in v or f[3] >= v[i][3] else v[i]
    for i, n, la, lo, ll in s['fermate']:
        for l in ll: segna(l, i, [n, la, lo, s['verificata']])
    try: mem = json.load(open(memoria, encoding='utf8')).items()
    except Exception: mem = ()
    for l, v in mem:   # una voce fatta male si salta, le altre valgono. Le memorie scritte prima avevano un giorno solo per tutta la linea
        try: voci = [(i, [str(f[0]), float(f[1]), float(f[2]), dt.date.fromisoformat(f[3] if len(f) > 3 else v['verificata']).isoformat()]) for i, f in v['fermate'].items()]
        except Exception: print('metro', l, ': memoria illeggibile, valgono le altre copie'); continue
        for i, f in voci: segna(l, i, f)
    for l, v in viste.items():
        for i, f in v.items(): segna(l, i, [*f[:3], data])
    for i, c in s.get('cessate', {}).items():
        assert c.get('fonte') and c.get('data'), f'fermata cessata senza giorno o senza fonte ufficiale: {i}'
        for v in out.values():
            if i in v and v[i][3] < c['data']: del v[i]
    os.makedirs(os.path.dirname(memoria), exist_ok=True); fermate.scrivi(memoria, {l: dict(verificata=max(f[3] for f in v.values()), fermate=v) for l, v in out.items() if v}, sort_keys=True); return out

def nome(n, linee):
    """«Termini, metro A»: la linea nel nome distingue la stazione dalla fermata dei bus che si chiama allo stesso modo."""
    return f"{n}, metro {'/'.join(l for l in sorted(linee) if not (l == 'B1' and 'B' in linee))}"
