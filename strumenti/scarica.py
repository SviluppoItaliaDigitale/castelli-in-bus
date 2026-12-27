#!/usr/bin/env python3
"""Scarica gli orari pubblici: UdR Astral (pagine ufficiali), Roma Servizi per la Mobilita', Cotral e Trenitalia (BusOne via Transitous) e,
per il resto d'Italia, le fonti elencate in fonti.json (Transitous, BusOne, siti delle aziende, Punto di accesso nazionale). Uso: scarica.py cartella"""
import json, os, re, sys, time, urllib.request
D = sys.argv[1]; os.makedirs(D, exist_ok=True); UA = {'User-Agent': 'italia-mobilita (aggiornamento orari, uso non commerciale; github.com/SviluppoItaliaDigitale/castelli-in-bus)'}
# BusOne chiede di dire chi legge i suoi archivi e per quale uso: app gratuita, uso non commerciale
BUSONE = {'X-BusOne-Client': 'Italia mobilita, app gratuita (github.com/SviluppoItaliaDigitale/castelli-in-bus)', 'X-BusOne-Use': 'personal'}
def prendi(u):
    for i in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={**UA, **(BUSONE if 'busone.app' in u else {})}), timeout=180).read()
        except Exception as e:
            if i == 2: raise
            time.sleep(10)
buone = 0
for n in range(1, 12):
    try: h = prendi(f'https://udr{n}.astralspa.it/').decode('utf8')
    except Exception as e: print('UdR', n, 'senza portale:', e); continue
    m = re.search(r'(?:const|let|var) (ORARI|D) ?= ?(?=\[?\{"agenzia)', h)
    if not m: print('UdR', n, 'formato non riconosciuto'); continue
    o = json.JSONDecoder().raw_decode(h[m.end():])[0]
    if isinstance(o, dict): o['periodo'] = o.get('periodo') or o['feed']; o = [o]
    json.dump(o, open(f'{D}/udr-{n}.json', 'w'), ensure_ascii=False); buone += 1; print('UdR', n, len(o[-1]['linee']), 'linee')
if buone < 7: sys.exit('Troppo poche UdR lette: mi fermo e resta online la versione di prima.')
for nome, u in {'roma.zip': 'https://romamobilita.it/sites/default/files/rome_static_gtfs.zip', **{f'it_{x}.zip': f'https://api.transitous.org/gtfs/it_{x}.gtfs.zip' for x in ('Lazio-Cotral', 'Lazio-Cotral-Ferrovie', 'trenitalia')}}.items():
    b = prendi(u)
    if b[:2] != b'PK': sys.exit(nome + ': il file ricevuto non e\' uno zip')
    open(f'{D}/{nome}', 'wb').write(b); print(nome, len(b))

# facoltativi: se uno manca la app resta aggiornata senza quel servizio
try:  # Italo: orari ufficiali del Punto di accesso nazionale convertiti da Clément Desouche, licenza CC BY 4.0
    b = prendi('https://raw.githubusercontent.com/deryclem/italo-gtfs/main/gtfs-italo.zip')
    if b[:2] == b'PK': open(f'{D}/italo.zip', 'wb').write(b); print('Italo', len(b))
except Exception as e: print('Italo non disponibile:', e)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
FONTI = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonti.json'), encoding='utf8'))
TUTTE = [] if os.environ.get('SOLO_LAZIO') else [f for v in FONTI['zone'].values() for f in v]
LOCALI = [f if f.startswith('bo_') or f in FONTI['dirette'] else 'it_' + f for f in TUTTE if not f.startswith('nap_')]
for x in ['eu_flixbus', 'eu_blablacar-bus', 'it_Toscana-Toremar', 'it_Sardegna-Ferries-Collegamenti-isole-minori'] + LOCALI:
    try:
        b = prendi(FONTI['dirette'].get(x) or (f'https://proxy.busone.app/{x[3:]}/gtfs.zip' if x.startswith('bo_') else f'https://api.transitous.org/gtfs/{x}.gtfs.zip'))
        if b[:2] == b'PK': open(f'{D}/{x}.zip', 'wb').write(b); print(x, len(b))
        else: print(x, 'non disponibile: il file ricevuto non e\' uno zip')
    except Exception as e: print(x, 'non disponibile:', e)
# Punto di accesso nazionale: file NeTEx di livello 1 di Regioni e aziende, uno al secondo, convertiti subito in GTFS (netex.py).
# Una fonte scaduta, vuota o che non risponde si salta: il resto va avanti e quella torna da sola quando viene caricato il file nuovo.
NAP = 'https://www.cciss.it/nap/mmtis/public/api/v1/download/blob/Asset/%s/%s'; buone = saltate = fila = 0
for x in [f for f in TUTTE if f.startswith('nap_')]:
    gz = f'{D}/{x}.xml.gz'
    try:
        import netex
        if fila >= 4: print('Punto di accesso nazionale: non risponde, per stanotte le sue fonti si saltano'); break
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
        open(gz, 'wb').write(b); r = netex.converti(gz, f'{D}/{x}.zip', FONTI['nomi'].get(x, '')); buone += 1
        print(x, r['corse'], 'corse,', r['linee'], 'linee, valido', *r['valido'])
        if x == 'nap_AIR':   # AIR Campania: il calendario delle corse scolastiche e delle feste si corregge con i quadri orari dell'azienda
            try:
                import air_campania; air_campania.correggi(D, f'{D}/{x}.zip')
            except BaseException as e: print('  AIR Campania: calendario non corretto,', str(e)[:200])
    except BaseException as e:
        if isinstance(e, KeyboardInterrupt): raise
        saltate += 1; print(x, 'saltata:', str(e)[:160])
    finally:
        if os.path.exists(gz): os.remove(gz)
if buone or saltate: print('Punto di accesso nazionale:', buone, 'fonti lette,', saltate, 'saltate')
# navi per Ponza e Ventotene: le prossime corse dal servizio che alimenta la pagina iniziale di laziomar.it, una lettura al giorno
try:
    r = json.loads(prendi('https://www.laziomar.it/?option=com_laziomar&task=backend.allRace&format=json&unit=3&number=40' + ''.join(f'&routes[]={i}' for i in (10, 1, 19, 3, 21, 11, 2, 20, 9, 5, 4, 22))))['data']['output']
    json.dump(r, open(f'{D}/laziomar.json', 'w'), ensure_ascii=False); print('Laziomar', sum(len(x.get('corse') or []) for x in r), 'corse')
except Exception as e: print('Laziomar non disponibile:', e)
