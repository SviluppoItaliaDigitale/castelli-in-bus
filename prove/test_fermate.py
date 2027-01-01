"""Prove del catalogo delle fermate: python3 -m unittest discover -s prove
Girano gli script veri (prepara_gtfs.py, luoghi.py, zone.py) su dati finti piccoli, senza rete."""
import csv, io, json, os, re, shutil, subprocess, sys, tempfile, time, unittest, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finti import CENTRI, FERIALI, METRO, STRUMENTI, TUTTI, cartella, gtfs, lancia, roma
import fermate, metro, proroga, stato_js

class Base(unittest.TestCase):
    def setUp(self): self.D = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, self.D)
    def prepara(self, primo, ultimo):
        D = self.D; lancia(f'{STRUMENTI}/prepara_gtfs.py', D, f'{D}/roma.zip', f'{D}/unito.zip', primo, ultimo)
        uscita = lancia(f'{STRUMENTI}/luoghi.py', f'{D}/unito.zip', f'{D}/luoghi.json')
        self.l = json.load(open(f'{D}/luoghi.json')); self.c = json.load(open(f'{D}/calendari.json')); return uscita
    def stato(self, nome, giorno, l=None, c=None):
        v = stato_js.stati(l or self.l, c or self.c, giorno); return [s for x, s in zip(l or self.l, v) if x[0] == nome and s]

class Centri(Base):
    def controlla_centri(self):
        for c in CENTRI:
            x = [y for y in self.l if y[0] == c['nome'] and y[1] == 'Centri']
            self.assertEqual(len(x), 1, c['nome']); self.assertAlmostEqual(x[0][2], c['lat'], 5); self.assertAlmostEqual(x[0][3], c['lon'], 5)
    def test_capodanno_fermata_senza_corse(self):
        """Il guasto del 1° gennaio 2027: un giorno solo, festivo, e la fermata di Genzano senza corse."""
        cartella(self.D); self.prepara('20270101', '20270101'); self.controlla_centri()
        self.assertEqual(self.c['centri'], {})                 # l'azienda la pubblica ancora: la posizione e' di stanotte, non una copia
        genzano = next(c for c in CENTRI if c['nome'] == 'Genzano di Roma centro')['fermata']
        self.assertEqual(self.stato(genzano, '2027-01-01'), ['nessuna'])
        self.assertEqual(self.stato('Via Prima (Genzano di Roma)', '2027-01-01'), ['previsto'])
    def test_ogni_codice_mancante(self):
        """Spariscono dalle fonti tutti i codici fissi, Ciampino compreso: l'elenco si fa lo stesso, con le posizioni verificate e la loro data."""
        cartella(self.D, senza={c['codice'] for c in CENTRI if c['codice'] not in ('T:08650', 'R:05019', 'C:f3562')}); uscita = self.prepara('20270101', '20270101'); self.controlla_centri()
        self.assertEqual(len(self.c['centri']), len(CENTRI) - 3); self.assertEqual(self.c['centri']['Ciampino aeroporto'], '2026-12-31')
        self.assertIn('centro con l\'ultima posizione verificata (2026-12-31): Genzano di Roma centro', uscita)
        self.assertEqual(len([x for x in self.l if x[0].startswith('Ciampino aeroporto, parcheggio')]), 2)
        self.assertEqual(json.load(open(f'{self.D}/centri-tenuti.json'))['Genzano di Roma centro']['ente'], 'Astral')
    def test_memoria_delle_notti_prima(self):
        """Una posizione vista negli orari di una notte vale piu' di quella scritta nel repository, finche' e' la piu' recente."""
        cartella(self.D, senza={'A:GnzR1_SR-004'}); os.makedirs(f'{self.D}/stato')
        json.dump({'A:GnzR1_SR-004': dict(codice='A:GnzR1_SR-004', fermata='Nuova', ente='Astral', lat=41.7077, lon=12.6886, verificata='2027-01-20')}, open(f'{self.D}/stato/centri.json', 'w'))
        self.prepara('20270101', '20270101'); x = next(y for y in self.l if y[0] == 'Genzano di Roma centro')
        self.assertEqual(x[2:4], [41.7077, 12.6886]); self.assertEqual(self.c['centri'], {'Genzano di Roma centro': '2027-01-20'})
    def test_senza_nessuna_copia_non_si_inventa(self):
        vecchio = fermate.json.load
        try:
            fissi = [dict(nome='Paese', codice='A:no', ente='Astral')]; fermate.json.load = lambda f: fissi if f.name.endswith('strumenti/centri.json') or f.name.endswith('/centri.json') and 'stato' not in f.name else vecchio(f)
            out, tenuti = fermate.centri({}, {}, f'{self.D}/stato/centri.json', '2027-01-01')
        finally: fermate.json.load = vecchio
        self.assertEqual((out, tenuti), ([], {}))
    def test_feriale(self):
        cartella(self.D); self.prepara('20270104', '20270108'); self.controlla_centri(); genzano = next(c for c in CENTRI if c['nome'] == 'Genzano di Roma centro')['fermata']
        self.assertEqual([self.stato(genzano, f'2027-01-0{g}')[0] for g in (4, 5, 6, 7, 8)], ['previsto', 'previsto', 'nessuna', 'previsto', 'previsto'])
        self.assertEqual(self.stato(genzano, '2027-01-09'), ['ignoto'])      # un giorno non preparato non e' un giorno senza corse
    def test_tutti_i_comuni(self):
        """Ogni comune del Lazio e ogni centro si trova, anche di Capodanno."""
        cartella(self.D); self.prepara('20270101', '20270101'); nomi = [x[0].lower().replace('’', "'") for x in self.l]
        for c, *_ in json.load(open(f'{STRUMENTI}/comuni.json')): self.assertTrue(any(n.startswith(c.lower()) for n in nomi), c)
    def test_controllo_finale(self):
        """Elenco e calendario di notti diverse non si pubblicano insieme."""
        cartella(self.D); self.prepara('20270101', '20270101'); W = f'{self.D}/www'; os.makedirs(W + '/dati')
        shutil.copy(f'{self.D}/luoghi.json', W); shutil.copy(f'{self.D}/calendari.json', W + '/dati'); self.assertEqual(fermate.controlla(W), [])
        l = json.load(open(W + '/luoghi.json')); l[0][0] += ' bis'; json.dump(l, open(W + '/luoghi.json', 'w')); self.assertEqual(len(fermate.controlla(W)), 2)

class Calendari(Base):
    def test_orario_finito(self):
        """Cotral ha pubblicato fino al 31 dicembre: dal 1° gennaio non si sa, anche se le linee restano con l'ultimo orario noto."""
        cartella(self.D, cotral=[g for g in TUTTI if g < '20270101'] + ['20261221', '20261222', '20261223', '20261227']); self.prepara('20270101', '20270104')
        self.assertEqual(self.stato('Largo Savelli (Ariccia)', '2027-01-04'), ['ignoto']); self.assertEqual(self.stato('Largo Savelli (Ariccia)', '2027-01-01'), ['ignoto'])
        f = next(f for f in self.c['fonti'] if f[0] == 'Cotral'); self.assertEqual(f[2], '2026-12-31'); self.assertRegex(f[3], r'^\d{4}-\d\d-\d\d$')
        self.assertEqual(json.load(open(f'{self.D}/unito.zip.scaduti.json')), {'Cotral': '2026-12-31'})
    def test_fonte_che_manca(self):
        """Una notte il file di Cotral non c'e' e non c'e' nemmeno la copia: le sue fermate restano, e non si dice che non passa niente."""
        cartella(self.D); self.prepara('20270104', '20270104'); self.assertEqual(self.stato('Largo Savelli (Ariccia)', '2027-01-04'), ['previsto'])
        os.remove(f'{self.D}/it_Lazio-Cotral.zip'); self.prepara('20270104', '20270104'); self.assertEqual(self.stato('Largo Savelli (Ariccia)', '2027-01-04'), ['ignoto'])
    def test_giorni_quasi_vuoti(self):
        """Un file che arriva fino a un giorno ma li' dentro ha solo qualche corsa non basta per dire «nessuna corsa»."""
        pieno = {g: 400 for g in ('20261214', '20261215', '20261216', '20261217', '20261218', '20261228', '20261229')}
        self.assertEqual(fermate.buchi({**pieno, '20270104': 3, '20270105': 150}, ['20270104', '20270105']), ['20270104'])
        self.assertEqual(fermate.buchi(pieno, ['20270101', '20270103', '20270106']), [])         # festivi e domeniche: zero e' normale
        self.assertEqual(fermate.buchi(pieno, ['20270104']), [])                                 # feriale di vacanza a zero: linea scolastica
        self.assertEqual(fermate.buchi(pieno, ['20270107']), ['20270107'])                       # a scuola aperta zero non e' normale
    def test_aziende_diverse_nello_stesso_file(self):
        """In un archivio con piu' aziende ognuna ha il suo ultimo giorno."""
        st = {'a': ('Uno', 45, 9), 'b': ('Due', 45.1, 9), 'c': ('Tre', 45.2, 9), 'd': ('Quattro', 45.3, 9)}
        gtfs(f'{self.D}/x.zip', st, [('s1', [('a', '08:00'), ('b', '09:00')], 'Alfa'), ('s2', [('c', '08:00'), ('d', '09:00')], 'Beta')], dict(s1=TUTTI, s2=[g for g in TUTTI if g < '20270101']))
        import csv, io, zipfile; z = zipfile.ZipFile(f'{self.D}/x.zip'); L = lambda n: csv.DictReader(io.TextIOWrapper(z.open(n), 'utf-8'))
        c = fermate.copertura(L, z.namelist(), {'Alfa': {'s1': 1}, 'Beta': {'s2': 1}, 'Gamma': {'s3': 1}}, ['20270104'])
        self.assertEqual([c[k][:2] for k in ('Alfa', 'Beta', 'Gamma')], [('20261228', '20270112'), ('20261228', '20261231'), ('', '')])

class Zone(Base):
    def test_zona(self):
        """Le altre zone d'Italia: stesse regole, con il calendario accanto alle fermate."""
        cartella(self.D); D = self.D; Z = 'sa'; import fonti
        F = fonti.leggi()['zone'][Z]; x = next(f for f in F if not f.startswith(('bo_', 'nap_')))
        gtfs(f'{D}/it_{x}.zip', {'a': ('Piazza Uno', 39.2, 9.1), 'b': ('Piazza Due', 39.25, 9.1), 'c': ('Scuola', 39.3, 9.1), 'mai': ('Mai servita', 39.35, 9.1)}, [('s1', [('a', '08:00'), ('b', '09:00')]), ('s2', [('a', '13:00'), ('c', '14:00')])], dict(s1=TUTTI, s2=FERIALI))
        lancia(f'{STRUMENTI}/prepara_gtfs.py', D, f'{D}/roma.zip', f'{D}/unito.zip', '20270101', '20270104')
        lancia(f'{STRUMENTI}/prepara_gtfs.py', D, f'{D}/roma.zip', f'{D}/zona-{Z}.zip', '20270101', '20270104', Z); os.makedirs(f'{D}/zone/dati'); lancia(f'{STRUMENTI}/zone.py', D, f'{D}/zone')
        l = json.load(open(f'{D}/zone/luoghi-{Z}.json')); c = json.load(open(f'{D}/zone/dati/{Z}-calendari.json')); s = lambda n, g: self.stato(n, g, l, c)
        self.assertEqual([s('Scuola', '2027-01-01'), s('Scuola', '2027-01-04'), s('Piazza Due', '2027-01-01'), s('Mai servita', '2027-01-04')], [['nessuna'], ['previsto'], ['previsto'], ['nessuna']])

class Metro(Base):
    """Manca la metro nel file di Roma: il resto si pubblica, le stazioni restano «non garantite», e tutto torna da solo."""
    def utili(self, oggi): return subprocess.run([sys.executable, f'{STRUMENTI}/giorni_utili.py', self.D, '4'], capture_output=True, text=True, env={**os.environ, 'PROVA_OGGI': oggi})
    def stazioni(self, giorno):
        v = stato_js.stati(self.l, self.c, giorno); return [s for x, s in zip(self.l, v) if re.search(r', metro (A|B|B1|C)$', x[0]) and x[1] == 'Roma']
    def corse_metro(self):
        z = zipfile.ZipFile(f'{self.D}/unito.zip'); L = lambda n: csv.DictReader(io.TextIOWrapper(z.open(n), 'utf-8')); linee = {r['route_id'] for r in L('routes.txt') if r['route_type'] == '1'}
        s = {}; [s.setdefault(c['service_id'], set()).add(c['date']) for c in L('calendar_dates.txt') if c['exception_type'] == '1']; return sorted({d for t in L('trips.txt') if t['route_id'] in linee for d in s.get(t['service_id'], ())})
    def degradato(self):
        lancia(f'{STRUMENTI}/stato.py', self.D, f'{self.D}/stato.json'); return (json.load(open(f'{self.D}/stato.json'))['degradato'].get('metro') or {}).get('linee', {})
    def controlla_senza(self, giorno):
        self.assertGreater(len(self.stazioni(giorno)), 70); self.assertEqual(set(self.stazioni(giorno)), {'ignoto'})
        self.assertEqual(self.stato('Anagnina (metro)', giorno), ['previsto'])      # la fermata dei bus con lo stesso nome non c'entra
        self.assertEqual(self.stato('Stazione Orte', giorno), ['previsto']); self.assertEqual(set(self.degradato()), {'A', 'B', 'B1', 'C'})
    def test_metro_assente(self):
        cartella(self.D); roma(f'{self.D}/roma.zip'); r = self.utili('2027-01-04'); self.assertEqual(r.stdout.split(), ['2027-01-04', '4', '20270104', '20270107']); self.assertIn('ATTENZIONE, metro A', r.stderr)
        self.prepara('20270104', '20270107'); self.assertEqual(self.corse_metro(), []); self.controlla_senza('2027-01-04'); self.assertEqual(len({x[0] for x in METRO}), 154)
    def test_metro_scaduta_poi_ritorna(self):
        cartella(self.D); roma(f'{self.D}/roma.zip', metro=[g for g in TUTTI if g <= '20270101']); self.assertEqual(self.utili('2027-01-04').returncode, 0)
        self.prepara('20270104', '20270107'); self.assertEqual(self.corse_metro(), []); self.controlla_senza('2027-01-04'); self.assertEqual(self.degradato()['A']['al'], '2027-01-01')
        f = next(f for f in self.c['fonti'] if f[0] == 'Roma Mobilità, metro A'); self.assertEqual(f[2], '2027-01-01'); self.assertRegex(f[3], r'^\d{4}')
        roma(f'{self.D}/roma.zip', metro=TUTTI); self.prepara('20270104', '20270107')
        self.assertEqual(self.corse_metro(), ['20270104', '20270105', '20270106', '20270107']); self.assertEqual(set(self.stazioni('2027-01-04')), {'previsto'}); self.assertEqual(self.degradato(), {})
    def test_metro_con_poche_corse(self):
        """Le poche corse rimaste in un giorno incompleto non si mostrano come se fossero l'orario."""
        cartella(self.D); roma(f'{self.D}/roma.zip', metro=TUTTI, poche=['20270105']); self.prepara('20270104', '20270105'); self.assertEqual(self.corse_metro(), ['20270104'])
        self.assertEqual(set(self.stazioni('2027-01-04')), {'previsto'}); self.assertEqual(set(self.stazioni('2027-01-05')), {'ignoto'}); self.assertEqual(self.degradato()['C']['giorni'], ['2027-01-05'])
    def test_fermata_sparita_con_la_linea_valida(self):
        """Il caso del 1° gennaio 2027: notte 1 tutta la linea A, notte 2 senza Ottaviano, notte 3 senza linea A, poi tornano. Ottaviano non sparisce mai."""
        via = {x[0] for x in METRO if x[1] == 'Ottaviano'}; self.assertEqual(len(via), 2); g = '2027-01-04'; O, T = 'Ottaviano, metro A', 'Anagnina, metro A'
        def notte(giorno, **k):
            roma(f'{self.D}/roma.zip', **{**dict(metro=TUTTI), **k}); t = time.mktime(time.strptime(giorno + ' 12', '%Y-%m-%d %H')); os.utime(f'{self.D}/roma.zip', (t, t)); self.prepara('20270104', '20270107')
            self.assertEqual(len([x for x in self.l if x[0] == O]), 1); q = json.load(open(f'{self.D}/stato/metro.json'))['A']['fermate']; return {q[i][3] for i in via}
        def fonte(nome):
            k = [x[0] for x in self.l].index(nome); n = 0; v = self.c['voci']
            for t, q in zip(v[::2], v[1::2]):
                n += q
                if k < n: return [self.c['fonti'][f] for f in self.c['tipi'][t][::2]]
        fermate_corse = lambda: {t['stop_id'] for t in csv.DictReader(io.TextIOWrapper(zipfile.ZipFile(f'{self.D}/unito.zip').open('stop_times.txt'), 'utf-8'))}
        cartella(self.D)
        self.assertEqual(notte('2027-01-02'), {'2027-01-02'}); self.assertEqual([self.stato(O, g), self.stato(T, g)], [['previsto'], ['previsto']])
        # il difetto: la linea e' valida, la fermata no
        self.assertEqual(notte('2027-01-03', senza=via), {'2027-01-02'}); self.assertEqual([self.stato(O, g), self.stato(T, g)], [['ignoto'], ['previsto']])
        self.assertEqual(fonte(O), [['Roma Mobilità, metro A', '', '', '2027-01-02', []]]); self.assertFalse({'R:' + i for i in via} & fermate_corse()); self.assertEqual(self.degradato(), {}); self.assertEqual(self.corse_metro(), ['20270104', '20270105', '20270106', '20270107'])
        self.assertEqual(notte('2027-01-04', linee_si=('B', 'B1', 'C'), senza=via), {'2027-01-02'}); self.assertEqual([self.stato(O, g), self.stato(T, g), self.stato('Laurentina, metro B', g)], [['ignoto'], ['ignoto'], ['previsto']]); self.assertEqual(set(self.degradato()), {'A'})
        self.assertEqual([fonte(O)[0][3], fonte(T)[0][3]], ['2027-01-02', '2027-01-03'])
        self.assertEqual(notte('2027-01-05'), {'2027-01-05'}); self.assertEqual(self.stato(O, g), ['previsto']); self.assertEqual(set(self.stazioni(g)), {'previsto'}); self.assertEqual(self.degradato(), {})
    def test_inventario_metro(self):
        """Una fermata nuova entra, si ricorda e non esce; esce solo con una cessazione scritta, con giorno e fonte. Una memoria vecchia o rovinata non fa perdere niente."""
        m = f'{self.D}/stato/metro.json'; base = dict(verificata='2026-12-31', fermate=[['A1', 'Uno', 41.9, 12.5, ['A']]]); uno = ['Uno', 41.9, 12.5]; due = ['Due', 41.8, 12.4]; K = lambda viste, data, **k: metro.catalogo(m, viste, data, {**base, **k})
        self.assertEqual(set(K(dict(A=dict(A1=uno, A2=due)), '2027-01-01')['A']), {'A1', 'A2'}); self.assertEqual(K(dict(A=dict(A1=uno)), '2027-01-02')['A'], dict(A1=uno + ['2027-01-02'], A2=due + ['2027-01-01']))
        self.assertEqual(K({}, '2027-01-03')['A'], dict(A1=uno + ['2027-01-02'], A2=due + ['2027-01-01']))
        fine = dict(A2=dict(data='2027-01-03', fonte='avviso ufficiale')); self.assertEqual(set(K({}, '2027-01-04', cessate=fine)['A']), {'A1'}); self.assertEqual(K(dict(A=dict(A2=due)), '2027-01-05', cessate=fine)['A']['A2'][3], '2027-01-05')
        with self.assertRaises(AssertionError): K({}, '2027-01-06', cessate=dict(A1=dict(data='2027-01-06')))
        json.dump(dict(A=dict(verificata='2027-01-01', fermate=dict(A2=due)), B='rotta'), open(m, 'w')); self.assertEqual(K({}, '2027-01-07')['A'], dict(A1=uno + ['2026-12-31'], A2=due + ['2027-01-01']))
    def test_guasto_generale_blocca(self):
        """Senza autobus e tram di oggi il file di Roma e' guasto: l'aggiornamento si ferma, anche se la metro c'e'."""
        roma(f'{self.D}/roma.zip', bus=[g for g in TUTTI if g < '20270104'], metro=TUTTI); r = self.utili('2027-01-04'); self.assertNotEqual(r.returncode, 0); self.assertEqual(r.stdout, ''); self.assertIn('mi fermo', r.stderr)
        r = subprocess.run(['bash', '-c', f'set -euo pipefail; read -r DAL N P U < <(PROVA_OGGI=2027-01-04 python3 "{STRUMENTI}/giorni_utili.py" "{self.D}" 8); echo avanti'], capture_output=True, text=True); self.assertNotEqual(r.returncode, 0); self.assertNotIn('avanti', r.stdout)

if __name__ == '__main__': unittest.main()
