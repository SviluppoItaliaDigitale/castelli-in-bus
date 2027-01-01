#!/usr/bin/env python3
"""Mette insieme, per l'app e per chi guarda il lavoro della notte, lo stato delle fonti: stato.json.
- scaduti: zona per zona, le aziende di cui e' finito l'orario pubblicato, con l'ultimo giorno pubblicato; le loro linee restano
  con l'ultimo orario noto (proroga.py) e l'app lo dice a chi cerca un viaggio dopo quel giorno;
- futuri: zona per zona, le aziende che hanno pubblicato solo l'orario che parte piu' avanti, con il giorno da cui e' in vigore; le loro linee
  ci sono gia' adesso con quell'orario (proroga.py) e l'app lo dice a chi cerca un viaggio prima di quel giorno;
- tenute: le fonti che stanotte non sono arrivate e sono rimaste con la copia delle notti prima (scarica.py);
- nuove, da_valutare: le fonti trovate nei cataloghi (catalogo.py);
- avvisi: cose che gli script non sanno ancora trattare (corse a frequenza, coincidenze vietate) e fonti nostre sparite dall'elenco di Transitous;
  saltate: le zone che stanotte non sono riuscite;
- centri_tenuti: i centri principali rimasti con l'ultima posizione verificata, perche' la loro fermata stanotte non e' in nessun orario (fermate.py);
- degradato: le linee della metro di Roma senza orari validi, con i giorni, l'ultimo giorno nel file e quando il file e' arrivato (metro.py);
- in_verifica: le fonti fermate dal guardiano (guardia.py) perche' il file nuovo e' cambiato troppo o non e' valido.
Scrive anche fonti.json, l'elenco pubblico delle fonti degli orari locali con le condizioni d'uso dichiarate da chi le pubblica,
e il riassunto nella pagina del lavoro su GitHub. Uso: stato.py cartella_di_lavoro uscita.json"""
import glob, json, os, re, sys, time
D, U = sys.argv[1:3]
def leggi(f, vuoto):
    try: return json.load(open(f, encoding='utf8'))
    except Exception: return vuoto
scaduti = {}
for f in sorted(glob.glob(f'{D}/*.zip.scaduti.json')):
    m = re.search(r'(?:zona-(\w+)|unito)\.zip\.scaduti\.json$', f); v = leggi(f, {})
    if m and v and (m[1] is None or os.path.exists(f'{D}/zone/dati/{m[1]}-fermate.bin')): scaduti[m[1] or ''] = v
futuri = {}
for f in sorted(glob.glob(f'{D}/*.zip.futuri.json')):
    m = re.search(r'(?:zona-(\w+)|unito)\.zip\.futuri\.json$', f); v = leggi(f, {})
    if m and v and (m[1] is None or os.path.exists(f'{D}/zone/dati/{m[1]}-fermate.bin')): futuri[m[1] or ''] = v
tenute = leggi(f'{D}/tenute.json', {}); A = leggi(f'{D}/fonti-auto.json', {}); N = leggi(f'{D}/novita.json', {})
# fonti fermate dal guardiano (guardia.py): hanno la copia buona di prima ma non sono fonti «che non hanno risposto»
verifica = leggi(f'{D}/in-verifica.json', {}); tenute = {k: v for k, v in tenute.items() if k not in verifica}
# centri principali la cui fermata stanotte non c'era in nessun orario: vale l'ultima posizione verificata (fermate.py)
centri = leggi(f'{D}/centri-tenuti.json', {})
# linee della metro di Roma senza orari validi: il resto si pubblica lo stesso e lo stato e' «degradato» (metro.py)
metro = leggi(f'{D}/unito.zip.metro.json', {}); degradato = dict(metro=dict(linee=metro)) if metro else {}
avvisi = sorted({a for f in glob.glob(f'{D}/*.zip.avvisi.json') for a in leggi(f, [])})
# fonti nostre che Transitous non elenca piu' (catalogo.py): il suo archivio non si aggiorna piu', va trovato un altro indirizzo
avvisi += [f'Transitous non elenca più la fonte {x}: resta l\'ultima copia, serve un altro indirizzo (fonti.json, «indirizzi»)' for x in A.get('sparite') or []]
def elenco(f):
    try: return sorted(set(open(f, encoding='utf8').read().split()))
    except Exception: return []
saltate = elenco(f'{D}/zone-saltate.txt'); zone_tenute = elenco(f'{D}/zone-tenute.txt')
os.environ.setdefault('TZ', 'Europe/Rome'); time.tzset(); oggi = time.strftime('%Y-%m-%d')
S = dict(giorno=oggi, scaduti=scaduti, futuri=futuri, tenute=tenute, nuove=A.get('nuove') or [], da_valutare=A.get('da_valutare') or [], avvisi=avvisi, saltate=saltate, zone_tenute=zone_tenute, in_verifica=verifica, centri_tenuti=centri, degradato=degradato)
json.dump(S, open(U + '.tmp', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); os.replace(U + '.tmp', U)
# elenco pubblico delle fonti degli orari locali: nome, da dove arriva, condizioni d'uso dichiarate. Niente permessi inventati: dove non sono dichiarate lo si dice
try:
    import fonti as _fonti
    F = _fonti.leggi(); C = leggi(f'{D}/condizioni.json', {}); CN, CT = C.get('nap') or {}, C.get('transitous') or {}
    def voce(z, k):
        nome = F['nomi'].get(k) or re.sub(r'^(nap_auto_|nap_|bo_)', '', k).replace('-', ' ').replace('_', ' ')
        if k.startswith('nap_'):
            c = CN.get(str(F['nap'].get(k, ''))) or ['', '', '']
            return dict(z=z, n=nome, o='Punto di accesso nazionale', l=c[0] or 'non dichiarate', u='https://www.cciss.it/nap/mmtis/public/catalog/Asset')
        if k.startswith('bo_'): return dict(z=z, n=nome, o='BusOne', l='uso non commerciale, citando BusOne e la fonte originale', u='https://busone.app')
        if k in F['dirette']: return dict(z=z, n=nome, o='sito di chi pubblica', l='vedi il sito', u=F['dirette'][k])
        if k in (F.get('indirizzi') or {}):   # nome di Transitous, ma scaricata da chi la pubblica: origine e condizioni sono scritte in fonti.json
            i = F['indirizzi'][k]; return dict(z=z, n=nome, o=i.get('origine') or 'sito di chi pubblica', l=i.get('licenza') or 'vedi il sito', u=i.get('sito') or i['indirizzo'])
        c = CT.get(k) or ['', '']
        # molte fonti di Transitous sono preparate da BusOne, che le concede solo per usi non commerciali: lo dice il testo di attribuzione
        return dict(z=z, n=nome, o='Transitous', l=c[0] or ('uso non commerciale, citando BusOne e la fonte originale' if 'busone' in c[1].lower() else 'non dichiarata'), a=c[1], u='https://github.com/public-transport/transitous/blob/main/feeds/it.json')
    voci = [voce(z, k) for z, v in F['zone'].items() for k in v]
    if CN or CT:   # senza i cataloghi di stanotte resta l'elenco della notte prima
        Uf = os.path.join(os.path.dirname(U), 'fonti.json'); json.dump(dict(giorno=oggi, voci=voci), open(Uf + '.tmp', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); os.replace(Uf + '.tmp', Uf)
        # la stessa cosa in una pagina che si legge (solo testo e collegamenti, nessuno script): l'app la apre da «Fonti e licenze»
        import html as _h
        E = _h.escape; ZN = dict(no='Piemonte, Valle d’Aosta e Liguria', lo='Lombardia', ne='Trentino-Alto Adige e Veneto', fv='Friuli-Venezia Giulia', er='Emilia-Romagna', ce='Toscana e Marche', am='Abruzzo e Molise', su='Campania, Puglia, Basilicata e Calabria', si='Sicilia', sa='Sardegna')
        righe_f = ''.join(f'<tr><td>{E(ZN.get(v["z"], v["z"]))}</td><td>{E(v["n"])}</td><td><a href="{E(v["u"])}" rel="noopener">{E(v["o"])}</a></td><td>{E(v["l"])}{"<br><small>" + E(v["a"]) + "</small>" if v.get("a") else ""}</td></tr>' for v in sorted(voci, key=lambda v: (list(ZN).index(v['z']) if v['z'] in ZN else 99, v['n'].lower())) if str(v.get('u', '')).startswith('https://'))
        pag = f'''<!doctype html>
<html lang="it"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Italia mobilità: fonti degli orari locali</title>
<style>body{{font:16px/1.5 system-ui,sans-serif;margin:0 auto;max-width:900px;padding:16px;color:#1c1c1c;background:#fff}}h1{{font-size:22px}}table{{border-collapse:collapse;width:100%;font-size:14px}}td,th{{border-bottom:1px solid #ddd;padding:6px 8px;text-align:left;vertical-align:top;overflow-wrap:anywhere}}small{{color:#555}}@media(prefers-color-scheme:dark){{body{{background:#15171a;color:#eee}}td,th{{border-color:#333}}small{{color:#aaa}}a{{color:#8ab4f8}}}}</style></head><body>
<h1>Italia mobilità: fonti degli orari locali</h1>
<p>Elenco aggiornato da solo ogni notte, l’ultima volta il {oggi[8:10]}/{oggi[5:7]}/{oggi[:4]}: {len(voci)} fonti. Per ogni fonte: da dove arriva il file e le condizioni d’uso dichiarate da chi lo pubblica (non le decidiamo noi). L’app è gratuita e non commerciale. Lazio, treni, bus a lunga percorrenza e navi sono nella pagina Info dell’app, alla voce «Fonti e licenze».</p>
<p lang="en">Sources of local timetables, refreshed automatically every night. For each source: where the file comes from and the terms of use declared by its publisher.</p>
<table><thead><tr><th>Zona</th><th>Fonte</th><th>Da dove arriva</th><th>Condizioni dichiarate</th></tr></thead><tbody>{righe_f}</tbody></table>
</body></html>'''
        Uh = os.path.join(os.path.dirname(U), 'fonti.html'); open(Uh + '.tmp', 'w', encoding='utf8').write(pag); os.replace(Uh + '.tmp', Uh)
except Exception as e: print('elenco delle fonti non scritto:', str(e)[:200])
it = lambda g: f'{g[8:10]}/{g[5:7]}/{g[:4]}'; righe = ['## Orari: come è andata stanotte', '']
if saltate: righe.append(f'- **ZONE NON PREPARATE STANOTTE**: {", ".join(saltate)}. ' + (f'Resta la copia pubblicata la notte prima per: {", ".join(zone_tenute)}. ' if zone_tenute else '') + (f'Senza copia (lì l\'app ha solo treni e linee nazionali): {", ".join(z for z in saltate if z not in zone_tenute)}. ' if set(saltate) - set(zone_tenute) else '') + 'Il secondo giro della notte riprova.')
if metro: righe.append(f'- **STATO DEGRADATO, METRO DI ROMA**: orari non validi per ' + '; '.join(f'linea {l}: {len(v["giorni"])} giorni dal {it(v["giorni"][0])} (ultimo giorno nel file: {it(v["al"]) if v["al"] else "nessuno"}, file del {it(v["letto"])})' for l, v in sorted(metro.items())) + '. Il resto è pubblicato; le stazioni restano con «Orari non garantiti» e senza corse. Torna tutto da solo quando Roma pubblica gli orari.')
if avvisi: righe += ['- **Da guardare**: ' + '; '.join(avvisi[:20])]
if verifica: righe += [f'- **Fonti in verifica (fermate dal guardiano, resta la copia buona)**: {len(verifica)}'] + [f'  - {k}: {v[1]}, dal {v[0]}, notte {v[2]}' for k, v in sorted(verifica.items())]
if centri: righe.append(f'- **Centri principali con l\'ultima posizione verificata** (la loro fermata stanotte non è in nessun orario): {len(centri)}: ' + ', '.join(f'{n} ({c["ente"]}, {c["codice"]}, verificata il {it(c["verificata"])})' for n, c in sorted(centri.items())))
n = sum(len(v) for v in scaduti.values())
righe.append(f'- **Orari finiti, tenuti online con l\'ultimo orario noto**: {n} aziende' + (':' if n else ''))
for z, v in scaduti.items(): righe += [f'  - {z or "Lazio e nazionali"}: ' + ', '.join(f'{a.replace("|", " UdR ")} (fino al {it(g)})' for a, g in sorted(v.items(), key=lambda x: x[1])[:40])]
# orari che partono piu' avanti: ogni notte il file si riscarica dalla fonte, e appena l'azienda pubblica l'orario di questi giorni quello prende il suo posto
nf = sum(len(v) for v in futuri.values())
righe.append(f'- **Orari che partono più avanti, usati già adesso con l\'avviso** (riscaricati ogni notte dalla fonte): {nf} aziende' + (':' if nf else ''))
for z, v in futuri.items(): righe += [f'  - {z or "Lazio e nazionali"}: ' + ', '.join(f'{a.replace("|", " UdR ")} (in vigore dal {it(g)})' for a, g in sorted(v.items(), key=lambda x: x[1])[:40])]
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
