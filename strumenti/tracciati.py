#!/usr/bin/env python3
"""Tracciati delle linee per la cartina dell'app: per ogni linea i percorsi piu' usati, presi dai file ufficiali delle aziende (shapes.txt del GTFS,
«shapes» delle pagine Astral), alleggeriti e scritti come polilinee con cinque decimali. Dove l'azienda non pubblica il tracciato non si scrive nulla
e l'app unisce le fermate. Si usa da prepara_gtfs.py; da solo: tracciati.py file-0.json file-1.json … (dice quante linee e quanti punti contengono)."""
import array, collections, csv, io, json, math, sys

QUANTI = 6        # percorsi tenuti per ogni linea: i due sensi e le varianti piu' usate
PARTI = 8         # in quanti file si divide l'elenco, per non far scaricare tutto a chi guarda una linea sola
METRI = 5.0       # quanto puo' scostarsi il tracciato alleggerito da quello dell'azienda

def semplifica(pts, tol=METRI):
    """Toglie i punti che non cambiano il disegno (Douglas-Peucker). Con shapely lo fa GEOS; senza, lo stesso calcolo in Python."""
    n = len(pts)
    if n < 3: return pts
    c = math.cos(math.radians(pts[0][0])); X = [p[1] * c * 111320.0 for p in pts]; Y = [p[0] * 110540.0 for p in pts]
    try:
        import shapely
        s = shapely.simplify(shapely.LineString(list(zip(X, Y))), tol, preserve_topology=False)
        return [(y / 110540.0, x / (c * 111320.0)) for x, y in s.coords]
    except ImportError: pass
    tieni = bytearray(n); tieni[0] = tieni[-1] = 1; pila = [(0, n - 1)]; t2 = tol * tol
    while pila:
        a, b = pila.pop()
        if b <= a + 1: continue
        ax, ay = X[a], Y[a]; dx, dy = X[b] - ax, Y[b] - ay; l2 = dx * dx + dy * dy; m = -1.0; k = a
        for i in range(a + 1, b):
            px, py = X[i] - ax, Y[i] - ay
            if l2:
                t = (px * dx + py * dy) / l2; t = 0.0 if t < 0 else 1.0 if t > 1 else t; px -= t * dx; py -= t * dy
            d = px * px + py * py
            if d > m: m = d; k = i
        if m > t2: tieni[k] = 1; pila.append((a, k)); pila.append((k, b))
    return [p for p, t in zip(pts, tieni) if t]

def codifica(pts):
    """Polilinea «Google» con cinque decimali (circa un metro): due o tre lettere per punto."""
    out = []; pla = plo = 0
    for la, lo in pts:
        a, o = round(la * 1e5), round(lo * 1e5)
        for v in (a - pla, o - plo):
            v = ~(v << 1) if v < 0 else v << 1
            while v >= 0x20: out.append(chr((0x20 | (v & 0x1f)) + 63)); v >>= 5
            out.append(chr(v + 63))
        pla, plo = a, o
    return ''.join(out)

def decodifica(s):
    out = []; i = la = lo = 0
    while i < len(s):
        for k in (0, 1):
            r = sh = 0
            while True:
                b = ord(s[i]) - 63; i += 1; r |= (b & 0x1f) << sh; sh += 5
                if b < 0x20: break
            d = ~(r >> 1) if r & 1 else r >> 1
            if k: lo += d
            else: la += d
        out.append((la / 1e5, lo / 1e5))
    return out

def metri(p):
    return sum(math.hypot(a[0] - b[0], (a[1] - b[1]) * math.cos(math.radians(a[0]))) * 111200 for a, b in zip(p, p[1:]))

class Tracciati:
    def __init__(self): self.t = {}
    def scegli(self, uso):
        """uso: {nome della linea: Counter(tracciato: corse)} → {tracciato: [nomi delle linee che lo vogliono]}, al massimo QUANTI per linea."""
        vuole = collections.defaultdict(list)
        for nome, c in uso.items():
            for sid, _ in c.most_common(QUANTI):
                if sid: vuole[sid].append(nome)
        return vuole
    def aggiungi(self, nome, punti):
        """Aggiunge un percorso (elenco di (lat, lon)) alla linea, se non c'e' gia' uguale. Un tracciato che non si riesce a leggere si salta."""
        if len(punti) < 2: return
        try: p = semplifica(punti)
        except Exception: return
        if len(p) < 2 or metri(p) < 150: return
        e = codifica(p); v = self.t.setdefault(nome, [])
        if e not in v and len(v) < QUANTI: v.append(e)
    def da_gtfs(self, z, uso):
        """Legge shapes.txt di un GTFS aperto (zipfile) e tiene i tracciati scelti. Il file puo' essere di centinaia di MB: si legge una riga alla volta.
        I tracciati sono un di piu': se qualcosa va storto si rinuncia a quelli di questa fonte e gli orari vanno avanti."""
        try: return self._da_gtfs(z, uso)
        except Exception as e: print('  tracciati non letti:', str(e)[:120]); return 0
    def _da_gtfs(self, z, uso):
        vuole = self.scegli(uso)
        if not vuole or 'shapes.txt' not in z.namelist(): return 0
        P = {}; S = {}
        with z.open('shapes.txt') as f:
            r = csv.reader(io.TextIOWrapper(f, 'utf-8-sig')); h = next(r, None)
            if not h: return 0
            try: i, a, o, q = h.index('shape_id'), h.index('shape_pt_lat'), h.index('shape_pt_lon'), h.index('shape_pt_sequence')
            except ValueError: return 0
            for x in r:
                if x[i] not in vuole: continue
                try: P.setdefault(x[i], array.array('d')).extend((float(x[a]), float(x[o]))); S.setdefault(x[i], array.array('l')).append(int(float(x[q])))
                except (ValueError, IndexError): continue
        n = 0
        for sid, v in P.items():
            s = S[sid]; pts = list(zip(v[0::2], v[1::2]))
            if any(s[k] > s[k + 1] for k in range(len(s) - 1)): pts = [p for _, p in sorted(zip(s, pts), key=lambda y: y[0])]
            pts = [p for k, p in enumerate(pts) if not k or p != pts[k - 1]]
            if any(not (35 < la < 48 and 6 < lo < 19.5) for la, lo in pts): continue
            for nome in vuole[sid]: self.aggiungi(nome, pts); n += 1
        return n
    def scrivi(self, f):
        """Scrive PARTI file (f-0.json … f-7.json): l'app legge solo quello dove sta la linea che serve, scelto dal nome (somma dei byte, resto di PARTI)."""
        parti = [{} for _ in range(PARTI)]
        for nome, v in self.t.items(): parti[sum(nome.encode('utf8')) % PARTI][nome] = v
        for k, d in enumerate(parti):
            with open(f'{f}-{k}.json', 'w', encoding='utf8') as o: json.dump(d, o, ensure_ascii=False, separators=(',', ':'))
        return len(self.t), sum(len(v) for v in self.t.values())

if __name__ == '__main__':
    t = {}
    for f in sys.argv[1:]: t.update(json.load(open(f, encoding='utf8')))
    n = sum(len(v) for v in t.values()); p = sum(len(decodifica(e)) for v in t.values() for e in v)
    print(len(t), 'linee,', n, 'percorsi,', p, 'punti,', round(sum(metri(decodifica(e)) for v in t.values() for e in v) / 1000), 'km')
