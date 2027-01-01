"""Prove del catalogo delle fermate: python3 -m unittest discover -s prove
Girano gli script veri (prepara_gtfs.py, luoghi.py, zone.py) su dati finti piccoli, senza rete."""
import json, os, shutil, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finti import CENTRI, FERIALI, STRUMENTI, TUTTI, cartella, gtfs, lancia
import fermate, proroga, stato_js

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

if __name__ == '__main__': unittest.main()
