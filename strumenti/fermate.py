#!/usr/bin/env python3
"""Il catalogo delle fermate: quello che serve a luoghi.py e zone.py per dire, fermata per fermata e giorno per giorno, come stanno le cose.

Tre stati, mai confusi fra loro (li calcola l'app, www/stati.js):
- «previsto»: l'orario della fonte copre quel giorno e alla fermata passa almeno una corsa;
- «nessuna corsa»: l'orario della fonte copre quel giorno e alla fermata non passa niente (festivi, linee scolastiche o stagionali);
- «non garantito»: la fonte non copre quel giorno (orario finito, non ancora partito, file che manca). Non si sa: non vuol dire che non passa niente.

Qui si scrivono i dati per calcolarli: calendari.json (Lazio e linee nazionali) e ZONA-calendari.json, accanto a luoghi.json e luoghi-ZONA.json.
  giorni  i giorni preparati, in ordine
  fonti   [nome, primo giorno coperto, ultimo giorno coperto, giorno in cui il file e' arrivato, giorni con l'orario incompleto]; primo e ultimo vuoti = file che manca.
          Se un file raccoglie piu' aziende ognuna ha la sua riga: gli orari di una possono finire prima di quelli delle altre
  tipi    combinazioni usate: [fonte, corse, fonte, corse...]; «corse» e' un numero con un bit per giorno (bit 0 = primo giorno)
  voci    per ogni voce del file dei luoghi, nello stesso ordine, il tipo (-1 = non e' una fermata), scritto come [tipo, quante volte di fila, ...]
  n, firma  quante voci ha il file dei luoghi e la sua impronta: se non tornano i due file vengono da notti diverse e l'app non li usa insieme
  centri  i centri principali che stanotte sono rimasti con l'ultima posizione verificata: {nome: giorno della verifica}"""
import collections, csv, datetime as dt, io, json, os, statistics, sys, time, zipfile
os.environ.setdefault('TZ', 'Europe/Rome'); time.tzset()   # le date sono quelle italiane
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, QUI); import proroga

def scrivi(f, x, **k):
    json.dump(x, open(f + '.tmp', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'), **k); os.replace(f + '.tmp', f)

def prefisso(i): return i.split(':')[0] + ':'

def passaggi(archivio, giorni):
    """Per ogni fermata dell'archivio GTFS unito: in quali giorni ci passa almeno una corsa (un bit per giorno) e quanti passaggi ha in tutto."""
    z = zipfile.ZipFile(archivio); L = lambda n: csv.DictReader(io.TextIOWrapper(z.open(n), 'utf-8')); posto = {g: i for i, g in enumerate(giorni)}
    si, no = collections.Counter(), collections.Counter()
    for c in L('calendar_dates.txt'):
        if c['date'] in posto: (si if c['exception_type'] == '1' else no)[c['service_id']] |= 1 << posto[c['date']]
    corsa = {t['trip_id']: si[t['service_id']] & ~no[t['service_id']] for t in L('trips.txt')}; bit, quanti = collections.Counter(), collections.Counter()
    for t in csv.reader(io.TextIOWrapper(z.open('stop_times.txt'), 'utf-8')):
        m = corsa.get(t[0])
        if m is not None: bit[t[3]] |= m; quanti[t[3]] += 1
    return bit, quanti

GG = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
D = lambda g: dt.date(int(g[:4]), int(g[4:6]), int(g[6:8]))

def buchi(quante, giorni, soglia=.1, sempre=False):
    """I giorni, fra quelli preparati, in cui un orario ancora in corso e' quasi vuoto: meno di un decimo delle corse di un giorno dello stesso tipo.
    Succede in fondo agli orari pubblicati a pezzi: il file arriva fino a quel giorno ma dentro c'e' solo qualche corsa. Chi a una fermata non trova niente, li',
    non puo' dire «nessuna corsa prevista»: non si sa. Domeniche e festivi non si guardano, perche' poche corse o nessuna e' normale; nelle vacanze e' normale
    anche zero (linee scolastiche). «quante» dice le corse di ogni giorno (AAAAMMGG), anche fuori dai giorni preparati.
    «sempre»: un servizio che c'e' tutti i giorni (metro, rete di Roma), dove un giorno senza corse e' sempre un buco."""
    out = []; tipo = lambda d: 'S' if proroga.classe(d) == 'S' else 'F' if proroga.classe(d) == 'F' else 'L'
    for g in giorni:
        d = D(g); n = quante.get(g, 0)
        if sempre and not n: out.append(g); continue
        if not sempre and (tipo(d) == 'F' or not n and proroga.periodo(d) == 'V'): continue
        v = [quante.get((d + dt.timedelta(k)).strftime('%Y%m%d'), 0) for k in range(-28, 29) if k and tipo(d + dt.timedelta(k)) == tipo(d)]; v = [x for x in v if x]
        if len(v) >= 2 and (sempre or statistics.median(v) >= 20) and n < statistics.median(v) * soglia: out.append(g)
    return out

def copertura(leggi, nomi, corse, giorni, **k_buchi):
    """Che giorni copre l'orario di ogni azienda di un archivio GTFS. «corse»: {azienda: {service_id: quante corse}}.
    Torna {azienda: (primo giorno, ultimo giorno, giorni incompleti)}; vuoti se l'azienda non ha giorni di servizio."""
    di = collections.defaultdict(list); a, b = D(giorni[0]) - dt.timedelta(28), D(giorni[-1]) + dt.timedelta(28)
    for k, v in corse.items():
        for s, n in v.items(): di[s].append((k, n))
    pri, ult, conta = {}, {}, collections.defaultdict(collections.Counter)
    def segna(s, x, y):
        for k, _ in di.get(s, ()): pri[k] = min(pri.get(k, x), x); ult[k] = max(ult.get(k, y), y)
    if 'calendar.txt' in nomi:
        for c in leggi('calendar.txt'):
            if c['service_id'] not in di or not any(c[g] == '1' for g in GG): continue
            segna(c['service_id'], c['start_date'], c['end_date']); d, fine = max(a, D(c['start_date'])), min(b, D(c['end_date']))
            while d <= fine:
                if c[GG[d.weekday()]] == '1':
                    for k, n in di[c['service_id']]: conta[k][d.strftime('%Y%m%d')] += n
                d += dt.timedelta(1)
    if 'calendar_dates.txt' in nomi:
        x, y = a.strftime('%Y%m%d'), b.strftime('%Y%m%d')
        for c in leggi('calendar_dates.txt'):
            if c['service_id'] not in di: continue
            if c['exception_type'] == '1': segna(c['service_id'], c['date'], c['date'])
            if x <= c['date'] <= y:
                for k, n in di[c['service_id']]: conta[k][c['date']] += n if c['exception_type'] == '1' else -n
    return {k: (pri.get(k, ''), ult.get(k, ''), buchi(conta[k], [g for g in giorni if pri[k] <= g <= ult[k]], **k_buchi) if k in pri else []) for k in corse}

def firma(luoghi):
    """Impronta dell'elenco dei luoghi; la stessa somma la rifa' l'app (www/stati.js). Le lettere si contano come in JavaScript (UTF-16)."""
    h = 7
    for x in luoghi: h = (h * 31 + len(x[0].encode('utf-16-le')) // 2 + int(abs(x[2]) * 1000)) % 1000003
    return h

class Calendari:
    """Raccoglie le fonti di ogni voce dell'elenco dei luoghi e scrive il file per l'app."""
    def __init__(self, archivio):
        c = json.load(open(archivio + '.calendari.json', encoding='utf8')); self.giorni = c['giorni']; self.fonti = c['fonti']
        self.posto = {k: i for i, k in enumerate(self.fonti)}; self.di = c['di']; self.bit, self.passaggi = passaggi(archivio, self.giorni)
    def voce(self, codici):
        """Il tipo di una voce che raccoglie una o piu' fermate (le due paline della stessa fermata contano insieme)."""
        v = {}
        for i in codici:
            for f in self.di.get(i) or [prefisso(i)]:
                k = self.posto.get(f)
                if k is not None: v[k] = v.get(k, 0) | self.bit[i]
        return tuple(x for k in sorted(v) for x in (k, v[k]))
    def scrivi(self, uscita, luoghi, voci, centri=None):
        tipi, corse = {}, []
        for v in voci:
            t = tipi.setdefault(v, len(tipi)) if v else -1
            if corse and corse[-2] == t: corse[-1] += 1
            else: corse += [t, 1]
        assert len(voci) == len(luoghi), 'una voce per ogni luogo'
        T = lambda g: f'{g[:4]}-{g[4:6]}-{g[6:]}' if g else ''
        usate = sorted({k for t in tipi for k in t[::2]}); nuovo = {k: i for i, k in enumerate(usate)}; F = list(self.fonti.values())   # solo le fonti che servono
        scrivi(uscita, dict(giorni=[T(g) for g in self.giorni], fonti=[[f['nome'], T(f['dal']), T(f['al']), f['letto'], [T(g) for g in f.get('buchi', [])]] for f in (F[k] for k in usate)],
                            tipi=[[nuovo[x] if i % 2 == 0 else x for i, x in enumerate(t)] for t in tipi], voci=corse, n=len(luoghi), firma=firma(luoghi), centri=centri or {}))

# ---- centri principali: una fermata fissa per paese, scelta a mano (centri.json)
def centri(oggi, censite, memoria, data):
    """Nome e posizione dei centri principali. Per ognuno la fermata si cerca, nell'ordine:
    1. fra le fermate degli orari di stanotte; 2. fra quelle censite dall'azienda ma senza corse in questi giorni (la fonte la pubblica ancora: posizione di stanotte);
    3. nell'ultima copia verificata, quella delle notti prima oppure quella scritta in centri.json: la piu' recente. La si dichiara, con la sua data.
    Mai una posizione inventata: se non c'e' nemmeno la copia il centro si salta e lo si scrive nel registro.
    Torna (elenco [nome, lat, lon], {nome: voce tenuta})."""
    fissi = json.load(open(os.path.join(QUI, 'centri.json'), encoding='utf8')); out, tenuti = [], {}
    try: mem = json.load(open(memoria, encoding='utf8'))
    except Exception: mem = {}
    for c in fissi:
        n, i = c['nome'], c['codice']; x = oggi.get(i) or censite.get(i)
        if x:
            try: la, lo = float(x[1]), float(x[2])
            except (TypeError, ValueError): x = None
            else: x = x if 35 < la < 47.6 and 6 < lo < 19.2 else None
        if x: mem[i] = dict(codice=i, fermata=x[0], ente=c['ente'], lat=la, lon=lo, verificata=data)
        else:
            v = [y for y in (mem.get(i), c) if isinstance(y, dict) and all(isinstance(y.get(k), (int, float)) for k in ('lat', 'lon')) and y.get('verificata')]
            if not v: print('centro senza fermata e senza copia verificata, saltato:', n, i); continue
            y = max(v, key=lambda y: y['verificata']); la, lo = y['lat'], y['lon']
            tenuti[n] = {k: y.get(k) for k in ('codice', 'fermata', 'ente', 'verificata')}
            print(f'centro con l\'ultima posizione verificata ({y["verificata"]}): {n}, fermata {i} «{y.get("fermata")}» ({y.get("ente")}) assente dagli orari di stanotte')
        out.append([n, la, lo])
    os.makedirs(os.path.dirname(memoria) or '.', exist_ok=True); scrivi(memoria, mem, sort_keys=True)
    return out, tenuti

# ---- memoria delle fermate di ogni fonte: se una notte il file manca del tutto, le sue fermate restano nel catalogo come «non garantite»
def ricorda(cartella, file, voce): 
    os.makedirs(cartella, exist_ok=True); scrivi(os.path.join(cartella, file + '.json'), voce)
def ricordate(cartella, file):
    try:
        v = json.load(open(os.path.join(cartella, file + '.json'), encoding='utf8')); assert isinstance(v['fermate'], list) and v['letto']; return v
    except Exception: return None
def arrivata(f):
    """Il giorno in cui il file di una fonte e' arrivato (le copie tenute conservano la data dello scarico)."""
    return time.strftime('%Y-%m-%d', time.localtime(os.path.getmtime(f)))

def controlla(www):
    """Ogni calendario va d'accordo con il suo elenco dei luoghi e i centri principali ci sono tutti. Torna l'elenco dei problemi."""
    import glob
    male = []; L = lambda f: json.load(open(f, encoding='utf8'))
    coppie = [(f'{www}/luoghi.json', f'{www}/dati/calendari.json')] + [(f, f'{www}/dati/{os.path.basename(f)[7:-5]}-calendari.json') for f in sorted(glob.glob(f'{www}/luoghi-??.json'))]
    for a, b in coppie:
        l = L(a)
        # una zona rimasta con la copia pubblicata da una versione di prima puo' non averlo: li' l'app non mostra gli stati
        if not os.path.exists(b) and a != coppie[0][0]: print(os.path.basename(a), 'senza calendario delle fermate (copia di una versione di prima)'); continue
        c = L(b); tot = sum(c['voci'][1::2])
        if not (c['n'] == len(l) == tot and c['firma'] == firma(l)): male.append(f'{os.path.basename(b)} non corrisponde a {os.path.basename(a)}: {c["n"]}, {tot}, {len(l)} voci')
        if max(c['voci'][0::2], default=-1) >= len(c['tipi']): male.append(f'{os.path.basename(b)}: tipo inesistente')
        print(os.path.basename(a), len(l), 'voci,', sum(n for t, n in zip(c['voci'][0::2], c['voci'][1::2]) if t >= 0), 'fermate con lo stato')
    nomi = {x[0] for x in L(coppie[0][0]) if x[1] == 'Centri'}
    male += [f'centro principale assente: {c["nome"]}' for c in L(os.path.join(QUI, 'centri.json')) if c['nome'] not in nomi]
    return male

if __name__ == '__main__':
    male = controlla(sys.argv[1]); print(*male, sep='\n') if male else None; sys.exit(1 if male else 0)
