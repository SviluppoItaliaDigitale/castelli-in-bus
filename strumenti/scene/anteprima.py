# Anteprima delle scene: una pagina con tante copie del disegno in alto dell'app, ognuna con una scena accesa, e la sua foto.
# Scritto da Claude il 27/12/2026. Serve Playwright con Chromium (licenza Apache 2.0), solo per le anteprime: per generare scene.js non serve.
# Uso: python3 strumenti/scene/anteprima.py foto.png [--notte] [--largo 360] [--colonne 3] [--scala 2] scena1 scena2 ...   (senza nomi: tutte le scene d'Italia)
import sys, re, tempfile, pathlib
CARTELLA = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(CARTELLA))
PAGINA = CARTELLA.parent.parent / 'www' / 'index.html'

def parti():
    """Dalla pagina dell'app: lo stile, il disegno prima e dopo le scene, e le scene del Lazio (una per riga)."""
    h = PAGINA.read_text(encoding='utf8'); stile = re.sub(r'@font-face\{[^}]*\}', '', '\n'.join(re.findall(r'<style>(.*?)</style>', h, re.S)))
    i = h.index('<div class="scena">'); righe = h[i:h.index('</svg>', i) + 6].split('\n')
    quali = [n for n, r in enumerate(righe) if r.startswith('<g class="sc')]; assert quali, 'nella pagina non trovo le scene'
    lazio = {re.match(r'<g class="sc[^"]*" id="sc-([a-z]+)"', righe[n])[1]: re.sub(r'^<g class="sc[^"]*"', '<g class="sc"', righe[n]) for n in quali}
    return stile, '\n'.join(righe[:quali[0]]).replace('<div class="scena">', '', 1), '\n'.join(righe[quali[-1] + 1:]), lazio

def pagina(nomi, scene, notte=False, largo=360, colonne=3):
    stile, prima, dopo, lazio = parti(); scene = {**lazio, **scene}; celle = []
    for k in nomi:
        g = scene[k].replace('class="sc"', 'class="sc on"', 1)
        celle.append(f'<div class="cella" style="width:{largo}px"><div class="scena{" notte" if notte else ""}" style="margin:0">{prima}{g}{dopo}</div><p class="nome">{k}</p></div>')
    js = """
const FIN = ['#5b4438', '#6d5a45', '#6d4b36', '#35596f', '#4d4238', '#2c4a5e', '#7d5a3c'];
document.querySelectorAll('.scena.notte').forEach(s => { const g = s.querySelector('.sc.on').cloneNode(true); g.removeAttribute('id'); g.removeAttribute('class');
  g.querySelectorAll('*').forEach(e => { if (e.tagName === 'g') return; if (FIN.includes(e.getAttribute('fill'))) e.setAttribute('fill', '#ffd76e'); else e.remove(); }); s.querySelector('#luci').replaceChildren(g); });
"""
    return (f'<!doctype html><meta charset="utf-8"><style>{stile}</style><style>body{{margin:0!important;padding:0!important;background:#fff!important;max-width:none!important}}'
            f'.griglia{{display:grid;grid-template-columns:repeat({colonne},{largo}px);gap:4px 8px;padding:6px}}.cella{{overflow:hidden}}.nome{{margin:0;font:600 12px system-ui,sans-serif;color:#333;text-align:center}}</style>'
            f'<div class="griglia">{"".join(celle)}</div><script>{js}</script>')

def foto(uscita, html, largo=360, colonne=3, scala=2, jpeg=False):
    from playwright.sync_api import sync_playwright
    with tempfile.TemporaryDirectory() as t:
        f = pathlib.Path(t) / 'anteprima.html'; f.write_text(html, encoding='utf8')
        with sync_playwright() as p:
            b = p.chromium.launch(); g = b.new_page(viewport={'width': colonne * (largo + 8) + 12, 'height': 900}, device_scale_factor=scala)   # alto 900: sotto i 500 la pagina si rimpicciolisce come sui telefoni di traverso
            er = []; g.on('pageerror', lambda e: er.append(str(e)[:200])); g.on('console', lambda m: m.type == 'error' and er.append(m.text[:200]))
            g.goto(f.as_uri()); g.wait_for_timeout(1500); g.screenshot(path=uscita, full_page=True, **({'type': 'jpeg', 'quality': 86} if jpeg else {})); b.close()
    return er

if __name__ == '__main__':
    a = sys.argv[1:]; uscita = a.pop(0); opz = {'notte': False, 'largo': 360, 'colonne': 3, 'scala': 2}
    while a and a[0].startswith('--'):
        k = a.pop(0)[2:]
        if k == 'notte': opz['notte'] = True
        else: opz[k] = float(a.pop(0)) if k == 'scala' else int(a.pop(0))
    import disegni
    nomi = a or list(disegni.SCENE)
    er = foto(uscita, pagina(nomi, disegni.SCENE, opz['notte'], opz['largo'], opz['colonne']), opz['largo'], opz['colonne'], opz['scala'])
    print(len(nomi), 'scene, errori:', er)
