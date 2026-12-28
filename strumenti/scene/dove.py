# I luoghi delle scene e del meteo: dove vale ogni scena, le scene di ogni zona, il giro d'Italia ad app vuota e i luoghi chiesti al meteo.
# Scritto da Claude il 27 e 28/12/2026. Lo legge genera.py, che lo scrive dentro www/scene.js.
# Dove vale ogni scena: elenco di luoghi [scena, latitudine, longitudine]. Vince il luogo più vicino.
# '' vuol dire Lazio: li' decide la regola che l'app aveva gia' (luogoScena in app.js).
# Le coordinate sono quelle del centro della citta' o del paese, arrotondate a due decimali (un chilometro circa): per scegliere uno sfondo basta.
DOVE = [
    # ---- Lazio (decide la regola di sempre)
    ('', 41.90, 12.50), ('', 42.42, 12.10), ('', 42.40, 12.86), ('', 41.64, 13.35), ('', 41.47, 12.90), ('', 42.09, 11.79), ('', 42.25, 11.76), ('', 42.35, 11.61),
    ('', 42.74, 11.87), ('', 42.64, 11.99), ('', 42.63, 12.09), ('', 42.55, 11.73), ('', 42.46, 12.39), ('', 42.29, 12.41), ('', 42.36, 12.48), ('', 42.27, 12.69),
    ('', 42.52, 12.80), ('', 42.57, 12.96), ('', 42.63, 13.29), ('', 42.69, 13.25), ('', 42.42, 13.08), ('', 42.19, 13.23), ('', 42.04, 13.02), ('', 41.93, 13.09),
    ('', 41.96, 12.80), ('', 41.89, 13.32), ('', 41.80, 13.22), ('', 41.72, 13.61), ('', 41.62, 13.80), ('', 41.65, 13.87), ('', 41.49, 13.83), ('', 41.46, 13.93),
    ('', 41.30, 13.83), ('', 41.26, 13.61), ('', 41.26, 13.75), ('', 41.21, 13.57), ('', 41.29, 13.25), ('', 41.45, 12.63), ('', 41.77, 12.24), ('', 41.69, 12.78),
    ('', 40.90, 12.96), ('', 40.80, 13.43),
    # ---- Valle d'Aosta e Piemonte
    ('aosta', 45.74, 7.32), ('aosta', 45.79, 6.97), ('aosta', 45.93, 7.63), ('aosta', 45.62, 7.73),
    ('torino', 45.07, 7.69), ('torino', 45.00, 7.68), ('torino', 45.14, 7.77),
    ('alpi', 45.14, 7.05), ('alpi', 44.96, 6.88), ('alpi', 46.11, 8.29), ('alpi', 44.39, 7.55), ('alpi', 44.20, 7.58), ('alpi', 45.57, 8.05), ('alpi', 45.47, 7.88), ('alpi', 44.65, 7.49),
    ('langhe', 44.70, 8.03), ('langhe', 44.90, 8.21), ('langhe', 44.91, 8.61), ('langhe', 45.13, 8.45), ('langhe', 44.68, 8.47), ('langhe', 44.55, 7.73),
    ('pianura', 45.45, 8.62), ('pianura', 45.32, 8.42),
    ('laghi', 45.92, 8.55), ('laghi', 45.88, 8.53), ('laghi', 45.80, 8.41),
    # ---- Liguria
    ('genova', 44.41, 8.93), ('genova', 44.43, 8.75),
    ('cinqueterre', 44.10, 9.82), ('cinqueterre', 44.15, 9.65), ('cinqueterre', 44.35, 9.23), ('cinqueterre', 44.31, 8.48), ('cinqueterre', 43.89, 8.03), ('cinqueterre', 43.82, 7.78),
    ('cinqueterre', 43.79, 7.61), ('cinqueterre', 44.05, 8.21), ('cinqueterre', 44.27, 9.40),
    # ---- Lombardia
    ('milano', 45.46, 9.19), ('milano', 45.58, 9.27), ('milano', 45.53, 9.04),
    ('bergamo', 45.70, 9.68),
    ('laghi', 45.81, 9.08), ('laghi', 45.86, 9.40), ('laghi', 45.82, 8.83), ('laghi', 45.99, 9.26), ('laghi', 46.00, 8.74), ('laghi', 45.72, 10.07),
    ('garda', 45.49, 10.61), ('garda', 45.47, 10.54), ('garda', 45.61, 10.52), ('garda', 45.89, 10.84), ('garda', 45.44, 10.69), ('garda', 45.76, 10.81), ('garda', 45.54, 10.22),
    ('pianura', 45.19, 9.16), ('pianura', 45.31, 9.50), ('pianura', 45.13, 10.02), ('pianura', 45.16, 10.79), ('pianura', 45.36, 9.69), ('pianura', 45.30, 8.86), ('pianura', 44.99, 9.01),
    ('alpi', 46.17, 9.87), ('alpi', 46.47, 10.37), ('alpi', 46.54, 10.14), ('alpi', 46.26, 10.51), ('alpi', 46.32, 9.40), ('alpi', 45.94, 10.28),
    # ---- Trentino-Alto Adige e Veneto
    ('dolomiti', 46.07, 11.12), ('dolomiti', 46.50, 11.35), ('dolomiti', 46.54, 12.14), ('dolomiti', 46.67, 11.16), ('dolomiti', 46.72, 11.66), ('dolomiti', 46.80, 11.94),
    ('dolomiti', 46.48, 11.77), ('dolomiti', 46.14, 12.22), ('dolomiti', 46.02, 11.90), ('dolomiti', 46.27, 11.45), ('dolomiti', 46.43, 12.38), ('dolomiti', 46.90, 11.43),
    ('venezia', 45.44, 12.33), ('venezia', 45.49, 12.24), ('venezia', 45.22, 12.28), ('venezia', 45.50, 12.64),
    ('verona', 45.44, 10.99), ('padova', 45.41, 11.88), ('padova', 45.23, 11.66),
    ('pianura', 45.55, 11.55), ('pianura', 45.67, 12.24), ('pianura', 45.07, 11.79), ('pianura', 45.77, 11.73), ('pianura', 45.19, 11.31), ('pianura', 45.78, 12.84),
    # ---- Friuli-Venezia Giulia
    ('trieste', 45.65, 13.77), ('trieste', 45.80, 13.53), ('trieste', 45.94, 13.62), ('trieste', 45.68, 13.39),
    ('pianura', 46.06, 13.24), ('pianura', 45.96, 12.66), ('pianura', 45.82, 13.01),
    ('alpi', 46.40, 13.02), ('alpi', 46.51, 13.58), ('alpi', 46.37, 12.59),
    # ---- Emilia-Romagna
    ('bologna', 44.49, 11.34), ('bologna', 44.35, 11.71), ('bologna', 44.16, 10.97),
    ('ferrara', 44.84, 11.62), ('ferrara', 44.69, 12.18),
    ('ravenna', 44.42, 12.20), ('ravenna', 44.29, 11.88),
    ('rimini', 44.06, 12.57), ('rimini', 44.20, 12.40), ('rimini', 43.94, 12.45), ('rimini', 43.96, 12.74), ('rimini', 44.22, 12.04), ('rimini', 44.14, 12.24),
    ('emilia', 44.80, 10.33), ('emilia', 44.70, 10.63), ('emilia', 44.65, 10.93), ('emilia', 45.05, 9.70), ('emilia', 44.78, 10.89), ('emilia', 44.86, 10.07), ('emilia', 44.54, 10.78),
    # ---- Toscana
    ('firenze', 43.77, 11.25), ('firenze', 43.88, 11.10),
    ('pisa', 43.72, 10.40), ('pisa', 43.55, 10.31),
    ('siena', 43.32, 11.33),
    ('toscana', 43.84, 10.50), ('toscana', 43.47, 11.04), ('toscana', 43.46, 11.88), ('toscana', 42.76, 11.11), ('toscana', 43.08, 11.68), ('toscana', 44.03, 10.14), ('toscana', 44.08, 10.10),
    ('toscana', 43.87, 10.25), ('toscana', 42.93, 10.53), ('toscana', 42.81, 10.32), ('toscana', 42.44, 11.21), ('toscana', 42.63, 11.67), ('toscana', 43.72, 10.95), ('toscana', 43.40, 10.86),
    ('toscana', 43.27, 11.99), ('toscana', 43.93, 10.92), ('toscana', 42.88, 11.54), ('toscana', 43.57, 11.53),
    # ---- Umbria e Marche
    ('assisi', 43.07, 12.62), ('assisi', 43.11, 12.39), ('assisi', 42.95, 12.70),
    ('orvieto', 42.72, 12.11),
    ('borgo', 42.56, 12.64), ('borgo', 42.73, 12.74), ('borgo', 43.35, 12.58), ('borgo', 42.78, 12.41), ('borgo', 43.46, 12.24), ('borgo', 42.79, 13.09), ('borgo', 42.52, 12.52), ('borgo', 43.13, 12.05),
    ('ancona', 43.62, 13.52), ('ancona', 43.71, 13.22), ('ancona', 43.52, 13.24), ('ancona', 43.44, 13.61),
    ('urbino', 43.73, 12.64), ('urbino', 43.91, 12.91), ('urbino', 43.84, 13.02),
    ('borgo', 43.30, 13.45), ('borgo', 43.16, 13.72), ('borgo', 42.85, 13.58), ('borgo', 43.14, 13.07), ('borgo', 43.34, 12.90), ('borgo', 42.94, 13.88),
    # ---- Abruzzo e Molise
    ('laquila', 42.35, 13.40), ('laquila', 42.03, 13.43), ('laquila', 42.05, 13.93), ('laquila', 42.66, 13.70), ('laquila', 42.10, 13.09), ('laquila', 41.85, 14.08), ('laquila', 41.78, 14.11),
    ('trabocchi', 42.46, 14.21), ('trabocchi', 42.35, 14.17), ('trabocchi', 42.35, 14.40), ('trabocchi', 42.11, 14.71), ('trabocchi', 42.23, 14.39), ('trabocchi', 42.75, 13.96),
    ('molise', 41.56, 14.66), ('molise', 41.59, 14.23), ('molise', 42.00, 14.99), ('molise', 41.48, 14.05), ('molise', 41.81, 14.37), ('molise', 41.70, 14.82),
    # ---- Campania
    ('napoli', 40.85, 14.27), ('napoli', 40.75, 14.50), ('napoli', 40.82, 14.12), ('napoli', 40.74, 13.94), ('napoli', 40.93, 14.53),
    ('caserta', 41.07, 14.33), ('caserta', 41.11, 14.21), ('caserta', 40.97, 14.21), ('caserta', 41.24, 13.93), ('caserta', 41.11, 13.89), ('caserta', 41.35, 14.37),
    ('benevento', 41.13, 14.78), ('benevento', 41.16, 14.53), ('benevento', 41.22, 14.53), ('benevento', 41.06, 14.64), ('benevento', 41.41, 15.02),
    ('amalfi', 40.63, 14.60), ('amalfi', 40.63, 14.37), ('amalfi', 40.68, 14.76), ('amalfi', 40.55, 14.24), ('amalfi', 40.35, 14.99), ('amalfi', 40.03, 15.29), ('amalfi', 40.07, 15.63),
    ('borgo', 40.91, 14.79), ('borgo', 41.15, 15.09), ('borgo', 40.93, 15.18), ('borgo', 40.40, 15.60),
    # ---- Puglia e Basilicata
    ('bari', 41.13, 16.87), ('bari', 41.00, 17.22), ('bari', 41.20, 16.60),
    ('casteldelmonte', 41.08, 16.27), ('casteldelmonte', 41.23, 16.29), ('casteldelmonte', 41.28, 16.42), ('casteldelmonte', 41.32, 16.28), ('casteldelmonte', 40.83, 16.55),
    ('trulli', 40.78, 17.24), ('trulli', 40.76, 17.33), ('trulli', 40.70, 17.34), ('trulli', 40.73, 17.58), ('trulli', 40.83, 17.36),
    ('lecce', 40.35, 18.17), ('lecce', 40.06, 17.99), ('lecce', 40.15, 18.49), ('lecce', 39.80, 18.36), ('lecce', 40.63, 17.94),
    ('gargano', 41.88, 16.18), ('gargano', 41.63, 15.92), ('gargano', 41.46, 15.54), ('gargano', 41.71, 15.73), ('gargano', 42.12, 15.50), ('gargano', 41.69, 15.38), ('gargano', 41.26, 15.90),
    ('taranto', 40.47, 17.24), ('taranto', 40.40, 17.63),
    ('matera', 40.67, 16.60), ('matera', 40.37, 16.81), ('matera', 40.21, 16.67),
    ('borgo', 40.64, 15.80), ('borgo', 41.00, 15.65), ('borgo', 40.13, 15.76),
    # ---- Calabria
    ('tropea', 38.68, 15.90), ('tropea', 38.68, 16.10), ('tropea', 38.97, 16.31), ('tropea', 39.36, 16.04), ('tropea', 39.81, 15.79), ('tropea', 39.99, 15.72), ('tropea', 38.43, 15.90),
    ('tropea', 38.91, 16.59), ('tropea', 39.08, 17.12), ('tropea', 39.58, 16.63), ('tropea', 38.69, 16.55), ('tropea', 38.24, 16.26),
    ('borgo', 39.30, 16.25), ('borgo', 39.26, 16.70), ('borgo', 39.81, 16.20),
    ('stretto', 38.11, 15.65), ('stretto', 38.22, 15.64), ('stretto', 38.25, 15.72), ('stretto', 38.19, 15.55), ('stretto', 38.22, 15.24), ('stretto', 38.47, 14.95),
    # ---- Sicilia
    ('palermo', 38.12, 13.36), ('palermo', 38.04, 14.02), ('palermo', 37.98, 13.70), ('palermo', 38.08, 13.51),
    ('etna', 37.50, 15.09), ('etna', 37.85, 15.29), ('etna', 37.61, 15.17), ('etna', 37.79, 14.83), ('etna', 37.57, 14.90),
    ('agrigento', 37.31, 13.58), ('agrigento', 37.51, 13.08), ('agrigento', 37.10, 13.94), ('agrigento', 37.58, 12.83), ('agrigento', 35.50, 12.60), ('agrigento', 37.07, 14.25),
    ('barocco', 36.93, 14.72), ('barocco', 36.86, 14.76), ('barocco', 36.89, 15.07), ('barocco', 37.07, 15.29), ('barocco', 37.24, 14.51), ('barocco', 37.49, 14.06), ('barocco', 37.57, 14.28),
    ('barocco', 37.38, 14.37),
    ('saline', 38.02, 12.51), ('saline', 37.80, 12.44), ('saline', 37.65, 12.59), ('saline', 38.17, 12.74), ('saline', 37.93, 12.33), ('saline', 36.83, 11.95), ('saline', 38.03, 12.88),
    # ---- Sardegna
    ('cagliari', 39.22, 9.12), ('cagliari', 39.00, 9.00), ('cagliari', 39.24, 9.19),
    ('nuraghe', 40.32, 9.33), ('nuraghe', 39.90, 8.59), ('nuraghe', 39.70, 9.00), ('nuraghe', 40.26, 8.78), ('nuraghe', 39.56, 8.90), ('nuraghe', 39.88, 9.54), ('nuraghe', 39.31, 8.54),
    ('nuraghe', 39.17, 8.52), ('nuraghe', 40.90, 9.10), ('nuraghe', 40.59, 9.00),
    ('sardegnamare', 40.92, 9.50), ('sardegnamare', 41.13, 9.53), ('sardegnamare', 41.21, 9.41), ('sardegnamare', 41.24, 9.19), ('sardegnamare', 40.56, 8.32), ('sardegnamare', 40.73, 8.56),
    ('sardegnamare', 40.84, 8.40), ('sardegnamare', 40.94, 8.23), ('sardegnamare', 39.93, 9.70), ('sardegnamare', 40.38, 9.69), ('sardegnamare', 40.77, 9.67), ('sardegnamare', 40.30, 8.50),
    ('sardegnamare', 39.14, 8.31), ('sardegnamare', 39.14, 9.52), ('sardegnamare', 39.06, 8.46),
]
# scene per le zone della scheda Linee
ZONA = {
    'no': ['torino', 'aosta', 'genova', 'langhe', 'cinqueterre', 'alpi', 'laghi', 'pianura'],
    'lo': ['milano', 'bergamo', 'laghi', 'garda', 'pianura', 'alpi'],
    'ne': ['venezia', 'verona', 'padova', 'dolomiti', 'garda', 'pianura'],
    'fv': ['trieste', 'alpi', 'pianura'],
    'er': ['bologna', 'emilia', 'ferrara', 'ravenna', 'rimini'],
    'ce': ['firenze', 'pisa', 'siena', 'toscana', 'ancona', 'urbino', 'borgo'],
    'am': ['laquila', 'trabocchi', 'molise'],
    'su': ['napoli', 'caserta', 'benevento', 'amalfi', 'bari', 'trulli', 'casteldelmonte', 'lecce', 'gargano', 'taranto', 'matera', 'tropea', 'stretto'],
    'si': ['palermo', 'etna', 'agrigento', 'barocco', 'saline', 'stretto'],
    'sa': ['cagliari', 'nuraghe', 'sardegnamare'],
}
# il giro d'Italia che si vede ad app vuota: da nord-ovest a sud, come un viaggio. Le scene del Lazio sono quelle che l'app aveva gia'
GIRO = ['aosta', 'alpi', 'torino', 'langhe', 'genova', 'cinqueterre', 'laghi', 'milano', 'bergamo', 'pianura', 'garda', 'verona', 'dolomiti', 'padova', 'venezia', 'trieste',
        'ferrara', 'emilia', 'bologna', 'ravenna', 'rimini', 'firenze', 'pisa', 'siena', 'toscana', 'urbino', 'ancona', 'borgo', 'assisi', 'orvieto',
        'viterbo', 'altolazio', 'roma', 'fiumicino', 'ciampino', 'frascati', 'castelli', 'gandolfo', 'aniene', 'monti', 'mare',
        'laquila', 'trabocchi', 'molise', 'caserta', 'benevento', 'napoli', 'amalfi', 'gargano', 'casteldelmonte', 'bari', 'trulli', 'taranto', 'lecce', 'matera',
        'tropea', 'stretto', 'etna', 'barocco', 'agrigento', 'saline', 'palermo', 'cagliari', 'nuraghe', 'sardegnamare']
LAZIO = ['castelli', 'roma', 'fiumicino', 'ciampino', 'frascati', 'altolazio', 'mare', 'aniene', 'monti', 'genzano', 'gandolfo', 'nemi', 'albano', 'marino', 'grottaferrata', 'rocca', 'velletri', 'viterbo']

# ---- Meteo. Il luogo di ogni scena (nome, latitudine, longitudine): è il punto di cui la scena mostra il tempo, con il nome che compare accanto ai gradi.
QUI = {
    'aosta': ('Aosta', 45.74, 7.32), 'alpi': ('Sondrio', 46.17, 9.87), 'torino': ('Torino', 45.07, 7.69), 'langhe': ('Alba', 44.7, 8.03),
    'genova': ('Genova', 44.41, 8.93), 'cinqueterre': ('La Spezia', 44.1, 9.82), 'laghi': ('Como', 45.81, 9.08), 'milano': ('Milano', 45.46, 9.19),
    'bergamo': ('Bergamo', 45.7, 9.68), 'pianura': ('Cremona', 45.13, 10.02), 'garda': ('Sirmione', 45.49, 10.61), 'verona': ('Verona', 45.44, 10.99),
    'dolomiti': ("Cortina d'Ampezzo", 46.54, 12.14), 'padova': ('Padova', 45.41, 11.88), 'venezia': ('Venezia', 45.44, 12.33), 'trieste': ('Trieste', 45.65, 13.77),
    'ferrara': ('Ferrara', 44.84, 11.62), 'emilia': ('Parma', 44.8, 10.33), 'bologna': ('Bologna', 44.49, 11.34), 'ravenna': ('Ravenna', 44.42, 12.2),
    'rimini': ('Rimini', 44.06, 12.57), 'firenze': ('Firenze', 43.77, 11.25), 'pisa': ('Pisa', 43.72, 10.4), 'siena': ('Siena', 43.32, 11.33),
    'toscana': ("Val d'Orcia", 43.08, 11.68), 'urbino': ('Urbino', 43.73, 12.64), 'ancona': ('Ancona', 43.62, 13.52), 'borgo': ('Macerata', 43.3, 13.45),
    'assisi': ('Assisi', 43.07, 12.62), 'orvieto': ('Orvieto', 42.72, 12.11), 'laquila': ("L'Aquila", 42.35, 13.4), 'trabocchi': ('Ortona', 42.35, 14.4),
    'molise': ('Campobasso', 41.56, 14.66), 'caserta': ('Caserta', 41.07, 14.33), 'benevento': ('Benevento', 41.13, 14.78), 'napoli': ('Napoli', 40.85, 14.27),
    'amalfi': ('Amalfi', 40.63, 14.6), 'gargano': ('Vieste', 41.88, 16.18), 'casteldelmonte': ('Castel del Monte', 41.08, 16.27), 'bari': ('Bari', 41.13, 16.87),
    'trulli': ('Alberobello', 40.78, 17.24), 'taranto': ('Taranto', 40.47, 17.24), 'lecce': ('Lecce', 40.35, 18.17), 'matera': ('Matera', 40.67, 16.6),
    'tropea': ('Tropea', 38.68, 15.9), 'stretto': ('Stretto di Messina', 38.22, 15.64), 'etna': ('Catania', 37.5, 15.09), 'barocco': ('Ragusa', 36.93, 14.72),
    'agrigento': ('Agrigento', 37.31, 13.58), 'saline': ('Trapani', 38.02, 12.51), 'palermo': ('Palermo', 38.12, 13.36), 'cagliari': ('Cagliari', 39.22, 9.12),
    'nuraghe': ('Barumini', 39.7, 9.0), 'sardegnamare': ('Olbia', 40.92, 9.5),
}
# Altri luoghi chiesti al meteo perché quasi ogni fermata d'Italia ne abbia uno entro 45 km (scelti il 28/12/2026 misurando le fermate: ne resta fuori meno dell'1%).
# L'elenco è uguale per tutti: chi dà il meteo non sa dove sei né dove vai. Il Lazio ha i suoi 12 luoghi dentro app.js.
METEO_ALTRI = [
    ('Udine', 46.06, 13.24), ('Cavalese', 46.29, 11.46), ('Biella', 45.57, 8.05), ('Cosenza', 39.3, 16.25), ('Voghera', 44.99, 9.01), ('Imperia', 43.89, 8.03),
    ('Belluno', 46.14, 12.22), ('Porretta Terme', 44.16, 10.97), ('Cuneo', 44.39, 7.55), ('Sala Consilina', 40.4, 15.6), ('Grosseto', 42.76, 11.11), ('Trento', 46.07, 11.12),
    ('Sassari', 40.73, 8.56), ('Merano', 46.67, 11.16), ('Ascoli Piceno', 42.85, 13.58), ('San Giovanni in Fiore', 39.26, 16.7), ('Castrovillari', 39.81, 16.2), ('Arezzo', 43.46, 11.88),
    ('Piombino', 42.93, 10.53), ('Domodossola', 46.11, 8.29), ('Macomer', 40.26, 8.78), ('Pontremoli', 44.38, 9.88), ('Locri', 38.24, 16.26), ('Tolmezzo', 46.4, 13.02),
    ("Capo d'Orlando", 38.16, 14.74), ('San Severo', 41.69, 15.38), ('Iglesias', 39.31, 8.54), ('Bormio', 46.47, 10.37), ('Enna', 37.57, 14.28), ('Modena', 44.65, 10.93),
    ('Tortolì', 39.93, 9.66), ('Susa', 45.14, 7.05), ('Castel di Sangro', 41.78, 14.11), ('Alessandria', 44.91, 8.61), ('Catanzaro', 38.91, 16.59), ('Melfi', 41.0, 15.65),
    ('Forlì', 44.22, 12.04), ('Pordenone', 45.96, 12.66), ('Vallo della Lucania', 40.23, 15.27), ('Nuoro', 40.32, 9.33), ('Savona', 44.31, 8.48), ('Brunico', 46.8, 11.94),
    ('Noto', 36.89, 15.07),
]
