#!/usr/bin/env python3
"""Il guardiano delle fonti degli orari.
Gli orari cambiano poco da una notte all'altra: un file che all'improvviso ha perso piu' di meta' delle corse o delle fermate, o che ha le
fermate fuori posto, e' piu' facilmente un file rotto (o manomesso) che un orario nuovo. Il guardiano lo ferma prima che arrivi nell'app:
scarica.py tiene la copia buona della notte prima e la fonte va «in verifica» (stato/guardia.json, poi stato.json e il riepilogo della notte).
- corse o fermate sotto la meta' di quelle della copia buona: in verifica; se lo stesso file si ripresenta per tre notti di fila e' un cambio
  vero (orario estivo, linee tagliate) e si accetta da solo;
- file senza corse o senza fermate, o con piu' del 30% delle fermate fuori dall'Italia (dall'Europa per treni e bus internazionali):
  non si accetta mai da solo, nemmeno se e' la prima volta che si vede quella fonte.
Uso dentro scarica.py: G = Guardiano(cartella_stato, oggi); motivo = G.giudica(nome, file_nuovo, copia_tenuta); in_verifica = G.salva().
Prova: guardia.py --autotest"""
import csv, io, json, os, sys, zipfile
QUI_IT, QUI_EU = (35.0, 47.6, 6.0, 19.2), (27.0, 71.5, -25.0, 45.0)      # latitudine e longitudine plausibili: Italia, Europa
MENO, NOTTI, FUORI = .5, 3, .3
EUROPEE = ('eu_', 'it_trenitalia', 'italo')                                # fonti con fermate anche oltre confine

def impronta(f, europa=False):
    """Quanto e' grande un archivio GTFS e dove stanno le sue fermate: {corse, fermate, linee, fuori}; None se non si legge."""
    try:
        z = zipfile.ZipFile(f); n = z.namelist()
        def righe(x):
            if x not in n: return 0
            with z.open(x) as g: return max(0, sum(b.count(b'\n') for b in iter(lambda: g.read(1 << 20), b'')) - 1)
        a, b, c, d = QUI_EU if europa else QUI_IT; tot = fuori = 0
        for r in csv.DictReader(io.TextIOWrapper(z.open('stops.txt'), 'utf-8-sig')):
            tot += 1
            try: la, lo = float(r['stop_lat']), float(r['stop_lon']); fuori += not (a <= la <= b and c <= lo <= d)
            except Exception: fuori += 1
        return dict(corse=righe('trips.txt'), fermate=tot, linee=righe('routes.txt'), fuori=round(fuori / tot, 3) if tot else 1)
    except Exception: return None

class Guardiano:
    def __init__(self, cartella, oggi):
        self.f = os.path.join(cartella, 'guardia.json'); self.oggi = oggi; self.verifica = {}; os.makedirs(cartella, exist_ok=True)
        try: self.q = json.load(open(self.f, encoding='utf8'))
        except Exception: self.q = {}
    def giudica(self, x, nuovo, tenuto=None):
        """Perche' il file nuovo della fonte x non si pubblica stanotte; stringa vuota se va bene."""
        eu = x.startswith(EUROPEE); n = impronta(nuovo, eu)
        if not n: return self._fermo(x, 'il file non si legge')
        if not n['corse'] or not n['fermate']: return self._fermo(x, 'file senza corse o senza fermate')
        if n['fuori'] > FUORI: return self._fermo(x, f"{round(n['fuori'] * 100)}% delle fermate fuori posto")
        t = impronta(tenuto, eu) if tenuto and os.path.exists(tenuto) else None; perche = ''
        if t and t['corse'] >= 50 and n['corse'] < t['corse'] * MENO: perche = f"corse scese da {t['corse']} a {n['corse']}"
        elif t and t['fermate'] >= 30 and n['fermate'] < t['fermate'] * MENO: perche = f"fermate scese da {t['fermate']} a {n['fermate']}"
        if not perche: self.q.pop(x, None); return ''
        g = self.q.get(x) or {}; oggi = g.get('visto') == self.oggi
        stesso = bool(g.get('corse')) and not g.get('mai') and abs(g['corse'] - n['corse']) <= max(3, g['corse'] * .1)
        notti = g.get('notti', 1) if oggi and stesso else g.get('notti', 0) + 1 if stesso else 1      # due giri nella stessa notte contano una volta
        if notti >= NOTTI:
            self.q.pop(x, None); print(x, f'cambio accettato dopo {notti} notti uguali:', perche); return ''
        dal = g.get('dal') if stesso and g.get('dal') else self._giorno()
        self.q[x] = dict(corse=n['corse'], fermate=n['fermate'], notti=notti, dal=dal, visto=self.oggi, perche=perche)
        self.verifica[x] = [dal, perche, notti]
        return f'cambio da verificare: {perche} (notte {notti} di {NOTTI})'
    def _giorno(self): return f'{self.oggi[:4]}-{self.oggi[4:6]}-{self.oggi[6:]}'
    def _fermo(self, x, perche):
        """Difetti che non si accettano mai da soli: restano in verifica finche' il file non torna a posto."""
        g = self.q.get(x) or {}; dal = g.get('dal') if g.get('mai') and g.get('dal') else self._giorno()
        notti = g.get('notti', 0) + (g.get('visto') != self.oggi) if g.get('mai') else 1
        self.q[x] = dict(mai=1, notti=notti, dal=dal, visto=self.oggi, perche=perche); self.verifica[x] = [dal, perche, notti]
        return 'file non valido: ' + perche
    def salva(self, tutte=True):
        """Scrive il quaderno; con tutte=True dimentica le fonti che stanotte non sono piu' in verifica. Torna {fonte: [dal, perche', notti]}."""
        if tutte:
            for k in [k for k, v in self.q.items() if v.get('visto') != self.oggi]: del self.q[k]
        json.dump(self.q, open(self.f + '.tmp', 'w', encoding='utf8'), ensure_ascii=False, sort_keys=True, indent=1); os.replace(self.f + '.tmp', self.f)
        return self.verifica

def _autotest():
    import tempfile
    T = tempfile.mkdtemp()
    def gtfs(nome, corse, fermate, la=41.9, lo=12.5):
        f = os.path.join(T, nome)
        with zipfile.ZipFile(f, 'w') as z:
            z.writestr('routes.txt', 'route_id,route_short_name\n' + ''.join(f'r{i},{i}\n' for i in range(max(1, corse // 20))))
            z.writestr('trips.txt', 'route_id,service_id,trip_id\n' + ''.join(f'r0,s,t{i}\n' for i in range(corse)))
            z.writestr('stops.txt', 'stop_id,stop_name,stop_lat,stop_lon\n' + ''.join(f's{i},Fermata {i},{la + i * 1e-4},{lo}\n' for i in range(fermate)))
        return f
    buono = gtfs('buono.zip', 1000, 200); simile = gtfs('simile.zip', 930, 205); meta = gtfs('meta.zip', 380, 190); meta2 = gtfs('meta2.zip', 395, 190)
    altro = gtfs('altro.zip', 120, 180); vuoto = gtfs('vuoto.zip', 0, 200); lontano = gtfs('lontano.zip', 1000, 200, la=-33.9, lo=151.2)
    rotto = os.path.join(T, 'rotto.zip'); open(rotto, 'wb').write(b'PK\x03\x04 non sono uno zip'); estero = gtfs('estero.zip', 500, 100, la=48.85, lo=2.35)
    S = os.path.join(T, 'stato'); ok = []
    def notte(g, x, nuovo, tenuto=buono):
        G = Guardiano(S, g); r = G.giudica(x, nuovo, tenuto); v = G.salva(); return r, v
    def vero(c, che): ok.append(bool(c)); print('  ' + ('bene ' if c else 'MALE '), che)
    assert impronta(buono) == dict(corse=1000, fermate=200, linee=50, fuori=0)
    vero(notte('20270101', 'a', simile)[0] == '', 'un file quasi uguale passa')
    r, v = notte('20270101', 'a', meta); vero(r.startswith('cambio da verificare') and v['a'][2] == 1, 'corse piu\' che dimezzate: in verifica, notte 1 -> ' + r)
    r, v = notte('20270101', 'a', meta); vero(v['a'][2] == 1, 'secondo giro della stessa notte: resta notte 1')
    r, v = notte('20270102', 'a', meta2); vero(r and v['a'][2] == 2 and v['a'][0] == '2027-01-01', 'notte 2 con lo stesso file (poche corse di differenza): ancora in verifica dal primo giorno')
    r, v = notte('20270103', 'a', meta); vero(r == '' and not v, 'notte 3 uguale: cambio vero, accettato')
    r, v = notte('20270104', 'b', meta); r, v = notte('20270105', 'b', altro); vero(r and v['b'][2] == 1, 'se il file cambia ancora il conto riparte da 1 -> ' + r)
    r, v = notte('20270106', 'b', simile); vero(r == '' and 'b' not in json.load(open(os.path.join(S, 'guardia.json'))), 'torna il file buono: esce dalla verifica')
    for g in ('20270107', '20270108', '20270109', '20270110'): r, v = notte(g, 'c', vuoto)
    vero(r.startswith('file non valido') and v['c'][2] == 4, 'file senza corse: mai accettato da solo, nemmeno dopo quattro notti -> ' + r)
    for g in ('20270107', '20270108', '20270109', '20270110'): r, v = notte(g, 'd', lontano, None)
    vero(r.startswith('file non valido') and 'fuori posto' in r, 'fermate dall\'altra parte del mondo, fonte mai vista: fermato -> ' + r)
    vero(notte('20270107', 'e', rotto)[0].startswith('file non valido'), 'file che non si legge: fermato')
    vero(notte('20270107', 'f', estero, None)[0] != '' and notte('20270107', 'eu_flixbus', estero, None)[0] == '', 'fermate a Parigi: fermate per una fonte italiana, giuste per un bus europeo')
    vero(notte('20270107', 'g', gtfs('piccolo.zip', 12, 8), gtfs('piccolo2.zip', 30, 20))[0] == '', 'fonte piccola (meno di 50 corse): niente allarme per pochi numeri')
    vero(notte('20270107', 'h', buono, None)[0] == '', 'fonte nuova e plausibile: passa')
    G = Guardiano(S, '20270120'); G.salva(); vero(json.load(open(os.path.join(S, 'guardia.json'))) == {}, 'le fonti non piu\' in verifica si dimenticano')
    print('guardiano:', sum(ok), 'prove su', len(ok), 'riuscite'); return all(ok)
if __name__ == '__main__':
    if '--autotest' in sys.argv: sys.exit(0 if _autotest() else 1)
    print(__doc__)
