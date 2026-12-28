# Misura quante fermate d'Italia hanno un luogo del meteo entro 45 km e, se serve, propone quali luoghi aggiungere all'elenco di dove.py.
# Scritto da Claude il 28/12/2026. Basta Python 3. Legge i luoghi dell'app (www/luoghi*.json) e non scrive niente: stampa soltanto.
# Uso: python3 strumenti/scene/copertura.py [--proponi]
import sys, json, math, glob, pathlib, collections
CARTELLA = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(CARTELLA))
from dove import QUI, METEO_ALTRI
RAGGIO = 45   # lo stesso di VICINO in www/app.js
# i 12 luoghi del Lazio, gli stessi di ZONE in www/app.js
LAZIO = [('Castelli Romani', 41.73, 12.67), ('Roma', 41.89, 12.49), ('Fiumicino', 41.79, 12.25), ('Velletri', 41.68, 12.78), ('Latina', 41.47, 12.9), ('Frosinone', 41.64, 13.35), ('Viterbo', 42.42, 12.1), ('Rieti', 42.4, 12.86),
         ('Civitavecchia', 42.09, 11.8), ('Anzio', 41.45, 12.62), ('Tivoli', 41.96, 12.8), ('Formia', 41.26, 13.6)]
# città e paesi fra cui scegliere i luoghi da aggiungere (capoluoghi e centri delle zone meno coperte)
CANDIDATI = [('Cuneo', 44.39, 7.55), ('Novara', 45.45, 8.62), ('Ivrea', 45.47, 7.88), ('Verbania', 45.92, 8.55), ('Alessandria', 44.91, 8.61), ('Savona', 44.31, 8.48), ('Sanremo', 43.82, 7.78), ('Susa', 45.14, 7.05), ('Domodossola', 46.11, 8.29),
             ('Pavia', 45.19, 9.16), ('Brescia', 45.54, 10.22), ('Mantova', 45.16, 10.79), ('Varese', 45.82, 8.83), ('Bormio', 46.47, 10.37), ('Edolo', 46.18, 10.33), ('Trento', 46.07, 11.12), ('Bolzano', 46.50, 11.35), ('Bressanone', 46.72, 11.66),
             ('Belluno', 46.14, 12.22), ('Vicenza', 45.55, 11.55), ('Treviso', 45.67, 12.24), ('Rovigo', 45.07, 11.79), ('Udine', 46.06, 13.24), ('Pordenone', 45.96, 12.66), ('Tolmezzo', 46.40, 13.02), ('Merano', 46.67, 11.16), ('Piacenza', 45.05, 9.70),
             ('Modena', 44.65, 10.93), ('Forlì', 44.22, 12.04), ('Lucca', 43.84, 10.50), ('Arezzo', 43.46, 11.88), ('Grosseto', 42.76, 11.11), ('Massa', 44.03, 10.14), ('Piombino', 42.93, 10.53), ('Terni', 42.56, 12.64), ('Pesaro', 43.91, 12.91),
             ('Ascoli Piceno', 42.85, 13.58), ('Città di Castello', 43.46, 12.24), ('Teramo', 42.66, 13.70), ('Avezzano', 42.03, 13.43), ('Sulmona', 42.05, 13.93), ('Termoli', 42.00, 14.99), ('Isernia', 41.59, 14.23), ('Avellino', 40.91, 14.79),
             ('Vallo della Lucania', 40.23, 15.27), ('Sapri', 40.07, 15.63), ('Ariano Irpino', 41.15, 15.09), ('Foggia', 41.46, 15.54), ('Brindisi', 40.63, 17.94), ('Gallipoli', 40.06, 17.99), ('Potenza', 40.64, 15.80), ('Lagonegro', 40.13, 15.76),
             ('Policoro', 40.21, 16.67), ('Cosenza', 39.30, 16.25), ('Catanzaro', 38.91, 16.59), ('Crotone', 39.08, 17.12), ('Scalea', 39.81, 15.79), ('Rossano', 39.58, 16.63), ('Locri', 38.24, 16.26), ('Enna', 37.57, 14.28), ('Siracusa', 37.07, 15.29),
             ('Gela', 37.07, 14.25), ('Sciacca', 37.51, 13.08), ('Cefalù', 38.04, 14.02), ("Capo d'Orlando", 38.16, 14.74), ('Sassari', 40.73, 8.56), ('Nuoro', 40.32, 9.33), ('Oristano', 39.90, 8.59), ('Tortolì', 39.93, 9.66), ('Iglesias', 39.31, 8.54),
             ('Perugia', 43.11, 12.39), ('Livorno', 43.55, 10.31), ('Salerno', 40.68, 14.76), ('Reggio Calabria', 38.11, 15.65), ('Monza', 45.58, 9.27), ('Lecco', 45.86, 9.40), ('Asti', 44.90, 8.21), ('Biella', 45.57, 8.05), ('Imperia', 43.89, 8.03),
             ('Chioggia', 45.22, 12.28), ('Gorizia', 45.94, 13.62), ('Reggio Emilia', 44.70, 10.63), ('Cesena', 44.14, 12.24), ('Pistoia', 43.93, 10.92), ('Fermo', 43.16, 13.72), ('Pescara', 42.46, 14.21), ('Vasto', 42.11, 14.71), ('Manfredonia', 41.63, 15.92),
             ('Barletta', 41.32, 16.28), ('Vibo Valentia', 38.68, 16.10), ('Caltanissetta', 37.49, 14.06), ('Marsala', 37.80, 12.44), ('Alghero', 40.56, 8.32), ('Lanusei', 39.88, 9.54), ('Carbonia', 39.17, 8.52), ('Spoleto', 42.73, 12.74), ('Fabriano', 43.34, 12.90),
             ('Castrovillari', 39.81, 16.20), ('Melfi', 41.00, 15.65), ('San Severo', 41.69, 15.38), ('Lamezia Terme', 38.97, 16.31), ('Paola', 39.36, 16.04), ('Noto', 36.89, 15.07), ('Licata', 37.10, 13.94), ('Mazara del Vallo', 37.65, 12.59),
             ('Tempio Pausania', 40.90, 9.10), ('Macomer', 40.26, 8.78), ('Bobbio', 44.77, 9.39), ('Pontremoli', 44.38, 9.88), ('Porretta Terme', 44.16, 10.97), ("Castelnovo ne' Monti", 44.43, 10.40), ('Borgo Val di Taro', 44.49, 9.77),
             ('Tirano', 46.22, 10.17), ('Chiavenna', 46.32, 9.40), ('Vipiteno', 46.90, 11.43), ('Brunico', 46.80, 11.94), ('Tarvisio', 46.51, 13.58), ('Cavalese', 46.29, 11.46), ('Feltre', 46.02, 11.90), ('Pinerolo', 44.89, 7.33), ('Mondovì', 44.39, 7.82),
             ('Voghera', 44.99, 9.01), ('Orbetello', 42.44, 11.21), ('Norcia', 42.79, 13.09), ('Castel di Sangro', 41.78, 14.11), ('Sala Consilina', 40.40, 15.60), ('San Giovanni in Fiore', 39.26, 16.70), ('Soverato', 38.69, 16.55), ('Otranto', 40.15, 18.49),
             ('Santa Maria di Leuca', 39.80, 18.36), ('Portoferraio', 42.81, 10.32), ('Gubbio', 43.35, 12.58), ('Camerino', 43.14, 13.07), ('Pantelleria', 36.83, 11.95), ('Lampedusa', 35.50, 12.60), ('Lipari', 38.47, 14.95), ('La Maddalena', 41.21, 9.41)]

def km(a, b, c, d): return math.hypot((d - b) * 111.2 * math.cos(math.radians((a + c) / 2)), (c - a) * 111.2)

def luoghi():
    """Le fermate e i luoghi dell'app, arrotondati al centesimo di grado: [zona, latitudine, longitudine]."""
    P = set()
    for f in sorted(glob.glob(str(CARTELLA.parent.parent / 'www' / 'luoghi*.json'))):
        z = pathlib.Path(f).stem.replace('luoghi', '').strip('-') or 'lazio'
        for x in json.load(open(f, encoding='utf8')):
            if isinstance(x[2], (int, float)) and 35 < x[2] < 48 and 6 < x[3] < 19: P.add((z, round(x[2], 2), round(x[3], 2)))
    return sorted(P)

if __name__ == '__main__':
    P = luoghi(); scelti = LAZIO + list(QUI.values()) + [tuple(x) for x in METEO_ALTRI]
    if not P: sys.exit('Non trovo i luoghi: servono i file www/luoghi*.json (quelli delle zone li prepara il lavoro notturno).')
    fuori = lambda pp, punti: [p for p in pp if min(km(p[1], p[2], q[1], q[2]) for q in punti) > RAGGIO]
    U = fuori(P, scelti); print(f'{len(scelti)} luoghi del meteo, {len(P)} fermate e luoghi: senza un luogo entro {RAGGIO} km ne restano {len(U)}, il {100 * len(U) / len(P):.2f}%')
    print('per zona:', collections.Counter(p[0] for p in U).most_common())
    if '--proponi' in sys.argv:
        cand = [c for c in CANDIDATI if c[0] not in {s[0] for s in scelti}]
        while U and cand:
            g = max(cand, key=lambda c: sum(1 for p in U if km(p[1], p[2], c[1], c[2]) <= RAGGIO)); n = sum(1 for p in U if km(p[1], p[2], g[1], g[2]) <= RAGGIO)
            if n < len(P) * 0.0008: break
            cand.remove(g); U = [p for p in U if km(p[1], p[2], g[1], g[2]) > RAGGIO]; print(f'  aggiungerei {g!r}: copre {n} luoghi, ne restano fuori {len(U)}')
