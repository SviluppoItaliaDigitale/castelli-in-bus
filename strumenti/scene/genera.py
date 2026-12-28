# Scrive www/scene.js dell'app a partire dai disegni (disegni.py) e dai luoghi (dove.py), controllando che dentro le scene ci siano solo forme.
# Scritto da Claude il 27/12/2026. Basta Python 3. Uso: python3 strumenti/scene/genera.py [file di uscita]
import sys, re, json, pathlib
CARTELLA = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(CARTELLA))
import disegni
from dove import DOVE, ZONA, GIRO, LAZIO, QUI, METEO_ALTRI

TAG = {'path', 'g', 'ellipse', 'circle', 'rect'}
ATTR = {'d', 'fill', 'stroke', 'stroke-width', 'stroke-linecap', 'stroke-linejoin', 'stroke-dasharray', 'opacity', 'transform', 'cx', 'cy', 'r', 'rx', 'ry', 'x', 'y', 'width', 'height', 'fill-rule'}

def corto(s):
    """Toglie gli zeri inutili dai numeri (2.500 -> 2.5, 3.0 -> 3): il disegno non cambia."""
    s = re.sub(r'(\.\d*?[1-9])0+(?![\d])', r'\1', s)
    return re.sub(r'\.0+(?![\d])', '', s)

def numeri(s):
    return [float(x) for x in re.findall(r'-?\d*\.?\d+', re.sub(r'#[0-9a-fA-F]{3,8}', '', s))]

def controlla(k, s):
    """Dentro una scena ci sono solo forme: niente script, collegamenti, immagini, stili o gestori di eventi."""
    assert "'" not in s and '\\' not in s and '\n' not in s and '`' not in s and '${' not in s, k
    for t in re.findall(r'<\s*/?\s*([A-Za-z][\w:-]*)', s): assert t in TAG, (k, t)
    for corpo in re.findall(r'<[A-Za-z][^>]*>', s):
        for a in re.findall(r'\s([A-Za-z_:][\w:.-]*)\s*=', corpo): assert a in ATTR, (k, a)
    assert not re.search(r'url\(|href|javascript:|<!--|<!\[|&', s, re.I), k
    assert s.count('<g') == s.count('</g>'), k

def main(uscita):
    righe, tot = [], 0
    for k, v in disegni.SCENE.items():
        m = re.fullmatch(r'<g class="sc" id="sc-%s">(.*)</g>' % re.escape(k), v, re.S); assert m, k
        assert re.fullmatch(r'[a-z]+', k), k
        c = corto(m.group(1)); a, b = numeri(m.group(1)), numeri(c)
        assert len(a) == len(b) and all(abs(x - y) < 1e-9 for x, y in zip(a, b)), k
        controlla(k, c); righe.append(f"{k}: '{c}'"); tot += len(c)
    nomi = set(disegni.SCENE)
    assert {d[0] for d in DOVE} - {''} <= nomi and all(set(l) <= nomi for l in ZONA.values()) and set(GIRO) <= nomi | set(LAZIO) and not nomi & set(LAZIO)
    assert set(QUI) == nomi and all(re.fullmatch(r"[A-Za-zÀ-ÿ' ]{2,24}", x[0]) and 35 < x[1] < 48 and 6 < x[2] < 19 for x in list(QUI.values()) + [tuple(y) for y in METEO_ALTRI])
    assert len({x[0] for x in list(QUI.values()) + [tuple(y) for y in METEO_ALTRI]}) == len(QUI) + len(METEO_ALTRI)
    dove = '[' + ','.join(f"['{s}',{la:g},{lo:g}]" for s, la, lo in DOVE) + ']'
    testo = f"""// Italia mobilità – le scene d'Italia per il disegno in alto: {len(righe)} disegni originali, fatti apposta per quest'app (non sono copie di immagini di altri).
// In fondo ci sono i luoghi delle scene e quelli chiesti al meteo.
// File generato da strumenti/scene/genera.py: per cambiare una scena si corregge il disegno e si rigenera, non si ritocca qui a mano.
// Dentro ci sono solo forme (tracciati, cerchi, gruppi): niente script, collegamenti o immagini. Le finestre hanno i colori che di notte l'app accende (FINESTRE in app.js).
const SCENE_IT = {{
{chr(10).join(r + ',' for r in righe)}
}};
// Dove vale ogni scena: [scena, latitudine, longitudine] di città e paesi. Vince il luogo più vicino; '' vuol dire Lazio, dove decide la regola che l'app aveva già (luogoScena in app.js).
const SCENE_DOVE = {dove};
// Le scene delle zone della scheda Linee e il giro d'Italia che scorre ad app vuota, da nord a sud come un viaggio.
const SCENE_ZONA = {json.dumps(ZONA, separators=(',', ':')).replace('"', "'")};
const SCENE_GIRO = {json.dumps(GIRO, separators=(',', ':')).replace('"', "'")};
// Meteo. Il luogo di ogni scena: [latitudine, longitudine], cioè il punto di cui la scena mostra il tempo.
const SCENE_QUI = {json.dumps({k: [v[1], v[2]] for k, v in QUI.items()}, separators=(',', ':'))};
// I luoghi chiesti al meteo fuori dal Lazio: [latitudine, longitudine, nome]. Prima quelli delle scene, poi gli altri che servono perché quasi ogni fermata ne abbia uno entro 45 km.
// L'elenco è uguale per tutti: chi dà il meteo non sa dove sei né dove vai. I 12 luoghi del Lazio stanno in app.js.
const SCENE_METEO = {json.dumps([[v[1], v[2], v[0]] for v in list(QUI.values()) + [tuple(x) for x in METEO_ALTRI]], ensure_ascii=False, separators=(',', ':'))};
"""
    open(uscita, 'w', encoding='utf8').write(testo)
    print(len(righe), 'scene,', tot, 'caratteri di disegno,', len(DOVE), 'luoghi,', len(QUI) + len(METEO_ALTRI), 'luoghi del meteo, file di', len(testo.encode('utf8')), 'byte')

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else str(CARTELLA.parent.parent / 'www' / 'scene.js'))
