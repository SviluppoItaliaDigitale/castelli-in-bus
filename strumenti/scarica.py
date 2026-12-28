#!/usr/bin/env python3
"""Scarica gli orari pubblici: UdR Astral (pagine ufficiali), Roma Servizi per la Mobilita', Cotral e Trenitalia (BusOne via Transitous) e,
per il resto d'Italia, le fonti elencate in fonti.json (Transitous, BusOne, siti delle aziende, Punto di accesso nazionale) piu' quelle trovate da catalogo.py.
Di ogni fonte tiene l'ultima copia buona (cartella tenuti): se una notte una fonte non risponde, arriva rotta o il file nuovo non vale ancora,
resta quella, e le sue linee non spariscono. Lo stesso succede se il file nuovo non convince il guardiano (guardia.py): corse o fermate
piu' che dimezzate da una notte all'altra, fermate fuori posto, file vuoto. Uso: scarica.py cartella"""
import csv, io, json, os, re, shutil, sys, time, urllib.request, zipfile
os.environ.setdefault('TZ', 'Europe/Rome'); time.tzset()
D = sys.argv[1]; os.makedirs(D, exist_ok=True); UA = {'User-Agent': 'italia-mobilita (aggiornamento orari, uso non commerciale; github.com/SviluppoItaliaDigitale/castelli-in-bus)'}
# BusOne chiede di dire chi legge i suoi archivi e per quale uso: app gratuita, uso non commerciale
BUSONE = {'X-BusOne-Client': 'Italia mobilita, app gratuita (github.com/SviluppoItaliaDigitale/castelli-in-bus)', 'X-BusOne-Use': 'personal'}
def prendi(u):
    for i in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={**UA, **(BUSONE if 'busone.app' in u else {})}), timeout=180).read()
        except Exception as e:
            if i == 2: raise
            time.sleep(10)
# ultima copia buona di ogni fonte: e' un secondo nome dello stesso file, non una copia, cosi' non occupa spazio due volte
TEN = f'{D}/tenuti'; os.makedirs(TEN, exist_ok=True); TENUTE = {}; OGGI = time.strftime('%Y%m%d'); VISTE = set()
def scrivi(nome, b):   # sempre un file nuovo, mai sopra uno che c'e' gia' (potrebbe essere la copia tenuta)
    with open(nome + '.tmp', 'wb') as f: f.write(b)
    os.replace(nome + '.tmp', nome)
def collega(a, b):
    if os.path.lexists(b + '.tmp'): os.remove(b + '.tmp')
    try: os.link(a, b + '.tmp')
    except OSError: shutil.copyfile(a, b + '.tmp')
    os.replace(b + '.tmp', b)
    try: os.chmod(b, 0o444)   # sola lettura: chi provasse a scriverci sopra rovinerebbe anche l'altra copia
    except OSError: pass
def validita(f):
    """Primo e ultimo giorno con corse di un archivio GTFS (AAAAMMGG); None se non si legge o non ha giorni."""
    try:
        z = zipfile.ZipFile(f); n = z.namelist(); L = lambda x: csv.DictReader(io.TextIOWrapper(z.open(x), 'utf-8-sig')); pri, ult = '99999999', ''
        if z.testzip(): return None
        if 'calendar.txt' in n:
            for c in L('calendar.txt'):
                if '1' in (c.get(g) for g in ('monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday')): pri = min(pri, c['start_date']); ult = max(ult, c['end_date'])
        if 'calendar_dates.txt' in n:
            for c in L('calendar_dates.txt'):
                if c['exception_type'] == '1': pri = min(pri, c['date']); ult = max(ult, c['date'])
        if 'feed_info.txt' in n and os.path.basename(f).startswith('nap_'):   # nei file convertiti da netex.py la validita' vera e' scritta qui
            for c in L('feed_info.txt'): pri = min(pri, c.get('feed_start_date') or pri); ult = max(ult, c.get('feed_end_date') or ult)
        return (pri, ult) if ult else None
    except Exception: return None
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import guardia
GUARDIANO = guardia.Guardiano(f'{D}/stato', OGGI)
def chiudi(x, motivo='', est='.zip'):
    """Dopo lo scarico della fonte x sceglie fra il file di stanotte e la copia tenuta. Vero se alla fine un file c'e'."""
    nuovo, tenuto = f'{D}/{x}{est}', f'{TEN}/{x}{est}'; VISTE.add(x + est); perche = ''
    leggi = validita if est == '.zip' else (lambda f: ('', '99999999'))
    vn = leggi(nuovo) if os.path.exists(nuovo) else None; vt = leggi(tenuto) if os.path.exists(tenuto) else None
    if vn and est == '.zip' and not (os.path.exists(tenuto) and os.path.samefile(nuovo, tenuto)):   # il guardiano guarda solo i file arrivati stanotte
        dubbio = GUARDIANO.giudica(x, nuovo, tenuto if vt else None)
        if dubbio: motivo = dubbio; vn = None; print(x, 'file di stanotte non pubblicato:', dubbio)
    if vt:
        if not vn: perche = motivo or 'stanotte non e\' arrivata'
        elif vn[0] > OGGI and vt[0] <= OGGI: perche = f'il file nuovo vale dal {vn[0][6:]}/{vn[0][4:6]}/{vn[0][:4]}'
        elif vn[1] < OGGI and vt[1] > vn[1]: perche = 'il file di stanotte e\' piu\' vecchio'
    if perche:
        quando = time.strftime('%Y-%m-%d', time.localtime(os.path.getmtime(tenuto))); collega(tenuto, nuovo); TENUTE[x] = [quando, perche]
        print(x, f'resta la copia del {quando}:', perche); return True
    if vn: collega(nuovo, tenuto)
    elif os.path.exists(nuovo): os.remove(nuovo)
    return bool(vn)
buone = 0
for n in range(1, 12):
    motivo = ''
    try:
        h = prendi(f'https://udr{n}.astralspa.it/').decode('utf8')
        m = re.search(r'(?:const|let|var) (ORARI|D) ?= ?(?=\[?\{"agenzia)', h)
        if m:
            o = json.JSONDecoder().raw_decode(h[m.end():])[0]
            if isinstance(o, dict): o['periodo'] = o.get('periodo') or o['feed']; o = [o]
            scrivi(f'{D}/udr-{n}.json', json.dumps(o, ensure_ascii=False).encode('utf8')); print('UdR', n, len(o[-1]['linee']), 'linee')
        else: motivo = 'formato della pagina non riconosciuto'; print('UdR', n, motivo)
    except Exception as e: motivo = 'il portale non risponde'; print('UdR', n, 'senza portale:', e)
    buone += chiudi(f'udr-{n}', motivo, '.json')
if buone < 7: sys.exit('Troppo poche UdR lette: mi fermo e resta online la versione di prima.')
for nome, u in {'roma': 'https://romamobilita.it/sites/default/files/rome_static_gtfs.zip', **{f'it_{x}': f'https://api.transitous.org/gtfs/it_{x}.gtfs.zip' for x in ('Lazio-Cotral', 'Lazio-Cotral-Ferrovie', 'trenitalia')}}.items():
    motivo = ''
    try:
        b = prendi(u)
        if b[:2] == b'PK': scrivi(f'{D}/{nome}.zip', b); print(nome, len(b))
        else: motivo = 'il file ricevuto non e\' uno zip'
    except Exception as e: motivo = 'non risponde: ' + str(e)[:80]
    if not chiudi(nome, motivo): sys.exit(nome + ': ' + (motivo or 'file senza giorni di servizio') + '. Mi fermo e resta online la versione di prima.')

# facoltativi: se uno manca la app resta aggiornata senza quel servizio
motivo = ''
try:  # Italo: orari ufficiali del Punto di accesso nazionale convertiti da Clément Desouche, licenza CC BY 4.0
    b = prendi('https://raw.githubusercontent.com/deryclem/italo-gtfs/main/gtfs-italo.zip')
    if b[:2] == b'PK': scrivi(f'{D}/italo.zip', b); print('Italo', len(b))
    else: motivo = 'il file ricevuto non e\' uno zip'
except Exception as e: motivo = 'non risponde'; print('Italo non disponibile:', e)
chiudi('italo', motivo)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import fonti
FONTI = fonti.leggi()
TUTTE = [] if os.environ.get('SOLO_LAZIO') else [f for v in FONTI['zone'].values() for f in v]
SOLO = set(filter(None, os.environ.get('SOLO_FONTI', '').split(',')))   # per le prove: solo queste fonti delle altre regioni
if SOLO: TUTTE = [f for f in TUTTE if f in SOLO]
LOCALI = [f if f.startswith('bo_') or f in FONTI['dirette'] else 'it_' + f for f in TUTTE if not f.startswith('nap_')]
for x in ['eu_flixbus', 'eu_blablacar-bus', 'it_Toscana-Toremar', 'it_Sardegna-Ferries-Collegamenti-isole-minori'] + LOCALI:
    # Di solito l'indirizzo e' uno. Le fonti che prendiamo da chi le pubblica (fonti.json, «indirizzi») hanno anche un ripiego, l'archivio di
    # Transitous: puo' essere piu' vecchio della copia tenuta, quindi si prova solo quando la copia tenuta non c'e' (fonti.indirizzi)
    primi, ripiego = fonti.indirizzi(FONTI, x, prendi); motivo = '' if primi else 'il sito di chi pubblica non risponde'
    for u in primi + ([] if os.path.exists(f'{TEN}/{x}.zip') else ripiego):
        try:
            b = prendi(u)
            if b[:2] == b'PK': scrivi(f'{D}/{x}.zip', b); print(x, len(b), *(['(dal ripiego)'] if u not in primi else [])); motivo = ''; break
            motivo = 'il file ricevuto non e\' uno zip'; print(x, 'non disponibile:', motivo)
        except Exception as e: motivo = 'non risponde: ' + str(e)[:80]; print(x, 'non disponibile:', e)
    chiudi(x, motivo)
# Punto di accesso nazionale: file NeTEx di livello 1 di Regioni e aziende, uno al secondo, convertiti subito in GTFS (netex.py).
# Un file scaduto resta con il suo ultimo orario (netex.py e proroga.py). Se una fonte arriva vuota o non risponde resta la copia tenuta;
# se non c'e' nemmeno quella si salta: il resto va avanti e quella torna da sola quando viene caricato il file nuovo.
NAP = 'https://www.cciss.it/nap/mmtis/public/api/v1/download/blob/Asset/%s/%s'; buone = saltate = fila = 0
for x in [f for f in TUTTE if f.startswith('nap_')]:
    gz = f'{D}/{x}.xml.gz'; motivo = ''
    try:
        import netex
        if fila == 4: fila = 5; print('Punto di accesso nazionale: non risponde, per stanotte restano le copie tenute')
        if fila >= 4: raise ValueError('il Punto di accesso nazionale non risponde')
        b = None
        for tipo in ('checkedResource', 'checkedResource', 'resource'):   # il file controllato dal catalogo (due tentativi: a volte arriva troncato); se manca, quello caricato dall'azienda
            try:
                b = urllib.request.urlopen(urllib.request.Request(NAP % (FONTI['nap'][x], tipo), headers=UA), timeout=150).read()
                if b[:2] == b'\x1f\x8b':
                    import gzip, io
                    with gzip.open(io.BytesIO(b)) as g:
                        while g.read(1 << 22): pass
                break
            except Exception as e: err = e; b = None
            finally: time.sleep(1)
        fila = 0 if b else fila + 1
        if not b or b[:2] not in (b'\x1f\x8b', b'<?'): raise ValueError(f'file non ricevuto ({err if not b else "formato sconosciuto"})')
        scrivi(gz, b); r = netex.converti(gz, f'{D}/{x}.zip.nuovo', FONTI['nomi'].get(x, '')); os.replace(f'{D}/{x}.zip.nuovo', f'{D}/{x}.zip'); buone += 1
        print(x, r['corse'], 'corse,', r['linee'], 'linee, giorni con corse dal', r['primo'], 'al', r['ultimo'])
        if x == 'nap_AIR':   # AIR Campania: il calendario delle corse scolastiche e delle feste si corregge con i quadri orari dell'azienda
            try:
                import air_campania; air_campania.correggi(D, f'{D}/{x}.zip')
            except BaseException as e: print('  AIR Campania: calendario non corretto,', str(e)[:200])
    except BaseException as e:
        if isinstance(e, KeyboardInterrupt): raise
        motivo = str(e)[:160]
    finally:
        for f in (gz, f'{D}/{x}.zip.nuovo'):
            if os.path.exists(f): os.remove(f)
    if not chiudi(x, motivo): saltate += 1; print(x, 'saltata:', motivo)
if buone or saltate: print('Punto di accesso nazionale:', buone, 'fonti lette,', saltate, 'saltate')
# navi per Ponza e Ventotene: le prossime corse dal servizio che alimenta la pagina iniziale di laziomar.it, una lettura al giorno
try:
    r = json.loads(prendi('https://www.laziomar.it/?option=com_laziomar&task=backend.allRace&format=json&unit=3&number=40' + ''.join(f'&routes[]={i}' for i in (10, 1, 19, 3, 21, 11, 2, 20, 9, 5, 4, 22))))['data']['output']
    json.dump(r, open(f'{D}/laziomar.json', 'w'), ensure_ascii=False); print('Laziomar', sum(len(x.get('corse') or []) for x in r), 'corse')
except Exception as e: print('Laziomar non disponibile:', e)
# le copie di fonti che non sono piu' in elenco si buttano; quelle usate stanotte al posto del file nuovo si scrivono in tenute.json
for f in os.listdir(TEN):
    if f not in VISTE and not os.environ.get('SOLO_LAZIO') and not SOLO: os.remove(os.path.join(TEN, f))
json.dump(TENUTE, open(f'{D}/tenute.json', 'w', encoding='utf8'), ensure_ascii=False, sort_keys=True)
# il guardiano: le fonti in verifica stanotte (per stato.json) e il suo quaderno fra una notte e l'altra
VERIFICA = GUARDIANO.salva(tutte=not os.environ.get('SOLO_LAZIO') and not SOLO)
json.dump(VERIFICA, open(f'{D}/in-verifica.json', 'w', encoding='utf8'), ensure_ascii=False, sort_keys=True)
if VERIFICA: print('Fonti in verifica (cambio troppo grande o file non valido: resta la copia buona):', len(VERIFICA))
if TENUTE: print('Fonti rimaste con la copia tenuta:', len(TENUTE))
