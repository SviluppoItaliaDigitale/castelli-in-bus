# Disegna l'icona dell'app (un autobus blu e verde con la sua ombra, su fondo blu notte, e il tricolore alla base) e ne ricava tutte le misure: Android, schermata di avvio, browser, iPhone e Google Play.
# Scritto da Claude il 28/12/2026 per quest'app, senza codice di altri. Il disegno è originale. Servono Python 3 e rsvg-convert (pacchetto librsvg2-bin), che trasforma i disegni in immagini.
# Uso: python3 strumenti/icone/genera.py   (riscrive www/icona*, android/res/ e android/grafica/; non tocca altro)
import math, pathlib, subprocess, sys, tempfile
RADICE = pathlib.Path(__file__).resolve().parent.parent.parent
WWW, RES, GRAFICA = RADICE / 'www', RADICE / 'android' / 'res', RADICE / 'android' / 'grafica'

# I colori. Ogni coppia è una sfumatura dall'alto in basso.
NOTTE = ('#1b3f73', '#0e2443')                    # il fondo
BLU, VERDE = ('#3f8ef0', '#2a6fd0'), ('#34b862', '#249a4d')   # la parte alta e la parte bassa dell'autobus
VETRO, FILO, GOMMA, MOZZO, FARO = ('#f2f8ff', '#cfe4fb'), '#ffffff', '#172231', '#e8eef5', '#ffe58a'
BANDIERA = ('#008c45', '#f4f5f0', '#cd212a')      # verde, bianco e rosso
AVVIO = '#173a6a'                                 # il fondo della schermata di avvio: lo stesso blu dell'intestazione dell'app (--testa in www/index.html)

# L'autobus, su un foglio di 108 x 108 (la misura delle icone adattive di Android). Guarda a destra: il davanti è più tondo.
CASSA = 'M30 34h43a12 12 0 0 1 12 12v19a5 5 0 0 1 -5 5h-53a5 5 0 0 1 -5 -5v-23a8 8 0 0 1 8 -8z'
ANGOLI = [(30, 42, 8), (73, 46, 12), (27, 65, 5), (80, 65, 5)]   # centro e raggio dei quattro angoli della cassa (servono al controllo qui sotto)
FASCIA, FILO_Y, FILO_H = 55, 53.6, 1.6            # da FASCIA in giù la cassa è verde; subito sopra passa un filo bianco
VETRI = [(28, 39, 10.5, 10.5), (41, 39, 10.5, 10.5), (54, 39, 10.5, 10.5)]
PARABREZZA = 'M67.5 39h6.5a6.5 6.5 0 0 1 6.5 6.5v4h-13z'
RUOTE, R_RUOTA, R_MOZZO, R_PASSARUOTA = [(37, 70), (71, 70)], 6.4, 2.5, 8.1
CENTRO = (53.5, 56.6)                             # il centro dell'autobus con la sua ombra

def _sfumatura(nome, coppia): return f'<linearGradient id="{nome}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{coppia[0]}"/><stop offset="1" stop-color="{coppia[1]}"/></linearGradient>'

def autobus():
    """L'autobus a colori."""
    s = f'<defs>{_sfumatura("blu", BLU)}{_sfumatura("verde", VERDE)}{_sfumatura("vetro", VETRO)}<clipPath id="cassa"><path d="{CASSA}"/></clipPath></defs>'
    s += f'<g clip-path="url(#cassa)"><rect x="20" y="32" width="68" height="{FASCIA - 32}" fill="url(#blu)"/><rect x="20" y="{FASCIA}" width="68" height="{72 - FASCIA}" fill="url(#verde)"/><rect x="20" y="{FILO_Y}" width="68" height="{FILO_H}" fill="{FILO}"/></g>'
    s += ''.join(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="1.8" fill="url(#vetro)"/>' for x, y, w, h in VETRI) + f'<path d="{PARABREZZA}" fill="url(#vetro)"/>'
    s += f'<rect x="81" y="59.5" width="3" height="3.2" rx="1.2" fill="{FARO}"/>'
    return s + ''.join(f'<circle cx="{x}" cy="{y}" r="{R_RUOTA}" fill="{GOMMA}"/><circle cx="{x}" cy="{y}" r="{R_MOZZO}" fill="{MOZZO}"/>' for x, y in RUOTE)

def ombra():
    """L'ombra per terra, sotto le ruote: un ovale scuro e sfocato."""
    return '<defs><filter id="sfoca" x="-20%" y="-200%" width="140%" height="500%"><feGaussianBlur stdDeviation="1.5"/></filter></defs><ellipse cx="54" cy="77.6" rx="27" ry="2.4" fill="#000" opacity=".34" filter="url(#sfoca)"/>'

def sagoma():
    """L'autobus in una tinta sola, per le icone «a tema» di Android 13 e successivi: conta solo dove c'è colore. Vetri, filo e mozzi sono buchi; attorno alle ruote c'è uno stacco, se no si confondono con la cassa. Niente ombra e niente tricolore: una tinta sola non li può mostrare."""
    m = f'<rect width="108" height="108" fill="#000"/><path d="{CASSA}" fill="#fff"/><rect x="20" y="{FILO_Y}" width="68" height="{FILO_H}" fill="#000"/>'
    m += ''.join(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="1.8" fill="#000"/>' for x, y, w, h in VETRI) + f'<path d="{PARABREZZA}" fill="#000"/>'
    m += ''.join(f'<circle cx="{x}" cy="{y}" r="{R_PASSARUOTA}" fill="#000"/><circle cx="{x}" cy="{y}" r="{R_RUOTA}" fill="#fff"/><circle cx="{x}" cy="{y}" r="{R_MOZZO}" fill="#000"/>' for x, y in RUOTE)
    return f'<defs><mask id="buchi" maskUnits="userSpaceOnUse" x="0" y="0" width="108" height="108">{m}</mask></defs><rect width="108" height="108" fill="#fff" mask="url(#buchi)"/>'

def fondo(): return f'<defs>{_sfumatura("notte", NOTTE)}</defs><rect width="108" height="108" fill="url(#notte)"/>'

def tricolore(x0, x1, y, h, ai_bordi=False):
    """La striscia con i tre colori, in tre parti uguali fra x0 e x1. Con ai_bordi il verde e il rosso proseguono fino ai lati del foglio: se il telefono sposta un po' lo sfondo non si vede dove finiscono."""
    w = (x1 - x0) / 3; a, b = (0, 108) if ai_bordi else (x0, x1)
    s = f'<rect x="{a}" y="{y}" width="{x0 + w + .2 - a}" height="{h}" fill="{BANDIERA[0]}"/><rect x="{x0 + w}" y="{y}" width="{w + .2}" height="{h}" fill="{BANDIERA[1]}"/><rect x="{x0 + 2 * w}" y="{y}" width="{b - x0 - 2 * w}" height="{h}" fill="{BANDIERA[2]}"/>'
    # un filo d'ombra in cima alla striscia, come se il fondo blu le stesse sopra
    return s + f'<defs><linearGradient id="bordo" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity=".22"/><stop offset="1" stop-color="#000" stop-opacity="0"/></linearGradient></defs><rect x="{a}" y="{y}" width="{b - a}" height="2.2" fill="url(#bordo)"/>'

def nastro(x0, x1, y, h):
    """Un nastrino tricolore con le punte tonde, per la schermata di avvio."""
    w = (x1 - x0) / 3
    return f'<defs><clipPath id="nastro"><rect x="{x0}" y="{y}" width="{x1 - x0}" height="{h}" rx="{h / 2}"/></clipPath></defs><g clip-path="url(#nastro)">' + ''.join(f'<rect x="{x0 + i * w}" y="{y}" width="{w + .2}" height="{h}" fill="{c}"/>' for i, c in enumerate(BANDIERA)) + '</g>'

def sposta(dentro, cx, cy, scala): return f'<g transform="translate({cx} {cy}) scale({scala}) translate({-CENTRO[0]} {-CENTRO[1]})">{dentro}</g>'

def svg(dentro, vista='0 0 108 108'): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vista}">{dentro}</svg>\n'

# Dove sta l'autobus nelle varie icone: (centro x, centro y, scala).
ADATTIVA = (54, 56, .93)        # icone adattive di Android e schermata di avvio
PIENA = (54, 57.5, .95)         # icona quadrata: il foglio è il quadrato centrale di 80
RITAGLIO = '14 14 80 80'

def lontano(dove):
    """Quanto dista dal centro del foglio il punto più lontano dell'autobus (cassa e ruote)."""
    cx, cy, k = dove
    return max(math.hypot(cx + k * (x - CENTRO[0]) - 54, cy + k * (y - CENTRO[1]) - 54) + k * r for x, y, r in ANGOLI + [(x, y, R_RUOTA) for x, y in RUOTE])

# Android taglia le icone adattive con la forma che vuole (cerchio, quadrato tondo, goccia): resta sempre intero solo un cerchio di raggio 33 al centro.
assert lontano(ADATTIVA) <= 33, f'l\'autobus esce dal cerchio sicuro delle icone adattive: {lontano(ADATTIVA):.2f} > 33'

def strato_dietro(): return svg(fondo() + tricolore(18, 90, 82, 26, True))                       # Android: sfondo dell'icona adattiva (il telefono ne mostra il quadrato centrale di 72)
def strato_davanti(): return svg(sposta(ombra() + autobus(), *ADATTIVA))                         # Android: l'autobus, sopra lo sfondo
def monocromo(): return svg(sposta(sagoma(), *ADATTIVA))                                         # Android 13+: icona a tema
def quadrata(raggio):                                                                            # browser, vecchi Android, Google Play, iPhone
    return svg(f'<defs><clipPath id="angoli"><rect x="14" y="14" width="80" height="80" rx="{raggio}"/></clipPath></defs><g clip-path="url(#angoli)">{fondo()}{tricolore(14, 94, 84, 10)}{sposta(ombra() + autobus(), *PIENA)}</g>', RITAGLIO)
def tonda():                                                                                     # vecchi Android con icone tonde: la stessa icona adattiva, già tagliata a cerchio
    return svg(f'<defs><clipPath id="angoli"><circle cx="54" cy="54" r="36"/></clipPath></defs><g clip-path="url(#angoli)">{fondo()}{tricolore(18, 90, 82, 26, True)}{sposta(ombra() + autobus(), *ADATTIVA)}</g>', '18 18 72 72')
def avvio(): return svg(sposta(ombra() + autobus(), *ADATTIVA) + nastro(40, 68, 82.8, 2.4))      # schermata di avvio: autobus e nastrino stanno nel cerchio centrale (due terzi del foglio), il resto Android lo taglia

DENSITA = {'mdpi': 1, 'hdpi': 1.5, 'xhdpi': 2, 'xxhdpi': 3, 'xxxhdpi': 4}
XML_ADATTIVA = '<?xml version="1.0" encoding="utf-8"?>\n<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n    <background android:drawable="@mipmap/ic_launcher_background"/>\n    <foreground android:drawable="@mipmap/ic_launcher_foreground"/>\n    <monochrome android:drawable="@mipmap/ic_launcher_monochrome"/>\n</adaptive-icon>\n'
XML_COLORE = f'<?xml version="1.0" encoding="utf-8"?>\n<!-- Il blu della schermata di avvio (lo sfondo dell\'icona è un\'immagine: mipmap/ic_launcher_background). -->\n<resources>\n    <color name="ic_launcher_background">{AVVIO.upper()}</color>\n</resources>\n'
XML_AVVIO = '<?xml version="1.0" encoding="utf-8"?>\n<!-- Schermata di avvio: fondo blu e autobus al centro, senza stirarlo. -->\n<layer-list xmlns:android="http://schemas.android.com/apk/res/android">\n    <item android:drawable="@color/ic_launcher_background"/>\n    <item>\n        <bitmap android:gravity="center" android:src="@drawable/splash_icona"/>\n    </item>\n</layer-list>\n'
XML_STILI = '''<?xml version="1.0" encoding="utf-8"?>
<resources>

    <!-- Base application theme. -->
    <style name="AppTheme" parent="Theme.AppCompat.Light.DarkActionBar">
        <!-- Customize your theme here. -->
        <item name="colorPrimary">@color/colorPrimary</item>
        <item name="colorPrimaryDark">@color/colorPrimaryDark</item>
        <item name="colorAccent">@color/colorAccent</item>
    </style>

    <style name="AppTheme.NoActionBar" parent="Theme.AppCompat.DayNight.NoActionBar">
        <item name="windowActionBar">false</item>
        <item name="windowNoTitle">true</item>
        <item name="android:background">@null</item>
    </style>

    <!-- Avvio: fondo blu e autobus, uguali su tutte le versioni di Android (senza queste due righe Android 12 e successivi mostrano un'icona generica). -->
    <style name="AppTheme.NoActionBarLaunch" parent="Theme.SplashScreen">
        <item name="windowSplashScreenBackground">@color/ic_launcher_background</item>
        <item name="windowSplashScreenAnimatedIcon">@drawable/splash_icona</item>
        <item name="android:background">@drawable/splash</item>
    </style>
</resources>
'''

def png(testo, lato, dove):
    dove.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile('w', suffix='.svg', delete=False, encoding='utf8') as f: f.write(testo)
    try: subprocess.run(['rsvg-convert', '-w', str(lato), '-h', str(lato), f.name, '-o', str(dove)], check=True)
    finally: pathlib.Path(f.name).unlink()

def scrivi(dove, testo): dove.parent.mkdir(parents=True, exist_ok=True); dove.write_text(testo, encoding='utf8')

def main():
    try: subprocess.run(['rsvg-convert', '--version'], check=True, capture_output=True)
    except Exception: sys.exit('Manca rsvg-convert (pacchetto librsvg2-bin): serve per trasformare i disegni in immagini.')
    # browser e iPhone (copia online)
    scrivi(WWW / 'icona.svg', quadrata(14.4).replace('<svg ', '<svg role="img" aria-label="Italia mobilità" ', 1))
    png(quadrata(14.4), 192, WWW / 'icona-192.png')          # browser che non leggono l'icona disegnata
    png(quadrata(0), 180, WWW / 'icona-180.png')             # iPhone e iPad («Aggiungi a Home»): piena, gli angoli li arrotonda il telefono
    # Android
    for nome, k in DENSITA.items():
        png(strato_dietro(), round(108 * k), RES / f'mipmap-{nome}' / 'ic_launcher_background.png')
        png(strato_davanti(), round(108 * k), RES / f'mipmap-{nome}' / 'ic_launcher_foreground.png')
        png(monocromo(), round(108 * k), RES / f'mipmap-{nome}' / 'ic_launcher_monochrome.png')
        png(quadrata(14.4), round(48 * k), RES / f'mipmap-{nome}' / 'ic_launcher.png')
        png(tonda(), round(48 * k), RES / f'mipmap-{nome}' / 'ic_launcher_round.png')
        png(avvio(), round(288 * k), RES / f'drawable-{nome}' / 'splash_icona.png')
    for n in ('ic_launcher.xml', 'ic_launcher_round.xml'): scrivi(RES / 'mipmap-anydpi-v26' / n, XML_ADATTIVA)
    scrivi(RES / 'values' / 'ic_launcher_background.xml', XML_COLORE); scrivi(RES / 'drawable' / 'splash.xml', XML_AVVIO); scrivi(RES / 'values' / 'styles.xml', XML_STILI)
    # Google Play: icona della scheda (512, piena: gli angoli li arrotonda Google)
    png(quadrata(0), 512, GRAFICA / 'icona-512.png')
    print('fatto:', len(list(RES.rglob('*.*'))), 'file in android/res,', len(list(WWW.glob('icona*'))), 'in www, 1 in android/grafica; punto più lontano dell\'autobus nelle icone adattive:', round(lontano(ADATTIVA), 2), 'su 33')

if __name__ == '__main__': main()
