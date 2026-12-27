#!/usr/bin/env python3
"""Legge dal sito del Ministero dei Trasporti gli scioperi nazionali, quelli di Roma e del Lazio e quelli delle aziende
di altre città che l'app conosce, e aggiorna www/scioperi.json. Gli scioperi di altre città («fuori») compaiono solo nei percorsi
che usano quell'azienda; quelli solo di Roma e del Lazio («lazio») solo nei percorsi che passano dal Lazio. Uso: scioperi.py www/scioperi.json (se il sito non risponde resta il file di prima)"""
import datetime as dt, html, json, re, sys, urllib.request
F = sys.argv[1]; vecchi = json.load(open(F, encoding='utf8')); righe = []
# testo semplice: via i tag, poi le entita' (&lt; diventa <), poi di nuovo i tag e ogni parentesi angolare rimasta: nel file non entra mai HTML
pul = lambda x: re.sub(r'\s+', ' ', re.sub(r'[<>]', ' ', re.sub('<[^>]+>', ' ', html.unescape(re.sub('<[^>]+>', ' ', x))))).strip(); iso = lambda d: '-'.join(reversed(d.split('/')))
try:
    for p in range(1, 12):
        s = urllib.request.urlopen(urllib.request.Request(f'https://scioperi.mit.gov.it/scioperi?page={p}', headers={'User-Agent': 'italia-mobilita'}), timeout=60).read().decode('utf8')
        c = [v for v in ([pul(x) for x in re.findall(r'<td[^>]*>(.*?)</td>', r, re.S)] for r in re.findall(r'<tr[^>]*>(.*?)</tr>', s, re.S)) if len(v) >= 8 and re.match(r'\d\d/\d\d/\d{4}$', v[0])]
        if not c: break
        righe += c
except Exception as e: print('Scioperi non aggiornati:', e); sys.exit(0)
if not righe: print('Scioperi non aggiornati: tabella vuota'); sys.exit(0)
def frase(t): t = t.strip(' ;,-'); t = re.sub(r'^personale soc\. ', 'personale ', t.lower()); t = re.sub(r'\b(rfi|atac|tpl|fs|bis|amt|anm|eav|arst|amat|gest|atm|gtt|tper|actv|atv|amtab|amts|ctm|tep|stp|sgm|atp|aspo|tft|fce|sasa|seta|asf|fvg|fal|sita|amet|ataf|svap|apt|saf)\b', lambda m: m[0].upper(), t); t = re.sub(r'\b(roma|lazio|italia|trenitalia|cotral|astral|schiaffini|troiani|trenord|italo|genova|firenze|palermo|napoli|sardegna|sicilia|milano|torino|bologna|ferrara|venezia|verona|veneto|bari|catania|messina|cagliari|sassari|nuoro|olbia|parma|romagna|brindisi|lecce|trento|trentino|bolzano|toscana|toscane|campania|puglia|calabria|lombardia|piemonte|liguria|busitalia|brescia|como|lodi|pavia|trieste|udine|gorizia|pordenone|belluno|modena|piacenza|taranto|foggia|matera|aosta|macerata|friuli|emilia|marche|basilicata|abruzzo|umbria|molise|arriva|autoguidovie|contram|miccolis|ferrotramviaria|alilaguna|kyma)\b', lambda m: m[0].title(), t); t = re.sub(r"(attivit)a'", r'\1à', t).replace('( ', '(').replace(' )', ')'); return t[:1].upper() + t[1:]
# aziende riconosciute nel testo della tabella: il nome a destra è quello usato negli orari dell'app
ENTI = [(r'\bATAC\b', 'Atac'), ('COTRAL', 'Cotral'), ('ASTRAL', 'Astral'), ('TROIANI', 'TROIANI'), (r'\bBIS\b', 'BIS'), ('TRENORD', 'Trenord'), (r'ITALO|\bNTV\b', 'Italo'),
        (r'\bATM\b.*MILAN|TRASPORTI MILANESI', 'ATM Milano'), (r'\bGTT\b|GRUPPO TORINESE', 'GTT Torino'), (r'\bAMT\b.*GENOVA', 'AMT Genova'), (r'\bANM\b', 'ANM Napoli'), (r'\bEAV\b|AUTONOMO VOLTURNO', 'EAV'),
        ('AUTOLINEE TOSCANE', 'Autolinee Toscane'), (r'\bGEST\b|TRA[NM]VIA DI FIRENZE', 'Tramvia Firenze'), (r'\bTPER\b', 'TPER'), (r'\bACTV\b', 'ACTV Venezia'), (r'\bATV\b', 'ATV Verona'), ('BUSITALIA VENETO', 'Busitalia Veneto'),
        (r'\bAMTAB\b', 'AMTAB Bari'), (r'\bAMAT\b(?!.*TARANTO)', 'AMAT Palermo'), (r'\bAMTS\b', 'AMTS Catania'), (r'\bATM\b.*MESSINA', 'ATM Messina'), (r'\bCTM\b', 'CTM Cagliari'), (r'\bARST\b', 'ARST'), ('START ROMAGNA', 'Start Romagna'),
        (r'\bTEP\b', 'TEP Parma'), ('TRENTINO TRASPORTI', 'Trentino Trasporti'), (r'\bSASA\b', 'Alto Adige Mobilità'), (r'CIRCUMETNEA|\bFCE\b', 'Circumetnea'), (r'\bTFT\b|TRASPORTO FERROVIARIO TOSCANO', 'TFT'),
        (r'\bSTP\b.*BRINDISI', 'STP Brindisi'), (r'\bSGM\b', 'SGM Lecce'), (r'\bATP\b.*SASSARI', 'ATP Sassari'), (r'\bATP\b.*NUORO', 'ATP Nuoro'), (r'\bASPO\b', 'ASPO Olbia'),
        (r'TPL FVG|TRIESTE TRASPORTI|\bAPT\b.*GORIZIA|ARRIVA UDINE|\bATAP\b.*PORDENONE', 'TPL FVG'), (r'BRESCIA TRASPORTI|BRESCIA MOBILIT', 'Brescia Trasporti'), (r'\bASF\b', 'ASF Autolinee'), ('AUTOGUIDOVIE', 'Autoguidovie'),
        (r'ARRIVA ITALIA', 'Arriva Italia'), (r'STAR MOBILITY|\bSTAR\b.*LODI', 'STAR Mobility'), (r'\bSETA\b', 'SETA'), (r'DOLOMITI ?BUS', 'Dolomiti Bus'), ('CONTRAM', 'Contram'), ('MICCOLIS', 'Miccolis'), (r'\bSAIS AUTOLINEE', 'SAIS Autolinee'),
        (r'KYMA|\bAMAT\b.*TARANTO', 'Kyma Mobilità Taranto'), (r'\bATAF\b', 'ATAF Foggia'), (r'APPULO LUCANE|\bFAL\b', 'Ferrovie Appulo Lucane'), ('FERROTRAMVIARIA', 'Ferrotramviaria'), ('FERROVIE DEL GARGANO', 'Ferrovie del Gargano'),
        (r'\bSITA\b', 'SITA Sud'), ('ALILAGUNA', 'Alilaguna'), ('INTERBUS', 'Interbus'), ('ETNA TRASPORTI', 'Etna Trasporti'), (r'\bSVAP\b', 'SVAP')]
LAZIO = {'Atac', 'Cotral', 'Astral', 'TROIANI', 'BIS'}
oggi = dt.date.today().isoformat(); out, visti = [], set(); nota = {(x['dal'], x['chi'], x.get('aziende')): x for x in vecchi['elenco']}; nota.update({(x['dal'], x['chi']): x for x in vecchi['elenco'] if not x.get('fuori')})
for dal, al, sind, sett, cat, mod, ril, *_ in righe:
    dal, al = iso(dal), iso(al); zona = re.search(r'\bROMA\b|\bLAZIO\b|\bATAC\b|COTRAL|ASTRAL|SCHIAFFINI|TROIANI|\bBIS\b|TRENITALIA DIREZIONE REGIONALE LAZIO', cat.upper()); naz = ril == 'Nazionale'
    enti = [n for rx, n in ENTI if re.search(rx, cat.upper())]; fuori = bool(enti) and not (set(enti) & LAZIO) and not zona and not naz
    if al < oggi or not (naz or zona or enti): continue
    tipi = {'Ferroviario': ['treni'], 'Trasporto pubblico locale': ['bus'], 'Plurisettoriale': (['treni'] if 'FERROV' in (cat + mod).upper() else []) + (['bus'] if re.search(r'TPL|PUBBLICO LOCALE', (cat + mod).upper()) else []), 'Generale': ['treni', 'bus']}.get(sett, [])
    for chi in tipi:
        ore = mod
        if sett == 'Plurisettoriale':
            m = re.search(r'TPL(?: E MARITTIMO)?[: ]+(.*?)(?:;| - |$)', mod, re.I) if chi == 'bus' else re.search(r'(\d+ ORE.*?)(?:;| - |$)', mod, re.I); ore = m[1] if m else mod
        v = nota.get((dal, chi, frase(cat))) or ({} if fuori else nota.get((dal, chi), {})); k = (dal, al, chi, cat)
        if k in visti: continue
        visti.add(k); out.append({'dal': dal, 'al': al, 'chi': chi, 'aziende': frase(cat), 'ore': frase(ore), 'stato': 'possibile' if chi == 'bus' and naz and not enti else 'previsto', **({'fasce': v['fasce']} if v.get('fasce') else {}), **({'ente': enti} if enti and not naz else {}), **({'fuori': True} if fuori else {}), **({'lazio': True} if zona and not naz else {})})
json.dump({'letto': oggi, 'fonte': 'https://scioperi.mit.gov.it/scioperi', 'elenco': sorted(out, key=lambda x: (x['dal'], x['chi']))}, open(F, 'w', encoding='utf8'), ensure_ascii=False, indent=1); print(len(righe), 'scioperi letti,', len(out), 'tenuti:', sum(1 for x in out if not x.get('fuori')), 'nazionali o del Lazio,', sum(1 for x in out if x.get('fuori')), 'di altre città')
