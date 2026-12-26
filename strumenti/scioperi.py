#!/usr/bin/env python3
"""Legge dal sito del Ministero dei Trasporti gli scioperi che toccano Roma e il Lazio e aggiorna www/scioperi.json.
Uso: scioperi.py www/scioperi.json (se il sito non risponde resta il file di prima)"""
import datetime as dt, html, json, re, sys, urllib.request
F = sys.argv[1]; vecchi = json.load(open(F, encoding='utf8')); righe = []
pul = lambda x: re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', ' ', x))).strip(); iso = lambda d: '-'.join(reversed(d.split('/')))
try:
    for p in range(1, 12):
        s = urllib.request.urlopen(urllib.request.Request(f'https://scioperi.mit.gov.it/scioperi?page={p}', headers={'User-Agent': 'muoviamoci-in-coincidenza'}), timeout=60).read().decode('utf8')
        c = [v for v in ([pul(x) for x in re.findall(r'<td[^>]*>(.*?)</td>', r, re.S)] for r in re.findall(r'<tr[^>]*>(.*?)</tr>', s, re.S)) if len(v) >= 8 and re.match(r'\d\d/\d\d/\d{4}$', v[0])]
        if not c: break
        righe += c
except Exception as e: print('Scioperi non aggiornati:', e); sys.exit(0)
if not righe: print('Scioperi non aggiornati: tabella vuota'); sys.exit(0)
def frase(t): t = t.strip(' ;,-'); t = re.sub(r'^personale soc\. ', 'personale ', t.lower()); t = re.sub(r'\b(rfi|atac|tpl|fs|bis)\b', lambda m: m[0].upper(), t); t = re.sub(r'\b(roma|lazio|italia|trenitalia|cotral|astral|schiaffini|troiani)\b', lambda m: m[0].title(), t); t = re.sub(r"(attivit)a'", r'\1à', t).replace('( ', '(').replace(' )', ')'); return t[:1].upper() + t[1:]
oggi = dt.date.today().isoformat(); out, visti = [], set(); nota = {(x['dal'], x['chi']): x for x in vecchi['elenco']}
for dal, al, sind, sett, cat, mod, ril, *_ in righe:
    dal, al = iso(dal), iso(al); zona = re.search(r'\bROMA\b|\bLAZIO\b|\bATAC\b|COTRAL|ASTRAL|SCHIAFFINI|TROIANI|\bBIS\b|TRENITALIA DIREZIONE REGIONALE LAZIO', cat.upper()); naz = ril == 'Nazionale'
    if al < oggi or not (naz or zona): continue
    tipi = {'Ferroviario': ['treni'], 'Trasporto pubblico locale': ['bus'], 'Plurisettoriale': (['treni'] if 'FERROV' in (cat + mod).upper() else []) + (['bus'] if re.search(r'TPL|PUBBLICO LOCALE', (cat + mod).upper()) else []), 'Generale': ['treni', 'bus']}.get(sett, [])
    for chi in tipi:
        ore = mod
        if sett == 'Plurisettoriale':
            m = re.search(r'TPL(?: E MARITTIMO)?[: ]+(.*?)(?:;| - |$)', mod, re.I) if chi == 'bus' else re.search(r'(\d+ ORE.*?)(?:;| - |$)', mod, re.I); ore = m[1] if m else mod
        v = nota.get((dal, chi), {}); k = (dal, al, chi, cat)
        if k in visti: continue
        visti.add(k); out.append({'dal': dal, 'al': al, 'chi': chi, 'aziende': frase(cat), 'ore': frase(ore), 'stato': 'possibile' if chi == 'bus' and naz else 'previsto', **({'fasce': v['fasce']} if v.get('fasce') else {})})
json.dump({'letto': oggi, 'fonte': 'https://scioperi.mit.gov.it/scioperi', 'elenco': sorted(out, key=lambda x: (x['dal'], x['chi']))}, open(F, 'w', encoding='utf8'), ensure_ascii=False, indent=1); print(len(righe), 'scioperi letti,', len(out), 'riguardano Roma e Lazio')
