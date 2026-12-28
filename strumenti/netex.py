#!/usr/bin/env python3
"""Converte in GTFS un orario NeTEx (profilo italiano, livello 1) del Punto di accesso nazionale: fermate con la loro posizione, linee, corse e
giorni di servizio veri (calendario giorno per giorno, feste comprese). Oltre ai prossimi giorni scrive le ultime settimane dell'orario:
servono a prepara_gtfs.py per tenere online le linee quando il file scade (proroga.py). Uso: netex.py file.xml.gz uscita.zip [nome dell'azienda] [giorni in avanti]"""
import csv, datetime as dt, gzip, io, json, math, os, re, sys, unicodedata, zipfile
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import proroga

QUI = os.path.dirname(os.path.abspath(__file__))
GIORNI = {'monday': 0, 'tuesday': 1, 'wednesday': 2, 'thursday': 3, 'friday': 4, 'saturday': 5, 'sunday': 6}
TIPI = {'bus': 3, 'coach': 3, 'trolleybus': 11, 'tram': 0, 'metro': 1, 'rail': 2, 'water': 4, 'ferry': 4, 'cableway': 6, 'funicular': 7, 'lift': 6, 'air': 1100}

def loc(t): return t.rsplit('}', 1)[-1]
def data(s):
    try: return dt.date(int(s[:4]), int(s[5:7]), int(s[8:10]))
    except Exception: return None
def norm(s):
    return re.sub(r'[^a-z0-9]+', ' ', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode()).strip()

def leggi(percorso, dal, al):
    """Legge il file una sola volta, a pezzi, e restituisce un dizionario con aziende, linee, fermate, percorsi, corse e giorni."""
    A = dict(aziende={}, linee={}, fermate={}, luoghi={}, assegna={}, punti={}, percorsi={}, tragitti={}, mete={}, tipi={}, periodi={}, giorni_singoli={}, assegnazioni=[], corse=[], valido=None)
    apri = gzip.open if open(percorso, 'rb').read(2) == b'\x1f\x8b' else open
    def figlio(e, nome):
        for c in e:
            if loc(c.tag) == nome: return c
    def testo(e, nome):
        c = figlio(e, nome); return (c.text or '').strip() if c is not None else ''
    def rif(e, nome):
        c = figlio(e, nome); return c.get('ref') if c is not None else ''
    def figli(e, nome):
        c = figlio(e, nome); return list(c) if c is not None else []
    def posizione(e):
        for c in e.iter():
            if loc(c.tag) == 'Location':
                la, lo = testo(c, 'Latitude'), testo(c, 'Longitude')
                try: return float(la), float(lo)
                except Exception: return None
    with apri(percorso, 'rb') as f:
        for ev, e in ET.iterparse(f, events=('end',)):
            n = loc(e.tag)
            if n in ('Operator', 'Authority'):
                A['aziende'][e.get('id')] = testo(e, 'Name') or testo(e, 'ShortName') or testo(e, 'LegalName')
            elif n == 'DayType':
                gg = None
                for c in e.iter():
                    if loc(c.tag) == 'DaysOfWeek' and c.text:
                        t = c.text.lower().split(); gg = set()
                        for w in t:
                            if w in GIORNI: gg.add(GIORNI[w])
                            elif w == 'weekdays': gg |= {0, 1, 2, 3, 4}
                            elif w == 'weekend': gg |= {5, 6}
                            elif w == 'everyday': gg |= set(range(7))
                A['tipi'][e.get('id')] = gg
            elif n in ('UicOperatingPeriod', 'OperatingPeriod'):
                A['periodi'][e.get('id')] = (data(testo(e, 'FromDate')), data(testo(e, 'ToDate')), testo(e, 'ValidDayBits'))
            elif n == 'OperatingDay':
                A['giorni_singoli'][e.get('id')] = data(testo(e, 'CalendarDate'))
            elif n == 'DayTypeAssignment':
                A['assegnazioni'].append((rif(e, 'DayTypeRef'), rif(e, 'OperatingPeriodRef'), rif(e, 'OperatingDayRef'), data(testo(e, 'Date')), testo(e, 'isAvailable').lower() != 'false'))
            elif n in ('Line', 'FlexibleLine'):
                A['linee'][e.get('id')] = (testo(e, 'Name'), testo(e, 'PublicCode') or testo(e, 'ShortName'), testo(e, 'TransportMode'), rif(e, 'OperatorRef') or rif(e, 'AuthorityRef'))
            elif n == 'ScheduledStopPoint':
                A['fermate'][e.get('id')] = (testo(e, 'Name') or testo(e, 'ShortName'), posizione(e))
            elif n == 'Quay':
                p = posizione(e)
                if p: A['luoghi'][e.get('id')] = (testo(e, 'Name'), p)
            elif n == 'StopPlace':
                p = None; c = figlio(e, 'Centroid')
                if c is not None: p = posizione(c)
                A['luoghi'][e.get('id')] = (testo(e, 'Name'), p)
            elif n == 'PassengerStopAssignment':
                A['assegna'][rif(e, 'ScheduledStopPointRef')] = (rif(e, 'QuayRef'), rif(e, 'StopPlaceRef'))
            elif n == 'Route':
                A['tragitti'][e.get('id')] = rif(e, 'LineRef')
            elif n == 'DestinationDisplay':
                A['mete'][e.get('id')] = testo(e, 'FrontText') or testo(e, 'Name')
            elif n in ('ServiceJourneyPattern', 'JourneyPattern'):
                linea = ''; tragitto = rif(e, 'RouteRef'); v = figlio(e, 'RouteView')
                if v is not None: linea = rif(v, 'LineRef')
                k = 0
                for p in figli(e, 'pointsInSequence'):
                    if loc(p.tag) != 'StopPointInJourneyPattern': continue
                    k += 1; A['punti'][p.get('id')] = (rif(p, 'ScheduledStopPointRef'), int(p.get('order') or k), testo(p, 'ForBoarding').lower() != 'false', testo(p, 'ForAlighting').lower() != 'false')
                A['percorsi'][e.get('id')] = (linea, tragitto, rif(e, 'DestinationDisplayRef'))
            elif n == 'ServiceJourney':
                tt = [c.get('ref') for c in figli(e, 'dayTypes') if loc(c.tag) == 'DayTypeRef']
                linea = rif(e, 'LineRef'); v = figlio(e, 'FlexibleLineView')
                if v is None: v = figlio(e, 'LineView')
                if not linea and v is not None: linea = rif(v, 'LineRef')
                pas = []
                for p in figli(e, 'passingTimes'):
                    if loc(p.tag) != 'TimetabledPassingTime': continue
                    a, d = testo(p, 'ArrivalTime'), testo(p, 'DepartureTime')
                    oa, od = testo(p, 'ArrivalDayOffset'), testo(p, 'DepartureDayOffset')
                    pas.append((rif(p, 'StopPointInJourneyPatternRef') or rif(p, 'PointInJourneyPatternRef'), a or d, int(oa or od or 0), d or a, int(od or oa or 0)))
                vb = figlio(e, 'ValidBetween'); tra = (data(testo(vb, 'FromDate')), data(testo(vb, 'ToDate'))) if vb is not None else (None, None)   # la corsa puo' valere solo per una parte del periodo del file
                A['corse'].append((e.get('id'), testo(e, 'Name'), tt, rif(e, 'ServiceJourneyPatternRef') or rif(e, 'JourneyPatternRef'), linea, rif(e, 'OperatorRef'), pas, tra))
            elif n == 'CompositeFrame' or (n == 'ValidBetween' and A['valido'] is None):
                if n == 'ValidBetween': A['valido'] = (data(testo(e, 'FromDate')), data(testo(e, 'ToDate')))
                continue
            else: continue
            e.clear()
    return A

def giorni_di_servizio(A, dal, al):
    """Per ogni tipo di giorno, l'insieme delle date in cui vale (fra «dal» e «al»): dai bit del periodo, dai giorni della settimana o dalle date singole."""
    si, no = {}, {}
    for tipo, periodo, giorno, d, vale in A['assegnazioni']:
        date = set()
        if d: date.add(d)
        if giorno and A['giorni_singoli'].get(giorno): date.add(A['giorni_singoli'][giorno])
        if periodo and periodo in A['periodi']:
            da, a, bit = A['periodi'][periodo]
            if da:
                if bit:
                    for i, b in enumerate(bit):
                        if b == '1': date.add(da + dt.timedelta(i))
                elif a:
                    gg = A['tipi'].get(tipo); x = max(da, dal)
                    while x <= min(a, al):
                        if gg is None or x.weekday() in gg: date.add(x)
                        x += dt.timedelta(1)
        (si if vale else no).setdefault(tipo, set()).update(x for x in date if dal <= x <= al)
    return {t: v - no.get(t, set()) for t, v in si.items()}

class Paesi:
    """Il paese piu' vicino a una fermata, dall'elenco nazionale gia' usato dall'app: serve a dare un nome chiaro a fermate che si chiamano solo «Via Roma»."""
    def __init__(self):
        self.g = {}
        try: v = json.load(open(os.path.join(QUI, 'italia.json'), encoding='utf8'))
        except Exception: v = []
        for n, la, lo, *_ in v:
            self.g.setdefault((int(la * 10), int(lo * 10)), []).append((re.sub(r'\s*\([^()]*\)$', '', n), la, lo))
    def vicino(self, la, lo, massimo=4.5):
        m = None; c = math.cos(math.radians(la))
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for n, a, o in self.g.get((int(la * 10) + i, int(lo * 10) + j), ()):
                    d = 111.2 * math.hypot(la - a, (lo - o) * c)
                    if d <= massimo and (m is None or d < m[0]): m = (d, n)
        return m and m[1]

def sigla_air(nome):
    """AIR Campania scrive la linea nel nome della corsa: «CAV000114BN015_46543» e' la corsa 15 della linea 14-BN."""
    m = re.match(r'^CAV\d{4}([0-9]{1,3}|[A-Z]{2,3}?)([A-Z]{2})\d{2,3}(?:_|$)', nome or '')
    return f'{m[1]}-{m[2]}' if m else ''

def converti(percorso, uscita, azienda='', avanti=16, oggi=None):
    if not oggi:
        try:
            from zoneinfo import ZoneInfo
            oggi = dt.datetime.now(ZoneInfo('Europe/Rome')).date()
        except Exception: oggi = dt.date.today()
    dal, al = oggi - dt.timedelta(1), oggi + dt.timedelta(avanti)
    # si guarda anche indietro: se il file e' scaduto serve sapere quando e che cosa passava nelle ultime settimane
    A = leggi(percorso, dal, al); G = giorni_di_servizio(A, oggi - dt.timedelta(proroga.MASSIMO + proroga.INDIETRO), al); P = Paesi()
    # Regione Marche: la corsa indica il calendario («...DayType:START_301_105757») e i giorni sono tipi con un numero in fondo («...105757-001»)
    GB = {}
    for t, v in G.items():
        m = re.match(r'^(.*)-\d{1,4}$', t)
        if m: GB.setdefault(m[1], set()).update(v)
    memo = {}
    def date_di(tipi, tra):
        k = (tuple(tipi), tra)
        if k not in memo:
            date = set()
            for t in tipi: date |= G.get(t) or GB.get(t, set())
            if tra[0] or tra[1]: date = {d for d in date if (not tra[0] or d >= tra[0]) and (not tra[1] or d <= tra[1])}
            memo[k] = frozenset(date)
        return memo[k]
    tutte = set()
    for c in A['corse']: tutte |= date_di(c[2], c[7])
    if not tutte: raise SystemExit(f'{os.path.basename(percorso)}: nessun giorno di servizio negli ultimi {proroga.MASSIMO} giorni ({len(A["corse"])} corse nel file); validita\' del file {A["valido"]}')
    # se l'orario finisce dentro i prossimi giorni (o e' gia' finito) servono anche le sue ultime settimane, da cui prendere i giorni di riferimento
    primo, ultimo = min(tutte), max(tutte); inizio = dal if ultimo >= al else min(ultimo, oggi) - dt.timedelta(proroga.INDIETRO)
    # l'orario parte piu' avanti e per ora e' l'unico: per usarlo gia' (proroga.py) servono due settimane intere dal suo primo giorno,
    # cosi' c'e' un giorno di riferimento per ogni giorno della settimana. Si rilegge il file una volta sola, guardando piu' avanti
    if primo > oggi and (al - primo).days < 14 and avanti < proroga.PRIMA + 14: return converti(percorso, uscita, azienda, (primo - oggi).days + 14, oggi)
    # dove la linea non ha una sigla pubblica si prende quella scritta nel nome delle corse (AIR Campania): la piu' frequente per linea
    import collections
    sigle = collections.defaultdict(collections.Counter)
    for cid, cnome, tipi, perc, linea, oper, pas, tra in A['corse']:
        k = sigla_air(cnome)
        if k: sigle[linea or A['percorsi'].get(perc, ('', '', ''))[0] or A['tragitti'].get(A['percorsi'].get(perc, ('', '', ''))[1], '')][k] += 1
    def dove(fid):
        n, p = A['fermate'].get(fid, ('', None))
        if not p:
            q, s = A['assegna'].get(fid, ('', ''))
            for k in (q, s):
                if k in A['luoghi'] and A['luoghi'][k][1]: p = A['luoghi'][k][1]; n = n or A['luoghi'][k][0]; break
        return n, p
    stops, routes, trips, times, cal, servizi = {}, {}, [], [], [], {}
    salt = dict(senza_giorni=0, senza_fermate=0, orari_non_validi=0, doppie=0); viste = {}
    def ore(t, off):
        h, m, s = (t.split(':') + ['0', '0'])[:3]; return int(h) * 60 + int(m) + 1440 * off
    for cid, cnome, tipi, perc, linea, oper, pas, tra in A['corse']:
        date = {d for d in date_di(tipi, tra) if d >= inizio}
        if not date: salt['senza_giorni'] += 1; continue
        seq = []
        for pref, a, oa, d, od in pas:
            pt = A['punti'].get(pref)
            if not pt or not (a or d): continue
            n, p = dove(pt[0])
            if not p or not (35 < p[0] < 48 and 6 < p[1] < 19): continue
            try: seq.append((pt[1], ore(a, oa), ore(d, od), pt[0], '' if pt[2] else '1', '' if pt[3] else '1'))      # ForBoarding e ForAlighting: salita e discesa non consentite
            except Exception: salt['orari_non_validi'] += 1; seq = []; break
        seq.sort()
        if len(seq) < 2: salt['senza_fermate'] += 1; continue
        if any(b[1] < a[2] for a, b in zip(seq, seq[1:])): salt['orari_non_validi'] += 1; continue      # orari che tornano indietro: la corsa non si pubblica
        if not linea: linea = A['percorsi'].get(perc, ('', '', ''))[0] or A['tragitti'].get(A['percorsi'].get(perc, ('', '', ''))[1], '')
        ln = A['linee'].get(linea, ('', '', 'bus', ''))
        corta = ln[1] or sigla_air(cnome) or (sigle[linea].most_common(1)[0][0] if sigle.get(linea) else '')
        rid = (linea or 'L') + ('|' + corta if corta and not ln[1] else '')
        routes[rid] = (A['aziende'].get(ln[3] or oper, '') or azienda, corta, ln[0], TIPI.get((ln[2] or 'bus').lower(), 3))
        for _, _, _, f, _, _ in seq:
            if f not in stops:
                n, p = dove(f); n = re.sub(r'\s+', ' ', n).strip() or 'Fermata'
                paese = P.vicino(p[0], p[1])
                if paese and norm(paese) not in norm(n): n = f'{n} ({paese})'
                stops[f] = (n, round(p[0], 6), round(p[1], 6))
        meta = A['mete'].get(A['percorsi'].get(perc, ('', '', ''))[2], '') or stops[seq[-1][3]][0]
        uguale = (rid, tuple((a, d, f, su, giu) for _, a, d, f, su, giu in seq))
        if uguale in viste: nuove = date - viste[uguale][1]; salt['doppie'] += not nuove; viste[uguale][1].update(date); continue
        viste[uguale] = [len(trips), set(date)]
        trips.append([rid, None, cid, meta])
        times.extend((cid, a, d, f, i, su, giu) for i, (_, a, d, f, su, giu) in enumerate(seq))
    for i, date in viste.values(): trips[i][1] = servizi.setdefault(tuple(sorted(date)), f'S{len(servizi)}')
    if not trips: raise SystemExit(f'{os.path.basename(percorso)}: nessuna corsa utilizzabile ({salt}); validita\' del file {A["valido"]}')
    hms = lambda m: f'{m // 60:02d}:{m % 60:02d}:00'
    nomi = sorted({r[0] for r in routes.values()})
    with zipfile.ZipFile(uscita, 'w', zipfile.ZIP_DEFLATED) as z:
        def scrivi(nome, testata, righe):
            b = io.StringIO(); w = csv.writer(b, lineterminator='\n'); w.writerow(testata); w.writerows(righe); z.writestr(nome, b.getvalue())
        scrivi('agency.txt', ['agency_id', 'agency_name', 'agency_url', 'agency_timezone'], [(n or 'A', n or azienda or 'Azienda', 'https://www.cciss.it/nap/mmtis/public/static/multimodal', 'Europe/Rome') for n in nomi])
        scrivi('stops.txt', ['stop_id', 'stop_name', 'stop_lat', 'stop_lon'], [(k.replace(':', '_'), *v) for k, v in stops.items()])
        scrivi('routes.txt', ['route_id', 'agency_id', 'route_short_name', 'route_long_name', 'route_type'], [(k.replace(':', '_'), v[0] or 'A', v[1], v[2], v[3]) for k, v in routes.items()])
        scrivi('trips.txt', ['route_id', 'service_id', 'trip_id', 'trip_headsign'], [(r.replace(':', '_'), s, t.replace(':', '_'), m) for r, s, t, m in trips])
        scrivi('stop_times.txt', ['trip_id', 'arrival_time', 'departure_time', 'stop_id', 'stop_sequence', 'pickup_type', 'drop_off_type'], [(t.replace(':', '_'), hms(a), hms(d), f.replace(':', '_'), i, su, giu) for t, a, d, f, i, su, giu in times])
        scrivi('calendar_dates.txt', ['service_id', 'date', 'exception_type'], [(s, d.strftime('%Y%m%d'), 1) for k, s in servizi.items() for d in k])
        # primo e ultimo giorno con corse nel file intero (non solo nei giorni scritti qui): prepara_gtfs.py li usa per capire se l'orario e' scaduto
        scrivi('feed_info.txt', ['feed_publisher_name', 'feed_publisher_url', 'feed_lang', 'feed_start_date', 'feed_end_date'], [(azienda or 'Punto di accesso nazionale', 'https://www.cciss.it/nap/', 'it', primo.strftime('%Y%m%d'), ultimo.strftime('%Y%m%d'))])
    return dict(corse=len(trips), linee=len(routes), fermate=len(stops), saltate=salt, valido=[str(x) for x in (A['valido'] or ())], aziende=nomi, primo=str(primo), ultimo=str(ultimo))

if __name__ == '__main__':
    r = converti(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else '', int(sys.argv[4]) if len(sys.argv) > 4 else 16)
    print(os.path.basename(sys.argv[1]), json.dumps(r, ensure_ascii=False))
