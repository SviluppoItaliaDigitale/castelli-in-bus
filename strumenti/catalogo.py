#!/usr/bin/env python3
"""Tiene aggiornato da solo l'elenco delle fonti degli orari. Ogni notte legge il catalogo pubblico del Punto di accesso nazionale
(www.cciss.it/nap: tre richieste, una al secondo) e l'elenco delle fonti italiane di Transitous (una richiesta) e scrive lavoro/fonti-auto.json:
- un file del catalogo che usiamo ha cambiato numero: per stanotte si usa il numero nuovo;
- nel catalogo c'e' un file NeTEx di livello 1 mai visto: si aggiunge alla zona della sua Regione, solo per le aziende che non abbiamo gia';
- Transitous ha una fonte italiana nuova con licenza aperta scritta: si aggiunge allo stesso modo; se la licenza non e' scritta si segnala e basta.
  Non e' nuova una fonte che Transitous prende da BusOne e che noi scarichiamo gia' da BusOne con un altro nome (bo_NOME): stesso indirizzo, stesso file;
- una fonte nostra con il nome di Transitous non e' piu' nell'elenco di Transitous: il suo archivio non si aggiornera' piu'. Si segnala («sparite»),
  perche' serve un altro indirizzo (fonti.json, «indirizzi»); intanto scarica.py tiene l'ultima copia buona.
I file gia' guardati uno per uno (catalogo_visti.json) non si aggiungono: quelli lasciati fuori ripetono fonti che abbiamo gia'.
Se un catalogo non risponde, per quella parte resta tutto com'e'. Uso: catalogo.py cartella_di_lavoro"""
import json, os, re, sys, time, urllib.request
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, QUI)
UA = {'User-Agent': 'italia-mobilita (aggiornamento orari, uso non commerciale; github.com/SviluppoItaliaDigitale/castelli-in-bus)'}
NAP = 'https://www.cciss.it/nap/mmtis/public/catalog/%s?maxRows=3000'
TRANSITOUS = 'https://raw.githubusercontent.com/public-transport/transitous/main/feeds/it.json'
REGIONI = {'piemonte': 'no', 'liguria': 'no', 'valle': 'no', 'aosta': 'no', 'lombardia': 'lo', 'veneto': 'ne', 'trentino': 'ne', 'bolzano': 'ne', 'trento': 'ne', 'friuli': 'fv',
           'emilia': 'er', 'toscana': 'ce', 'umbria': 'ce', 'marche': 'ce', 'campania': 'su', 'puglia': 'su', 'basilicata': 'su', 'calabria': 'su', 'sicilia': 'si', 'sardegna': 'sa', 'abruzzo': 'am', 'molise': 'am'}
APERTE = {'CC-BY-4.0', 'CC-BY-3.0', 'CC0-1.0', 'IODL-2.0'}     # licenze che chiedono al massimo di citare la fonte
# condizioni d'uso che il catalogo nazionale dichiara per ogni file (attributo «licence»): entrano da sole solo le fonti che non chiedono licenza ne' contratto
LIBERE_NAP = {'no_licence_no_contract'}
MASSIMO = 30                                                    # fonti aggiunte da sole in una notte, al massimo
# archivi di Transitous che scarica.py prende sempre, anche se non sono in una zona di fonti.json
FISSE = ('Lazio-Cotral', 'Lazio-Cotral-Ferrovie', 'trenitalia', 'Toscana-Toremar', 'Sardegna-Ferries-Collegamenti-isole-minori')

def zona_di(testo):
    for w in re.split(r'[^a-z]+', (testo or '').lower()):
        if w in REGIONI: return REGIONI[w]
    return None

def pagina(tipo):
    h = urllib.request.urlopen(urllib.request.Request(NAP % tipo, headers=UA), timeout=120).read().decode('utf8', 'replace'); time.sleep(1)
    m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', h, re.S)
    return json.loads(m[1])['props']['pageProps']['searchResults']

def file_l1(nap):
    """I file NeTEx di livello 1 del catalogo: [{id, file, regione, caricato}]."""
    org = {o['objectId']: re.sub(r'^(RAP|OAP|NAP)\s+', '', o.get('name') or '') for o in nap['org']}; ds = {d['objectId']: org.get(d.get('parentId'), '') for d in nap['ds']}; out = []
    for a in nap['as']:
        v = {t['name']: t.get('value') for t in a.get('attributes') or []}
        if ((v.get('netexLevel') or {}).get('value') or '') != 'LEVEL1': continue
        r = v.get('checkedResource') or v.get('resource') or {}
        lic = v.get('licence') or {}
        if r.get('fileName'): out.append(dict(id=a['objectId'], file=r['fileName'], regione=ds.get(a.get('parentId'), ''), caricato=(r.get('uploadDate') or '')[:10], condizioni=lic.get('value') or '', condizioni_testo=((lic.get('translations') or {}).get('it') or lic.get('value') or '')))
    return out

def confronta(F, visti, l1, transitous):
    """Da cataloghi letti e file gia' visti: le fonti da aggiungere stanotte e i numeri cambiati. Non tocca la rete."""
    A = dict(zone={}, solo_nuove=[], nap={}, nomi={}, nuove=[], da_valutare=[], numeri=[], sparite=[])
    if l1 is not None:
        per_file = {x['file']: x for x in l1}; file_di = {i: f for f, i in visti['nap'].items()}
        for nome, i in F['nap'].items():          # un file che usiamo e' stato caricato di nuovo con un altro numero
            if nome == '_': continue
            x = per_file.get(file_di.get(i))
            if x and x['id'] != i: A['nap'][nome] = x['id']; A['numeri'].append(nome)
        usati = set(F['nap'].values()) | set(A['nap'].values())
        for x in sorted(l1, key=lambda x: x['id']):
            if x['file'] in visti['nap'] or x['id'] in usati: continue
            z = zona_di(x['regione']); nome = 'nap_auto_' + re.sub(r'[^A-Za-z0-9]+', '_', re.sub(r'(_L1)?\.xml(\.gz)?$', '', x['file'])).strip('_')
            voce = dict(nome=nome, origine='Punto di accesso nazionale', file=x['file'], regione=x['regione'], zona=z, caricato=x['caricato'], licenza=x.get('condizioni_testo', ''))
            if z is None or x.get('condizioni', 'no_licence_no_contract') not in LIBERE_NAP or len(A['nuove']) >= MASSIMO: A['da_valutare'].append(voce); continue
            A['zone'].setdefault(z, []).append(nome); A['solo_nuove'].append(nome); A['nap'][nome] = x['id']; A['nuove'].append(voce)
    if transitous is not None:
        gia = set(visti['transitous']) | {f for v in F['zone'].values() for f in v}; altrove = F.get('indirizzi') or {}
        # gli indirizzi da cui scarichiamo gia': gli archivi di BusOne (bo_NOME) e quelli dell'elenco «indirizzi»
        nostri = {f'https://proxy.busone.app/{f[3:]}/gtfs.zip' for v in F['zone'].values() for f in v if f.startswith('bo_')} | {x.get('indirizzo') for x in altrove.values()}
        for s in transitous:
            n = s.get('name') or ''
            if not n or n in gia or s.get('spec', 'gtfs') != 'gtfs' or s.get('skip') or re.search(r'flex|plane|rt$', n, re.I): continue
            if s.get('url') and s['url'] in nostri: continue     # lo stesso file che scarichiamo gia' con un altro nome
            lic = (s.get('license') or {}).get('spdx-identifier') or ''; z = zona_di(n.split('-')[0])
            voce = dict(nome=n, origine='Transitous', regione=n.split('-')[0], zona=z, licenza=lic, attribuzione=(s.get('license') or {}).get('attribution-text') or '')
            if z is None or lic not in APERTE or len(A['nuove']) >= MASSIMO: A['da_valutare'].append(voce); continue
            A['zone'].setdefault(z, []).append(n); A['solo_nuove'].append(n); A['nuove'].append(voce)
        elenco = {s.get('name') for s in transitous}
        A['sparite'] = sorted({f for f in [*FISSE, *(f for v in F['zone'].values() for f in v)] if not f.startswith(('bo_', 'nap_')) and f not in F['dirette'] and f not in altrove and f not in elenco})
    return A

if __name__ == '__main__':
    D = sys.argv[1]; os.makedirs(D, exist_ok=True); import fonti
    os.environ.setdefault('TZ', 'Europe/Rome'); time.tzset()   # il giorno e' quello italiano, ora legale compresa
    os.environ['FONTI_AUTO'] = os.devnull; F = json.load(open(os.path.join(QUI, 'fonti.json'), encoding='utf8')); visti = json.load(open(os.path.join(QUI, 'catalogo_visti.json'), encoding='utf8'))
    try: l1 = file_l1({k: pagina(t) for k, t in (('org', 'Organisation'), ('ds', 'Dataset'), ('as', 'Asset'))}); print('Punto di accesso nazionale:', len(l1), 'file di livello 1 nel catalogo')
    except Exception as e: l1 = None; print('catalogo del Punto di accesso nazionale non letto:', str(e)[:160])
    if l1 is not None and len(l1) < 150: l1 = None; print('catalogo del Punto di accesso nazionale: troppo corto, non lo uso')
    try: tr = json.loads(urllib.request.urlopen(urllib.request.Request(TRANSITOUS, headers=UA), timeout=60).read())['sources']; print('Transitous:', len(tr), 'fonti italiane in elenco')
    except Exception as e: tr = None; print('elenco di Transitous non letto:', str(e)[:160])
    A = confronta(F, visti, l1, tr); A['giorno'] = time.strftime('%Y-%m-%d')
    # condizioni dichiarate da chi pubblica, fonte per fonte: servono all'elenco pubblico delle fonti (stato.py)
    cond = dict(nap={str(x['id']): [x.get('condizioni_testo', ''), x['regione'], x['file']] for x in l1 or []}, transitous={s['name']: [(s.get('license') or {}).get('spdx-identifier') or '', (s.get('license') or {}).get('attribution-text') or ''] for s in tr or [] if s.get('name')})
    if l1 is not None or tr is not None: json.dump(cond, open(os.path.join(D, 'condizioni.json'), 'w', encoding='utf8'), ensure_ascii=False)
    json.dump(A, open(os.path.join(D, 'fonti-auto.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    for x in A['numeri']: print('  numero cambiato nel catalogo:', x, '->', A['nap'][x])
    for x in A['nuove']: print('  fonte nuova aggiunta da sola:', x['nome'], '|', x['origine'], '|', x['regione'], '| zona', x['zona'])
    for x in A['da_valutare']: print('  fonte nuova da valutare a mano:', x['nome'], '|', x['origine'], '|', x.get('regione'), '|', x.get('licenza', ''))
    for x in A['sparite']: print('  fonte nostra che Transitous non elenca piu\' (serve un altro indirizzo):', x)
    print('catalogo:', len(A['nuove']), 'fonti nuove aggiunte,', len(A['da_valutare']), 'da valutare,', len(A['numeri']), 'numeri cambiati,', len(A['sparite']), 'sparite dall\'elenco di Transitous')
