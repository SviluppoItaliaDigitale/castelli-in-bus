#!/usr/bin/env python3
"""Trova da solo, ogni notte, che cosa e' cambiato nei percorsi delle linee: linee nuove, linee tornate, linee che non hanno piu' corse,
fermate aggiunte e fermate non piu' servite. Confronta gli orari appena preparati (unito.zip e zona-*.zip) con quello che ha visto nelle notti prima
(cartella stato, conservata fra una notte e l'altra) e scrive novita.json con le novita' degli ultimi 30 giorni, che l'app mostra nella scheda Linee.

Come evita i falsi allarmi:
- una fermata conta come «aggiunta» solo se quella linea non l'ha mai servita negli ultimi 120 giorni (cosi' le corse scolastiche che tornano non fanno notizia);
- una fermata conta come «non piu' servita» solo dopo 14 notti di fila senza corse (le vacanze di Natale non bastano);
- una linea conta come «senza corse» solo dopo 21 notti; se poi torna si dice che e' tornata, non che e' nuova;
- una fermata spostata di pochi metri o con il nome ritoccato resta la stessa;
- la prima notte in cui si guarda una zona si prende nota e basta.
Treni, bus a lunga percorrenza e navi non si confrontano: non hanno un percorso fisso per linea.
Sono confronti fra orari pubblicati: una novita' qui non e' un avviso ufficiale dell'azienda.
Uso: novita.py cartella_di_lavoro [AAAA-MM-GG]"""
import collections, csv, datetime as dt, gzip, io, json, math, os, re, sys, unicodedata, urllib.request, zipfile
from zoneinfo import ZoneInfo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import fonti
SITO = 'https://sviluppoitaliadigitale.github.io/castelli-in-bus/dati/novita.json'
LUNGHI = {'FlixBus', 'BlaBlaCar Bus', 'Italo', 'Trenitalia', 'Toremar', 'Delcomar', 'Laziomar'}
GIORNI = 30            # quanto restano in elenco le novita'
RICORDA = 120          # una fermata che torna entro questi giorni non e' nuova
TOLTA, ASSENTE, DIMENTICA = 14, 21, 400
VICINA, STESSO_NOME = 40, 200      # metri

def chiave(nome, zona):
    """Azienda e linea come le legge chi usa l'app; None per i mezzi che non si confrontano."""
    p = nome.split('|')
    if zona: return (p[0], p[1]) if len(p) > 3 and p[3] == 'z' else None
    if p[0] in LUNGHI or len(p) < 2: return None
    if p[0] == 'Astral': return (f'Astral UdR {p[3] if len(p) > 3 and p[3] else 4}', p[1])
    if p[0] == 'Cotral': return ('Cotral', p[2] if p[1] == 'Cotral' else f'{p[1]} {p[2]}'.strip())
    return (p[0], p[1])

def linee_di(percorso, zona):
    """{(azienda, linea): {chiave della fermata: nome}} dalle corse dell'archivio unito."""
    z = zipfile.ZipFile(percorso); L = lambda n: csv.reader(io.TextIOWrapper(z.open(n), 'utf-8', newline=''))
    r = L('routes.txt'); next(r); linea = {}
    for x in r:
        k = chiave(x[2], zona)
        if k and (zona or x[4] in ('0', '1', '3') or k[0] == 'Cotral'): linea[x[0]] = k
    t = L('trips.txt'); next(t); corsa = {x[2]: linea[x[0]] for x in t if x[0] in linea}
    s = L('stops.txt'); next(s); fermata = {}
    for x in s:
        try: fermata[x[0]] = (f'{float(x[2]):.4f},{float(x[3]):.4f}', ' '.join(x[1].split()))
        except ValueError: pass
    usate = collections.defaultdict(set); st = L('stop_times.txt'); next(st)
    for x in st:
        k = corsa.get(x[0])
        if k is not None: usate[k].add(x[3])
    return {k: dict(fermata[i] for i in v if i in fermata) for k, v in usate.items()}

def metri(a, b):
    (la, lo), (lb, lob) = (map(float, a.split(',')), map(float, b.split(',')))
    return math.hypot(la - lb, (lo - lob) * math.cos(math.radians(la))) * 111200
semplice = lambda n: re.sub(r'[^a-z0-9]+', ' ', unicodedata.normalize('NFD', n.lower()).encode('ascii', 'ignore').decode()).strip()

def confronta(stato, ora, T):
    """Aggiorna lo stato di una zona con le linee di stanotte e restituisce le novita': {azienda: {'n': [...], 'r': [...], 's': [...], 'c': [...]}}."""
    S = stato['linee']; nov = collections.defaultdict(lambda: collections.defaultdict(list)); note = {k.split('\t')[0] for k in S}
    for (az, li), ferm in ora.items():
        k = f'{az}\t{li}'; V = S.get(k)
        if V is None:
            S[k] = dict(p=T, u=T, f={q: [n, T] for q, n in ferm.items()}); nov[az]['n' if az in note else 'a'].append(li); continue
        if V.pop('a', None): nov[az]['r'].append(li)                      # era stata data per assente: e' tornata
        F = V['f']; mancano = [q for q in F if q not in ferm]; piu = []
        for q, n in ferm.items():
            if q in F: F[q] = [n, T]; continue
            # la stessa fermata spostata di poco o rinominata: nessuna novita'
            sn = semplice(n); j = next((m for m in mancano if (d := metri(q, m)) < VICINA or (d < STESSO_NOME and semplice(F[m][0]) == sn)), None)
            if j is not None: mancano.remove(j); del F[j]
            elif any(metri(q, m) < 15 for m in F): pass                    # doppione di una fermata che la linea ha gia'
            else: piu.append(n)
            F[q] = [n, T]
        meno = []
        for q in mancano:
            n, u = F[q]
            if V['u'] >= T - 1 and T - u >= TOLTA: meno.append(n); del F[q]       # la linea c'era anche ieri e la fermata manca da due settimane
            elif T - u > RICORDA: del F[q]
        V['u'] = T
        if piu or meno: nov[az]['c'].append(dict(n=li, piu=sorted(set(piu)), meno=sorted(set(meno))))
    oggi = {f'{a}\t{l}' for a, l in ora}
    for k in [k for k in S if k not in oggi]:
        V = S[k]; az, li = k.split('\t')
        if T - V['u'] > DIMENTICA: del S[k]
        elif T - V['u'] >= ASSENTE and not V.get('a'): V['a'] = 1; nov[az]['s'].append(li)
    return nov

def voci(nov, zona, giorno):
    """Le novita' di una zona nella forma che legge l'app: una voce per azienda e per tipo, con elenchi corti e il conto vero."""
    num = lambda x: [int(n) if n.isdigit() else n.lower() for n in re.split(r'(\d+)', x)]; out = []
    for az in sorted(nov):
        for t in 'anrsc':
            v = nov[az].get(t)
            if not v: continue
            if t == 'c':
                v.sort(key=lambda x: num(x['n'])); out.append(dict(g=giorno, z=zona, a=az, t=t, n=len(v), l=[dict(n=x['n'], piu=x['piu'][:8], meno=x['meno'][:8], np=len(x['piu']), nm=len(x['meno'])) for x in v[:25]]))
            else: v = sorted(set(v), key=num); out.append(dict(g=giorno, z=zona, a=az, t=t, n=len(v), l=v[:40]))
    return out

def storia(cartella, giorno):
    """Le novita' delle notti prima: dalla cartella conservata; se manca, da quelle gia' online."""
    try: v = json.load(open(os.path.join(cartella, 'novita.json'), encoding='utf8'))
    except Exception:
        try: v = json.loads(urllib.request.urlopen(urllib.request.Request(SITO, headers={'User-Agent': 'italia-mobilita (aggiornamento orari)'}), timeout=30).read())
        except Exception: v = {}
    limite = (dt.date.fromisoformat(giorno) - dt.timedelta(GIORNI)).isoformat()
    return [x for x in v.get('voci') or [] if isinstance(x, dict) and limite <= x.get('g', '') < giorno], v.get('dal') or giorno

if __name__ == '__main__':
    D = sys.argv[1]; giorno = sys.argv[2] if len(sys.argv) > 2 else dt.datetime.now(ZoneInfo('Europe/Rome')).date().isoformat(); T = dt.date.fromisoformat(giorno).toordinal()
    C = os.path.join(D, 'stato'); os.makedirs(C, exist_ok=True); vecchie, dal = storia(C, giorno); nuove = []; conto = collections.Counter()
    for zona in [''] + list(fonti.leggi()['zone']):
        f = os.path.join(D, f'zona-{zona}.zip' if zona else 'unito.zip'); fs = os.path.join(C, f'percorsi-{zona or "lazio"}.json.gz')
        if not os.path.exists(f): continue
        try: ora = linee_di(f, zona)
        except Exception as e: print(f'novita\': zona {zona or "Lazio"} non letta ({str(e)[:120]})'); continue
        try:
            with gzip.open(fs, 'rt', encoding='utf8') as g: stato = json.load(g)
        except Exception: stato = None
        if stato is None or stato.get('giorno') == T:      # prima notte per questa zona (o lavoro rifatto nello stesso giorno): si prende nota e basta
            if stato is None: stato = dict(linee={}); confronta(stato, ora, T); print(f'novita\': zona {zona or "Lazio"}, prima lettura: {len(ora)} linee annotate')
            else: print(f'novita\': zona {zona or "Lazio"} gia\' confrontata oggi')
            v = []
        else:
            v = voci(confronta(stato, ora, T), zona, giorno); nuove += v
            for x in v: conto[x['t']] += x['n']
            print(f'novita\': zona {zona or "Lazio"}, {len(ora)} linee;', ', '.join(f"{x['a']}: {x['n']} {dict(a='linee (azienda nuova)', n='linee nuove', r='linee tornate', s='linee senza corse', c='percorsi cambiati')[x['t']]}" for x in v[:12]) or 'nessuna novita\'')
        stato['giorno'] = T
        with gzip.open(fs + '.tmp', 'wt', encoding='utf8', compresslevel=5) as g: json.dump(stato, g, ensure_ascii=False, separators=(',', ':'))
        os.replace(fs + '.tmp', fs)
    # le novita' di oggi gia' scritte da un giro precedente dello stesso giorno restano (il confronto si fa una volta sola al giorno)
    try: oggi_prima = [x for x in json.load(open(os.path.join(C, 'novita.json'), encoding='utf8')).get('voci') or [] if x.get('g') == giorno]
    except Exception: oggi_prima = []
    tutte = sorted(nuove + oggi_prima + vecchie, key=lambda x: (x['g'], ), reverse=True)[:600]
    esito = dict(giorno=giorno, dal=dal, voci=tutte)
    for dove in (os.path.join(C, 'novita.json'), os.path.join(D, 'novita.json')):
        json.dump(esito, open(dove + '.tmp', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); os.replace(dove + '.tmp', dove)
    print('novita\' di stanotte:', dict(conto) or 'nessuna', '| in elenco', len(tutte), 'voci degli ultimi', GIORNI, 'giorni')
