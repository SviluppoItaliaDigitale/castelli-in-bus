#!/usr/bin/env python3
"""L'elenco delle fonti degli orari che usano gli altri script: fonti.json, piu' quelle che catalogo.py ha trovato da solo stanotte
(lavoro/fonti-auto.json; se manca, resta l'elenco scritto a mano)."""
import json, os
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
if __name__ == '__main__': print(*leggi()['zone'])
