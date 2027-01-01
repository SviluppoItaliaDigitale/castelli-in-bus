#!/usr/bin/env python3
"""Unisce in un solo GTFS gli orari pubblici delle UdR Astral (letti dalle pagine udrN.astralspa.it, file udr-N.json) e il GTFS di Roma.
Aggiunge Cotral, ferrovie Cotral e treni regionali del Lazio (GTFS BusOne distribuiti da Transitous, solo uso non commerciale).
Uso: prepara_gtfs.py cartella_con_udr-N.json roma.zip uscita.zip AAAAMMGG AAAAMMGG  (primo e ultimo giorno; gli altri zip stanno accanto a roma.zip)."""
import csv, io, json, os, re, sys, unicodedata, zipfile, datetime as dt
udr, roma, out, d1, d2 = sys.argv[1:6]; zona = sys.argv[6] if len(sys.argv) > 6 else ''
# con una zona (no, ne, ce, su, sa) si prepara il resto d'Italia: treni, bus a lunga percorrenza e navi di tutti, piu' i mezzi locali di quella zona
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import fonti; FONTI = fonti.leggi(); ZONE, NOMI = FONTI['zone'], FONTI['nomi']
archivio = lambda f: (f if f.startswith(('bo_', 'nap_')) or f in FONTI['dirette'] else 'it_' + f) + '.zip'
# tracciati delle linee per la cartina: quelli pubblicati dalle aziende, alleggeriti (tracciati.py)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import collections, tracciati; TRC = tracciati.Tracciati()
# orari finiti: le linee restano con l'ultimo orario noto (proroga.py). SCADUTI dice all'app fino a che giorno ogni azienda ha pubblicato gli orari
import proroga; SCADUTI = {}
# orari che partono piu' avanti: se un'azienda ha pubblicato solo quelli, le sue linee ci sono gia' adesso (proroga.py). FUTURI dice all'app da che giorno l'orario e' in vigore
FUTURI = {}
AVVISI = []
# fermate «censite»: tutte quelle che le fonti pubblicano, anche se nei giorni preparati non ci passa niente
# (linee scolastiche durante le vacanze, linee stagionali). Non entrano negli orari, ma l'app le deve far trovare lo stesso (file .ferme.json)
CITATE = set()
# calendario di ogni fonte, per prefisso dei codici di fermata: nome, primo e ultimo giorno pubblicato, giorno in cui il file e' arrivato (file .calendari.json).
# Serve all'app per distinguere «nessuna corsa prevista» (l'orario c'e' e quel giorno non passa niente) da «orari non garantiti» (per quel giorno l'orario non c'e')
import fermate as catalogo; CALENDARI = {}; MEMORIA = os.path.join(udr, 'stato', 'fermate')
FONTI_DI = {}   # per le fonti che raccolgono piu' aziende: di quali aziende e' ogni fermata (chiavi di CALENDARI)
def calendario(pre, nome, dal, al, letto, buchi=()): CALENDARI[pre] = dict(nome=nome, dal=dal if al else '', al=al, letto=letto, buchi=list(buchi))
def ricorda(chiave, pre, prefisso, nome):
    """Mette da parte le fermate censite di una fonte: se una notte il file manca del tutto restano nel catalogo."""
    catalogo.ricorda(MEMORIA, chiave, dict(nome=nome, letto=CALENDARI[pre]['letto'], fermate=[[k[len(prefisso):], v[0], float(v[1]), float(v[2])] for k, v in stops.items() if k.startswith(prefisso) and k in CITATE]))
def richiama(chiave, pre, nome=''):
    """La fonte stanotte non c'e' e non ha nemmeno la copia tenuta: le sue fermate restano nel catalogo, senza corse e con gli orari «non garantiti»."""
    v = catalogo.ricordate(MEMORIA, chiave)
    if not v: return
    for i, n, la, lo in v['fermate']: stops.setdefault(pre + i, (n, la, lo)); CITATE.add(pre + i)
    calendario(pre, nome or v.get('nome') or chiave, '', '', v['letto']); print(f'{chiave}: restano nel catalogo {len(v["fermate"])} fermate, con gli orari non garantiti')
def avviso(t): print('  ATTENZIONE:', t); AVVISI.append(t)
def finito(chi, ult): SCADUTI[chi] = min(SCADUTI.get(chi, '9999-99-99'), f'{ult[:4]}-{ult[4:6]}-{ult[6:]}')
def futuro(chi, pri): FUTURI[chi] = min(FUTURI.get(chi, '9999-99-99'), f'{pri[:4]}-{pri[4:6]}-{pri[6:]}')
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
UDR = {u: json.load(open(f'{udr}/udr-{u}.json')) for u in udrs}
# giorni oltre l'ultimo periodo pubblicato da una UdR: vale un giorno di riferimento dell'ultimo orario
oltre = {u: proroga.giorni(giorni, min(x['periodo']['dal'] for x in v), max(x['periodo']['al'] for x in v), giorni[0]) for u, v in UDR.items() if v}
# giorni che vengono prima del primo periodo pubblicato da una UdR: vale gia' un giorno di riferimento di quell'orario
prima_udr = {u: proroga.anticipo(giorni, min(x['periodo']['dal'] for x in v), max(x['periodo']['al'] for x in v), giorni[0]) for u, v in UDR.items() if v}
for u, pi, x in [(u, f'{u}_{i}', x) for u in udrs for i, x in enumerate(UDR[u])]:
    A = 'A:' if u == 4 else f'A{u}:'
    p = x['periodo']; att = {}
    for s, v in x['servizi'].items():
        dd = [d for d in v['date'] if d in S and p['dal'] <= d <= p['al']]; vd = set(v['date'])
        in_piu = [d for d, r in oltre.get(u, {}).items() if r in vd and p['dal'] <= r <= p['al']]
        if in_piu: dd += in_piu; finito(f'Astral|{u}', max(y['periodo']['al'] for y in UDR[u]))
        in_ant = [d for d, r in prima_udr.get(u, {}).items() if r in vd and p['dal'] <= r <= p['al']]
        if in_ant: dd += in_ant; futuro(f'Astral|{u}', min(y['periodo']['dal'] for y in UDR[u]))
        if dd:
            att[s] = f'A{pi}_{len(att)}'
            cal += [(att[s], d, 1) for d in dd]
    for i, f in enumerate(x['fermate']): stops[A + f[0]] = (pulisci(f[1]) + (f' ({f[2]})' if f[2] and f[2].lower() not in f[1].lower() else ''), f[3], f[4])
    CITATE.update(A + x['fermate'][q][0] for l in x['linee'] for t in l['tab'] for q in t['fermate'])
    uso = collections.defaultdict(collections.Counter)
    for l in x['linee']:
        for ti, t in enumerate(l['tab']):
            if t['svc'] not in att: continue
            rid = A + l['id']
            routes[rid] = ('ASTRAL', f"Astral|{l['n']}|{l['area']}|{u}", pulisci(l['nome']), 3)
            for ci, c in enumerate(t['corse']):
                tid = f'A{pi}:{l["id"]}:{ti}:{ci}'
                r = [(t['fermate'][k], m) for k, m in enumerate(c['o']) if m is not None]
                if len(r) < 2: continue
                uso[routes[rid][1]][c.get('shape') or ''] += 1
                trips.append((rid, att[t['svc']], tid))
                times += [(tid, hms(m), hms(m), A + x['fermate'][s][0], n) for n, (s, m) in enumerate(r)]
    for sid, nomi in TRC.scegli(uso).items():
        try: pts = tracciati.decodifica((x.get('shapes') or {})[sid])
        except Exception: continue
        if all(35 < la < 48 and 6 < lo < 19.5 for la, lo in pts):
            for n in nomi: TRC.aggiungi(n, pts)
nA = len(trips)
if not zona:
    for u in range(1, 12):
        A = 'A:' if u == 4 else f'A{u}:'
        if UDR.get(u):
            quante = collections.Counter()   # corse di ogni giorno, per riconoscere i giorni con l'orario incompleto
            for x in UDR[u]:
                corse = collections.Counter()
                for l in x['linee']:
                    for t in l['tab']: corse[t['svc']] += len(t['corse'])
                for k, v in x['servizi'].items():
                    for d in set(v['date']):
                        if x['periodo']['dal'] <= d <= x['periodo']['al']: quante[d] += corse[k]
            calendario(A, f'Astral UdR {u}', min(x['periodo']['dal'] for x in UDR[u]), max(x['periodo']['al'] for x in UDR[u]), catalogo.arrivata(f'{udr}/udr-{u}.json'), catalogo.buchi(quante, giorni))
            ricorda(f'udr-{u}', A, A, f'Astral UdR {u}')
        else: richiama(f'udr-{u}', A)
dove = udr; GG = ['monday','tuesday','wednesday','thursday','friday','saturday','sunday']
def minusc(n): return re.sub(r"(^|[\s'.(/-])([a-zà-ù])", lambda k: k[1] + k[2].upper(), n.lower())
LAZIO, ITALIA = (41.15, 42.95, 11.3, 14.1), (35.4, 47.2, 6.6, 18.7)  # latitudine e longitudine minime e massime
ieri = (dt.datetime.strptime(giorni[0], '%Y%m%d') - dt.timedelta(1)).strftime('%Y%m%d'); domani = lambda d: (dt.datetime.strptime(d, '%Y%m%d') + dt.timedelta(1)).strftime('%Y%m%d')
minuti = lambda t: (lambda x: int(x[0]) * 60 + int(x[1]))(t.split(':'))
def tipo(t):
    t = int(t or 3); return str({11: 3, 5: 0, 6: 0, 7: 0, 12: 0}.get(t, 2 if 100 <= t < 200 else 3 if 200 <= t < 300 or 700 <= t < 900 else 1 if 400 <= t < 700 else 0 if 900 <= t < 1000 else 4 if 1000 <= t < 1300 else 0 if t >= 1300 else t))
# fonti locali di una zona: «viste» ricorda le corse gia' lette (partenza, arrivo e giorno, con i due capolinea) e «ditte» le aziende gia' lette
viste, ditte = {}, []
VUOTE = set('srl spa sa sc arl scarl scpa sas snc societa azienda aziende trasporti trasporto autolinee autoservizi servizi servizio pubblici pubblico consorzio consortile mobilita bus di del della delle dei e ed in piu brevemente forma abbreviata province provincia gruppo italia linee urbani urbano noleggio turismo benefit responsabilita limitata automobilistici navigazione nuova nuovo stabile s a r l p c rl ar per'.split())
def parole(n):  # parole che distinguono un'azienda: «A.t.a.p. - Azienda Trasporti ... Biella E Vercelli» e «ATAP Biella e Vercelli» danno le stesse
    n = unicodedata.normalize('NFD', n.lower().replace('.', '').replace("'", '')).encode('ascii', 'ignore').decode()
    return frozenset(w for w in re.split(r'[^a-z0-9]+', n) if w and w not in VUOTE)
def validita(z, nome=''):
    """Primo e ultimo giorno dell'orario pubblicato in un archivio GTFS aperto (AAAAMMGG); ultimo vuoto se non ha giorni."""
    L = lambda n: csv.DictReader(io.TextIOWrapper(z.open(n), 'utf-8-sig')); nz = z.namelist(); pri, ult = '99999999', ''
    if 'calendar.txt' in nz:
        for c in L('calendar.txt'):
            if any(c[g] == '1' for g in GG): pri = min(pri, c['start_date']); ult = max(ult, c['end_date'])
    if 'calendar_dates.txt' in nz:
        for c in L('calendar_dates.txt'):
            if c['exception_type'] == '1': pri = min(pri, c['date']); ult = max(ult, c['date'])
    if 'feed_info.txt' in nz and nome.startswith('nap_'):   # nei file convertiti da netex.py il primo giorno vero e' scritto qui
        for c in L('feed_info.txt'): pri = min(pri, c.get('feed_start_date') or pri)
    return pri, ult
def finita(f):
    """Vero se l'orario di questa fonte e' finito prima del primo giorno che prepariamo: resta online con l'ultimo orario noto, ma dopo le fonti in corso."""
    try: return validita(zipfile.ZipFile(os.path.join(dove, f)), os.path.basename(f))[1] < giorni[0]
    except Exception: return False
def futura(f):
    """Vero se l'orario di questa fonte comincia dopo il primo giorno che prepariamo: si legge dopo le fonti in corso, cosi' si sa gia' quali aziende hanno un orario per questi giorni."""
    try: v = validita(zipfile.ZipFile(os.path.join(dove, f)), os.path.basename(f)); return bool(v[1]) and v[0] > giorni[0]
    except Exception: return False
def altro(f, pre, scegli, nomef, box=LAZIO, italiana=lambda q: True, fuso=None, intero=False, zonale=False, nuove=False, traccia=True, scarto=None, nome=''):
    chiave = f[:-4]; f = os.path.join(dove, f)
    if not os.path.exists(f): print(f, 'manca'); richiama(chiave, pre, nome); return
    z = zipfile.ZipFile(f); L = lambda n: csv.DictReader(io.TextIOWrapper(z.open(n), 'utf-8-sig')); att = {}; utili = [ieri] + giorni; agg = 0; var = ''
    # primo e ultimo giorno dell'orario pubblicato; per i giorni che vengono dopo vale un giorno di riferimento (proroga.py)
    nz = z.namelist(); pri, ult = validita(z, os.path.basename(f))
    est = proroga.giorni(utili, pri, ult, giorni[0]) if ult else {}
    # orario che parte piu' avanti: per i giorni che vengono prima dell'inizio vale gia' un suo giorno di riferimento (proroga.py), e l'app lo dice
    ant = proroga.anticipo(utili, pri, ult, giorni[0]) if ult else {}
    da = collections.defaultdict(list)      # giorno letto nell'orario -> giorni della finestra che gli corrispondono
    for d in utili:
        if d in ant: da[ant[d]].append(d)
        elif d <= ult: da[d].append(d)
        elif d in est: da[est[d]].append(d)
    if fuso:
        # orari scritti in un altro fuso (FlixBus li scrive in ora universale): si portano all'ora italiana con lo scarto del giorno letto nell'orario,
        # 60 minuti con l'ora solare e 120 con l'ora legale. Se nei giorni preparati cade il cambio dell'ora la fonte si legge due volte, una per scarto.
        from zoneinfo import ZoneInfo
        sc = lambda d: int((lambda x: x.utcoffset() - x.replace(tzinfo=ZoneInfo(fuso)).utcoffset())(dt.datetime.strptime(d + '12', '%Y%m%d%H').replace(tzinfo=ZoneInfo('Europe/Rome'))).total_seconds() // 60)
        scarti = sorted({sc(r) for r in da})
        if scarto is None and len(scarti) > 1:
            for k, x in enumerate(scarti): altro(os.path.basename(f), pre, scegli, nomef, box, italiana, fuso, intero, zonale, nuove, traccia and not k, x, nome)
            return
        agg = scarti[0] if scarto is None and scarti else scarto or 0; da = {r: dd for r, dd in da.items() if sc(r) == agg}; var = '' if scarto is None else f'~{agg}'
    prorogati = {d for dd in da.values() for d in dd if d > ult} & S
    anticipati = {d for dd in da.values() for d in dd if d < pri}     # compreso ieri, per le corse che passano la mezzanotte
    if 'calendar.txt' in nz:
        for c in L('calendar.txt'):
            for r, dd in da.items():
                if c['start_date'] <= r <= c['end_date'] and c[GG[dt.datetime.strptime(r, '%Y%m%d').weekday()]] == '1': att.setdefault(c['service_id'], set()).update(dd)
    if 'calendar_dates.txt' in nz:
        for c in L('calendar_dates.txt'):
            if c['date'] in da: (set.update if c['exception_type'] == '1' else set.difference_update)(att.setdefault(c['service_id'], set()), da[c['date']])
    ok = {}
    for q in L('stops.txt'):
        if not q['stop_lat'] or not italiana(q) or q.get('location_type') not in (None, '', '0'): continue
        la, lo = float(q['stop_lat']), float(q['stop_lon']); b = q['stop_id'].replace(':', '_') if intero else q['stop_id'].split(':')[0]
        if box[0] < la < box[1] and box[2] < lo < box[3]: ok[q['stop_id']] = b; stops.setdefault(pre + b, (nomef(q['stop_name']), la, lo))
    AG = {a.get('agency_id', ''): a['agency_name'] for a in L('agency.txt')}; R = {x['route_id']: {**x, 'ag': AG.get(x.get('agency_id', ''), '' if len(AG) > 1 else next(iter(AG.values()), ''))} for x in L('routes.txt')}
    # il nome della fonte per chi legge: quello scritto a mano, o l'azienda se nel file ce n'e' una sola, o il nome dell'archivio
    scritto = nome; nome = nome or (ditta(next(iter(AG.values()))) if len(set(AG.values())) == 1 else '') or re.sub(r'^(nap_auto_|nap_|bo_|it_|eu_)', '', chiave).replace('-', ' ').replace('_', ' ')
    PA = {n: parole(n) for n in set(AG.values())}; doppie = {n for n, w in PA.items() if nuove and w and n not in FONTI.get('tieni', ()) and any(w <= x or x <= w for x in ditte)}; mie, lette, tolte = [], set(), 0
    if doppie: print('  gia\' lette da un\'altra fonte:', ', '.join(sorted(doppie)))
    # un'azienda che un'altra fonte pubblica gia' per questi giorni non ha bisogno dell'orario anticipato: di questa fonte le restano i giorni dentro l'orario
    gia = {n for n, w in PA.items() if anticipati and w and any(w <= x or x <= w for x in ditte)}
    tutte = {t['trip_id']: t for t in L('trips.txt')}; T = {i: t for i, t in tutte.items() if att.get(t['service_id'])}; seq = {}
    # il calendario di ogni azienda del file: la prima prende il prefisso della fonte, le altre un numero in piu'
    quante = collections.defaultdict(collections.Counter)
    for t in tutte.values(): quante[R.get(t['route_id'], {}).get('ag', '')][t['service_id']] += 1
    chiavi = {a: pre + (str(k) if k else '') for k, a in enumerate(quante)}; letto = catalogo.arrivata(f); calendario(pre, nome, pri, ult, letto)
    for a, (x, y, b) in catalogo.copertura(L, nz, quante, giorni).items(): calendario(chiavi[a], nome if scritto or len(chiavi) < 2 else ditta(a) or nome, min(x, pri) if x and chiave.startswith('nap_') else x, y, letto, b)   # nei file del Punto di accesso nazionale il primo giorno di validita' e' scritto a parte
    # corse a frequenza (frequencies.txt): l'orario delle fermate e' solo un modello, non una corsa vera. Qui non si sanno ripetere: si lasciano fuori e si avvisa
    freq = {x['trip_id'] for x in L('frequencies.txt')} if 'frequencies.txt' in nz else set()
    if freq & set(T): avviso(f"{os.path.basename(f)}: {len(freq & set(T))} corse a frequenza lasciate fuori (frequencies.txt non gestito)")
    if 'transfers.txt' in nz and any((x.get('transfer_type') or '').strip() == '3' for x in L('transfers.txt')): avviso(f"{os.path.basename(f)}: coincidenze vietate dall'azienda (transfer_type 3) non riportate")
    # salita o discesa non consentite a una fermata (pickup_type, drop_off_type): arrivano fino al motore, che non fa salire ne' scendere li'
    sd = lambda x: x if x in ('1', '2', '3') else ''
    # le corse di un'azienda gia' letta da un'altra fonte non contano: le sue fermate sono quelle dell'altra fonte
    evita = {t['trip_id'] for t in tutte.values() if R.get(t['route_id'], {}).get('ag') in doppie} if doppie else set()
    for t in L('stop_times.txt'):
        if t['stop_id'] in ok and t['trip_id'] not in evita:
            q = pre + ok[t['stop_id']]; CITATE.add(q)
            if len(chiavi) > 1 and t['trip_id'] in tutte: FONTI_DI.setdefault(q, set()).add(chiavi[R.get(tutte[t['trip_id']]['route_id'], {}).get('ag', '')])
        if t['trip_id'] in T and t['trip_id'] not in freq and t['stop_id'] in ok and (t['arrival_time'] or t['departure_time']): seq.setdefault(t['trip_id'], []).append((int(t['stop_sequence']), minuti(t['arrival_time'] or t['departure_time']) + agg, minuti(t['departure_time'] or t['arrival_time']) + agg, pre + ok[t['stop_id']], sd((t.get('pickup_type') or '').strip()), sd((t.get('drop_off_type') or '').strip())))
    if not doppie: CITATE.update(pre + b for b in ok.values())   # anche le poche fermate che il file elenca senza nessuna corsa
    if zonale or not zona: ricorda(chiave, pre, pre, nome)
    usati = {}; n = 0; uso = collections.defaultdict(collections.Counter); tenute = set(); anticipate = set()
    for i, v in seq.items():
        v.sort(); x = R[T[i]['route_id']]; s = T[i]['service_id']
        if x['ag'] in doppie: continue
        e = scegli(x, T[i], v)
        if len(v) < 2 or not e: continue
        gg = att[s]; sid = pre + s + var; ti = pre + i + var
        if x['ag'] in gia: gg = gg - anticipati; sid += '<'
        if zonale:  # la stessa corsa pubblicata da due fonti: stessi minuti di partenza e di arrivo, capolinea a meno di 300 metri
            p0, p1 = stops[v[0][3]], stops[v[-1][3]]; q4 = (p0[1], p0[2], p1[1], p1[2]); ora = (v[0][2], v[-1][1]); interi = gg
            gg = {d for d in gg if not any(abs(q4[0] - w[0]) < .003 and abs(q4[1] - w[1]) < .004 and abs(q4[2] - w[2]) < .003 and abs(q4[3] - w[3]) < .004 for w in viste.get((*ora, d), ()))}
            mie.extend(((*ora, d), q4) for d in gg); lette.add(x['ag'])
            if gg != interi: sid += '~' + i; tolte += not gg & S
        rid = pre + e; routes[rid] = ('ROMA', e, e, tipo(x['route_type']))
        if gg & prorogati: tenute.add(e.split('|')[0])
        if gg & anticipati & S: anticipate.add(e.split('|')[0])
        if gg & S:
            uso[e][T[i].get('shape_id') or ''] += 1
            trips.append((rid, sid, ti)); usati[sid] = gg & S; n += 1; times.extend((ti, hms(a), hms(b), q, k, su, giu) for k, (_, a, b, q, su, giu) in enumerate(v))
        # corse che passano la mezzanotte: le fermate dopo le 24 valgono anche nel giorno dopo
        w = [x for x in v if x[1] >= 1440]; dopo = {domani(d) for d in gg} & S
        if len(w) > 1 and dopo: trips.append((rid, sid + '+1', ti + '+1')); usati[sid + '+1'] = dopo; times.extend((ti + '+1', hms(a - 1440), hms(b - 1440), q, k, su, giu) for k, (_, a, b, q, su, giu) in enumerate(w))
    for k, q4 in mie: viste.setdefault(k, []).append(q4)
    ditte.extend(PA[n] for n in lette if PA[n])
    nt = TRC.da_gtfs(z, uso) if traccia else 0
    for a in tenute: finito(a, ult)
    for a in anticipate: futuro(a, pri)
    cal.extend((u, d, 1) for u, x in usati.items() for d in x); print(os.path.basename(f), n, 'corse' + (f', {tolte} tolte perche\' gia\' lette' if tolte else '') + (f', {nt} tracciati' if nt else '') + (f', orario pubblicato fino al {ult}: per {len(prorogati)} giorni vale l\'ultimo orario noto' if tenute else '') + (f', orario in vigore dal {pri}: per {len(anticipati & S)} giorni vale gia\' quello' if anticipate else ''))
def cotral(n):
    n = n.split(' # ')[0]; a, _, b = n.partition(' | '); return f'{b} ({minusc(a)})' if b else n
TIPI = {'FR': 'Frecciarossa', 'FA': 'Frecciargento', 'FB': 'Frecciabianca', 'IC': 'Intercity', 'ICN': 'Intercity Notte', 'EC': 'EuroCity', 'EN': 'EuroNight', 'BUS': 'Autobus sostitutivo'}
def treno(x, t, v):
    leo = len(v) == 2 and {v[0][3], v[1][3]} == {'T:08412', 'T:08409'}
    return 'Trenitalia|' + ('Leonardo Express' if leo else TIPI.get(x['route_short_name'], 'Treno')) + '|' + minusc(t['trip_headsign'])
if not zona: altro('it_Lazio-Cotral.zip', 'C:', lambda x, t, v: 'Cotral|Cotral|' + x['route_long_name'].split(' # ')[0].replace(' (Comune)', ''), cotral, nome='Cotral')
if not zona: altro('it_Lazio-Cotral-Ferrovie.zip', 'F:', lambda x, t, v: 'Cotral|' + {'ROMALIDO': 'Metromare'}.get(x['route_short_name'], 'Treno') + '|' + ('Roma Porta San Paolo - Lido' if x['route_short_name'] == 'ROMALIDO' else x['route_long_name']), lambda n: n, nome='Cotral, ferrovie')
altro('it_trenitalia.zip', 'T:', treno, lambda n: 'Stazione ' + minusc(n), ITALIA, traccia=False, nome='Trenitalia')
altro('italo.zip', 'I:', lambda x, t, v: 'Italo|' + ('Italo' if x['route_type'] == '2' else 'ItaloBus') + '|' + (t.get('trip_headsign') or stops[v[-1][3]][0]), lambda n: n, ITALIA, intero=True, traccia=False, nome='Italo')
IT = lambda q: q.get('stop_timezone') == 'Europe/Rome'
netto = lambda n: re.sub(r'\s+', ' ', (n or '').replace('|', ' ')).strip()
FORMA = re.compile(r"(?:[\s,]+(?:s\.?\s?[pr]\.?\s?[al]\.?|s\.?\s?c\.?\s?(?:p\.?\s?)?a\.?(?:\s?r\.?\s?l\.?)?|s\.?[an]\.?[sc]\.?|societ[aà]'? benefit))+\.?\s*$", re.I)
def ditta(n):  # nome dell'azienda come lo scrive la fonte, senza forma societaria, sottotitoli e note tra parentesi
    n = re.sub(r'\s*\(.*?\)', '', re.split(r'\s+[–·-]\s+', netto(n))[0]); n = FORMA.sub('', n).strip(' ,-') or netto(n)
    n = re.sub(r'^((?:[A-Za-z]\.){2,}[A-Za-z]?)\.?(?=\s|$)', lambda m: m[1].replace('.', '').upper(), n); n = minusc(n) if n == n.upper() and len(n) > 5 else n
    return n if len(n) <= 28 else n[:29].rsplit(' ', 1)[0]
def locale(f):
    return lambda x, t, v: netto(NOMI.get(f) or ditta(x['ag']) or f) + '|' + (netto(x['route_short_name'])[:14] or netto(x['route_long_name'])[:26] or 'Linea') + '|' + (netto(t.get('trip_headsign')) or netto(x['route_long_name']) or stops[v[-1][3]][0])[:60] + '|z'
etichette = {}
# prima le fonti con l'orario in corso, poi quelle con l'orario che parte piu' avanti, poi quelle con l'orario finito: di queste ultime restano solo
# le aziende che nessun'altra fonte pubblica, e di quelle che partono piu' avanti i giorni anticipati valgono solo per le aziende che nessuna fonte in corso pubblica.
# Cosi' un orario scaduto resta online finche' non arriva quello nuovo, anche se l'azienda lo carica in un file diverso, e poi lascia il posto;
# e l'orario nuovo, appena pubblicato, vale gia' se per questi giorni non ce n'e' un altro.
FINITE = {f for f in ZONE.get(zona, []) if finita(archivio(f))}
FUTURE = {f for f in ZONE.get(zona, []) if f not in FINITE and futura(archivio(f))}
for k, f in sorted(enumerate(ZONE.get(zona, [])), key=lambda x: 2 * (x[1] in FINITE) + (x[1] in FUTURE)):
    pre = f'Z{zona}{k}:'; etichette[pre] = NOMI.get(f, ''); altro(archivio(f), pre, locale(f), lambda n: minusc(n) if n == n.upper() and len(n) > 4 else n.strip(), ITALIA, intero=True, zonale=True, nuove=f in FONTI['solo_nuove'] or f in FINITE, nome=NOMI.get(f, ''))
if zona: json.dump(etichette, open(out + '.etichette.json', 'w'), ensure_ascii=False)
INGLESE = [('Rome', 'Roma'), ('Naples', 'Napoli'), ('Milan', 'Milano'), ('Florence', 'Firenze'), ('Venice', 'Venezia'), ('Turin', 'Torino'), ('Genoa', 'Genova'), ('Padua', 'Padova'), ('Syracuse', 'Siracusa'), ('Mantua', 'Mantova'), ('Trent', 'Trento'), ('Leghorn', 'Livorno'), ('Bus [Ss]tation', 'autostazione'), ('[Tt]rain [Ss]tation', 'stazione'), ('Central [Ss]tation', 'stazione centrale'), ('Airport', 'aeroporto'), ('Bus [Ss]top', 'fermata'), ('City [Cc]ent(?:er|re)', 'centro')]
def italiano(n):
    for a, b in INGLESE: n = re.sub(r'\b' + a + r'\b', b, n)
    return n
altro('eu_flixbus.zip', 'X:', lambda x, t, v: None if x['route_type'] != '3' or re.match(r'\(Cancel', x['route_long_name']) else 'FlixBus|FlixBus|' + stops[v[-1][3]][0], italiano, ITALIA, IT, 'UTC', nome='FlixBus')
altro('eu_blablacar-bus.zip', 'B:', lambda x, t, v: 'BlaBlaCar Bus|BlaBlaCar Bus|' + stops[v[-1][3]][0], italiano, ITALIA, IT, nome='BlaBlaCar Bus')
def porto(n):
    n = re.sub(r'\s*\([A-Z ]+\)\s*$', '', n.strip()).replace('P. Mediceo', 'Porto Mediceo'); n = re.sub(r'^Porto di ', '', n) if n.startswith('Porto di ') else n
    return ('' if n.startswith('Porto') else 'Porto, ' if n.startswith('Isola') else 'Porto di ') + n + (" (Isola d'Elba)" if re.search(r'Cavo|Rio Marina|Portoferraio|Porto Azzurro', n) else '')
altro('it_Toscana-Toremar.zip', 'M1:', lambda x, t, v: 'Toremar|Toremar|' + stops[v[-1][3]][0], porto, ITALIA, nome='Toremar')
altro('it_Sardegna-Ferries-Collegamenti-isole-minori.zip', 'M2:', lambda x, t, v: 'Delcomar|Delcomar|' + stops[v[-1][3]][0], porto, ITALIA, nome='Delcomar')
# Laziomar: corse singole con data, ora e durata dette dalla compagnia; quelle sospese si saltano
PORTI = {'FORMIA': ('Porto di Formia, navi per Ponza e Ventotene', 41.25657, 13.61163), 'PONZA': ('Porto di Ponza', 40.89426, 12.96339), 'VENTOTENE': ('Porto di Ventotene', 40.79888, 13.43344), 'ANZIO': ('Porto di Anzio', 41.4456, 12.6302)}; nl = 0
# i porti restano nel catalogo anche quando le navi non si leggono; l'orario vale fino all'ultimo giorno che la compagnia da' per tutte le tratte
for k, v in PORTI.items(): stops['M:' + k] = v; CITATE.add('M:' + k)
calendario('M:', 'Laziomar', '', '', '')
if os.path.exists(dove + '/laziomar.json'):
    LM = json.load(open(dove + '/laziomar.json')); dd = [[c['data'].replace('-', '') for c in x.get('corse') or []] for x in LM]; dd = [d for d in dd if d]
    if dd: calendario('M:', 'Laziomar', min(min(d) for d in dd), min(max(d) for d in dd), catalogo.arrivata(dove + '/laziomar.json'))
    for x in LM:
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
ok = set(); uso = collections.defaultdict(collections.Counter)
# la metro: una linea senza orari validi in un giorno, quel giorno non ha corse (nemmeno le poche rimaste nel file), e le sue stazioni restano nel catalogo (metro.py)
import metro; LINEA = {r['route_id']: metro.linea(r) for r in leggi('routes.txt')}; MM, corsa_m, letto = {}, {}, ''
if not zona:
    letto = catalogo.arrivata(roma); QC = metro.corse(leggi); MM = metro.mancanti(leggi, z.namelist(), giorni, QC)
    x, y, b = catalogo.copertura(leggi, z.namelist(), {'': QC['']}, giorni)['']; calendario('R:', 'Roma Mobilità', x, y, letto, b)
date_s = collections.defaultdict(set)
for c in leggi('calendar_dates.txt'):
    if c['date'] in S: (date_s[c['service_id']].add if c['exception_type'] == '1' else date_s[c['service_id']].discard)(c['date'])
fatti = set()
for t in leggi('trips.txt'):
    l = LINEA.get(t['route_id'], ''); sid = 'R' + t['service_id']
    if l: corsa_m[t['trip_id']] = l
    if t['service_id'] not in serv: continue
    via = date_s[t['service_id']] & set(MM[l]['giorni']) if l in MM else set()
    if via:
        resta = date_s[t['service_id']] - via
        if not resta: continue
        sid += '~' + l
        if sid not in fatti: fatti.add(sid); cal += [(sid, d, 1) for d in sorted(resta)]
    trips.append(('R:' + t['route_id'], sid, 'R' + t['trip_id'])); ok.add(t['trip_id']); uso[routes['R:' + t['route_id']][1]][t.get('shape_id') or ''] += 1
print('Roma', TRC.da_gtfs(z, uso), 'tracciati')
for s in leggi('stops.txt'): stops['R:' + s['stop_id']] = (s['stop_name'].strip(), s['stop_lat'], s['stop_lon'])
if not zona:
    viste_m = {l: {} for l in MM}
    if corsa_m:
        rr = csv.reader(io.TextIOWrapper(z.open('stop_times.txt'), 'utf-8-sig')); hh = [c.strip() for c in next(rr)]; i, j = hh.index('trip_id'), hh.index('stop_id')
        for t in rr:
            l = corsa_m.get(t[i])
            if l and t[j] not in viste_m[l] and 'R:' + t[j] in stops: n, la, lo = stops['R:' + t[j]]; viste_m[l][t[j]] = [n, float(la), float(lo)]
    KM = metro.catalogo(os.path.join(udr, 'stato', 'metro.json'), viste_m, letto); linee_di = collections.defaultdict(set)
    for l, v in KM.items():
        m = MM.get(l) or dict(dal='', al='', giorni=giorni); ultima = max((f[3] for f in v.values()), default=''); tenute = collections.Counter()
        calendario(f'R:m{l}', f'Roma Mobilità, metro {l}', m['dal'], m['al'], letto if viste_m.get(l) else ultima, [g for g in m['giorni'] if m['dal'] and m['dal'] <= g <= m['al']])
        for i, f in v.items():
            # una fermata che stanotte non e' nel file, mentre la linea c'e': degli altri orari della linea non si fida, per lei non si sa (una fonte senza giorni, con la sua data)
            k = f'R:m{l}'
            if i not in viste_m.get(l, {}) and (viste_m.get(l) or f[3] != ultima): k += ':' + f[3]; calendario(k, f'Roma Mobilità, metro {l}', '', '', f[3]); tenute[f[0]] += 1
            linee_di[i].add(l); FONTI_DI.setdefault('R:' + i, set()).add(k)
        if tenute and viste_m.get(l): print(f'metro {l}: fermate non più nel file, tenute con gli orari non garantiti:', ', '.join(sorted(tenute)))
    for i, ll in linee_di.items():
        n, la, lo, _ = max((KM[l][i] for l in sorted(ll)), key=lambda f: f[3]); q = stops.get('R:' + i); la, lo = (q[1], q[2]) if q else (la, lo)
        stops['R:' + i] = (metro.nome(minusc(n) if n == n.upper() else n, ll), la, lo); CITATE.add('R:' + i)
    senza = {l: dict(giorni=[metro.iso(g) for g in v['giorni']], al=metro.iso(v['al']), letto=CALENDARI[f'R:m{l}']['letto']) for l, v in MM.items() if v['giorni'] and f'R:m{l}' in CALENDARI}
    for l, v in senza.items(): print(f'metro {l}: orari non validi per {len(v["giorni"])} giorni, le stazioni restano con gli orari non garantiti')
    catalogo.scrivi(out + '.metro.json', senza)
# restano solo le fermate dove passa almeno una corsa nei giorni preparati: una fonte letta ma lasciata da parte (azienda gia' presa da un'altra fonte,
# orario finito e sostituito) non deve lasciare fermate «morte», da cui l'app proverebbe a partire senza trovare nulla
usate = {t[3] for t in times}; prima = len(stops); tutte = stops; stops = {k: v for k, v in stops.items() if k in usate or k[0] == 'R'}
print('fermate senza corse tolte:', prima - len(stops))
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
        w = csv.writer(tx); w.writerow(['trip_id','arrival_time','departure_time','stop_id','stop_sequence','pickup_type','drop_off_type']); w.writerows(t if len(t) == 7 else (*t, '', '') for t in times)
        rr = csv.reader(io.TextIOWrapper(z.open('stop_times.txt'), 'utf-8-sig')); hh = [c.strip() for c in next(rr)]
        ci = [hh.index(c) for c in ('trip_id', 'arrival_time', 'departure_time', 'stop_id', 'stop_sequence')]; cs = [hh.index(c) if c in hh else -1 for c in ('pickup_type', 'drop_off_type')]
        sd = lambda t, i: t[i].strip() if 0 <= i < len(t) and t[i].strip() in ('1', '2', '3') else ''
        for t in rr:
            CITATE.add('R:' + t[ci[3]])
            if t[ci[0]] in ok: usate.add('R:' + t[ci[3]]); w.writerow(('R' + t[ci[0]], t[ci[1]], t[ci[2]], 'R:' + t[ci[3]], t[ci[4]], sd(t, cs[0]), sd(t, cs[1])))
import collections
print('corse per UdR', dict(collections.Counter(t[2].split('_')[0] for t in trips if t[2].startswith('A'))))
print(len(giorni), 'giorni; corse Astral', nA, '; corse Roma', len(ok), '; fermate', len(stops))
try: print('tracciati: %d linee, %d percorsi' % TRC.scrivi(out + '.tracciati'))
except Exception as e: print('tracciati non scritti:', e)
json.dump(SCADUTI, open(out + '.scaduti.json', 'w'), ensure_ascii=False, sort_keys=True)
json.dump(FUTURI, open(out + '.futuri.json', 'w'), ensure_ascii=False, sort_keys=True)
# fermate censite ma senza corse nei giorni preparati: [codice, nome, latitudine, longitudine]. Le leggono luoghi.py e zone.py per la ricerca dei luoghi
ferme = [(k, v[0], float(v[1]), float(v[2])) for k, v in tutte.items() if k in CITATE and k not in usate]
json.dump(ferme, open(out + '.ferme.json', 'w'), ensure_ascii=False, separators=(',', ':')); print('fermate censite senza corse in questi giorni:', len(ferme))
catalogo.scrivi(out + '.calendari.json', dict(giorni=giorni, fonti=CALENDARI, di={k: sorted(v) for k, v in FONTI_DI.items()}))
json.dump(AVVISI, open(out + '.avvisi.json', 'w'), ensure_ascii=False)
if SCADUTI: print('orari finiti, tenuti con l\'ultimo orario noto:', len(SCADUTI), 'aziende')
if FUTURI: print('orari che partono piu\' avanti, usati gia\' adesso:', len(FUTURI), 'aziende', FUTURI)
