# Attrezzi per disegnare le scene del disegno in alto dell'app: forme semplici in SVG (case, torri, cupole, alberi, monti, mare, barche).
# Scritto da Claude il 27/12/2026, senza codice di altri. Lo usa disegni.py.
# Stesso stile delle scene del Lazio: tinte piatte, poche forme. Il terreno è a y = 87; su un telefono si vede da x = 180 a x = 540.
# I colori di FINESTRE sono quelli che di notte l'app accende di giallo: si usano solo per finestre e luci, mai per tetti o scafi.
G = 87
FINESTRE = ['#5b4438', '#6d5a45', '#6d4b36', '#35596f', '#4d4238', '#2c4a5e', '#7d5a3c']
F1, F2, F3 = '#5b4438', '#4d4238', '#6d5a45'

def n(v):
    v = round(float(v), 1)
    return str(int(v)) if v == int(v) else str(v)

def P(d, f, extra=''): return f'<path d="{d}" fill="{f}"{extra}/>'
def S(d, c, w=1, extra=''): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{n(w)}"{extra}/>'
def R(x, y, w, h, f, rx=0): return f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}"' + (f' rx="{n(rx)}"' if rx else '') + f' fill="{f}"/>'
def C(x, y, r, f): return f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="{f}"/>'
def E(x, y, rx, ry, f): return f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(rx)}" ry="{n(ry)}" fill="{f}"/>'
def T(x, y, s, dentro, rot=0): return f'<g transform="translate({n(x)} {n(y)})' + (f' rotate({n(rot)})' if rot else '') + (f' scale({n(s)})' if s != 1 else '') + f'">{dentro}</g>'

def poli(pt, f, extra=''):
    return P('M' + 'L'.join(f'{n(x)} {n(y)}' for x, y in pt) + 'z', f, extra)

def archi(x, y, q, passo, w, h, f=F1):
    """Fila di finestre ad arco: x del bordo sinistro della prima, y della base, q quante, w larghe, h alte (parte dritta)."""
    r = w / 2
    return P(''.join(f'M{n(x + i * passo)} {n(y)}v{n(-h)}a{n(r)} {n(r)} 0 0 1 {n(w)} 0v{n(h)}z' for i in range(q)), f)

def quadri(x, y, q, passo, w, h, f=F1):
    """Fila di finestre rettangolari: y del bordo alto."""
    return P(''.join(f'M{n(x + i * passo)} {n(y)}h{n(w)}v{n(h)}h{n(-w)}z' for i in range(q)), f)

def merli(x0, x1, y, lw, lh, f, coda=False):
    """Merlatura sopra un muro, da x0 a x1, con la base a y. coda: merli a coda di rondine (ghibellini)."""
    d, x, su = f'M{n(x0)} {n(y)}', x0, True
    while x < x1 - .01:
        w = min(lw, x1 - x)
        if su:
            d += (f'v{n(-lh)}l{n(w / 2)} {n(lh * .45)}l{n(w / 2)} {n(-lh * .45)}v{n(lh)}' if coda else f'v{n(-lh)}h{n(w)}v{n(lh)}')
        else: d += f'h{n(w)}'
        x += w; su = not su
    return P(d + 'z', f)

def colonne(x, y, q, passo, w, h, f):
    return P(''.join(f'M{n(x + i * passo)} {n(y)}v{n(-h)}h{n(w)}v{n(h)}z' for i in range(q)), f)

def cupola(cx, y, r, f, alto=1.0, coste=None, lanterna=None):
    """Mezza cupola con la base a y. alto: quanto e' slanciata. coste: colore delle nervature. lanterna: colore del lanternino."""
    h = r * alto
    s = P(f'M{n(cx - r)} {n(y)}C{n(cx - r)} {n(y - h * .75)} {n(cx - r * .55)} {n(y - h)} {n(cx)} {n(y - h)}S{n(cx + r)} {n(y - h * .75)} {n(cx + r)} {n(y)}z', f)
    if coste: s += S(f'M{n(cx)} {n(y)}v{n(-h)}M{n(cx - r * .5)} {n(y)}Q{n(cx - r * .5)} {n(y - h * .8)} {n(cx)} {n(y - h)}M{n(cx + r * .5)} {n(y)}Q{n(cx + r * .5)} {n(y - h * .8)} {n(cx)} {n(y - h)}', coste, .8)
    if lanterna: s += P(f'M{n(cx - 1.6)} {n(y - h + .5)}v-4h3.2v4zM{n(cx - 2.4)} {n(y - h - 3.5)}l2.4-3.6 2.4 3.6z', lanterna)
    return s

def tetto(x0, x1, y, h, f, sporge=1.5):
    return P(f'M{n(x0 - sporge)} {n(y)}L{n((x0 + x1) / 2)} {n(y - h)}L{n(x1 + sporge)} {n(y)}z', f)

def casa(x, y, w, h, f, t='#b5583a', fin=2, ft=F1):
    """Casetta con il tetto a due falde; y e' la base."""
    s = P(f'M{n(x)} {n(y)}v{n(-h)}h{n(w)}v{n(h)}z', f) + tetto(x, x + w, y - h, 4, t)
    for i in range(fin): s += R(x + 3 + i * 6, y - h + 5, 2.6, 4, ft, .6)
    return s

def torre(x, y, w, h, f, t=None, th=7, fin=F1, cima=None):
    """Torre o campanile a base quadrata: x del bordo sinistro, y della base. t: colore della cuspide; cima: merli."""
    s = P(f'M{n(x)} {n(y)}v{n(-h)}h{n(w)}v{n(h)}z', f)
    if t: s += P(f'M{n(x - 1)} {n(y - h)}h{n(w + 2)}l{n(-w / 2 - 1)} {n(-th)}z', t)
    if cima: s += merli(x - 1, x + w + 1, y - h, 2.2, 2.4, cima)
    if fin: s += archi(x + w / 2 - 1.5, y - h + 9, 1, 0, 3, 3.5, fin)
    return s

# ---- alberi (gli stessi delle scene del Lazio, piu' qualcuno nuovo)
PINO = '<path d="M-2 0l1-34h3l1 34z" fill="#7b5236"/><path d="M0-22l-9-10M1-24l10-9" stroke="#7b5236" stroke-width="1.800"/><path d="M-27-34c-3-9 9-17 27-17s31 8 27 17c-8 5-46 5-54 0z" fill="#2f7044"/><path d="M-22-38c2-7 11-11 22-11s18 3 21 8c-13-2-31-3-43 3z" fill="#4c9860"/>'
def pino(x, y=G, s=.6): return T(x, y, s, PINO)
def cipresso(x, y=G, h=27, f='#2c6640'):
    k = h / 27
    return P(f'M{n(x)} {n(y)}c{n(-4 * k)} {n(-8 * k)} {n(-3 * k)} {n(-20 * k)} 0 {n(-27 * k)}c{n(3 * k)} {n(7 * k)} {n(4 * k)} {n(19 * k)} 0 {n(27 * k)}z', f)
def abete(x, y=G, s=1):
    return P(f'M{n(x)} {n(y)}l{n(-7 * s)} 0 {n(7 * s)} {n(-19 * s)} {n(7 * s)} {n(19 * s)}z', '#2f6a47') + P(f'M{n(x)} {n(y - 7 * s)}l{n(-6 * s)} 0 {n(6 * s)} {n(-16 * s)} {n(6 * s)} {n(16 * s)}z', '#3b7c55')
def pioppo(x, y=G, h=30, f='#5f9a4a'):
    return P(f'M{n(x - .7)} {n(y)}v{n(-h * .3)}h1.400v{n(h * .3)}z', '#7b5236') + E(x, y - h * .58, h * .13, h * .44, f)
def ulivo(x, y=G, s=1):
    return S(f'M{n(x)} {n(y)}q{n(-1 * s)} {n(-4 * s)} {n(1 * s)} {n(-7 * s)}', '#6b5a48', 1.6 * s) + E(x + s, y - 9.5 * s, 6.5 * s, 4.2 * s, '#8fa77a') + E(x - 2 * s, y - 8.5 * s, 4 * s, 3 * s, '#a3b88c')
def palma(x, y=G, s=1):
    d = ''.join(f'M0-22q{a}{b} {c}{e}' for a, b, c, e in (('-7', '-7', '-14', ' -1'), ('7', '-7', '14', ' -1'), ('-5', '-10', '-9', ' -11'), ('5', '-10', '9', ' -11'), ('-8', '-2', '-12', ' 5'), ('8', '-2', '12', ' 5')))
    return T(x, y, s, '<path d="M-1.300 0q2-11 .5-22h2q1.500 11-.2 22z" fill="#8a6a4a"/>' + f'<path d="{d}" fill="none" stroke="#2f7a44" stroke-width="2.400" stroke-linecap="round"/>')
def macchia(x, y, r=5, f='#3f8552'): return E(x, y, r * 1.5, r, f)
def fico(x, y=G, s=1):   # fico d'India
    return E(x, y - 4 * s, 2.4 * s, 4 * s, '#4f9a5c') + E(x + 3.2 * s, y - 8 * s, 2 * s, 3 * s, '#5fae6a') + E(x - 2.8 * s, y - 8.5 * s, 1.8 * s, 2.8 * s, '#5fae6a') + C(x + 3.6 * s, y - 11.2 * s, .9 * s, '#e2574c')

# ---- sfondi
def colli(a='#9dbfa6', b='#8bbd74', v=0):
    forme = [('M-940 78C-600 66-200 78 60 74s300-8 420-2 600 4 1180 4v100H-940z', 'M-940 88C-600 76-200 86 60 82s260 6 420 2 700 0 1180 2v100H-940z'),
             ('M-940 76C-560 58-180 74 80 68s240-16 380-8 620 14 1200 12v100H-940z', 'M-940 88C-520 78-140 86 120 83s280 5 400 1 680 2 1140 2v100H-940z'),
             ('M-940 80C-640 70-300 60-60 70s220 10 380-2 300-12 460 2 500 6 820 6v100H-940z', 'M-940 88C-600 80-200 84 60 86s300-6 440-2 640 2 1160 2v100H-940z')][v]
    return P(forme[0], a) + P(forme[1], b)
def piana(a='#a9c88a', b='#8fbf6f', y=80):
    return P(f'M-940 {y}h2600v100H-940z', a) + P(f'M-940 {y + 5}h2600v100H-940z', b)
def mare(y=70, a='#3f9acb', b='#5fb0d8', onde=True):
    s = P(f'M-940 {y}h2600v{100 - y + 6}H-940z', a) + P(f'M-940 {y}h2600v6H-940z', b)
    if onde: s += S(f'M196 {y + 7}h26M262 {y + 11}h40M372 {y + 6}h30M452 {y + 12}h28M310 {y + 4}h18M-60 {y + 9}h40M640 {y + 8}h44M820 {y + 12}h30', '#cbe8f5', 1.3)
    return s
def monti(pt, f, neve=None, base=110, d=14):
    """Catena di monti: elenco di punti (x, y) da sinistra a destra. neve: indici delle cime innevate; d: quanto scende la neve."""
    s = P('M-940 ' + n(pt[0][1] + 6) + 'L' + ' '.join(f'{n(x)} {n(y)}' for x, y in pt) + f' 1660 {n(pt[-1][1] + 8)}v{base - 60}H-940z', f)
    for i in (neve or []):
        x, y = pt[i]; (xa, ya), (xb, yb) = pt[max(0, i - 1)], pt[min(len(pt) - 1, i + 1)]
        if xa == x or xb == x: continue
        ta, tb = min(1, d / abs(x - xa)), min(1, d / abs(xb - x))
        L, Rr = (x + (xa - x) * ta, y + (ya - y) * ta), (x + (xb - x) * tb, y + (yb - y) * tb)
        z = [(Rr[0] + (L[0] - Rr[0]) * k, Rr[1] + (L[1] - Rr[1]) * k + (2.6 if j % 2 == 0 else -2.2) * min(1, d / 14)) for j, k in enumerate((.22, .42, .62, .82))]
        s += P('M' + 'L'.join(f'{n(a)} {n(b)}' for a, b in [(x, y), Rr] + z + [L]) + 'z', '#fff')
    return s
def barca(x, y, s=1, scafo='#8c3b2a'):
    return T(x, y, s, f'<path d="M-11 0h22l-4 5H-7z" fill="{scafo}"/><path d="M0-1v-22l11 20z" fill="#fff"/><path d="M-1.500-1v-17l-8 15z" fill="#f2dfc0"/>')
def nave(x, y, s=1):
    return T(x, y, s, '<path d="M-26 0h52l-5 7h-42z" fill="#2d4b5f"/><path d="M-18 0v-6h32v6z" fill="#fff"/><path d="M-12-6v-5h20v5z" fill="#f3ead6"/><path d="M-2-11v-6h6v6z" fill="#d6453c"/>' + quadri(-15, -4.5, 7, 4, 2, 1.6, '#35596f'))
def ombrelloni(x, y, q, passo=28):
    col = ['#e2574c', '#f0a92e', '#2f86c6']
    return ''.join(S(f'M{n(x + i * passo)} {n(y + 10)}v-13', '#8a6a4a', 1.3) + P(f'M{n(x + i * passo - 9)} {n(y)}a9 7 0 0 1 18 0z', col[i % 3]) + P(f'M{n(x + i * passo - 3)} {n(y)}a3 7 0 0 1 6 0z', '#fff') for i in range(q))
def gabbiani(x=282, y=40):
    return S(f'M{x} {y}q4-4 7 0 3-4 7 0M{x + 26} {y - 8}q3-3 6 0 3-3 6 0', '#54646e', 1.4)
def fumo(x, y, s=1):
    return T(x, y, s, '<path d="M0 0q-6-6 0-11q-7-7 2-12q-3-8 7-9q10 1 6 9q8 5 0 12q5 6-2 11z" fill="#fff" opacity=".7"/>')

def scena(nome, *pezzi): return f'<g class="sc" id="sc-{nome}">' + ''.join(pezzi) + '</g>'
