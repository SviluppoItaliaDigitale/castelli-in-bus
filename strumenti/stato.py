#!/usr/bin/env python3
"""Mette insieme, per l'app e per chi guarda il lavoro della notte, lo stato delle fonti: stato.json.
- scaduti: zona per zona, le aziende di cui e' finito l'orario pubblicato, con l'ultimo giorno pubblicato; le loro linee restano
  con l'ultimo orario noto (proroga.py) e l'app lo dice a chi cerca un viaggio dopo quel giorno;
- tenute: le fonti che stanotte non sono arrivate e sono rimaste con la copia delle notti prima (scarica.py);
- nuove, da_valutare: le fonti trovate nei cataloghi (catalogo.py).
Scrive anche il riassunto nella pagina del lavoro su GitHub. Uso: stato.py cartella_di_lavoro uscita.json"""
import glob, json, os, re, sys, time
D, U = sys.argv[1:3]
def leggi(f, vuoto):
    try: return json.load(open(f, encoding='utf8'))
    except Exception: return vuoto
scaduti = {}
for f in sorted(glob.glob(f'{D}/*.zip.scaduti.json')):
    m = re.search(r'(?:zona-(\w+)|unito)\.zip\.scaduti\.json$', f); v = leggi(f, {})
    if m and v and (m[1] is None or os.path.exists(f'{D}/zone/dati/{m[1]}-fermate.bin')): scaduti[m[1] or ''] = v
tenute = leggi(f'{D}/tenute.json', {}); A = leggi(f'{D}/fonti-auto.json', {}); N = leggi(f'{D}/novita.json', {})
os.environ.setdefault('TZ', 'Europe/Rome'); time.tzset(); oggi = time.strftime('%Y-%m-%d')
S = dict(giorno=oggi, scaduti=scaduti, tenute=tenute, nuove=A.get('nuove') or [], da_valutare=A.get('da_valutare') or [])
json.dump(S, open(U + '.tmp', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); os.replace(U + '.tmp', U)
it = lambda g: f'{g[8:10]}/{g[5:7]}/{g[:4]}'; righe = ['## Orari: come è andata stanotte', '']
n = sum(len(v) for v in scaduti.values())
righe.append(f'- **Orari finiti, tenuti online con l\'ultimo orario noto**: {n} aziende' + (':' if n else ''))
for z, v in scaduti.items(): righe += [f'  - {z or "Lazio e nazionali"}: ' + ', '.join(f'{a.replace("|", " UdR ")} (fino al {it(g)})' for a, g in sorted(v.items(), key=lambda x: x[1])[:40])]
righe.append(f'- **Fonti non arrivate, rimaste con la copia delle notti prima**: {len(tenute)}' + (': ' + ', '.join(f'{k} (copia del {it(q[0])}: {q[1]})' for k, q in list(tenute.items())[:40]) if tenute else ''))
righe.append(f'- **Fonti nuove aggiunte da sole**: {len(S["nuove"])}' + (': ' + ', '.join(f'{x["nome"]} ({x["origine"]}, {x.get("regione", "")})' for x in S['nuove']) if S['nuove'] else ''))
if S['da_valutare']: righe.append(f'- **Fonti nuove da valutare a mano** (licenza non scritta o zona non riconosciuta): ' + ', '.join(f'{x["nome"]} ({x["origine"]})' for x in S['da_valutare'][:40]))
if A.get('numeri'): righe.append('- Numeri cambiati nel catalogo nazionale: ' + ', '.join(A['numeri']))
T = dict(a='azienda nuova', n='linee nuove', r='linee tornate', s='linee senza corse da tre settimane', c='percorsi cambiati'); di_oggi = [x for x in N.get('voci') or [] if x.get('g') == oggi]
righe.append(f'- **Novità sui percorsi trovate stanotte**: {len(di_oggi)} voci' + (':' if di_oggi else ''))
for x in di_oggi[:60]: righe.append(f'  - {x["z"] or "Lazio"} · {x["a"]}: {x["n"]} {T.get(x["t"], x["t"])}' + (' (' + ', '.join(l if isinstance(l, str) else l['n'] for l in x['l'][:12]) + ')' if x.get('l') else ''))
testo = '\n'.join(righe); print(testo)
if os.environ.get('GITHUB_STEP_SUMMARY'):
    with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf8') as f: f.write(testo + '\n')
