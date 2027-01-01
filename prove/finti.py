"""Dati finti per le prove: una cartella di lavoro piccola, con la stessa forma di quella vera, e gli script della notte fatti girare li' dentro."""
import csv, io, json, os, subprocess, sys, zipfile
QUI = os.path.dirname(os.path.abspath(__file__)); STRUMENTI = os.path.join(QUI, '..', 'strumenti'); sys.path.insert(0, STRUMENTI)
CENTRI = json.load(open(os.path.join(STRUMENTI, 'centri.json'), encoding='utf8'))

def gtfs(f, fermate, corse, servizi, ente='Ditta', tipo=3, linee=None):
    """fermate {codice: (nome, lat, lon)}; corse [(servizio, [(codice, 'hh:mm')...])] con in piu', se serve, l'azienda (o la linea, se «linee» dice {nome: tipo}); servizi {servizio: [AAAAMMGG...]}."""
    enti = sorted({c[2] if len(c) > 2 else ente for c in corse} | ({ente} if not corse else set()))
    def testo(h, righe): b = io.StringIO(); w = csv.writer(b); w.writerow(h); w.writerows(righe); return b.getvalue()
    with zipfile.ZipFile(f, 'w') as z:
        z.writestr('agency.txt', testo(['agency_id', 'agency_name'], [(f'a{i}', e) for i, e in enumerate(enti)]))
        z.writestr('routes.txt', testo(['route_id', 'agency_id', 'route_short_name', 'route_long_name', 'route_type'], [(f'r{i}', f'a{i}', e if linee and e in linee else f'L{i}', f'Linea {i}', (linee or {}).get(e, tipo)) for i, e in enumerate(enti)]))
        z.writestr('trips.txt', testo(['route_id', 'service_id', 'trip_id', 'trip_headsign'], [(f'r{enti.index(c[2] if len(c) > 2 else ente)}', c[0], f't{i}', 'Arrivo') for i, c in enumerate(corse)]))
        z.writestr('stops.txt', testo(['stop_id', 'stop_name', 'stop_lat', 'stop_lon'], [(k, *v) for k, v in fermate.items()]))
        z.writestr('stop_times.txt', testo(['trip_id', 'arrival_time', 'departure_time', 'stop_id', 'stop_sequence'], [(f't{i}', o + ':00', o + ':00', q, n) for i, c in enumerate(corse) for n, (q, o) in enumerate(c[1])]))
        z.writestr('calendar_dates.txt', testo(['service_id', 'date', 'exception_type'], [(s, d, 1) for s, v in servizi.items() for d in v]))

def udr(f, fermate, feriali, dal, al, festivi=()):
    """Una UdR Astral: fermate [[codice, nome, comune, lat, lon]]; una linea che le tocca tutte nei giorni feriali (e una corsa fra le prime due nei festivi)."""
    tab = [dict(svc='fer', fermate=list(range(len(fermate))), corse=[dict(o=[480 + 5 * k for k in range(len(fermate))]), dict(o=[900 + 5 * k for k in range(len(fermate))])])]
    if festivi: tab.append(dict(svc='fes', fermate=[len(fermate) - 2, len(fermate) - 1], corse=[dict(o=[600, 610])]))
    x = dict(agenzia='Astral', periodo=dict(dal=dal, al=al), servizi=dict(fer=dict(date=feriali), **(dict(fes=dict(date=list(festivi))) if festivi else {})), fermate=fermate,
             linee=[dict(id='1', n='1', area='Prova', nome='Linea di prova', tab=tab)])
    json.dump([x], open(f, 'w'))

def lancia(*a, **k):
    r = subprocess.run([sys.executable, *a], capture_output=True, text=True, env={**os.environ, 'TZ': 'Europe/Rome'}, **k)
    if r.returncode: raise AssertionError(f'{a[0]} uscito con {r.returncode}:\n{r.stdout[-1500:]}\n{r.stderr[-3000:]}')
    return r.stdout

FERIALI = ['20261228', '20261229', '20261230', '20261231', '20270104', '20270105', '20270107', '20270108', '20270111', '20270112']
TUTTI = sorted(FERIALI + ['20270101', '20270102', '20270103', '20270106', '20270109', '20270110'])

def cartella(D, senza=(), roma_senza=(), cotral=FERIALI, cotral_manca=False):
    """I centri principali distribuiti nelle loro fonti. «senza»: codici che la fonte non pubblica piu'. Di Capodanno Astral passa solo alle ultime due fermate."""
    di = lambda p: {c['codice'][2:]: (c['fermata'], c['lat'], c['lon']) for c in CENTRI if c['codice'].startswith(p) and c['codice'] not in senza}
    a = di('A:'); udr(f'{D}/udr-4.json', [[k, n, '', la, lo] for k, (n, la, lo) in a.items()] + [['x1', 'Via Prima', 'Genzano di Roma', 41.70, 12.69], ['x2', 'Via Seconda', 'Genzano di Roma', 41.71, 12.70]], FERIALI, '20261201', '20270131', ['20270101', '20270106'])
    def semplice(f, st, giorni, ente, tipo=3): gtfs(f, st, [('s', [(q, f'{8 + i // 60:02d}:{i % 60:02d}') for i, q in enumerate(st)])], dict(s=giorni), ente, tipo)
    semplice(f'{D}/roma.zip', di('R:'), TUTTI, 'Atac')
    semplice(f'{D}/it_trenitalia.zip', {**di('T:'), 'z9': ('ORTE', 42.45, 12.38)}, TUTTI, 'Trenitalia', 2)
    if not cotral_manca: semplice(f'{D}/it_Lazio-Cotral.zip', {**di('C:'), 'c2': ('ARICCIA | Via Uccelliera', 41.72, 12.68)}, cotral, 'Cotral')

METRO = json.load(open(os.path.join(STRUMENTI, 'metro_roma.json'), encoding='utf8'))['fermate']
def roma(f, bus=TUTTI, metro=None, poche=(), linee_si=('A', 'B', 'B1', 'C'), senza=()):
    """Il file di Roma: autobus nei giorni «bus» e quattro linee di metro nei giorni «metro» (None: il file non ha proprio la metro). Nei giorni «poche» la metro ha una corsa su otto.
    «linee_si»: le linee che ci sono; «senza»: i codici delle fermate che mancano."""
    st = {c['codice'][2:]: (c['fermata'], c['lat'], c['lon']) for c in CENTRI if c['codice'].startswith('R:')}; corse = [('b', [(q, f'08:{i:02d}') for i, q in enumerate(st)], 'Atac')]; serv = dict(b=bus); linee = {}
    if metro is not None:
        serv.update(m=[g for g in metro if g not in poche], p=list(poche))
        for l in linee_si:
            q = [x for x in METRO if l in x[4] and x[0] not in senza]; st.update({x[0]: (x[1], x[2], x[3]) for x in q}); linee['ME' + l] = 1
            corse += [(k, [(x[0], f'{9 + h}:{i % 60:02d}') for i, x in enumerate(q)], 'ME' + l) for k, n in (('m', 8), ('p', 1)) for h in range(n)]
    gtfs(f, st, corse, serv, 'Atac', 3, linee)
