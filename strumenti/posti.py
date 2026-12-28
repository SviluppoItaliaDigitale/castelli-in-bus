#!/usr/bin/env python3
"""Rilegge ogni giorno da OpenStreetMap (ODbL) scuole, luoghi pubblici, frazioni e chiese del Lazio, li unisce ai luoghi di Overture Maps Foundation
(che esce una volta al mese: si riscarica solo quando cambia) e riscrive posti.json, comuni.json, italia.json e, per l'app, www/frazioni.json
(frazioni e quartieri del resto d'Italia: [nome, latitudine, longitudine] e un 1 in fondo per i quartieri). Se una fonte non risponde o i numeri
non tornano, restano i file di prima. Uso: posti.py cartella_di_lavoro"""
import collections, json, os, re, subprocess, sys, time, unicodedata, urllib.parse, urllib.request
from math import cos, hypot, radians
D = sys.argv[1]; QUI = os.path.dirname(os.path.abspath(__file__)); O = D + '/overture'; os.makedirs(O, exist_ok=True)
def fermo(m): print('posti: restano i file di prima,', m); sys.exit(0)
nn = lambda s: re.sub(r'[^a-z0-9]+', ' ', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode()).strip()
km = lambda a, b, c, d: hypot(a - c, (b - d) * cos(radians(a))) * 111.2
# 1. OpenStreetMap, con piu' server di riserva
A = 'area["ISO3166-2"="IT-62"]->.a;'
Q = {'scuole': 'nwr(area.a)[amenity~"^(school|kindergarten|university|college|music_school|language_school)$"][name];',
     # i luoghi pubblici in tre domande piu' leggere: una sola, grande, fa scadere il tempo dei server
     'posti1': 'nwr(area.a)[amenity~"^(hospital|clinic|townhall|courthouse|theatre|cinema|library|bus_station|police|fire_station|prison|marketplace|community_centre|social_facility|embassy|exhibition_centre|conference_centre|post_office)$"][name];',
     'posti2': 'nwr(area.a)[tourism~"^(museum|attraction|theme_park|zoo|gallery|camp_site)$"][name];nwr(area.a)[shop~"^(mall|department_store)$"][name];nwr(area.a)[leisure~"^(stadium|sports_centre|park|water_park|marina|nature_reserve|beach_resort)$"][name];',
     'posti3': 'nwr(area.a)[landuse=cemetery][name];nwr(area.a)[historic~"^(castle|archaeological_site|monument|monastery)$"][name];nwr(area.a)[office=government][name];',
     'abitati': 'node(area.a)[place~"^(city|town|village|hamlet|suburb|quarter|neighbourhood)$"][name];', 'chiese': 'nwr(area.a)[amenity=place_of_worship][name];'}
osm = {}
for n, q in Q.items():
    d = urllib.parse.urlencode({'data': f'[out:json][timeout:170];{A}({q});out tags center;'}).encode()
    for i in range(9):
        h = ['https://overpass-api.de', 'https://overpass.private.coffee', 'https://overpass.kumi.systems'][i % 3]
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request(h + '/api/interpreter', d, {'User-Agent': 'italia-mobilita (aggiornamento giornaliero, uso non commerciale)'}), timeout=200))['elements']
            if len(r) < 300: raise ValueError('risposta troppo corta')
            osm[n] = r; print(n, len(r), flush=True); break
        except Exception as e: print(n, h, e, flush=True); time.sleep(20)
    else: fermo('OpenStreetMap non risponde')
    time.sleep(5)
osm['posti'] = osm.pop('posti1') + osm.pop('posti2') + osm.pop('posti3')
# 2. Overture: si scarica solo se manca (la cartella resta tra una notte e l'altra finche' non esce una versione nuova)
def scarica(tipo, riquadro, f):
    subprocess.run(['overturemaps', 'download', '--bbox=' + riquadro, '-f', 'geojsonseq', '--type=' + tipo, '-o', f], check=True, timeout=2400)
try:
    from shapely.geometry import shape, Point
    from shapely.prepared import prep
    from shapely.strtree import STRtree
    if not all(os.path.exists(f'{O}/{x}') for x in ('confini.jsonl', 'luoghi.jsonl', 'italia.json', 'frazioni.json')):
        scarica('division_area', '11.4,40.75,14.1,42.9', O + '/a.tmp'); reg = None
        with open(O + '/confini.jsonl', 'w') as u:
            for l in open(O + '/a.tmp'):
                p = json.loads(l)['properties']
                if p.get('region') == 'IT-62' or p.get('country') == 'VA':
                    if p['subtype'] == 'region': reg = shape(json.loads(l)['geometry'])
                    if p['subtype'] in ('locality', 'localadmin', 'county', 'country'): u.write(l)
        scarica('place', '11.4,40.75,14.1,42.9', O + '/b.tmp'); R = prep(reg)
        with open(O + '/luoghi.jsonl', 'w') as u:
            for l in open(O + '/b.tmp'):
                f = json.loads(l); x, y = f['geometry']['coordinates']; p = f['properties']
                if R.contains(Point(x, y)): a = (p.get('addresses') or [{}])[0]; u.write(json.dumps([p['names']['primary'], (p.get('categories') or {}).get('primary') or (p.get('taxonomy') or {}).get('primary'), round(p.get('confidence') or 0, 2), round(y, 5), round(x, 5), a.get('freeform'), p.get('operating_status')], ensure_ascii=False) + '\n')
        scarica('division', '6.6,35.4,18.7,47.2', O + '/c.tmp'); out = []; vis = set()
        def it(nm):
            # il nome italiano: i nomi nelle varie lingue arrivano come elenco di coppie [lingua, nome] (in altre versioni come dizionario)
            c = nm.get('common'); c = c.items() if isinstance(c, dict) else [(x.get('key') or x.get('language'), x.get('value')) if isinstance(x, dict) else tuple(x[:2]) for x in c or [] if isinstance(x, dict) or (isinstance(x, (list, tuple)) and len(x) >= 2)]
            return dict(c).get('it') or re.split(r'\s*/\s*|\s+-\s+', nm['primary'])[0]
        prov = {}; paese = {}  # nome italiano di province e comuni: «Bolzano», non «Bolzano - Bozen»
        for l in open(O + '/c.tmp'):
            f = json.loads(l); p = f['properties']
            if p.get('country') != 'IT': continue
            if p.get('subtype') == 'county': prov[f.get('id')] = it(p['names'])
            elif p.get('subtype') in ('locality', 'localadmin'): paese[f.get('id')] = it(p['names']).strip()
        corto = lambda x: re.split(r'\s*/\s*|\s+-\s+', x or '')[0]; cand = []
        for l in open(O + '/c.tmp'):
            f = json.loads(l); p = f['properties']; st = p.get('subtype')
            # frazioni (le localita' piu' piccole) e quartieri delle citta': fuori dal Lazio arrivano da qui, nel Lazio da OpenStreetMap (piu' sotto)
            piccolo = st in ('macrohood', 'neighborhood') or (st == 'locality' and p.get('class') == 'hamlet')
            if p.get('country') != 'IT' or (st != 'locality' and not piccolo) or p.get('region') == 'IT-62' or f['geometry']['type'] != 'Point': continue
            n = it(p['names']).strip().replace("'", '’'); h = (p.get('hierarchies') or [[]])[0]
            pr = next((prov.get(x.get('division_id')) or corto(x.get('name')) for x in h if x.get('subtype') == 'county'), '').replace("'", '’')
            pr = re.sub(r'^(Provincia|Città metropolitana|Libero consorzio comunale)( autonoma)? (di |del |della |dell’)?', '', pr, flags=re.I).strip(); lo, la = f['geometry']['coordinates']
            if piccolo:   # il comune e' la prima localita' che la contiene, scendendo dalla provincia
                co = next((paese.get(x.get('division_id')) or corto(x.get('name')) for x in h[:-1] if x.get('subtype') in ('locality', 'localadmin')), '').strip().replace("'", '’')
                cand.append((n, co, pr, la, lo, int(st != 'locality'))); continue
            k = (n.lower(), pr.lower(), round(la, 1), round(lo, 1))
            if not 3 <= len(n) <= 45 or k in vis: continue
            # citta' grandi e capoluoghi (nome uguale alla provincia; Aosta non ha provincia): nell'app vengono prima dei paesi
            grande = p.get('class') == 'city' or (p.get('population') or 0) >= 40000 or (pr and pr.lower() == n.lower()) or (not pr and (p.get('population') or 0) >= 20000)
            vis.add(k); out.append([n if not pr or pr.lower() == n.lower() else f'{n} ({pr})', round(la, 5), round(lo, 5), 1 if grande else 0])
        # una provincia con pochissimi paesi e' un errore dei dati: li' il nome resta senza provincia
        quante = collections.Counter(x[0].split(' (')[1] for x in out if ' (' in x[0])
        for x in out:
            if ' (' in x[0] and quante[x[0].split(' (')[1]] < 5: x[0] = x[0].split(' (')[0]
        json.dump(out, open(O + '/italia.json', 'w'), ensure_ascii=False, separators=(',', ':'))
        # frazioni e quartieri: «Nansignano, Frasso Telesino» (con la provincia solo se due comuni hanno lo stesso nome). Restano fuori i nomi che non sono
        # luoghi (numeri, lotti, municipalita'), quelli uguali al comune o a un paese gia' in elenco li' vicino, i doppioni e chi non ha un comune
        NO = re.compile(r'["“”«»|?+&°`<>=*#@\\]|^(municipalit|circoscrizione|lotto|isolato|comparto)', re.I)
        # «quartiere» (1 in fondo) solo nelle citta' grandi: nei paesi le stesse voci sono contrade e localita', per l'app frazioni
        centri = {(nn(x[0].split(' (')[0]), round(x[1], 1), round(x[2], 1)) for x in out}; grandi = {nn(x[0].split(' (')[0]) for x in out if x[3]}; dove = collections.defaultdict(set); fra = []; vf = set()
        for n, co, pr, la, lo, q in cand: dove[nn(co)].add(pr)
        for n, co, pr, la, lo, q in sorted(cand, key=lambda c: (nn(c[1]), nn(c[0]), c[3])):
            k = (nn(n), nn(co))
            if not co or not 2 <= len(n) <= 45 or not re.search(r'[^\W\d_]{2}', n) or n[0].isdigit() or NO.search(n) or k[0] == k[1] or k in vf or (k[0], round(la, 1), round(lo, 1)) in centri: continue
            vf.add(k); fra.append([f'{n}, {co}' + (f' ({pr})' if pr and len(dove[k[1]]) > 1 else ''), round(la, 4), round(lo, 4)] + ([1] if q and k[1] in grandi else []))
        json.dump(fra, open(O + '/frazioni.json', 'w'), ensure_ascii=False, separators=(',', ':'))
        for x in 'abc': os.remove(f'{O}/{x}.tmp')
except Exception as e: fermo(f'Overture: {e}')
# 3. si mette tutto insieme
COM = json.load(open(QUI + '/comuni.json')); nomi = {nn(c[0]): c[0] for c in COM}; pol = []
for l in open(O + '/confini.jsonl'):
    f = json.loads(l); p = f['properties']; n = 'Città del Vaticano' if p.get('country') == 'VA' else nomi.get(nn(p['names']['primary']))
    if n: pol.append((n, shape(f['geometry'])))
T = STRtree([x[1] for x in pol])
def comune(la, lo):
    P = Point(lo, la); v = [pol[i] for i in T.query(P) if pol[i][1].contains(P)]
    return min(v, key=lambda x: x[1].area)[0] if v else min(COM, key=lambda c: km(la, lo, c[1], c[2]))[0]
def el(n):
    for e in osm[n]: t = e['tags']; yield t.get('name:it') or t['name'], e.get('lat') or e['center']['lat'], e.get('lon') or e['center']['lon'], t
out = []; celle = collections.defaultdict(list)
VUOTE = set('di del della dei degli delle e il la lo i gli le san santa santo s c via piazza statale comunale scuola istituto'.split())
def simile(a, b):
    A = set(nn(a).split()); B = set(nn(b).split())
    if A == B: return 1
    X = A - VUOTE; Y = B - VUOTE; return len(X & Y) / max(1, min(len(X), len(Y))) if X and Y else 0
def met(n, la, lo, tipo, via=''):
    n = re.sub(r'\s+', ' ', re.sub('["“”«»]', '', n)).strip(' ,.-').replace("'", '’')
    if n == n.upper() and len(n) > 5: n = re.sub(r"(^|[\s’.(/-])([a-zà-ù])", lambda k: k[1] + k[2].upper(), n.lower())
    if not 3 <= len(n) <= 75 or not re.search('[A-Za-z]{3}', n): return
    c = (round(la * 200), round(lo * 150)); r = .35 if tipo != 'chiesa' else .12
    for i in range(-1, 2):
        for j in range(-1, 2):
            for x in celle[c[0] + i, c[1] + j]:
                if km(la, lo, x[1], x[2]) < r and simile(n, x[0]) >= (.99 if x[3] != tipo else .75): return
    x = [n, la, lo, tipo, via]; celle[c].append(x); out.append(x)
for n, a, b in json.load(open(QUI + '/noti.json')): met(n, a, b, 'curato')
curati = len(out)
for n, la, lo, t in el('abitati'):
    if nn(n) != nn(comune(la, lo)): met(n, la, lo, 'abitato')
via = lambda t: t.get('addr:street') or ''
for n, la, lo, t in el('scuole'): met(n, la, lo, 'scuola', via(t))
for n, la, lo, t in el('posti'):
    if t.get('amenity') == 'post_office' and 'post' not in n.lower(): n = 'Poste, ' + n
    if t.get('amenity') == 'police' and not re.search('poliz|carab|commiss|quest|guardia|vigili', n, re.I): n = 'Polizia, ' + n
    if t.get('landuse') == 'cemetery' and 'cimit' not in n.lower(): n = 'Cimitero ' + n
    if t.get('amenity') == 'theatre' and 'teatro' not in n.lower(): n = 'Teatro ' + n
    if t.get('amenity') == 'cinema' and not re.search('cinema|cine', n, re.I): n = 'Cinema ' + n
    met(n, la, lo, t.get('amenity') or t.get('leisure') or t.get('landuse') or 'x', via(t))
for n, la, lo, t in el('chiese'): met(n, la, lo, 'chiesa', via(t))
S = r'scuol|istitut|liceo|asilo|nido|infanzia|primaria|comprensiv|\bi\.? ?c\.?\b|i\.?t\.?i\.?s|i\.?i\.?s|\bitc|\bitis|colleg|school|convitto|universit|accademi|cpia|plesso|elementar|matern|facolt|dipartimento|ludoteca|kinder|montessori'
CAT = {**{c: S for c in 'school elementary_school high_school preschool private_school day_care_preschool college_university middle_school public_school vocational_and_technical_school education child_care_and_day_care music_school montessori_school'.split()},
       'hospital': r'ospedal|policlin|clinic|casa di cura|\basl\b|poliambul|casa della|hospital|irccs|pronto|san |istituto', 'public_health_clinic': r'asl|casa della|poliambul|consult|distretto|ambulat|centro', 'post_office': r'post', 'library': r'bibliot|library', 'town_hall': r'comun|municip', 'police_station': r'poliz|carab|commiss|quest|guardia', 'fire_station': 'vigili|fuoco',
       'government_office': r'agenzia|comun|municip|minist|inps|inail|region|prefett|tribunal|questur|motorizz|anagrafe|centro per|provinc|ufficio|procura|corte|camera|dogan|entrate|catasto|protezione', 'courthouse': '.', 'embassy': '.', 'department_of_motor_vehicles': 'motoriz|aci|pra', 'stadium_arena': r'stadi|pala|arena|campo|velodr|ippodr', 'museum': r'muse|galler|palazz|villa|casa|scavi|parco',
       'shopping_mall': r'centro|mall|outlet|shopping|galleria|parco', 'cemetery': 'cimit|camposanto', 'theatre_venue': 'teatr|auditor', 'movie_theater': 'cinema|space|uci|multip|cine', 'beach': 'spiagg|lido|beach|baia', 'lake': 'lago', 'monument': '.', 'department_store': '.', 'campground': 'camp', 'cultural_center': 'centro|casa', 'community_and_government': r'comun|municip|minist|inps|agenzia|protezione|centro|ufficio', 'retirement_home': r'casa di|rsa|residenza', 'swimming_pool': 'piscin|aquat|nuoto'}
RIF = re.compile(r'studio|avv|dott|dr\.|psicol|s\.?r\.?l|s\.?p\.?a|b&b|agriturismo|hotel|autoscuol|scuola guida|scuola di (danza|ballo|sci|vela|surf|cucina|tatu|equit)|danza|sindac|uil|cisl|cgil|chius|bancomat|lavoro interinale|patente|immobil', re.I)
for l in open(O + '/luoghi.jsonl'):
    n, c, cf, la, lo, ad, st = json.loads(l)
    if c in CAT and cf >= .8 and n and not RIF.search(n) and re.search(CAT[c], n, re.I) and st in (None, 'open'): met(n, la, lo, 'scuola' if CAT[c] == S else c, re.sub(r'[, ]*\d+.*$', '', ad or ''))
R = []
for i, (n, la, lo, t, v) in enumerate(out): c = comune(la, lo); R.append([n if i < curati or nn(c) in nn(n) else f'{n}, {c}', round(la, 5), round(lo, 5), v])
K = collections.Counter(nn(x[0]) for x in R)
res = [[x[0] + (f' ({x[3].replace(chr(39), "’")})' if K[nn(x[0])] > 1 and x[3] and nn(x[3]) not in nn(x[0]) else ''), x[1], x[2], 'Noto' if i < curati else 'Paese' if out[i][3] == 'abitato' else 'Luogo'] for i, x in enumerate(R)]
P = {}
for n, la, lo, t in el('abitati'):
    if t['place'] in ('city', 'town', 'village', 'hamlet') and nn(n) in nomi:
        c = nomi[nn(n)]; k = next(x for x in COM if x[0] == c)
        if km(la, lo, k[1], k[2]) < 8: P[c] = [c, round(la, 5), round(lo, 5)]
com = [P.get(c[0], c) for c in COM]; prima = len(json.load(open(QUI + '/posti.json'))); ita = json.load(open(O + '/italia.json'))
if not .85 * prima <= len(res) <= 1.3 * prima or len(ita) < 12000: fermo(f'numeri strani: {len(res)} luoghi (prima {prima}), {len(ita)} paesi')
for f, v in (('posti', res), ('comuni', com), ('italia', ita)): json.dump(v, open(f'{QUI}/{f}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
# frazioni e quartieri del resto d'Italia: un file a parte per l'app, che lo legge solo quando si comincia a cercare un luogo
FR = os.path.join(QUI, '..', 'www', 'frazioni.json'); fra = json.load(open(O + '/frazioni.json'))
try: pf = len(json.load(open(FR, encoding='utf8')))
except Exception: pf = 0
if len(fra) < 30000 or (pf and not .85 * pf <= len(fra) <= 1.3 * pf): print(f'posti: frazioni, numeri strani ({len(fra)}, prima {pf}): resta il file di prima')
else: json.dump(fra, open(FR, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print('frazioni e quartieri:', len(fra))
print('posti', len(res), 'comuni', len(com), 'italia', len(ita))
