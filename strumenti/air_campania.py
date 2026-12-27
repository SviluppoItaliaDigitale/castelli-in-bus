#!/usr/bin/env python3
"""Corregge i giorni di servizio di AIR Campania: il file ufficiale del Punto di accesso nazionale lascia attive nelle vacanze le corse «scuole aperte»
e «università», che i quadri orari PDF e gli avvisi dell'azienda danno sospese. Rilegge i PDF di aircampania.it, riconosce ogni corsa (stessa linea,
stessa partenza, stesso arrivo) e toglie solo i giorni in cui la corsa non si fa. Uso: air_campania.py cartella_di_lavoro air.zip"""
import collections, csv, datetime as dt, html, io, json, os, re, statistics, sys, time, unicodedata, urllib.parse, urllib.request, zipfile

QUI = os.path.dirname(os.path.abspath(__file__))
UA = {'User-Agent': 'italia-mobilita (app gratuita di orari, una lettura al giorno; github.com/SviluppoItaliaDigitale/castelli-in-bus)'}
PAGINA = 'https://aircampania.it/linee-e-orari/'

# ---------- lettura dei PDF: dalle parole con la loro posizione alle tabelle (colonne = corse, righe = fermate) ----------
ORA = re.compile(r'^([01]?\d|2[0-4])[:.,]([0-5]\d)$')
SIGLA = re.compile(r'^(?:[A-Z]{1,6}[0-9]?[A-Za-z0-9_-]{0,9}|[A-Z0-9]{2,6}_+[A-Z0-9_]*|\*+[A-Z]{0,3}|[LMmGgVvSsDd]{2,7})$')
ETICHETTE = ('stagionalita corsa', 'giorni di effettuazione', 'validita', 'periodo', 'cadenza', 'note', 'percorso', 'tipo', 'descrizione', 'fermata', 'fermate')
def semplice(s):
    s = unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode()
    return re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9/*+ ]+', ' ', s)).strip()
def minuti(t):
    m = ORA.match(t); return int(m[1]) * 60 + int(m[2])
def righe_di(parole):
    if not parole: return []
    tol = max(1.6, statistics.median(w['bottom'] - w['top'] for w in parole) * .42)
    righe, cur, yc = [], [], None
    for w in sorted(parole, key=lambda w: ((w['top'] + w['bottom']) / 2, w['x0'])):
        y = (w['top'] + w['bottom']) / 2
        if yc is None or abs(y - yc) <= tol: cur.append(w); yc = y if yc is None else (yc * (len(cur) - 1) + y) / len(cur)
        else: righe.append(cur); cur, yc = [w], y
    if cur: righe.append(cur)
    return [dict(y=sum((w['top'] + w['bottom']) / 2 for w in r) / len(r), w=sorted(r, key=lambda w: w['x0'])) for r in righe]
def gruppi(valori, salto):
    v = sorted(valori); out, cur = [], [v[0]]
    for x in v[1:]:
        if x - cur[-1] > salto: out.append(cur); cur = [x]
        else: cur.append(x)
    out.append(cur); return [sum(g) / len(g) for g in out]
def tabelle_di_pagina(pagina):
    R = righe_di(pagina.extract_words(keep_blank_chars=False, x_tolerance=1.5, y_tolerance=2, use_text_flow=False))
    for r in R:
        r['ore'] = [w for w in r['w'] if ORA.match(w['text'])]; r['testo'] = ' '.join(w['text'] for w in r['w'])
        if r['ore']: r['x_primo'] = min(w['x0'] for w in r['ore'])
    dati = [i for i, r in enumerate(R) if r['ore']]
    if not dati: return []
    passo = statistics.median([R[b]['y'] - R[a]['y'] for a, b in zip(dati, dati[1:]) if R[b]['y'] - R[a]['y'] > 2] or [14])
    testata = re.compile(r'(?i)validit|stagionalit|periodo\b|cadenza|percorso|giorni di effett|\bandata\b|\britorno\b|direzione|orari[o]? valid|in vigore')
    blocchi, cur = [], [dati[0]]
    for a, b in zip(dati, dati[1:]):
        if R[b]['y'] - R[a]['y'] > passo * 3.2 or any(testata.search(x['testo']) for x in R[a + 1:b]): blocchi.append(cur); cur = [b]
        else: cur.append(b)
    blocchi.append(cur); T = []
    for bi, bl in enumerate(blocchi):
        righe = [R[i] for i in bl]
        if len(righe) < 2: continue
        larg = statistics.median(w['x1'] - w['x0'] for r in righe for w in r['ore'])
        col = gruppi([(w['x0'] + w['x1']) / 2 for r in righe for w in r['ore']], max(3.5, larg * .45))
        spazio = statistics.median(b - a for a, b in zip(col, col[1:])) if len(col) > 1 else larg * 2.2
        meta = max(4.0, min(spazio * .5, larg * 1.3)); x_sin = min(r['x_primo'] for r in righe)
        def colonna(xc):
            k = min(range(len(col)), key=lambda j: abs(col[j] - xc)); return k if abs(col[k] - xc) <= meta else None
        celle = []
        for r in righe:
            riga = [None] * len(col)
            for w in r['ore']:
                k = colonna((w['x0'] + w['x1']) / 2)
                if k is not None: riga[k] = minuti(w['text'])
            celle.append(riga)
        testate, contesto = [], []
        for r in R[(blocchi[bi - 1][-1] + 1) if bi else 0:bl[0]]:
            parti = [None] * len(col); fuori = []
            for w in r['w']:
                k = colonna((w['x0'] + w['x1']) / 2) if w['x0'] > x_sin - spazio * .6 else None
                if k is None: fuori.append(w['text'])
                else: parti[k] = (parti[k] + ' ' if parti[k] else '') + w['text']
            et = semplice(' '.join(fuori)); pieni = [x for x in parti if x]; e = next((e for e in ETICHETTE if et.startswith(e) or et.endswith(e)), None)
            sigle = [x for x in pieni if SIGLA.match(x.replace(' ', ''))]
            if pieni and (e or (len(sigle) >= max(1, len(pieni) * .7) and len(pieni) >= max(1, len(col) * .34) and any(re.search(r'[0-9_]', x) for x in sigle))): testate.append((e or '', parti))
            else: contesto.append(r['testo'])
        T.append(dict(colonne=len(col), celle=celle, testate=testate, contesto=contesto))
    return T
def leggi_pdf(percorso):
    import pdfplumber
    out = []
    with pdfplumber.open(percorso) as pdf:
        for pg in pdf.pages:
            try: out += tabelle_di_pagina(pg)
            except Exception: pass
    return out

# ---------- che cosa dice una sigla di validita' ----------
def classe(cod, giorni='', contesto=''):
    """Dalla sigla del PDF («SA__FE5_», «UR__FE5», «A9__FE5», «CS1») ricava: scuola (True aperta, False chiusa, None), universita', esclusioni e giorni."""
    c = re.sub(r'[\s_-]', '', cod).upper(); t = semplice(giorni); x = semplice(contesto)
    r = dict(scuola=None, uni=False, no_natale=False, solo=None, no_mesi=set(), giorni=None)
    if re.match(r'^(SA|SPSA|CS1|US1|NA3)', c): r['scuola'] = True
    elif re.match(r'^(SC|SR|NS1|UE2|CE2)', c): r['scuola'] = False
    elif 'periodi scolastici' in x or 'periodo scolastico' in x: r['scuola'] = True
    if re.match(r'^(UR|SPUR|UA|AGU|UC)', c) and not c.startswith('UA6'): r['uni'] = True; r['no_natale'] = True; r['no_mesi'] |= {8}
    if re.match(r'^(A9|A4|A5)', c): r['no_natale'] = True; r['no_mesi'] |= {8} | ({7} if c[1] in '95' else set()) | ({6} if c[1] == '5' else set())
    if re.match(r'^(A8|SPA8|CA9|NA9)', c): r['no_mesi'] |= {8}
    if re.match(r'^A7', c): r['no_mesi'] |= {7, 8}
    if re.match(r'^(NAF|NOF)', c): r['no_natale'] = True; r['no_mesi'] |= {8}
    if re.match(r'^(NR)', c): r['solo'] = 'natale+agosto'
    if re.match(r'^(FN)', c): r['solo'] = 'natale'
    if re.match(r'^(E8|SPE8)', c): r['solo'] = 'agosto'
    if re.match(r'^(E7)', c): r['solo'] = 'luglio+agosto'
    if re.match(r'^(E3)', c): r['solo'] = 'luglio'
    # giorni: prima la riga «Giorni di effettuazione», poi la coda della sigla
    g = None
    if re.search(r'\bdom\b|festiv', t): g = 'fest'
    elif re.search(r'^(sab|sabato)$', t): g = 'sab'
    elif re.search(r'lmmgvs|l m m g v s', t.replace(' ', '')) or 'lmmgvs' in t: g = 'fer6'
    elif re.fullmatch(r'l[m]{2}g[v]', t.replace(' ', '')) or t in ('lmmgv', 'lmmgv '): g = 'fer5'
    elif '7 domenica' in t: g = 'tutti'
    if g is None:
        if re.search(r'(FE6DOM|FD7)', c): g = 'tutti'
        elif re.search(r'(FE6|F6)$', c) or re.search(r'FE6', c): g = 'fer6'
        elif re.search(r'(FE5|F5)$', c) or re.search(r'FE5', c): g = 'fer5'
        elif re.search(r'DOM', c): g = 'fest'
        elif re.search(r'(SAB|SABA)$', c): g = 'sab'
    r['giorni'] = g
    return r

# ---------- lettura della pagina, dei PDF e indice delle colonne ----------
def prendi(u, attesa=1.0):
    time.sleep(attesa)
    return urllib.request.urlopen(urllib.request.Request(urllib.parse.quote(u, safe=':/?=&%'), headers=UA), timeout=60).read()
def sigla_linea(et):
    e = et.strip()
    m = re.match(r'^U\s?(\d{1,2}(?:/\d{1,2})?)\s?AV\b', e)                      # urbani di Avellino: «U03AV», «U01/02AV»
    if m: return f'{m[1]}-UA'
    m = re.match(r'^(?:U)?([0-9]{1,2}(?:/[0-9]{1,2})?[A-Z]?(?:-BIS)?|[A-Z]{2})[-\s]?([A-Z]{2})\b', e)
    if m: return f'{m[1]}-{m[2]}'
    m = re.match(r'^([A-Z]{2})-([0-9]{2})\b', e)
    return f'{m[2]}-{m[1]}' if m else ''
def chiave_linea(s):
    """«01-BN», «1-BN», «3/12-UB», «312-UB», «6-BIS-UB», «BIS-UB» → una forma sola per il confronto."""
    a, _, b = s.upper().rpartition('-'); a = re.sub(r'[^A-Z0-9]', '', a).lstrip('0')
    return (a, b)
def colonne_dei_pdf(cartella):
    """Scarica (solo i PDF nuovi) e legge i quadri orari. Restituisce {linea: [colonna]}; ogni colonna ha sigla, giorni, primo e ultimo orario."""
    import pdfplumber                                      # senza il lettore dei PDF non si corregge nulla: lo dice chi chiama
    os.makedirs(cartella, exist_ok=True); oggi = dt.date.today()
    h = prendi(PAGINA, 0).decode('utf8', 'replace'); out = collections.defaultdict(list); n = letti = 0
    memo_f = os.path.join(cartella, 'colonne.json'); memo = json.load(open(memo_f, encoding='utf8')) if os.path.exists(memo_f) else {}
    nuovo = {}
    for m in re.finditer(r'<a[^>]+href="(https://aircampania\.it/wp-content/uploads/[^"]+\.pdf)"[^>]*>(.*?)</a>', h, re.S):
        u = m[1]; et = html.unescape(re.sub(r'<[^>]+>', '', m[2])).strip(); sig = sigla_linea(et)
        if not sig or u in nuovo: continue
        # un quadro gia' letto vale una settimana: poi si rilegge, perche' l'azienda puo' sostituire il PDF senza cambiargli nome
        if u in memo and len(memo[u]) > 3 and (oggi - dt.date.fromisoformat(memo[u][3])).days < 7: nuovo[u] = memo[u]
        else:
            f = os.path.join(cartella, re.sub(r'[^A-Za-z0-9._-]', '_', u.split('uploads/')[1]))
            try:
                if not (os.path.exists(f) and os.path.getsize(f) > 1000):
                    b = prendi(u)
                    if b[:4] != b'%PDF': continue
                    open(f, 'wb').write(b)
                cc = []
                for t in leggi_pdf(f):
                    ctx = ' '.join(t['contesto'])[:300]
                    for k in range(t['colonne']):
                        ore = [r[k] for r in t['celle'] if r[k] is not None]
                        if len(ore) < 2: continue
                        cc.append([' '.join(p[k] for e, p in t['testate'] if p[k] and e in ('', 'validita', 'stagionalita corsa', 'periodo')),
                                   ' '.join(p[k] for e, p in t['testate'] if p[k] and e in ('giorni di effettuazione', 'cadenza')), min(ore), max(ore), ctx])
                nuovo[u] = [sig, et, cc, oggi.isoformat()]; letti += 1
                os.remove(f)                                  # letto: resta solo l'elenco delle colonne, in colonne.json
            except Exception as e:
                print('  PDF non letto:', u.rsplit('/', 1)[-1], e)
                if u in memo: nuovo[u] = memo[u]              # resta la lettura di prima
                else: continue
        n += 1
    json.dump(nuovo, open(memo_f, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    for u, (_, et, cc, *_) in nuovo.items():
        sig = sigla_linea(et); num, _, zona = sig.rpartition('-')
        chiavi = {chiave_linea(sig)} | {chiave_linea(f'{x}-{zona}') for x in num.split('/')} | ({(zona, num)} if re.fullmatch(r'[A-Z]{2}', num) else set())   # «03/04-SA» vale per la 3 e per la 4; «AV-NA» e' la «NA-AV»
        for k in chiavi:
            for cod, gio, a, b, ctx in cc: out[k].append(dict(cod=cod, giorni=gio, primo=a, ultimo=b, ctx=ctx + ' ' + et))
    print(f'  AIR Campania: {n} quadri orari, {letti} letti ora, {sum(len(v) for v in out.values())} colonne')
    return out

# ---------- calendario: scuola, feste, vacanze di Natale, avvisi con data ----------
class Calendario:
    def __init__(self, f=os.path.join(QUI, 'calendario_campania.json')):
        c = json.load(open(f, encoding='utf8')); D = dt.date.fromisoformat
        self.inizio, self.fine = D(c['scuola']['inizio']), D(c['scuola']['fine']); self.chiuse = [(D(a), D(b)) for a, b in c['scuola']['chiusure']]
        self.natale = [(D(a), D(b)) for a, b in c['natale']]; self.feste = {D(x) for x in c['feste']}; self.riduzioni = c.get('riduzioni', {})
    def festa(self, d): return d.weekday() == 6 or d in self.feste
    def noto(self, d): return d <= self.fine + dt.timedelta(100)          # oltre, il calendario scolastico non e' stato aggiornato: non si tocca nulla
    def scuola(self, d): return self.inizio <= d <= self.fine and not self.festa(d) and not any(a <= d <= b for a, b in self.chiuse)
    def in_natale(self, d): return any(a <= d <= b for a, b in self.natale)

def tiene(r, d, cal):
    """La corsa con questa validita' si fa nel giorno d?"""
    if not cal.noto(d): return True
    if r['scuola'] is True and not cal.scuola(d): return False
    if r['scuola'] is False and cal.scuola(d): return False
    if r['no_natale'] and cal.in_natale(d): return False
    if d.month in r['no_mesi']: return False
    if r['solo']:
        ok = ('natale' in r['solo'] and cal.in_natale(d)) or ('agosto' in r['solo'] and d.month == 8) or ('luglio' in r['solo'] and d.month == 7)
        if not ok: return False
    return True

def correggi(cartella, zip_gtfs):
    cal = Calendario(); P = colonne_dei_pdf(os.path.join(cartella, 'air'))
    z = zipfile.ZipFile(zip_gtfs); L = lambda n: list(csv.DictReader(io.TextIOWrapper(z.open(n), 'utf8')))
    tutti = {n: z.read(n) for n in z.namelist()}
    R = {r['route_id']: r for r in L('routes.txt')}; T = L('trips.txt'); date = collections.defaultdict(set); primo, ultimo = {}, {}
    for c in L('calendar_dates.txt'): date[c['service_id']].add(dt.datetime.strptime(c['date'], '%Y%m%d').date())
    for x in L('stop_times.txt'):
        t = x['trip_id']; m = int(x['departure_time'][:2]) * 60 + int(x['departure_time'][3:5])
        if t not in primo: primo[t] = m
        ultimo[t] = int(x['arrival_time'][:2]) * 60 + int(x['arrival_time'][3:5])
    def giorni_di(dd):
        fer = {d.weekday() for d in dd if not cal.festa(d)}; fes = any(cal.festa(d) for d in dd)
        return 'fest' if not fer else 'sab' if fer == {5} else 'tutti' if fes and len(fer) >= 5 else 'fer6' if 5 in fer else 'fer5'
    compat = lambda mio, suo: suo is None or mio == suo or (mio == 'fer5' and suo in ('fer6', 'tutti')) or (mio == 'fer6' and suo == 'tutti') or (mio == 'sab' and suo in ('fer6', 'tutti')) or (mio == 'fest' and suo == 'tutti')
    # corse gemelle: stessa linea e stessi orari; una vale solo a scuole chiuse, l'altra sempre
    gemelle = collections.defaultdict(list)
    for t in T: gemelle[(t['route_id'], primo[t['trip_id']], ultimo[t['trip_id']])].append(t)
    nuove, esito = {}, collections.Counter()
    for t in T:
        dd = date[t['service_id']]; kl = chiave_linea(R[t['route_id']]['route_short_name'] or ''); tid = t['trip_id']
        cc = [c for c in P.get(kl, ()) if c['primo'] == primo[tid] and c['ultimo'] == ultimo[tid]]
        if not cc: esito['non riconosciuta'] += 1; nuove[tid] = dd; continue
        mio = giorni_di(dd); rr = [classe(c['cod'], c['giorni'], c['ctx']) for c in cc]; buone = [r for r in rr if compat(mio, r['giorni'])]
        if not buone: esito['giorni diversi dal quadro'] += 1; nuove[tid] = dd; continue
        # se fra le colonne che combaciano ce n'e' una senza limiti, la corsa resta com'e'
        libere = [r for r in buone if r['scuola'] is None and not r['no_natale'] and not r['solo'] and not r['no_mesi']]
        if libere: esito['annuale'] += 1; nuove[tid] = dd; continue
        aperte = [r for r in buone if r['scuola'] is True]; chiuse = [r for r in buone if r['scuola'] is False]
        if aperte and chiuse:
            sorelle = [s for s in gemelle[(t['route_id'], primo[tid], ultimo[tid])] if s['trip_id'] != tid]
            solo_vacanze = lambda x: all(not cal.scuola(d) for d in x)
            if solo_vacanze(dd): esito['scuole chiuse'] += 1; nuove[tid] = dd; continue
            if any(solo_vacanze(date[s['service_id']]) and date[s['service_id']] for s in sorelle): r = aperte[0]
            else: esito['vale sempre (due quadri uguali)'] += 1; nuove[tid] = dd; continue
        else:
            # tutte le colonne che combaciano devono essere d'accordo nel togliere un giorno
            nuove[tid] = {d for d in dd if any(tiene(r, d, cal) for r in buone)}
            esito['limitata' if nuove[tid] != dd else 'riconosciuta, nessun giorno da togliere'] += 1; continue
        nuove[tid] = {d for d in dd if tiene(r, d, cal)}; esito['limitata' if nuove[tid] != dd else 'riconosciuta, nessun giorno da togliere'] += 1
    # avvisi con data (riduzioni serali della vigilia): per ogni linea l'ultima delle «ultime partenze» dell'avviso, oppure «no» se la linea non si fa
    tolte_sera = 0
    for giorno, per_linea in cal.riduzioni.items():
        g = dt.date.fromisoformat(giorno)
        for t in T:
            tid = t['trip_id']
            if g not in nuove[tid]: continue
            limite = per_linea.get('-'.join(chiave_linea(R[t['route_id']]['route_short_name'] or '')))
            if limite is None: continue
            if limite == 'no' or primo[tid] > int(limite[:2]) * 60 + int(limite[3:5]): nuove[tid] = nuove[tid] - {g}; tolte_sera += 1
    # riscrive calendario e corse (le corse rimaste senza giorni spariscono)
    servizi = {}; righe_t = []
    for t in T:
        dd = nuove[t['trip_id']]
        if not dd: continue
        sid = servizi.setdefault(tuple(sorted(dd)), f'S{len(servizi)}'); righe_t.append({**t, 'service_id': sid})
    vive = {t['trip_id'] for t in righe_t}
    def csv_di(testata, righe):
        b = io.StringIO(); w = csv.writer(b, lineterminator='\n'); w.writerow(testata); w.writerows(righe); return b.getvalue()
    tutti['trips.txt'] = csv_di(list(T[0].keys()), [list(t.values()) for t in righe_t])
    tutti['calendar_dates.txt'] = csv_di(['service_id', 'date', 'exception_type'], [(s, d.strftime('%Y%m%d'), 1) for k, s in servizi.items() for d in k])
    st = io.StringIO(); righe = io.TextIOWrapper(z.open('stop_times.txt'), 'utf8'); st.write(next(righe))
    for l in righe:
        if l.split(',', 1)[0] in vive: st.write(l)
    tutti['stop_times.txt'] = st.getvalue(); z.close()
    with zipfile.ZipFile(zip_gtfs + '.tmp', 'w', zipfile.ZIP_DEFLATED) as o:
        for n, b in tutti.items(): o.writestr(n, b)
    os.replace(zip_gtfs + '.tmp', zip_gtfs)
    print('  AIR Campania:', dict(esito), f'| corse rimaste {len(righe_t)} su {len(T)}', f'| tolte per riduzione serale {tolte_sera}' if tolte_sera else '')

if __name__ == '__main__':
    correggi(sys.argv[1], sys.argv[2])
