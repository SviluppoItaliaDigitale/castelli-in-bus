# Foglio con tutte le scene d'Italia e il nome del luogo, in ordine da nord a sud: un'immagine sola, da far vedere a chi deve dire se vanno bene.
# Scritto da Claude il 27/12/2026. Usa anteprima.py (serve Playwright con Chromium). Uso: python3 strumenti/scene/foglio.py uscita.jpg [--notte]
import sys, pathlib
CARTELLA = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(CARTELLA))
import anteprima, disegni
from dove import GIRO
NOMI = {'aosta': "Valle d'Aosta", 'alpi': 'Alpi', 'torino': 'Torino', 'langhe': 'Langhe e Monferrato', 'genova': 'Genova', 'cinqueterre': 'Cinque Terre e Riviera', 'laghi': 'Laghi lombardi', 'milano': 'Milano', 'bergamo': 'Bergamo', 'pianura': 'Pianura padana',
        'garda': 'Lago di Garda', 'verona': 'Verona', 'dolomiti': 'Dolomiti', 'padova': 'Padova', 'venezia': 'Venezia', 'trieste': 'Trieste', 'ferrara': 'Ferrara', 'emilia': 'Parma e Modena', 'bologna': 'Bologna', 'ravenna': 'Ravenna', 'rimini': 'Rimini e la riviera',
        'firenze': 'Firenze', 'pisa': 'Pisa', 'siena': 'Siena', 'toscana': 'Colline toscane', 'urbino': 'Urbino', 'ancona': 'Ancona', 'borgo': 'Borghi del centro e del sud', 'assisi': 'Assisi', 'orvieto': 'Orvieto', 'laquila': "L'Aquila e il Gran Sasso",
        'trabocchi': 'Costa dei trabocchi', 'molise': 'Molise', 'caserta': 'Reggia di Caserta', 'benevento': 'Benevento e il Sannio', 'napoli': 'Napoli', 'amalfi': 'Costiera amalfitana', 'gargano': 'Gargano', 'casteldelmonte': 'Castel del Monte e Trani', 'bari': 'Bari',
        'trulli': "Trulli e Valle d'Itria", 'taranto': 'Taranto', 'lecce': 'Lecce e il Salento', 'matera': 'Matera', 'tropea': 'Tropea', 'stretto': 'Stretto di Messina', 'etna': 'Etna, Catania e Taormina', 'barocco': 'Barocco siciliano', 'agrigento': 'Agrigento',
        'saline': 'Saline di Trapani', 'palermo': 'Palermo', 'cagliari': 'Cagliari', 'nuraghe': 'Nuraghi', 'sardegnamare': 'Mare di Sardegna'}
if __name__ == '__main__':
    uscita = sys.argv[1]; notte = '--notte' in sys.argv
    ordine = [k for k in GIRO if k in disegni.SCENE]; assert set(ordine) == set(NOMI) == set(disegni.SCENE), 'manca il nome di una scena'
    h = anteprima.pagina(ordine, disegni.SCENE, notte, 360, 2)
    for k in ordine: h = h.replace(f'<p class="nome">{k}</p>', f'<p class="nome">{NOMI[k]}</p>')
    h = h.replace('</style>', '.nome{font:600 15px Archivo,system-ui,sans-serif!important;color:#2b2030!important;margin:4px 0 12px!important;text-align:center}.cella .scena{height:124px!important;min-height:0!important;overflow:hidden!important;border-radius:8px}</style>', 1)
    er = anteprima.foto(uscita, h, 360, 2, 1.5, jpeg=True); print('fatto', uscita, 'errori:', er)
