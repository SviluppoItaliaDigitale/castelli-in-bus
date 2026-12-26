#!/usr/bin/env python3
"""Unisce in un solo GTFS gli orari pubblici delle UdR Astral (letti dalle pagine udrN.astralspa.it, file udr-N.json) e il GTFS di Roma.
Aggiunge Cotral, ferrovie Cotral e treni regionali del Lazio (GTFS BusOne distribuiti da Transitous, solo uso non commerciale).
Uso: prepara_gtfs.py cartella_con_udr-N.json roma.zip uscita.zip AAAAMMGG AAAAMMGG  (primo e ultimo giorno; gli altri zip stanno accanto a roma.zip)."""
import csv, io, json, re, sys, zipfile, datetime as dt
udr, roma, out, d1, d2 = sys.argv[1:6]; zona = sys.argv[6] if len(sys.argv) > 6 else ''
# con una zona (no, ne, ce, su, sa) si prepara il resto d'Italia: treni, bus a lunga percorrenza e navi di tutti, piu' i mezzi locali di quella zona
ZONE = {'no': ['Piemonte-Gruppo-Torinese-Trasporti', 'Piemonte-GrandaBus', 'Piemonte-Bus', 'Liguria-Genova', 'Lombardia-ATM', 'Lombardia-Trenord', 'Lombardia-Autolinee-Varesine'],
        'ne': ['Bolzano-STA', 'Trentino-Trasporti', 'Veneto-Venezia-Bus', 'Veneto-Venezia-Ferries', 'Veneto-ATV-Verona', 'Veneto-Busitalia', 'Emilia-Romagna-TPER-Bologna', 'Emilia-Romagna-TPER-Ferrara', 'Emilia-Romagna-TEP-Parma', 'Emilia-Romagna-START-Romagna', 'Emilia-Romagna-TPER-BLQ-Airport'],
        'ce': ['Toscana-AT', 'Toscana-GEST', 'Toscana-TFT'],
        'su': ['Campania-ANM', 'Campania-EAV', 'Puglia-Bari', 'Puglia-Brindisi', 'Puglia-Brindisi-Extraurbano', 'Puglia-Brindisi-Francavilla', 'Puglia-Brindisi-Ostuni', 'Puglia-Lecce', 'Calabria-CORE', 'Sicilia-Palermo-AMAT', 'Sicilia-Catania-AMTS', 'Sicilia-Messina-ATM', 'Sicilia-FCE-Circumetnea', 'Sicilia-intercity-coaches'],
        'sa': ['Sardegna-ARST', 'Sardegna-CTM', 'Sardegna-ATP-Sassari', 'Sardegna-ATP-Nuoro', 'Sardegna-ASPO-Olbia', 'Sardegna-Contributate']}
NOMI = {'Piemonte-Gruppo-Torinese-Trasporti': 'GTT Torino', 'Liguria-Genova': 'AMT Genova', 'Lombardia-ATM': 'ATM Milano', 'Lombardia-Trenord': 'Trenord', 'Veneto-Venezia-Bus': 'ACTV Venezia', 'Veneto-Venezia-Ferries': 'ACTV Venezia', 'Veneto-ATV-Verona': 'ATV Verona', 'Veneto-Busitalia': 'Busitalia Veneto', 'Emilia-Romagna-TPER-Bologna': 'TPER', 'Emilia-Romagna-TPER-Ferrara': 'TPER', 'Emilia-Romagna-TEP-Parma': 'TEP Parma', 'Emilia-Romagna-START-Romagna': 'Start Romagna', 'Emilia-Romagna-TPER-BLQ-Airport': 'Marconi Express', 'Bolzano-STA': 'Alto Adige Mobilità', 'Trentino-Trasporti': 'Trentino Trasporti', 'Toscana-AT': 'Autolinee Toscane', 'Toscana-GEST': 'Tramvia Firenze', 'Toscana-TFT': 'TFT', 'Campania-ANM': 'ANM Napoli', 'Campania-EAV': 'EAV', 'Puglia-Bari': 'AMTAB Bari', 'Puglia-Brindisi': 'STP Brindisi', 'Puglia-Brindisi-Extraurbano': 'STP Brindisi', 'Puglia-Brindisi-Francavilla': 'STP Brindisi', 'Puglia-Brindisi-Ostuni': 'STP Brindisi', 'Puglia-Lecce': 'SGM Lecce', 'Sicilia-Palermo-AMAT': 'AMAT Palermo', 'Sicilia-Catania-AMTS': 'AMTS Catania', 'Sicilia-Messina-ATM': 'ATM Messina', 'Sicilia-FCE-Circumetnea': 'Circumetnea', 'Sardegna-ARST': 'ARST', 'Sardegna-CTM': 'CTM Cagliari', 'Sardegna-ATP-Sassari': 'ATP Sassari', 'Sardegna-ATP-Nuoro': 'ATP Nuoro', 'Sardegna-ASPO-Olbia': 'ASPO Olbia'}
if zona:  # niente Roma: al suo posto un archivio vuoto
    roma = out + '.vuoto'
    with zipfile.ZipFile(roma, 'w') as v:
        for n, h in {'agency': 'agency_id,agency_name', 'calendar_dates': 'service_id,date,exception_type', 'routes': 'route_id,agency_id,route_short_name,route_long_name,route_type', 'trips': 'route_id,service_id,trip_id', 'stops': 'stop_id,stop_name,stop_lat,stop_lon', 'stop_times': 'trip_id,arrival_time,departure_time,stop_id,stop_sequence'}.items(): v.writestr(n + '.txt', h + '\n')
g = dt.datetime.strptime(d1, '%Y%m%d'); fine = dt.datetime.strptime(d2, '%Y%m%d'); giorni = []
while g <= fine: giorni.append(g.strftime('%Y%m%d')); g += dt.timedelta(1)
S = set(giorni)
def hms(m): return f'{m//60:02d}:{m%60:02d}:00'
def pulisci(n):
    n = re.sub(r'^AVia', 'Via', n.strip()); n = re.sub(r'^Ia ', 'Via ', n)
    n = re.sub(r'\s*;\s*-?\s*', ', ', n); return re.sub(r'\s+', ' ', n).strip(' ,')
stops, routes, trips, times, cal = {}, {}, [], [], []
import glob
udrs = [] if zona else sorted(int(re.search(r'udr-(\d+)', f)[1]) for f in glob.glob(udr + '/udr-*.json'))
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
dove = udr; GG = ['monday','tuesday','wednesday','thursday','friday','saturday','sunday']
def minusc(n): return re.sub(r"(^|[\s'.(/-])([a-zà-ù])", lambda k: k[1] + k[2].upper(), n.lower())
LAZIO, ITALIA = (41.15, 42.95, 11.3, 14.1), (35.4, 47.2, 6.6, 18.7)  # latitudine e longitudine minime e massime
ieri = (dt.datetime.strptime(giorni[0], '%Y%m%d') - dt.timedelta(1)).strftime('%Y%m%d'); domani = lambda d: (dt.datetime.strptime(d, '%Y%m%d') + dt.timedelta(1)).strftime('%Y%m%d')
minuti = lambda t: (lambda x: int(x[0]) * 60 + int(x[1]))(t.split(':'))
def tipo(t):
    t = int(t or 3); return str({11: 3, 5: 0, 6: 0, 7: 0, 12: 0}.get(t, 2 if 100 <= t < 200 else 3 if 200 <= t < 300 or 700 <= t < 900 else 1 if 400 <= t < 700 else 0 if 900 <= t < 1000 else 4 if 1000 <= t < 1300 else 0 if t >= 1300 else t))
def altro(f, pre, scegli, nomef, box=LAZIO, italiana=lambda q: True, fuso=None, intero=False):
    f = os.path.join(dove, f)
    if not os.path.exists(f): print(f, 'manca'); return
    z = zipfile.ZipFile(f); L = lambda n: csv.DictReader(io.TextIOWrapper(z.open(n), 'utf-8-sig')); att = {}; utili = [ieri] + giorni; U = set(utili); agg = 0
    if fuso:  # orari scritti in un altro fuso: si portano all'ora italiana; se cambia l'ora legale si tengono solo i giorni con lo stesso scarto
        from zoneinfo import ZoneInfo
        sc = lambda d: int((lambda x: x.utcoffset() - x.replace(tzinfo=ZoneInfo(fuso)).utcoffset())(dt.datetime.strptime(d + '12', '%Y%m%d%H').replace(tzinfo=ZoneInfo('Europe/Rome'))).total_seconds() // 60)
        agg = sc(giorni[0]); utili = [d for d in utili if sc(d) == agg]; U = set(utili)
    if 'calendar.txt' in z.namelist():
        for c in L('calendar.txt'):
            for d in utili:
                if c['start_date'] <= d <= c['end_date'] and c[GG[dt.datetime.strptime(d, '%Y%m%d').weekday()]] == '1': att.setdefault(c['service_id'], set()).add(d)
    if 'calendar_dates.txt' in z.namelist():
        for c in L('calendar_dates.txt'):
            if c['date'] in U: (set.add if c['exception_type'] == '1' else set.discard)(att.setdefault(c['service_id'], set()), c['date'])
    ok = {}
    for q in L('stops.txt'):
        if not q['stop_lat'] or not italiana(q) or q.get('location_type') not in (None, '', '0'): continue
        la, lo = float(q['stop_lat']), float(q['stop_lon']); b = q['stop_id'].replace(':', '_') if intero else q['stop_id'].split(':')[0]
        if box[0] < la < box[1] and box[2] < lo < box[3]: ok[q['stop_id']] = b; stops.setdefault(pre + b, (nomef(q['stop_name']), la, lo))
    AG = {a.get('agency_id', ''): a['agency_name'] for a in L('agency.txt')}; R = {x['route_id']: {**x, 'ag': AG.get(x.get('agency_id', ''), '')} for x in L('routes.txt')}; T = {t['trip_id']: t for t in L('trips.txt') if att.get(t['service_id'])}; seq = {}
    for t in L('stop_times.txt'):
        if t['trip_id'] in T and t['stop_id'] in ok and (t['arrival_time'] or t['departure_time']): seq.setdefault(t['trip_id'], []).append((int(t['stop_sequence']), minuti(t['arrival_time'] or t['departure_time']) + agg, minuti(t['departure_time'] or t['arrival_time']) + agg, pre + ok[t['stop_id']]))
    usati = {}; n = 0
    for i, v in seq.items():
        v.sort(); e = scegli(R[T[i]['route_id']], T[i], v); s = T[i]['service_id']
        if len(v) < 2 or not e: continue
        rid = pre + e; routes[rid] = ('ROMA', e, e, tipo(R[T[i]['route_id']]['route_type']))
        if att[s] & S:
            trips.append((rid, pre + s, pre + i)); usati[pre + s] = att[s] & S; n += 1; times.extend((pre + i, hms(a), hms(b), q, k) for k, (_, a, b, q) in enumerate(v))
        # corse che passano la mezzanotte: le fermate dopo le 24 valgono anche nel giorno dopo
        w = [x for x in v if x[1] >= 1440]; dopo = {domani(d) for d in att[s]} & S
        if len(w) > 1 and dopo: trips.append((rid, pre + s + '+1', pre + i + '+1')); usati[pre + s + '+1'] = dopo; times.extend((pre + i + '+1', hms(a - 1440), hms(b - 1440), q, k) for k, (_, a, b, q) in enumerate(w))
    cal.extend((u, d, 1) for u, x in usati.items() for d in x); print(os.path.basename(f), n, 'corse')
def cotral(n):
    n = n.split(' # ')[0]; a, _, b = n.partition(' | '); return f'{b} ({minusc(a)})' if b else n
TIPI = {'FR': 'Frecciarossa', 'FA': 'Frecciargento', 'FB': 'Frecciabianca', 'IC': 'Intercity', 'ICN': 'Intercity Notte', 'EC': 'EuroCity', 'EN': 'EuroNight', 'BUS': 'Autobus sostitutivo'}
def treno(x, t, v):
    leo = len(v) == 2 and {v[0][3], v[1][3]} == {'T:08412', 'T:08409'}
    return 'Trenitalia|' + ('Leonardo Express' if leo else TIPI.get(x['route_short_name'], 'Treno')) + '|' + minusc(t['trip_headsign'])
if not zona: altro('it_Lazio-Cotral.zip', 'C:', lambda x, t, v: 'Cotral|Cotral|' + x['route_long_name'].split(' # ')[0].replace(' (Comune)', ''), cotral)
if not zona: altro('it_Lazio-Cotral-Ferrovie.zip', 'F:', lambda x, t, v: 'Cotral|' + {'ROMALIDO': 'Metromare'}.get(x['route_short_name'], 'Treno') + '|' + ('Roma Porta San Paolo - Lido' if x['route_short_name'] == 'ROMALIDO' else x['route_long_name']), lambda n: n)
altro('it_trenitalia.zip', 'T:', treno, lambda n: 'Stazione ' + minusc(n), ITALIA)
altro('italo.zip', 'I:', lambda x, t, v: 'Italo|' + ('Italo' if x['route_type'] == '2' else 'ItaloBus') + '|' + (t.get('trip_headsign') or stops[v[-1][3]][0]), lambda n: n, ITALIA, intero=True)
IT = lambda q: q.get('stop_timezone') == 'Europe/Rome'
netto = lambda n: re.sub(r'\s+', ' ', (n or '').replace('|', ' ')).strip()
def locale(f):
    return lambda x, t, v: netto(NOMI.get(f) or minusc(x['ag'])[:28] or f) + '|' + (netto(x['route_short_name'])[:14] or netto(x['route_long_name'])[:26] or 'Linea') + '|' + (netto(t.get('trip_headsign')) or netto(x['route_long_name']) or stops[v[-1][3]][0])[:60] + '|z'
etichette = {}
for k, f in enumerate(ZONE.get(zona, [])):
    pre = f'Z{zona}{k}:'; etichette[pre] = NOMI.get(f, ''); altro(f'it_{f}.zip', pre, locale(f), lambda n: minusc(n) if n == n.upper() and len(n) > 4 else n.strip(), ITALIA, intero=True)
if zona: json.dump(etichette, open(out + '.etichette.json', 'w'), ensure_ascii=False)
INGLESE = [('Rome', 'Roma'), ('Naples', 'Napoli'), ('Milan', 'Milano'), ('Florence', 'Firenze'), ('Venice', 'Venezia'), ('Turin', 'Torino'), ('Genoa', 'Genova'), ('Padua', 'Padova'), ('Syracuse', 'Siracusa'), ('Mantua', 'Mantova'), ('Trent', 'Trento'), ('Leghorn', 'Livorno'), ('Bus [Ss]tation', 'autostazione'), ('[Tt]rain [Ss]tation', 'stazione'), ('Central [Ss]tation', 'stazione centrale'), ('Airport', 'aeroporto'), ('Bus [Ss]top', 'fermata'), ('City [Cc]ent(?:er|re)', 'centro')]
def italiano(n):
    for a, b in INGLESE: n = re.sub(r'\b' + a + r'\b', b, n)
    return n
altro('eu_flixbus.zip', 'X:', lambda x, t, v: None if x['route_type'] != '3' or re.match(r'\(Cancel', x['route_long_name']) else 'FlixBus|FlixBus|' + stops[v[-1][3]][0], italiano, ITALIA, IT, 'UTC')
altro('eu_blablacar-bus.zip', 'B:', lambda x, t, v: 'BlaBlaCar Bus|BlaBlaCar Bus|' + stops[v[-1][3]][0], italiano, ITALIA, IT)
def porto(n):
    n = re.sub(r'\s*\([A-Z ]+\)\s*$', '', n.strip()).replace('P. Mediceo', 'Porto Mediceo'); n = re.sub(r'^Porto di ', '', n) if n.startswith('Porto di ') else n
    return ('' if n.startswith('Porto') else 'Porto, ' if n.startswith('Isola') else 'Porto di ') + n + (" (Isola d'Elba)" if re.search(r'Cavo|Rio Marina|Portoferraio|Porto Azzurro', n) else '')
altro('it_Toscana-Toremar.zip', 'M1:', lambda x, t, v: 'Toremar|Toremar|' + stops[v[-1][3]][0], porto, ITALIA)
altro('it_Sardegna-Ferries-Collegamenti-isole-minori.zip', 'M2:', lambda x, t, v: 'Delcomar|Delcomar|' + stops[v[-1][3]][0], porto, ITALIA)
# Laziomar: corse singole con data, ora e durata dette dalla compagnia; quelle sospese si saltano
PORTI = {'FORMIA': ('Porto di Formia, navi per Ponza e Ventotene', 41.25657, 13.61163), 'PONZA': ('Porto di Ponza', 40.89426, 12.96339), 'VENTOTENE': ('Porto di Ventotene', 40.79888, 13.43344), 'ANZIO': ('Porto di Anzio', 41.4456, 12.6302)}; nl = 0
if os.path.exists(dove + '/laziomar.json'):
    for x in json.load(open(dove + '/laziomar.json')):
        r = x['tratta']; veloce = r['descrizione'].endswith('UV')
        if not {r['porto_partenza'], r['porto_arrivo']} <= set(PORTI): continue
        for c in x.get('corse') or []:
            d = c['data'].replace('-', '')
            if d not in S or c.get('flag_sospeso') == '1': continue
            for k in (r['porto_partenza'], r['porto_arrivo']): stops['M:' + k] = PORTI[k]
            n = f"Laziomar|Laziomar{' veloce' if veloce else ''}|{PORTI[r['porto_arrivo']][0].split(',')[0]}"; rid = 'M:' + n; routes[rid] = ('ROMA', n, n, 4); i = f"M:{c['id_corsa']}"; a = minuti(c['partenza_ora']); nl += 1
            trips.append((rid, i, i)); cal.append((i, d, 1)); times += [(i, hms(a), hms(a), 'M:' + r['porto_partenza'], 0), (i, hms(a + int(c['tempo_percorrenza'])), hms(a + int(c['tempo_percorrenza'])), 'M:' + r['porto_arrivo'], 1)]
print('Laziomar', nl, 'corse')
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
    # dal porto alla stazione o alla fermata si cammina di piu': collegamenti a piedi fino a 1,8 km
    from math import cos, radians, hypot
    dist = lambda a, b: hypot(float(a[1]) - float(b[1]), (float(a[2]) - float(b[2])) * cos(radians(float(a[1])))) * 111200
    tr = []
    for k, v in stops.items():
        if k[0] == 'M':
            for h, w in stops.items():
                if h[0] != 'M' and abs(float(w[1]) - float(v[1])) < .02 and 440 < (d := dist(v, w)) < 1800: m = int(d * 1.3 / 1.25) + 60; tr += [(k, h, 2, m), (h, k, 2, m)]
    scrivi('transfers.txt', ['from_stop_id', 'to_stop_id', 'transfer_type', 'min_transfer_time'], tr)
    scrivi('routes.txt', ['route_id','agency_id','route_short_name','route_long_name','route_type'], [(k, *v) for k, v in routes.items()])
    scrivi('trips.txt', ['route_id','service_id','trip_id'], trips); scrivi('calendar_dates.txt', ['service_id','date','exception_type'], cal)
    with o.open('stop_times.txt', 'w', force_zip64=True) as f, io.TextIOWrapper(f, 'utf-8', newline='') as tx:
        w = csv.writer(tx); w.writerow(['trip_id','arrival_time','departure_time','stop_id','stop_sequence']); w.writerows(times)
        for t in csv.reader(io.TextIOWrapper(z.open('stop_times.txt'), 'utf-8-sig')):
            if t[0] in ok: w.writerow(('R' + t[0], t[1], t[2], 'R:' + t[3], t[4]))
import collections
print('corse per UdR', dict(collections.Counter(t[2].split('_')[0] for t in trips if t[2].startswith('A'))))
print(len(giorni), 'giorni; corse Astral', nA, '; corse Roma', len(ok), '; fermate', len(stops))
