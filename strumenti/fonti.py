#!/usr/bin/env python3
"""L'elenco delle fonti degli orari che usano gli altri script: fonti.json, piu' quelle che catalogo.py ha trovato da solo stanotte
(lavoro/fonti-auto.json; se manca, resta l'elenco scritto a mano). Dice anche da quale indirizzo si scarica ogni archivio (indirizzi)."""
import json, os, re
QUI = os.path.dirname(os.path.abspath(__file__)); AUTO = os.environ.get('FONTI_AUTO') or os.path.join(QUI, '..', 'lavoro', 'fonti-auto.json')
def leggi():
    F = json.load(open(os.path.join(QUI, 'fonti.json'), encoding='utf8'))
    try: A = json.load(open(AUTO, encoding='utf8'))
    except Exception: return F
    for z, v in (A.get('zone') or {}).items():
        if z in F['zone']: F['zone'][z] += [x for x in v if x not in F['zone'][z]]
    F['solo_nuove'] += [x for x in A.get('solo_nuove') or [] if x not in F['solo_nuove']]
    F['nap'].update(A.get('nap') or {}); F['nomi'].update(A.get('nomi') or {})
    return F

def solito(F, x):
    """L'indirizzo di sempre dell'archivio x (nome del file senza .zip): quello scritto in «dirette», BusOne per i «bo_», altrimenti Transitous."""
    return F['dirette'].get(x) or (f'https://proxy.busone.app/{x[3:]}/gtfs.zip' if x.startswith('bo_') else f'https://api.transitous.org/gtfs/{x}.gtfs.zip')

_PAGINE = {}   # pagine di chi pubblica gia' lette stanotte: una richiesta sola anche se servono a piu' archivi
def indirizzi(F, x, prendi):
    """Da dove scaricare l'archivio x: (indirizzi da provare stanotte, indirizzi di ripiego).
    Di solito c'e' un indirizzo solo. Le fonti dell'elenco «indirizzi» di fonti.json hanno il nome di Transitous ma si prendono da chi le pubblica,
    perche' Transitous non le elenca piu' o ne tiene una copia ferma. Se l'indirizzo cambia a ogni versione («pagina» e «cerca»), la versione
    piu' recente si legge dalla pagina di chi pubblica: vale solo una data di otto cifre. Per queste fonti l'archivio di Transitous e' un ripiego:
    scarica.py lo prova solo se non c'e' nemmeno la copia tenuta, perche' puo' essere piu' vecchio di quella."""
    v = (F.get('indirizzi') or {}).get(x[3:] if x.startswith('it_') else x)
    if not v: return [solito(F, x)], []
    u = v['indirizzo']
    if v.get('pagina'):
        try:
            if v['pagina'] not in _PAGINE: _PAGINE[v['pagina']] = prendi(v['pagina']).decode('utf8', 'replace')
            vv = sorted(g for g in set(re.findall(v['cerca'], _PAGINE[v['pagina']])) if re.fullmatch(r'20\d{6}', g))
        except Exception as e: print(x, 'pagina di chi pubblica non letta:', str(e)[:80]); return [], [solito(F, x)]
        if not vv: print(x, 'versione non trovata nella pagina di chi pubblica'); return [], [solito(F, x)]
        u = u.replace('{versione}', vv[-1]); print(x, 'versione piu\' recente sul sito di chi pubblica:', vv[-1])
    return [u], [solito(F, x)]

if __name__ == '__main__': print(*leggi()['zone'])
