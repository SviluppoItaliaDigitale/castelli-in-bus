#!/usr/bin/env python3
"""Unisce in un solo GTFS gli orari pubblici delle UdR Astral (letti dalle pagine udrN.astralspa.it, file udr-N.json) e il GTFS di Roma.
Aggiunge Cotral, ferrovie Cotral e treni regionali del Lazio (GTFS BusOne distribuiti da Transitous, solo uso non commerciale).
Uso: prepara_gtfs.py cartella_con_udr-N.json roma.zip uscita.zip AAAAMMGG AAAAMMGG  (primo e ultimo giorno; gli altri zip stanno accanto a roma.zip)."""
import csv, io, json, re, sys, zipfile, datetime as dt
udr, roma, out, d1, d2 = sys.argv[1:6]
g = dt.datetime.strptime(d1, '%Y%m%d'); fine = dt.datetime.strptime(d2, '%Y%m%d'); giorni = []
while g <= fine: giorni.append(g.strftime('%Y%m%d')); g += dt.timedelta(1)
S = set(giorni)
def hms(m): return f'{m//60:02d}:{m%60:02d}:00'
def pulisci(n):
    n = re.sub(r'^AVia', 'Via', n.strip()); n = re.sub(r'^Ia ', 'Via ', n)
    n = re.sub(r'\s*;\s*-?\s*', ', ', n); return re.sub(r'\s+', ' ', n).strip(' ,')
stops, routes, trips, times, cal = {}, {}, [], [], []
import glob
udrs = sorted(int(re.search(r'udr-(\d+)', f)[1]) for f in glob.glob(udr + '/udr-*.json'))
for u, pi, x in [(u, f'{u}_{i}', x) for u in udrs for i, x in enumerate(json.load(open(f'{udr}/udr-{u}.json')))]:
    A = 'A:' if u == 4 else f'A{u}:'
    p = x['periodo']; att = {}
    for s, v in x['servizi'].items():
        dd = [d for d in v['date'] if d in S and p['dal'] <= d <= p['al']]
        if dd:
            att[s] = f'A{pi}_{len(att)}'
            cal += [(att[s], d, 1) for d in dd]
    for i, f in enumerate(x['fermate']): stops[A + f[0]] = (pulisci(f[1]) + (f' ({f[2]})' if f[2] and f[2].lower() not in f[1].lower() else ''), f[3], f[4])
    for l in x['linee']:
        for ti, t in enumerate(l['tab']):
            if t['svc'] not in att: continue
            rid = A + l['id']
            routes[rid] = ('ASTRAL', f"Astral|{l['n']}|{l['area']}|{u}", pulisci(l['nome']), 3)
            for ci, c in enumerate(t['corse']):
                tid = f'A{pi}:{l["id"]}:{ti}:{ci}'
                r = [(t['fermate'][k], m) for k, m in enumerate(c['o']) if m is not None]
                if len(r) < 2: continue
                trips.append((rid, att[t['svc']], tid))
                times += [(tid, hms(m), hms(m), A + x['fermate'][s][0], n) for n, (s, m) in enumerate(r)]
nA = len(trips)
import os
dove = os.path.dirname(roma); GG = ['monday','tuesday','wednesday','thursday','friday','saturday','sunday']
def minusc(n): return re.sub(r"(^|[\s'.(/-])([a-zà-ù])", lambda k: k[1] + k[2].upper(), n.lower())
def altro(f, pre, scegli, nomef):
    z = zipfile.ZipFile(os.path.join(dove, f)); L = lambda n: csv.DictReader(io.TextIOWrapper(z.open(n), 'utf-8-sig')); att = {}
    for c in L('calendar.txt'):
        for d in giorni:
            if c['start_date'] <= d <= c['end_date'] and c[GG[dt.datetime.strptime(d, '%Y%m%d').weekday()]] == '1': att.setdefault(c['service_id'], set()).add(d)
    for c in L('calendar_dates.txt'):
        if c['date'] in S: (set.add if c['exception_type'] == '1' else set.discard)(att.setdefault(c['service_id'], set()), c['date'])
    ok = {}
    for q in L('stops.txt'):
        la, lo = float(q['stop_lat']), float(q['stop_lon']); b = q['stop_id'].split(':')[0]
        if 41.15 < la < 42.95 and 11.3 < lo < 14.1:  # tutto il Lazio, Cassinate compreso
            ok[q['stop_id']] = b; stops.setdefault(pre + b, (nomef(q['stop_name']), la, lo))
    R = {x['route_id']: x for x in L('routes.txt')}; T = {t['trip_id']: t for t in L('trips.txt') if att.get(t['service_id'])}; seq = {}
    for t in L('stop_times.txt'):
        if t['trip_id'] in T and t['stop_id'] in ok: seq.setdefault(t['trip_id'], []).append((int(t['stop_sequence']), t['arrival_time'], t['departure_time'], pre + ok[t['stop_id']]))
    usati = set(); n = 0
    for i, v in seq.items():
        v.sort(); e = scegli(R[T[i]['route_id']], T[i], v)
        if len(v) < 2 or not e: continue
        rid = pre + e; routes[rid] = ('ROMA', e, e, R[T[i]['route_id']]['route_type']); trips.append((rid, pre + T[i]['service_id'], pre + i)); usati.add(T[i]['service_id']); n += 1
        times.extend((pre + i, a, b, q, k) for k, (_, a, b, q) in enumerate(v))
    cal.extend((pre + u, d, 1) for u in usati for d in att[u]); print(f, n, 'corse')
def cotral(n):
    n = n.split(' # ')[0]; a, _, b = n.partition(' | '); return f'{b} ({minusc(a)})' if b else n
def treno(x, t, v):
    if x['route_short_name'] not in ('REG', 'RV', 'BUS'): return None
    leo = len(v) == 2 and {v[0][3], v[1][3]} == {'T:08412', 'T:08409'}
    return 'Trenitalia|' + ('Leonardo Express' if leo else 'Autobus sostitutivo' if x['route_short_name'] == 'BUS' else 'Treno') + '|' + minusc(t['trip_headsign'])
altro('it_Lazio-Cotral.zip', 'C:', lambda x, t, v: 'Cotral|Cotral|' + x['route_long_name'].split(' # ')[0].replace(' (Comune)', ''), cotral)
altro('it_Lazio-Cotral-Ferrovie.zip', 'F:', lambda x, t, v: 'Cotral|' + {'ROMALIDO': 'Metromare'}.get(x['route_short_name'], 'Treno') + '|' + ('Roma Porta San Paolo - Lido' if x['route_short_name'] == 'ROMALIDO' else x['route_long_name']), lambda n: n)
altro('it_trenitalia.zip', 'T:', treno, lambda n: 'Stazione ' + minusc(n))
z = zipfile.ZipFile(roma); leggi = lambda n: csv.DictReader(io.TextIOWrapper(z.open(n), 'utf-8-sig'))
ag = {a['agency_id']: a['agency_name'] for a in leggi('agency.txt')}
serv = set()
for c in leggi('calendar_dates.txt'):
    if c['date'] in S: cal.append(('R' + c['service_id'], c['date'], c['exception_type'])); serv.add(c['service_id'])
for r in leggi('routes.txt'): routes['R:' + r['route_id']] = ('ROMA', f"{ag.get(r['agency_id'],'Roma')}|{r['route_short_name']}|", r['route_long_name'], r['route_type'])
ok = set()
for t in leggi('trips.txt'):
    if t['service_id'] in serv: trips.append(('R:' + t['route_id'], 'R' + t['service_id'], 'R' + t['trip_id'])); ok.add(t['trip_id'])
for s in leggi('stops.txt'): stops['R:' + s['stop_id']] = (s['stop_name'].strip(), s['stop_lat'], s['stop_lon'])
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=1) as o:
    def scrivi(n, h, righe):
        b = io.StringIO(); w = csv.writer(b); w.writerow(h); w.writerows(righe); o.writestr(n, b.getvalue())
    scrivi('agency.txt', ['agency_id','agency_name','agency_url','agency_timezone'], [('ASTRAL','Astral','https://udr.astralspa.it','Europe/Rome'),('ROMA','Roma','https://romamobilita.it','Europe/Rome')])
    scrivi('stops.txt', ['stop_id','stop_name','stop_lat','stop_lon'], [(k, *v) for k, v in stops.items()])
    scrivi('routes.txt', ['route_id','agency_id','route_short_name','route_long_name','route_type'], [(k, *v) for k, v in routes.items()])
    scrivi('trips.txt', ['route_id','service_id','trip_id'], trips); scrivi('calendar_dates.txt', ['service_id','date','exception_type'], cal)
    with o.open('stop_times.txt', 'w', force_zip64=True) as f, io.TextIOWrapper(f, 'utf-8', newline='') as tx:
        w = csv.writer(tx); w.writerow(['trip_id','arrival_time','departure_time','stop_id','stop_sequence']); w.writerows(times)
        for t in csv.reader(io.TextIOWrapper(z.open('stop_times.txt'), 'utf-8-sig')):
            if t[0] in ok: w.writerow(('R' + t[0], t[1], t[2], 'R:' + t[3], t[4]))
import collections
print('corse per UdR', dict(collections.Counter(t[2].split('_')[0] for t in trips if t[2].startswith('A'))))
print(len(giorni), 'giorni; corse Astral', nA, '; corse Roma', len(ok), '; fermate', len(stops))
