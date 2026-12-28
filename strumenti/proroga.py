#!/usr/bin/env python3
"""Quando un orario pubblicato finisce (file scaduto o pubblicato solo per pochi giorni) le linee non spariscono:
per ogni giorno oltre la fine si prende un giorno di riferimento dentro l'orario, dello stesso tipo
(stesso giorno della settimana, sabato, festivo) e, se c'e', dello stesso periodo (scuola, vacanze, estate).
L'app avvisa che per quei giorni vale l'ultimo orario noto.
Lo stesso al contrario: se un'azienda ha pubblicato solo l'orario che parte piu' avanti, per i giorni che vengono prima
si prende un giorno di riferimento dall'inizio di quell'orario, e l'app avvisa che l'orario e' in vigore da quel giorno.
Dal giorno di partenza l'orario vale normalmente. Lo usano prepara_gtfs.py e netex.py."""
import datetime as dt

FESTE = {(1, 1), (1, 6), (4, 25), (5, 1), (6, 2), (8, 15), (11, 1), (12, 8), (12, 25), (12, 26)}
VIGILIE = {(12, 24), (12, 31)}        # servizio spesso ridotto: non fanno da riferimento per gli altri giorni
MASSIMO = 400                         # giorni dopo la fine oltre i quali un orario e' troppo vecchio per tenerlo
INDIETRO = 84                         # quanto indietro si cerca il giorno di riferimento
PRIMA = 60                            # quanti giorni prima della partenza si puo' usare gia' un orario che parte piu' avanti
AVANTI = 84                           # quanto avanti, dall'inizio di quell'orario, si cerca il giorno di riferimento

def pasqua(anno):
    a, b, c = anno % 19, anno // 100, anno % 100
    d, e = b // 4, b % 4; f = (b + 8) // 25; g = (b - f + 1) // 3; h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4; l = (32 + 2 * e + 2 * i - h - k) % 7; m = (a + 11 * h + 22 * l) // 451
    mese = (h + l - 7 * m + 114) // 31; giorno = (h + l - 7 * m + 114) % 31 + 1
    return dt.date(anno, mese, giorno)

def festa(d):
    return (d.month, d.day) in FESTE or d == pasqua(d.year) + dt.timedelta(1)

def classe(d):
    """F festivo, S sabato, 0-4 da lunedi' a venerdi'."""
    return 'F' if d.weekday() == 6 or festa(d) else 'S' if d.weekday() == 5 else str(d.weekday())

def periodo(d):
    """V vacanze di Natale e di Pasqua, E estate senza scuola, S scuola. E' una stima nazionale: le Regioni cambiano di pochi giorni."""
    if (d.month, d.day) >= (12, 23) or (d.month, d.day) <= (1, 6): return 'V'
    p = pasqua(d.year)
    if p - dt.timedelta(3) <= d <= p + dt.timedelta(2): return 'V'
    return 'E' if (6, 11) <= (d.month, d.day) <= (9, 11) else 'S'

def riferimento(d, primo, ultimo):
    """Il giorno, fra «primo» e «ultimo», che fa da modello per il giorno d (oltre «ultimo»). None se non ce n'e' uno adatto."""
    c, p = classe(d), periodo(d); scelti = []
    x = ultimo
    while x >= primo and (ultimo - x).days <= INDIETRO:
        if (x.month, x.day) not in VIGILIE or (x.month, x.day) == (d.month, d.day):
            cx = classe(x)
            if cx == c: scelti.append(((periodo(x) == p) * 4 + (c != 'F' or x.weekday() == 6) * 2 + 1, x))
            elif c in '01234' and cx in '01234': scelti.append(((periodo(x) == p) * 4, x))   # manca lo stesso giorno della settimana: un altro feriale
        x -= dt.timedelta(1)
    if not scelti: return None
    m = max(v for v, _ in scelti)
    return max(x for v, x in scelti if v == m)

def riferimento_prima(d, primo, ultimo):
    """Il giorno, fra «primo» e «ultimo», che fa da modello per il giorno d (prima di «primo»): come riferimento(), ma a parita' vale il piu' vicino all'inizio."""
    c, p = classe(d), periodo(d); scelti = []
    x = primo
    while x <= ultimo and (x - primo).days <= AVANTI:
        if (x.month, x.day) not in VIGILIE or (x.month, x.day) == (d.month, d.day):
            cx = classe(x)
            if cx == c: scelti.append(((periodo(x) == p) * 4 + (c != 'F' or x.weekday() == 6) * 2 + 1, x))
            elif c in '01234' and cx in '01234': scelti.append(((periodo(x) == p) * 4, x))   # manca lo stesso giorno della settimana: un altro feriale
        x += dt.timedelta(1)
    if not scelti: return None
    m = max(v for v, _ in scelti)
    return min(x for v, x in scelti if v == m)

def si_anticipa(primo, ultimo, oggi):
    """Un orario che parte piu' avanti si usa gia' se parte presto: entro PRIMA giorni, o entro tre settimane se e' pubblicato per meno di 45 giorni."""
    if not primo or not ultimo: return False
    mancano = (primo - oggi).days
    return 0 < mancano <= PRIMA and not ((ultimo - primo).days < 45 and mancano > 21)

def anticipo(utili, primo, ultimo, oggi):
    """Per le date «utili» (AAAAMMGG) che vengono prima dell'inizio dell'orario, la data di riferimento: {giorno: riferimento}."""
    D = lambda s: dt.date(int(s[:4]), int(s[4:6]), int(s[6:8]))
    try: p, u, o = D(primo), D(ultimo), D(oggi)
    except Exception: return {}
    if not si_anticipa(p, u, o): return {}
    r = {}
    for g in utili:
        if g < primo:
            x = riferimento_prima(D(g), p, u)
            if x: r[g] = x.strftime('%Y%m%d')
    return r

def si_tiene(primo, ultimo, oggi):
    """Un orario finito si tiene se non e' troppo vecchio e se non era un orario di poche settimane (stagionale o provvisorio) finito da tempo."""
    if not primo or not ultimo: return False
    passati = (oggi - ultimo).days
    return passati <= MASSIMO and not ((ultimo - primo).days < 45 and passati > 21)

def giorni(utili, primo, ultimo, oggi):
    """Per le date «utili» (AAAAMMGG) oltre la fine dell'orario, la data di riferimento: {giorno: riferimento}."""
    D = lambda s: dt.date(int(s[:4]), int(s[4:6]), int(s[6:8]))
    try: p, u, o = D(primo), D(ultimo), D(oggi)
    except Exception: return {}
    if not si_tiene(p, u, o): return {}
    r = {}
    for g in utili:
        if g > ultimo:
            x = riferimento(D(g), p, u)
            if x: r[g] = x.strftime('%Y%m%d')
    return r

if __name__ == '__main__':
    import sys
    for g in sys.argv[3:] or ['20270101', '20270102', '20270104', '20270106', '20270107', '20270109', '20270110']:
        print(g, giorni([g], sys.argv[1], sys.argv[2], g).get(g) or anticipo([g], sys.argv[1], sys.argv[2], g).get(g))
