# I disegni delle scene d'Italia per il disegno in alto dell'app: skyline e monumenti, una funzione per scena, nello stile delle scene del Lazio.
# Scritti da Claude il 27/12/2026: sono disegni originali, non copie di immagini di altri.
# Per cambiare una scena si corregge qui, si guarda con anteprima.py e si rigenera www/scene.js con genera.py.
from attrezzi import *

MARMO, MARMO2, COTTO, COTTO2, PIETRA, PIETRA2, OCRA, ROSA, PIOMBO, RAME, TEGOLA, ORO = '#efe6da', '#d9cdbd', '#b5653a', '#9c5230', '#d8cbb5', '#bfae93', '#e8cf9a', '#f0cfc0', '#9aa9b0', '#7fae9a', '#b5583a', '#f0c94a'
SCENE = {}
def S_(nome, *pezzi): SCENE[nome] = scena(nome, *pezzi)

# ---------------------------------------------------------------- MILANO: Duomo, Torre Velasca, grattacieli di Porta Nuova
def milano():
    s = monti([(-600, 62), (-300, 54), (-60, 64), (120, 52), (230, 60), (330, 50), (430, 58), (520, 50), (700, 62), (1000, 56)], '#bccdd8', neve=[3, 5, 7], d=8)
    s += piana('#a9c88a', '#8fbf6f', 79)
    # grattacieli
    s += P('M452 87V24l3.500-3h6l3.500 3v63z', '#8fb4c9') + S('M458.500 21V5', '#aab9c2', 1.3) + quadri(454.500, 28, 2, 5, 2, 55, '#35596f')
    s += R(474, 40, 13, 47, '#6a6e73') + R(491, 52, 12, 35, '#6a6e73')
    for x, y0 in ((474, 40), (491, 52)):
        s += ''.join(E(x + (2 if (i + j) % 2 else 9 + (x > 480) * -1), y0 + 4 + j * 6, 2.6, 1.5, '#5fae6a') for j in range(7 if x < 480 else 5) for i in range(1))
        s += quadri(x + 4.500, y0 + 3, 1, 0, 3, 40 if x < 480 else 28, '#35596f')
    s += P('M512 87V34l5-5 5 5v53z', '#a9bcc8') + quadri(514.500, 38, 1, 0, 5, 46, '#2c4a5e')
    # Torre Velasca
    s += R(396, 50, 12, 37, '#b0897a') + P('M392 50v-17h20v17l-4 6h-12z', '#b0897a') + quadri(394, 36, 4, 4.600, 2.400, 11, F1) + quadri(398.500, 58, 2, 4.500, 2.400, 26, F2) + P('M391 33h22l-3-3h-16z', '#8a5a44')
    # il Duomo: fianco e facciata
    s += R(276, 64, 62, 23, MARMO2) + archi(281, 84, 6, 9.500, 4, 11, F1)
    s += ''.join(P(f'M{n(277 + i * 9.500)} 64l1.500-11 1.500 11z', MARMO) for i in range(7))
    s += P('M214 87V63l32-25 32 25v24z', MARMO) + S('M224 87V56M235 87V47M257 87V47M268 87V56', MARMO2, 1.5)
    for x, y in ((214, 63), (224, 55.500), (235, 47), (246, 38), (257, 47), (268, 55.500), (278, 63)): s += P(f'M{n(x - 1.700)} {n(y)}l1.700-11 1.700 11z', MARMO)
    s += P('M300 53l2.500-33 2.500 33z', MARMO) + C(302.500, 19, 1.500, ORO) + P('M293 64v-11h19v11z', MARMO2) + archi(297, 62, 3, 5, 2.600, 4, F1)
    s += archi(217.500, 87, 1, 0, 4, 6, F1) + archi(227.500, 87, 1, 0, 4.500, 7, F1) + archi(242, 87, 1, 0, 8, 10, F1) + archi(260, 87, 1, 0, 4.500, 7, F1) + archi(270.500, 87, 1, 0, 4, 6, F1)
    s += archi(228, 70, 1, 0, 3.500, 6, F3) + archi(260.500, 70, 1, 0, 3.500, 6, F3) + archi(243.500, 62, 1, 0, 5, 9, F3)
    # il Castello Sforzesco, per gli schermi larghi
    s += R(604, 62, 86, 25, COTTO) + merli(604, 690, 62, 3, 3, COTTO) + R(598, 50, 14, 37, COTTO2) + R(684, 50, 14, 37, COTTO2) + merli(597, 613, 50, 3, 3, COTTO2) + merli(683, 699, 50, 3, 3, COTTO2)
    s += R(640, 44, 14, 43, COTTO2) + R(642, 32, 10, 12, COTTO) + R(644, 24, 6, 8, COTTO2) + P('M643 24l4-9 4 9z', '#7a8a92') + archi(644.500, 87, 1, 0, 5, 7, F1) + quadri(618, 70, 3, 7, 2.600, 4, F1) + quadri(660, 70, 3, 7, 2.600, 4, F1)
    s += pioppo(196, 87, 30) + pioppo(205, 87, 24) + pioppo(352, 87, 26) + pioppo(362, 87, 32) + pioppo(372, 87, 24) + pioppo(560, 87, 30) + pioppo(120, 87, 28) + pioppo(-40, 87, 30)
    return s
S_('milano', milano())

# ---------------------------------------------------------------- TORINO: Mole Antonelliana, Superga, le Alpi
def torino():
    s = monti([(-700, 54), (-420, 30), (-200, 50), (-40, 24), (110, 46), (200, 26), (270, 44), (340, 18), (410, 42), (470, 28), (560, 48), (700, 22), (900, 46), (1200, 30)], '#a7bccd', neve=[1, 3, 5, 7, 9, 11, 13])
    s += colli('#8fb59a', '#84b96e', 1)
    # Superga sul colle
    s += P('M420 87q40-36 110-34 60 4 110 34z', '#6fa35f')
    s += R(486, 44, 26, 12, OCRA) + cupola(499, 44, 8, PIOMBO, 1.25, lanterna=OCRA) + R(483, 36, 4, 20, OCRA) + R(511, 36, 4, 20, OCRA) + P('M482.500 36l2.500-5 2.500 5zM510.500 36l2.500-5 2.500 5z', PIOMBO) + colonne(492, 56, 4, 4, 1.500, 8, MARMO) + quadri(488, 48, 1, 0, 2, 3, F1) + quadri(508, 48, 1, 0, 2, 3, F1)
    # la Mole
    s += R(287, 64, 26, 23, PIETRA) + colonne(290, 87, 6, 4, 1.600, 12, MARMO) + P('M286 75h28v-2h-28z', MARMO) + quadri(290, 67, 6, 4, 1.800, 4, F1)
    s += P('M287 64Q288 46 295 42h10Q312 46 313 64z', '#8b979d') + S('M294 64q0-15 3-22M306 64q0-15-3-22M300 64V42', '#74828a', .8)
    s += R(295, 34, 10, 8, PIETRA) + colonne(296, 42, 4, 2.600, 1.200, 7, MARMO) + P('M294 34h12l-2-3h-8z', '#8b979d') + P('M297.500 31l2.500-26 2.500 26z', '#8b979d') + C(300, 4.500, 1.400, ORO)
    # la Gran Madre e le case lungo il Po
    s += R(210, 70, 34, 17, MARMO) + cupola(227, 70, 12, PIOMBO, .75) + colonne(214, 87, 7, 4.300, 1.600, 12, '#fff') + P('M211 75l16-7 16 7z', MARMO2)
    for x, h, c in ((250, 15, '#e8d6b8'), (263, 19, '#e3b9a0'), (330, 17, '#e8d6b8'), (346, 21, '#dcb68a'), (364, 16, '#e3b9a0'), (380, 20, '#e8d6b8'), (398, 15, '#dcb68a')):
        s += R(x, 87 - h, 13, h, c) + P(f'M{x - 1} {87 - h}h15l-2-3h-11z', TEGOLA) + quadri(x + 2, 87 - h + 3, 3, 3.600, 1.800, 2.600, F1) + quadri(x + 2, 87 - h + 9, 3, 3.600, 1.800, 2.600, F1)
    s += abete(196, 87, 1) + abete(560, 87, 1.1) + abete(574, 87, .9) + abete(150, 87, 1.1) + abete(-80, 87, 1.2)
    return s
S_('torino', torino())

# ---------------------------------------------------------------- VENEZIA: campanile e basilica di San Marco, Palazzo Ducale, la Salute, gondole
def venezia():
    s = P('M-940 68h2600v40H-940z', '#4aa7c4') + P('M-940 68h2600v5H-940z', '#86cbdb') + S('M-200 79h40M40 81h30M640 80h36M820 78h30', '#cdeaf2', 1.2)
    # isole lontane, per gli schermi larghi
    for x in (-160, 20, 640, 800):
        s += P(f'M{x} 68h110v-3h-110z', '#c9b596') + ''.join(R(x + 6 + i * 13, 56 - (i % 3) * 3, 12, 9 + (i % 3) * 3, c) for i, c in enumerate(('#e2574c', '#f0a92e', '#5fa8d3', '#e9a0b4', '#8fbf6f', '#f3ead6', '#e2574c'))) + R(x + 96, 40, 5, 25, COTTO) + P(f'M{x + 95} 40l3.500-8 3.500 8z', RAME)
    s += P('M186 77h368v9H186z', MARMO2) + P('M186 77h368v1.500H186z', '#fff')
    # la basilica
    s += R(234, 55, 56, 22, '#eadbc6') + archi(236.500, 77, 5, 10.700, 8.600, 5, '#c9a24b') + archi(239, 77, 5, 10.700, 3.600, 4, F1) + archi(238, 63, 5, 10.700, 5.500, 2, '#c9a24b')
    for x, r in ((246, 7.500), (262, 9), (278, 7.500)): s += cupola(x, 55, r, PIOMBO, 1.3) + P(f'M{n(x - 1.200)} {n(55 - r * 1.3 + .5)}v-3.500h2.400v3.500z', PIOMBO) + C(x, 55 - r * 1.3 - 4.500, 1.200, ORO)
    # il campanile
    s += R(296, 30, 11, 47, COTTO) + S('M299.700 77V31M303.400 77V31', COTTO2, .8) + R(295, 23, 13, 7.500, MARMO) + archi(296.300, 30, 4, 2.900, 1.900, 3, F1) + R(296, 17, 11, 6, COTTO) + P('M295.200 17l6.300-14 6.300 14z', RAME) + C(301.500, 2.500, 1.300, ORO)
    # le due colonne e il Palazzo Ducale
    s += R(310.500, 62, 1.600, 15, MARMO) + R(314.500, 62, 1.600, 15, MARMO) + R(309.700, 60, 3.200, 2, MARMO2) + R(313.700, 60, 3.200, 2, MARMO2)
    s += R(320, 50, 62, 15, ROSA) + R(320, 65, 62, 12, '#f8f1e6') + merli(320, 382, 50, 1.800, 2.400, '#fff') + archi(325, 61, 6, 9.800, 3.400, 3, F1)
    s += archi(321.300, 70.500, 17, 3.600, 2.300, 2, '#b9a58c') + archi(322, 77, 9, 6.800, 4.600, 3.500, F3)
    # la Salute
    s += R(455, 60, 30, 17, '#f3ead6') + P('M452 60h36l-3-4h-30z', MARMO2) + cupola(470, 56, 13, PIOMBO, 1.2, lanterna='#f3ead6') + cupola(492, 62, 6.500, PIOMBO, 1.2) + R(486, 62, 12, 15, '#f3ead6')
    s += R(499, 46, 3.400, 31, '#f3ead6') + P('M498.300 46l2.400-6 2.400 6z', PIOMBO) + archi(466.500, 77, 1, 0, 7, 7, F1) + quadri(459, 66, 2, 19, 3, 5, F3)
    s += R(504, 68, 44, 9, '#e8d6b8') + P('M503 68h46l-3-3h-40z', TEGOLA) + quadri(508, 71, 8, 5, 2, 3, F1)
    # case sul Canal Grande
    for x, h, c in ((190, 20, '#e9b98a'), (204, 25, '#e3b9a0'), (219, 18, '#f0cf9f'), (392, 22, '#e3b9a0'), (407, 27, '#f0cf9f'), (422, 20, '#e9b98a'), (437, 24, '#d98f6f')):
        s += R(x, 77 - h, 14, h, c) + P(f'M{x - 1} {77 - h}h16l-2-3h-12z', TEGOLA) + archi(x + 2, 77 - h + 9, 3, 4, 2.200, 3, F1) + archi(x + 2, 77 - h + 17, 3, 4, 2.200, 3, F2)
    # gondole e bricole
    for x in (214, 414):
        s += P(f'M{x} 82.500q12 3.500 26 0l3-4q-1 3-4 3.200-11 1.800-22 0-2-.200-3.500-2.700z', '#1d2127') + S(f'M{x + 21} 81v-8', '#1d2127', 1.3) + C(x + 21, 72, 1.300, '#1d2127') + S(f'M{x + 17} 83l8-11', '#7b5236', .9)
    s += S('M350 87v-8M353.500 87v-10M547 87v-9M183 87v-9', '#7b5236', 1.4) + gabbiani(330, 22)
    return s
S_('venezia', venezia())

# ---------------------------------------------------------------- FIRENZE: Duomo e campanile di Giotto, Palazzo Vecchio, Ponte Vecchio
def firenze():
    s = colli('#9dbfa6', '#86b86d', 2)
    s += ''.join(cipresso(x, y, h) for x, y, h in ((150, 76, 22), (164, 74, 26), (566, 74, 26), (580, 76, 20), (-60, 76, 24), (700, 76, 24), (716, 78, 20)))
    # il Duomo: navata, tamburo e cupola
    s += R(240, 62, 44, 25, MARMO) + S('M240 68h44M240 76h44', '#7d9a84', 1.2) + archi(246, 84, 4, 9.500, 3.400, 8, F1) + P('M238 62h48l-3-4h-42z', TEGOLA)
    s += R(281, 52, 38, 35, MARMO) + S('M281 60h38M281 70h38M281 80h38', '#7d9a84', 1.2) + ''.join(C(x, 56.500, 2, F1) for x in (288, 300, 312))
    s += P('M281 52C282 30 291 19 300 17C309 19 318 30 319 52z', TEGOLA) + S('M300 52V17M290.500 52C291 34 295 22 300 17M309.500 52C309 34 305 22 300 17', '#fff', 1.2)
    s += R(297.300, 9, 5.400, 8.500, '#fff') + P('M296 9l4-5.500 4 5.500z', '#fff') + C(300, 2.800, 1.400, ORO)
    s += P('M272 87V72q9-9 18 0v15z', MARMO2) + P('M310 87V72q9-9 18 0v15z', MARMO2) + P('M272 72q9-9 18 0zM310 72q9-9 18 0z', TEGOLA)
    # il campanile di Giotto
    s += R(222, 24, 13, 63, MARMO) + S('M222 34h13M222 46h13M222 58h13M222 70h13', '#c98f86', 1.2) + S('M222 30h13M222 40h13M222 52h13M222 64h13M222 78h13', '#7d9a84', .9)
    s += archi(224, 44, 2, 5, 2.400, 4, F1) + archi(224, 56, 2, 5, 2.400, 4, F1) + archi(225.500, 34, 1, 0, 6, 5, F1) + P('M221 24h15v-2.500h-15z', MARMO2)
    # Palazzo Vecchio
    s += R(372, 52, 36, 35, '#c9a36b') + P('M370 52h40v-5h-40z', '#b88f58') + merli(370, 410, 47, 2.500, 3, '#b88f58') + archi(377, 64, 4, 8, 3, 3, F1) + archi(377, 76, 4, 8, 3, 3, F1)
    s += R(385, 24, 9, 23, '#c9a36b') + P('M383 24h13v-5h-13z', '#b88f58') + merli(383, 396, 19, 2.200, 2.500, '#b88f58') + R(387, 11, 5, 8, '#c9a36b') + P('M386 11l3.500-7 3.500 7z', TEGOLA) + C(390, 30, 2, '#f3ead6')
    # case e Ponte Vecchio sull'Arno
    for x, h, c in ((338, 20, '#e8d6b8'), (352, 24, '#e9b98a'), (414, 20, '#f0cf9f'), (428, 16, '#e8d6b8')):
        s += R(x, 87 - h, 13, h, c) + P(f'M{x - 1} {87 - h}h15l-2-3h-11z', TEGOLA) + quadri(x + 2, 87 - h + 4, 3, 3.600, 1.800, 2.600, F1) + quadri(x + 2, 87 - h + 11, 3, 3.600, 1.800, 2.600, F2)
    s += P('M444 78h96v10h-96z', '#5fa8d3') + P('M446 87V74h92v13h-8q-1-9-11-9t-11 9h-8q-1-9-11-9t-11 9h-8q-1-9-11-9t-11 9z', '#d9b283')
    s += R(448, 62, 88, 12, '#e8b96a') + P('M447 62h90l-2-3h-86z', TEGOLA) + quadri(451, 65, 11, 7.800, 3, 3.500, F1) + R(483, 58, 18, 4, '#f0cf9f') + P('M482 58h20l-2-2.500h-16z', TEGOLA)
    s += ''.join(cipresso(x, 87, h) for x, h in ((200, 26), (208, 20), (548, 24)))
    return s
S_('firenze', firenze())

# ---------------------------------------------------------------- PISA: Torre pendente, Duomo, Battistero
def pisa():
    s = monti([(-600, 66), (-200, 56), (60, 66), (240, 54), (420, 64), (620, 52), (900, 64)], '#a9c1b4') + piana('#9fca7c', '#86bd66', 79)
    # il Battistero
    s += R(196, 60, 36, 27, MARMO) + archi(199, 87, 6, 5.400, 3.200, 8, MARMO2) + archi(211.500, 87, 1, 0, 5, 7, F1) + archi(198.500, 68, 9, 3.600, 2, 3.500, F3)
    s += P('M195 60l3-4h32l3 4z', MARMO2) + ''.join(P(f'M{n(198 + i * 4.600)} 56l1.300-5 1.300 5z', MARMO) for i in range(7))
    s += P('M199 56Q200 38 214 34V56z', TEGOLA) + P('M229 56Q228 38 214 34V56z', PIOMBO) + P('M212.300 34v-4h3.400v4z', MARMO) + C(214, 28.500, 1.500, ORO)
    # il Duomo
    s += R(258, 62, 78, 25, MARMO) + S('M258 68h78M258 75h78M258 82h78', '#b9b3a6', .8) + archi(262, 86, 9, 8.300, 3.400, 6, MARMO2) + P('M256 62h82l-3-4h-76z', PIOMBO)
    s += R(326, 50, 30, 37, MARMO) + P('M324 50l17-10 17 10z', MARMO2) + ''.join(archi(328.500, y, 7, 3.800, 2.200, 3, F3) for y in (58, 65, 72)) + archi(331, 87, 3, 8, 4, 7, F1)
    s += E(296, 56, 9, 9, PIOMBO) + R(287, 54, 18, 8, MARMO) + archi(289, 61, 4, 4.200, 2.400, 3, F3) + C(296, 45.500, 1.400, ORO)
    # la Torre pendente
    t = R(-9, -52, 18, 52, MARMO)
    for i in range(6): t += archi(-8, -4 - i * 8, 6, 2.800, 1.800, 3.500, F3) + P(f'M-10 {-8 * i - 8.400}h20v1.400h-20z', MARMO2)
    t += archi(-7.500, -1, 5, 3.200, 2, 4, MARMO2) + R(-6.500, -60, 13, 8, MARMO) + archi(-5.500, -53.500, 4, 3, 1.900, 3, F1) + P('M-7.500 -60h15v-1.500h-15z', MARMO2) + S('M0 -61.500v-6', '#8a6a4a', 1) + P('M0 -67.500h5v3h-5z', '#d6453c')
    s += T(430, 88, 1, t, rot=5)
    s += ''.join(pino(x, 87, k) for x, k in ((470, .6), (500, .5), (160, .6), (560, .55), (-40, .6), (640, .6)))
    s += P('M380 87V70h22v17z', OCRA) + P('M378.500 70h25l-3-4h-19z', TEGOLA) + quadri(383, 74, 3, 6, 2.600, 4, F1)
    return s
S_('pisa', pisa())

# ---------------------------------------------------------------- NAPOLI: Vesuvio, golfo, Castel dell'Ovo, Maschio Angioino, pino
def napoli():
    s = P('M300 74Q380 70 420 34q8-8 18-4l14 10q8-10 22-6 40 34 126 40z', '#8194ad') + P('M420 34q8-8 18-4l14 10-8 6-12-6-10 4zM452 40q8-10 22-6l8 8-14 2z', '#9aacc2') + fumo(431, 31, .6)
    s += P('M-940 74Q-500 62-100 70t500 2 700 0 500 2v40H-940z', '#93aabb')
    s += P('M-940 72h2600v36H-940z', '#3f9acb') + P('M-940 72h2600v5H-940z', '#6fb9dc') + S('M330 80h30M400 84h26M470 79h30M520 85h24M650 82h40', '#cbe8f5', 1.2)
    # la citta' che scende al mare
    s += P('M-200 74q150-34 300-30 80 2 130 22l110 8v14H-200z', '#b7c9a4')
    for x, y, h, c in ((186, 62, 12, '#f0cf9f'), (199, 58, 14, '#e9b98a'), (213, 56, 13, '#f3ead6'), (227, 60, 15, '#e3b9a0'), (242, 62, 13, '#f0cf9f'), (256, 64, 12, '#f3ead6'), (270, 66, 11, '#e9b98a'), (284, 68, 10, '#f0cf9f'), (206, 46, 11, '#f3ead6'), (220, 44, 11, '#e9b98a'), (234, 48, 11, '#f0cf9f'), (160, 60, 13, '#e3b9a0'), (140, 56, 14, '#f3ead6'), (120, 58, 13, '#f0cf9f')):
        s += R(x, y, 12, h + 2, c) + quadri(x + 2, y + 2.500, 3, 3.300, 1.700, 2.400, F1) + quadri(x + 2, y + 7, 3, 3.300, 1.700, 2.400, F2)
    s += R(228, 28, 26, 9, '#e8d6b8') + merli(228, 254, 28, 2.200, 2, '#e8d6b8') + P('M222 46q20-14 40-2l4 6h-48z', '#8fae62')   # Castel Sant'Elmo sul Vomero
    # Maschio Angioino
    s += R(300, 66, 40, 16, '#8a7f76') + ''.join(R(x, 58, 9, 24, '#6f665f') + merli(x - 1, x + 10, 58, 2.200, 2.600, '#6f665f') for x in (296, 315, 336)) + R(306, 62, 8, 20, '#f3ead6') + archi(307.500, 82, 1, 0, 5, 9, F1) + quadri(326, 70, 2, 5, 2, 3, F1)
    # Castel dell'Ovo sul suo isolotto
    s += P('M372 84q24-5 52 0z', '#b9a37f') + P('M378 82V66h16v-5h18v9h8v12z', '#d9b283') + merli(394, 412, 61, 2.200, 2, '#d9b283') + quadri(382, 70, 2, 6, 2.200, 3, F1) + quadri(398, 66, 3, 5, 2.200, 3, F1) + archi(403, 82, 1, 0, 4, 5, F2) + S('M346 83h30', '#b9a37f', 2)
    s += barca(476, 80, .8) + barca(516, 78, .55, '#2c4a5e') + nave(600, 80, .9) + gabbiani(250, 20)
    s += T(206, 88, 1.05, PINO)
    return s
S_('napoli', napoli())

CASE = ['#e9b98a', '#f0cf9f', '#e3b9a0', '#f3ead6', '#d98f6f', '#e8d6b8', '#dcb68a']
def case(x0, x1, y, hmin=14, hvar=9, w=12, salto=0, tetti=TEGOLA, passo=None):
    """Una fila di case di citta' da x0 a x1 con la base a y: altezze e colori variano con la posizione. Pochi tracciati: uno per colore."""
    muri, tt, f1, f2, i, x = {}, '', '', '', 0, x0
    while x + w <= x1 + .1:
        h = hmin + (i * 7 + int(x0)) % (hvar + 1); yy = y - (i * 5 % (salto + 1) if salto else 0); c = CASE[(i * 3 + int(x0)) % 7]; q = (w - 3.4) / 3
        muri[c] = muri.get(c, '') + f'M{n(x)} {n(yy - h)}h{n(w)}v{n(h + y - yy)}h{n(-w)}z'
        tt += f'M{n(x - .8)} {n(yy - h)}h{n(w + 1.6)}l-2-2.800h{n(-(w - 2.4))}z'
        f1 += ''.join(f'M{n(x + 2 + j * q)} {n(yy - h + 3)}h1.700v2.400h-1.700z' for j in range(3))
        if h > 13: f2 += ''.join(f'M{n(x + 2 + j * q)} {n(yy - h + 8.5)}h1.700v2.400h-1.700z' for j in range(3))
        x += passo or w + 1; i += 1
    return ''.join(P(d, c) for c, d in muri.items()) + P(tt, tetti) + P(f1, F1) + (P(f2, F2) if f2 else '')

# ---------------------------------------------------------------- GENOVA: la Lanterna, la citta' che sale sui monti, il porto
def genova():
    s = monti([(-600, 52), (-300, 36), (-80, 48), (120, 30), (260, 42), (380, 24), (500, 38), (680, 28), (900, 46)], '#7fa58a')
    s += R(372, 19.500, 14, 5, PIETRA) + merli(372, 386, 19.500, 2, 1.600, PIETRA) + R(112, 26, 14, 5, PIETRA) + merli(112, 126, 26, 2, 1.600, PIETRA) + R(672, 23.500, 14, 5, PIETRA)
    for y, x0, x1, k in ((54, 262, 540, 0), (70, 246, 552, 4)):
        s += case(x0 + k, x1, y, 12, 9, 12, 0)
    s += case(-120, 170, 70, 10, 7, 13, passo=22) + case(566, 860, 70, 10, 7, 13, passo=22)
    s += R(340, 30, 5, 22, '#e8d6b8') + P('M339 30l3.500-7 3.500 7z', PIOMBO) + cupola(430, 44, 7, PIOMBO, 1.2, lanterna='#f3ead6') + R(423, 44, 14, 8, '#f3ead6')
    s += P('M-940 72h2600v36H-940z', '#3f9acb') + P('M-940 72h2600v5H-940z', '#6fb9dc') + S('M250 80h30M330 84h26M470 79h30M520 85h24M650 82h40M40 81h34', '#cbe8f5', 1.2)
    # la Lanterna
    s += P('M186 80q10-16 30-16t26 16z', '#7f867d') + R(209, 42, 12, 23, '#e8d6b8') + P('M207 42h16v-2.500h-16z', PIETRA2) + R(211.500, 23, 7, 17, '#e8d6b8') + P('M210 23h10v-2h-10z', PIETRA2)
    s += R(213, 15.500, 4, 5.500, '#35596f') + P('M212 15.500l3-5 3 5z', '#7a8a92') + R(211.500, 48, 7, 7, '#fff') + S('M215 48v7M211.500 51.500h7', '#d6453c', 1.6) + quadri(214, 30, 1, 0, 2, 3, F1)
    # gru, navi e il Bigo
    s += S('M296 78V58h20v20M291 58h36M316 58l13-9M306 58V50h6', '#d6453c', 1.6) + nave(372, 80, 1) + S('M452 78V50M452 52l-15 11M452 52l15 11M452 54l-9 17M452 54l9 17', '#fff', 1.3) + barca(506, 80, .6)
    return s
S_('genova', genova())

# ---------------------------------------------------------------- AOSTA: Cervino, Monte Bianco, castello di Fenis
def aosta():
    s = monti([(-600, 40), (-380, 16), (-200, 38), (-40, 12), (100, 36), (190, 22), (262, 40), (322, 6), (346, 30), (420, 22), (500, 42), (600, 14), (760, 38), (1000, 18)], '#9fb6c9', neve=[1, 3, 5, 7, 9, 11, 13], d=17)
    s += P('M-940 82C-500 60-100 78 100 66s160-12 260 0 200 16 320 4 500 6 980 8v30H-940z', '#6f9f7c') + P('M-940 88C-520 78-140 86 120 83s280 5 400 1 680 2 1140 2v20H-940z', '#79b266')
    # il castello di Fenis
    s += R(246, 64, 88, 23, PIETRA2) + merli(246, 334, 64, 2.600, 2.600, PIETRA2, coda=True) + archi(286, 87, 1, 0, 7, 8, F1)
    for x, y, w in ((243, 48, 11), (268, 54, 8), (326, 46, 12), (306, 56, 8)):
        s += R(x, y, w, 87 - y, PIETRA) + P(f'M{n(x - 1.500)} {y}l{n(w / 2 + 1.500)} {n(-w - 2)} {n(w / 2 + 1.500)} {n(w + 2)}z', '#59656e') + quadri(x + w / 2 - 1, y + 5, 1, 0, 2, 3.500, F1)
    s += R(283, 36, 14, 51, '#cdbfa8') + merli(282, 298, 36, 2.600, 2.600, '#cdbfa8', coda=True) + quadri(288.500, 43, 1, 0, 3, 4, F1) + quadri(288.500, 55, 1, 0, 3, 4, F2) + S('M290 33.500V25', '#8a6a4a', 1) + P('M290 25h6v3.500h-6z', '#d6453c')
    # baita, funivia, abeti
    s += R(396, 72, 22, 9, '#f3ead6') + R(396, 66, 22, 6, '#8a5a44') + P('M393 66l14-8 14 8z', '#5c4539') + quadri(400, 74, 3, 6, 2.600, 3, F1)
    s += S('M430 74L600 24', '#59656e', .9) + R(486, 53, 9, 6.500, '#d6453c', 1.5) + S('M490.500 53v-4.500', '#59656e', .9) + S('M448 87V70M556 87V38', '#59656e', 1.6)
    s += ''.join(abete(x, y, k) for x, y, k in ((190, 87, 1.2), (204, 86, 1), (220, 87, 1.1), (350, 87, 1.2), (366, 86, 1), (380, 87, 1.1), (432, 87, 1.2), (520, 87, 1.2), (536, 86, 1), (150, 87, 1.2), (100, 86, 1.1), (600, 87, 1.2), (-60, 87, 1.2)))
    return s
S_('aosta', aosta())

# ---------------------------------------------------------------- LAGHI (Como, Maggiore, Lecco, Varese): monti, villa con la loggia, battello
def laghi():
    s = monti([(-600, 44), (-300, 24), (-100, 44), (60, 20), (200, 46), (360, 16), (520, 44), (700, 22), (1000, 42)], '#9fb6c9', neve=[1, 3, 5, 7], d=13)
    s += P('M-940 76L-300 60-60 30 120 62 240 74H-940z', '#5f9470') + P('M300 74L430 44 520 26 640 50 800 34 1100 74z', '#6a9f78')
    s += P('M-940 72h2600v36H-940z', '#4a9bc6') + P('M-940 72h2600v5H-940z', '#7cc0de') + S('M300 80h30M352 84h26M30 81h34M640 83h40', '#d3ecf6', 1.2)
    # il promontorio con la villa e la loggia
    s += P('M180 80q22-26 66-22 36 4 52 22z', '#4f8f5c') + R(208, 56, 20, 13, '#f3ead6') + P('M206.500 56h23l-3-4h-17z', TEGOLA) + quadri(211, 59, 3, 5.500, 2.400, 3.500, F1)
    s += R(232, 60, 26, 9, '#f6efe4') + archi(234.500, 69, 3, 8, 5, 4, F1) + P('M231 60h28v-2h-28z', MARMO2) + ''.join(cipresso(x, 70, h) for x, h in ((200, 20), (262, 18), (268, 22), (194, 15))) + P('M198 76q40-8 84 0v4h-84z', '#d9cdbd')
    # il paese sull'altra riva, con il campanile
    s += case(402, 540, 74, 10, 7, 12) + case(416, 520, 62, 9, 5, 12) + R(456, 34, 7, 28, '#e8d6b8') + P('M455 34l4.500-10 4.500 10z', '#8a5a44') + archi(457.500, 44, 1, 0, 4, 4, F1) + case(566, 760, 74, 10, 7, 12, passo=20) + case(-140, 160, 76, 9, 6, 12, passo=20)
    # il battello e le vele
    s += T(340, 80, 1, '<path d="M-24 0h48l-5 6h-38z" fill="#fff"/><path d="M-17 0v-5h32v5z" fill="#f3ead6"/><path d="M-4-5v-7h6v7z" fill="#2d4b5f"/><path d="M-24 1.500h48" stroke="#d6453c" stroke-width="1.200"/>' + quadri(-14, -3.800, 7, 4, 2, 1.600, '#35596f')) + barca(390, 80, .55) + barca(296, 78, .45)
    return s
S_('laghi', laghi())

# ---------------------------------------------------------------- BERGAMO: Citta' Alta sul colle, con le mura
def bergamo():
    s = monti([(-600, 50), (-300, 34), (-100, 46), (100, 30), (260, 42), (400, 24), (540, 40), (760, 28), (1000, 46)], '#9fb6c9', neve=[3, 5, 7], d=11)
    s += P('M-940 88C-400 86 0 82 150 70s130-20 220-20 170 8 250 20 280 16 1040 18v20H-940z', '#74ac62')
    s += case(232, 500, 60, 10, 7, 11, salto=3)
    for x, y, w, c, t in ((300, 26, 7, '#a89c8a', None), (330, 20, 8, PIETRA2, '#59656e'), (352, 28, 6, '#e8d6b8', RAME), (452, 36, 7, PIETRA2, None)):
        s += R(x, y, w, 60 - y, c) + (P(f'M{n(x - 1)} {y}l{n(w / 2 + 1)} -8 {n(w / 2 + 1)} 8z', t) if t else merli(x - 1, x + w + 1, y, 2, 2, c)) + archi(x + w / 2 - 1.300, y + 8, 1, 0, 2.600, 3, F1)
    s += R(366, 44, 16, 16, '#f3ead6') + cupola(374, 44, 8, PIOMBO, 1.2, lanterna='#f3ead6') + R(392, 46, 12, 14, ROSA) + cupola(398, 46, 5, RAME, 1.3) + R(460, 48, 30, 12, PIETRA) + merli(460, 490, 48, 2.400, 2, PIETRA)
    s += P('M182 80q88-20 196-18t172 18v8H182z', '#c2b196') + S('M182 80q88-20 196-18t172 18', '#e6dac6', 1.6) + S('M236 87V71M290 87V65M344 87V63M398 87V63M452 87V66M506 87V72', '#a9977c', 1.2)
    s += ''.join(cipresso(x, y, h) for x, y, h in ((214, 74, 16), (222, 72, 20), (516, 72, 18), (526, 76, 14)))
    return s
S_('bergamo', bergamo())

# ---------------------------------------------------------------- PIANURA PADANA: pioppi, cascina, campanile, risaie
def pianura():
    s = monti([(-600, 64), (-300, 56), (-60, 66), (120, 54), (230, 62), (330, 52), (430, 60), (520, 52), (700, 64), (1000, 58)], '#c3d2dc', neve=[3, 5, 7], d=7)
    s += P('M-940 77h2600v30H-940z', '#b9d38f') + P('M-940 80h2600v3H-940z', '#e2d77e') + P('M-940 83h2600v24H-940z', '#93c46f') + P('M180 84.500h150v2.500H180zM420 84.500h200v2.500H420z', '#a8d6e6')
    s += ''.join(pioppo(x, 80, 24 + (i % 3) * 3) for i, x in enumerate(range(188, 262, 9))) + ''.join(pioppo(x, 80, 24 + (i % 3) * 3) for i, x in enumerate(range(476, 540, 9))) + ''.join(pioppo(x, 80, 26) for x in range(-160, 160, 26)) + ''.join(pioppo(x, 80, 26) for x in range(600, 900, 26))
    # il campanile (come il Torrazzo) e la chiesa
    s += R(296, 26, 11, 54, COTTO) + S('M296 40h11M296 54h11', COTTO2, 1) + R(297.500, 15, 8, 11, COTTO2) + P('M297 15l4.500-12 4.500 12z', COTTO) + archi(299.500, 24, 2, 3.200, 2, 3.500, F1) + C(301.500, 46, 2.400, '#f3ead6')
    s += R(309, 58, 30, 22, '#e3b9a0') + P('M307 58l17-9 17 9z', COTTO) + C(324, 64, 2.600, F1) + archi(321, 80, 1, 0, 6, 7, F1)
    # la cascina
    s += R(386, 62, 70, 18, '#e9b98a') + P('M384 62h74l-5-6h-64z', TEGOLA) + archi(390, 80, 5, 9, 6, 6, F1) + quadri(392, 66, 5, 9, 3, 3.500, F2) + R(438, 66, 18, 14, '#d9b283') + archi(442, 80, 1, 0, 8, 8, F3) + R(362, 60, 9, 20, '#cfd4d6') + P('M361.500 60q5-6 10 0z', '#aab2b6')
    s += S('M562 76q3-4 6 0 3-4 6 0', '#fff', 1.4) + S('M246 76q3-4 6 0', '#fff', 1.4)
    return s
S_('pianura', pianura())

# ---------------------------------------------------------------- VERONA: Arena, Torre dei Lamberti, Ponte Scaligero
def verona():
    s = colli('#9dbfa6', '#86b86d', 1) + ''.join(cipresso(x, y, h) for x, y, h in ((160, 74, 22), (170, 72, 26), (560, 72, 24), (574, 76, 18)))
    # l'Arena
    A = '#e3b7a0'
    s += P('M222 87V62q0-7 9-7h100q9 0 9 7v25z', A) + archi(227, 87, 12, 9.300, 5.600, 6, F1) + archi(227, 71, 12, 9.300, 5.600, 4, F2) + P('M222 62q0-7 9-7h100q9 0 9 7z', '#d19f88', ' opacity=".5"')
    s += R(240, 34, 30, 22, A) + archi(242, 54, 3, 9.500, 5.600, 4, '#9cc9e6') + archi(242, 45, 3, 9.500, 5.600, 3, '#9cc9e6') + P('M240 34h30v-2h-30z', '#d19f88')
    # la Torre dei Lamberti e le case di piazza Erbe
    s += R(372, 24, 9, 63, COTTO) + S('M372 60h9M372 66h9M372 72h9M372 78h9', MARMO, 1.6) + R(371, 16, 11, 8, MARMO) + archi(372.500, 23, 3, 3.200, 2, 3, F1) + P('M372.500 16l4-9 4 9z', MARMO2) + C(376.500, 40, 2.300, '#f3ead6')
    s += case(346, 372, 87, 16, 6, 12) + case(382, 422, 87, 16, 8, 12)
    # il Ponte Scaligero sull'Adige
    s += P('M430 80h130v8H430z', '#5fa8d3') + P('M430 87V66h112v21h-10q-2-13-16-13t-16 13h-10q-2-13-16-13t-16 13h-6z', COTTO) + merli(430, 542, 66, 2.600, 3, COTTO, coda=True) + R(478, 52, 12, 14, COTTO2) + merli(477, 491, 52, 2.600, 3, COTTO2, coda=True) + quadri(482.500, 58, 1, 0, 3, 4, F1)
    s += R(196, 70, 20, 17, '#e8d6b8') + P('M194.500 70h23l-3-4h-17z', TEGOLA) + quadri(199, 74, 3, 5.500, 2.400, 3.500, F1)
    return s
S_('verona', verona())

# ---------------------------------------------------------------- PADOVA: la basilica del Santo, il Palazzo della Ragione, i Colli Euganei
def padova():
    s = P('M-940 80L-300 78-220 54-170 70-110 46-40 78 600 78 660 56 720 76 790 50 860 78 1660 80v30H-940z', '#8fae9a') + piana('#a9c88a', '#8fbf6f', 79)
    B = '#cf9a78'
    s += R(232, 56, 124, 31, B) + P('M222 87V60l17-13 17 13v27z', '#d9a686') + archi(226.500, 68, 6, 4.400, 2.600, 3.500, F3) + C(239, 56, 2.600, F1) + archi(236, 87, 1, 0, 6, 8, F1)
    for x, r in ((270, 9), (294, 11), (318, 9), (340, 8)): s += R(x - r, 50, r * 2, 6, B) + cupola(x, 50, r, PIOMBO, 1.15, lanterna=B)
    s += P('M302 39l4-20 4 20z', PIOMBO) + C(306, 18, 1.300, ORO)
    for x, y in ((281, 24), (328, 20)): s += R(x, y, 4.400, 56 - y, B) + archi(x + .7, y + 8, 1, 0, 3, 3, F1) + P(f'M{n(x - 1)} {y}l3.200-10 3.200 10z', PIOMBO)
    s += archi(262, 84, 9, 10, 4, 9, F1)
    # il Palazzo della Ragione
    s += R(396, 60, 92, 27, '#e8d6b8') + P('M392 60q50-26 100 0z', PIOMBO) + archi(399, 73, 13, 6.800, 4, 3.500, F3) + archi(399, 87, 9, 9.900, 6.400, 6, F1) + P('M394 74.500h96v-1.500h-96z', MARMO)
    s += R(494, 34, 8, 53, '#d9b283') + merli(493, 503, 34, 2, 2.400, '#d9b283') + C(498, 46, 2.300, '#f3ead6')
    s += ''.join(pioppo(x, 87, h) for x, h in ((196, 28), (206, 22), (366, 24), (376, 30), (520, 26), (530, 22), (150, 26), (580, 28)))
    return s
S_('padova', padova())

# ---------------------------------------------------------------- DOLOMITI (Trento, Bolzano, Belluno): Tre Cime, chiesetta, maso
def dolomiti():
    R1, R2, G1 = '#dcb9a2', '#bd937d', '#d6cabb'
    s = P('M-940 70L-700 40-640 50-600 22-560 46-500 30-440 60-300 44-200 64-60 40 0 56 60 44 120 66H-940z', '#cdb3a6') + P('M560 70l40-30 30 12 40-36 30 30 50-20 60 44 100-30 80 24 200-10 480 30v40H560z', '#cdb3a6')
    s += P('M150 76l40-12 30 6 50-10 60 6 50-8 60 10 50-4 70 14H150z', G1)
    # le Tre Cime
    for x0, x1, top, sp in ((236, 268, 26, 1), (276, 330, 8, 0), (338, 386, 18, 2)):
        m = (x0 + x1) / 2
        s += P(f'M{x0 - 4} 72L{x0 + 2} {top + 14}l4-{6 + sp} {n((x1 - x0) / 2 - 8)}-8 6 3 {n((x1 - x0) / 2 - 8)} 4 4 {8 + sp}L{x1 + 5} 72z', R1) + P(f'M{n(m + 4)} {top + 3}l{n((x1 - x0) / 2 - 8)} 4 4 {8 + sp}L{x1 + 5} 72H{n(m + 8)}z', R2) + S(f'M{n(x0 + 8)} {top + 22}v30M{n(m - 4)} {top + 12}v44', R2, .8)
    s += P('M-940 84C-500 70-100 82 100 74s160-10 260-2 200 10 320 2 500 6 980 10v30H-940z', '#7fb46b') + P('M-940 88C-520 80-140 86 120 84s280 4 400 0 680 2 1140 2v20H-940z', '#6fa85c')
    # chiesetta con il campanile a cipolla, maso
    s += R(432, 60, 22, 16, '#f6f1e6') + P('M430 60l13-11 13 11z', '#8a5a44') + archi(436, 72, 2, 9, 3, 4, F1) + R(454, 44, 7, 32, '#f6f1e6') + P('M453 44q-3-7 4.500-11 7.500 4 4.500 11z', '#a8452f') + S('M457.500 33v-7', '#a8452f', 1.2) + archi(455.800, 54, 1, 0, 3.400, 3, F1)
    s += R(196, 70, 26, 9, '#f6f1e6') + R(196, 63, 26, 7, '#8a5a44') + P('M192 63l17-9 17 9z', '#5c4539') + quadri(200, 72, 3, 7.500, 3, 3.500, F1) + S('M197 66.500h24', '#d6453c', 1.4)
    s += ''.join(abete(x, y, k) for x, y, k in ((230, 82, 1.1), (244, 84, 1), (400, 80, 1.2), (414, 82, 1), (480, 80, 1.2), (494, 83, 1), (508, 81, 1.1), (528, 84, 1.2), (160, 82, 1.2), (120, 84, 1.1), (580, 82, 1.2), (640, 84, 1.2), (-40, 84, 1.2)))
    return s
S_('dolomiti', dolomiti())

# ---------------------------------------------------------------- TRIESTE: castello di Miramare, faro della Vittoria, le vele
def trieste():
    s = monti([(-600, 56), (-300, 46), (-60, 54), (140, 42), (320, 50), (460, 38), (620, 48), (900, 40)], '#8fae93')
    s += case(446, 548, 70, 12, 8, 12) + R(470, 52, 34, 18, '#f3ead6') + quadri(473, 56, 7, 4.500, 2.200, 3, F1) + quadri(473, 62, 7, 4.500, 2.200, 3, F2) + R(483, 44, 8, 8, '#f3ead6') + P('M482 44l5-5 5 5z', RAME) + C(487, 48, 1.800, F1)
    s += P('M-940 72h2600v36H-940z', '#3f9acb') + P('M-940 72h2600v5H-940z', '#6fb9dc') + S('M300 80h30M330 85h26M40 81h34M650 82h40', '#cbe8f5', 1.2)
    # Miramare sullo scoglio
    B = '#f6f1e6'
    s += P('M186 84q8-24 44-26t64 10l14 16z', '#8c9a84') + P('M186 84q8-10 30-12', '#7a8873') + T(196, 62, .42, PINO) + T(210, 59, .5, PINO) + T(294, 68, .42, PINO)
    s += R(222, 46, 38, 20, B) + merli(222, 260, 46, 2.400, 2.200, B) + R(250, 28, 14, 38, B) + merli(249, 265, 28, 2.400, 2.400, B) + R(264, 54, 22, 12, B) + merli(264, 286, 54, 2.400, 2, B)
    s += quadri(225, 50, 4, 6, 2.600, 3.500, F1) + quadri(225, 58, 4, 6, 2.600, 3.500, F2) + archi(254.500, 40, 1, 0, 5, 5, F1) + quadri(267, 58, 3, 6, 2.600, 3.500, F1) + S('M257 25.500v-8', '#8a6a4a', 1) + P('M257 17.500h6v3.500h-6z', '#d6453c')
    # il faro della Vittoria sul colle
    s += P('M398 72q20-16 50 0z', '#7c9a76') + P('M417 64L419 28h5l2 36z', '#f3ead6') + R(416, 62, 11, 5, MARMO2) + R(418.500, 22, 6, 6, '#35596f') + P('M417.500 22l4-5 4 5z', RAME) + C(421.500, 16, 1.200, RAME)
    s += barca(322, 80, .8) + barca(346, 78, .5) + barca(366, 82, .65) + barca(388, 79, .45) + barca(308, 78, .4) + barca(600, 80, .7) + barca(640, 78, .5) + gabbiani(300, 24)
    return s
S_('trieste', trieste())

# ---------------------------------------------------------------- BOLOGNA: le Due Torri, San Petronio, i portici, San Luca
def bologna():
    s = colli('#9dbfa6', '#86b86d', 1)
    # San Luca sul colle
    s += P('M430 87q30-40 90-40t90 40z', '#6fa35f') + R(506, 36, 22, 11, '#e9a070') + cupola(517, 36, 8, '#c98f6f', 1, lanterna='#e9a070') + R(498, 40, 8, 7, '#e9a070') + R(528, 40, 8, 7, '#e9a070') + S('M498 47q-30 10-52 38', '#e9a070', 2.4) + S('M498 47q-30 10-52 38', F3, 1, ' stroke-dasharray="1.2 2.6"')
    # San Petronio
    s += P('M206 87V52l22-12 22 12v35z', '#b07a5a') + P('M206 87V70h44v17z', ROSA) + S('M206 76h44M206 82h44', '#fff', 1) + archi(211, 87, 1, 0, 6, 8, F1) + archi(224, 87, 1, 0, 8, 11, F1) + archi(239, 87, 1, 0, 6, 8, F1) + C(228, 56, 3, F1)
    # le case con i portici
    for i, x in enumerate(range(254, 420, 15)):
        if 292 <= x <= 322: continue
        h = 20 + (i * 7) % 8
        s += R(x, 87 - h, 14, h, ['#d98f6f', '#e9a070', '#e8b96a', '#c9714f', '#e3b9a0'][i % 5]) + P(f'M{x - 1} {87 - h}h16l-2-3h-12z', TEGOLA) + archi(x + 1.500, 87, 2, 6, 4.600, 4.500, F1) + quadri(x + 2.500, 87 - h + 4, 3, 3.600, 1.800, 2.800, F2)
    # la Garisenda (piu' bassa e pendente) e gli Asinelli
    s += T(322, 88, 1, R(-4.500, -36, 9, 36, '#b9825f') + merli(-5.500, 5.500, -36, 2.200, 2, '#b9825f') + quadri(-1, -26, 1, 0, 2, 3, F1), rot=5)
    s += P('M294 87V72h14v15z', '#c08a66') + merli(293, 309, 72, 2.300, 2.200, '#c08a66') + P('M296.500 72L297.500 16h7l1 56z', '#c9916c') + P('M296 16h10v-2.500h-10z', '#b07a5a') + merli(296, 306, 13.500, 2, 2, '#b07a5a') + R(299, 6, 4, 6, '#c9916c') + P('M298 6l3-5 3 5z', RAME) + quadri(300, 30, 1, 0, 2, 3, F1) + quadri(300, 50, 1, 0, 2, 3, F1)
    s += ''.join(cipresso(x, y, h) for x, y, h in ((186, 86, 20), (194, 86, 26), (540, 62, 14), (480, 58, 12)))
    return s
S_('bologna', bologna())

# ---------------------------------------------------------------- RIMINI e la riviera: la ruota, l'Arco d'Augusto, San Marino sul monte, gli ombrelloni
def rimini():
    s = P('M-940 72L60 70 150 62 210 34l8-6 6 5 10-8 8 7 10-5 8 9L330 62l120 8 1210 2v30H-940z', '#8fae9a')
    s += ''.join(R(x, y, 3, 6, PIETRA) + merli(x - .500, x + 3.500, y, 1.200, 1.300, PIETRA) for x, y in ((216.500, 23), (233, 21), (249.500, 23)))
    s += P('M-940 72h2600v12H-940z', '#3f9acb') + P('M-940 72h2600v4H-940z', '#6fb9dc') + P('M-940 82C-400 78 100 84 360 83s700-3 1300 0v22H-940z', '#f1dca6')
    # la ruota panoramica
    s += S('M292 82l12-34 12 34', '#aab2b6', 1.6) + f'<circle cx="304" cy="46" r="22" fill="none" stroke="#e7ecef" stroke-width="1.600"/>' + S(''.join(f'M304 46l{n(22 * c)} {n(22 * d)}' for c, d in ((1, 0), (.5, .87), (-.5, .87), (-1, 0), (-.5, -.87), (.5, -.87), (.87, .5), (0, 1), (-.87, .5), (-.87, -.5), (0, -1), (.87, -.5))), '#e7ecef', .7)
    s += ''.join(R(304 + 22 * c - 2, 46 + 22 * d - 1, 4, 3.600, col, 1) for (c, d), col in zip(((1, 0), (.5, .87), (-.5, .87), (-1, 0), (-.5, -.87), (.5, -.87), (.87, .5), (0, 1), (-.87, .5), (-.87, -.5), (0, -1), (.87, -.5)), ['#e2574c', '#f0a92e', '#2f86c6', '#5fae6a'] * 3)) + C(304, 46, 2, '#aab2b6')
    # l'Arco d'Augusto e il Grand Hotel
    s += R(356, 50, 28, 33, MARMO) + P('M362 83V66a8 8 0 0 1 16 0v17z', '#8fc3e3') + merli(356, 384, 50, 2.600, 2.600, COTTO) + P('M356 58h28l-14-6z', MARMO2) + R(359, 60, 2, 23, MARMO2) + R(379, 60, 2, 23, MARMO2)
    s += R(410, 56, 76, 26, '#f6f1e6') + quadri(414, 60, 12, 6, 2.600, 3.500, F1) + quadri(414, 67, 12, 6, 2.600, 3.500, F2) + archi(414, 82, 12, 6, 3, 4, F1) + cupola(424, 56, 7, '#c9d6dd', 1.3, lanterna='#f6f1e6') + cupola(472, 56, 7, '#c9d6dd', 1.3, lanterna='#f6f1e6') + P('M440 56l8-6 8 6z', MARMO2)
    s += ombrelloni(196, 78, 4, 26) + ombrelloni(498, 79, 2, 26) + T(244, 76, 1, '<path d="M-1 8V-6h8v14" fill="none" stroke="#8a6a4a" stroke-width="1.300"/><path d="M-3-6h12v-5h-12z" fill="#e2574c"/><path d="M-3-11h12l-6-4z" fill="#fff"/>')
    s += barca(520, 76, .5) + T(560, 88, .6, PINO) + T(160, 88, .6, PINO) + ombrelloni(-200, 79, 7, 50) + ombrelloni(590, 79, 7, 50)
    return s
S_('rimini', rimini())

def croce_linee(x0, y0, x1, y1, passo, c, w=.8):
    """Righe incrociate in diagonale dentro un rettangolo (il disegno a scacchi di certe facciate)."""
    d = ''; W, H = x1 - x0, y1 - y0; k = -H
    while k < W:
        a, b = max(0, k), min(W, k + H)
        d += f'M{n(x0 + a)} {n(y0 + a - k)}L{n(x0 + b)} {n(y0 + b - k)}' + f'M{n(x0 + a)} {n(y1 - (a - k))}L{n(x0 + b)} {n(y1 - (b - k))}'
        k += passo
    return S(d, c, w)

def pecora(x, y, s=1):
    return T(x, y, s, '<ellipse cx="0" cy="-4" rx="5" ry="3.400" fill="#f6f1e6"/><circle cx="-5" cy="-5" r="1.900" fill="#4e4339"/><path d="M-3-1v3M3-1v3" stroke="#4d4238" stroke-width="1"/>')
def girasoli(x0, x1, y, passo=7):
    s = ''
    for i, x in enumerate(range(x0, x1, passo)):
        yy = y - (i % 3) * 2.500
        s += f'M{x} {n(yy + 6)}v-6'
    return S(s, '#4f8f3c', 1) + ''.join(C(x, y - (i % 3) * 2.500, 2.300, '#f2c230') + C(x, y - (i % 3) * 2.500, .900, '#6e4c37') for i, x in enumerate(range(x0, x1, passo)))
def rotoballe(*pt): return ''.join(E(x, y, 3.600, 3.200, '#e2c76a') + E(x, y, 1.800, 1.600, '#cdb04f') for x, y in pt)
def vigne(x0, x1, y0, y1, c='#6fa052', q=5, pend=0):
    return S(''.join(f'M{n(x0)} {n(y0 + (y1 - y0) * i / (q - 1))}L{n(x1)} {n(y0 + (y1 - y0) * i / (q - 1) + pend)}' for i in range(q)), c, 1.2, ' stroke-dasharray="3 1.600"')

# ---------------------------------------------------------------- SIENA: Torre del Mangia e Palazzo Pubblico, il Duomo a strisce
def siena():
    s = colli('#b9c79a', '#9dbf77', 2) + ''.join(cipresso(x, y, h) for x, y, h in ((160, 76, 22), (172, 74, 26), (560, 74, 22), (572, 76, 18), (-60, 78, 22), (700, 76, 22)))
    B, B2 = '#b9825f', '#a8714f'
    # Palazzo Pubblico
    s += R(226, 56, 86, 31, B) + R(252, 46, 34, 41, B) + merli(226, 252, 56, 2.600, 2.600, B) + merli(252, 286, 46, 2.600, 2.600, B) + merli(286, 312, 56, 2.600, 2.600, B)
    s += archi(230, 70, 3, 7.500, 4.400, 3, F1) + archi(256, 62, 4, 7.800, 4.400, 3, F1) + archi(290, 70, 3, 7.500, 4.400, 3, F1) + archi(230, 87, 3, 7.500, 4.400, 5, F2) + archi(256, 87, 4, 7.800, 4.400, 5, F2) + archi(290, 87, 3, 7.500, 4.400, 5, F2) + C(269, 51, 2.400, '#f3ead6')
    # Torre del Mangia
    s += R(231, 24, 8, 32, B) + quadri(234, 40, 1, 0, 2, 3, F1) + P('M229 24h12v-7h-12z', MARMO) + merli(228.500, 241.500, 17, 2.200, 2, MARMO) + archi(230.500, 23.500, 3, 3.200, 2, 3, B2) + R(232, 9, 6, 6, MARMO) + archi(233.700, 15, 1, 0, 2.600, 2.500, F1) + P('M231.500 9l3.500-5 3.500 5z', MARMO2) + S('M235 4v-3', '#8a6a4a', 1)
    s += case(196, 224, 87, 16, 6, 13) + case(316, 400, 87, 16, 8, 13)
    # il Duomo: campanile a strisce, cupola, facciata
    s += P('M400 87q50-34 120-30t60 30z', '#8fb46a') + R(428, 60, 56, 16, MARMO) + S('M428 64h56M428 68h56M428 72h56', '#4d4238', .9)
    s += R(436, 22, 9, 38, MARMO) + S('M436 26h9M436 31h9M436 36h9M436 41h9M436 46h9M436 51h9M436 56h9', '#4d4238', 1.5) + P('M435 22l5.500-10 5.500 10z', MARMO2) + R(452, 46, 20, 14, MARMO) + S('M452 50h20M452 55h20', '#4d4238', 1) + cupola(462, 46, 10, PIOMBO, 1.1, lanterna=MARMO)
    s += P('M484 76V52l8-10 8 10v24z', MARMO) + P('M484 52l8-10 8 10z', '#e2b84f') + C(492, 58, 3, F1) + archi(489, 76, 1, 0, 6, 7, F1) + P('M483 52l1.500-9 1.500 9zM498 52l1.500-9 1.500 9z', MARMO2) + case(504, 556, 78, 10, 6, 12)
    return s
S_('siena', siena())

# ---------------------------------------------------------------- TOSCANA: colline con i cipressi, il casale, le torri di San Gimignano
def toscana():
    s = P('M-940 70C-600 52-300 66-60 58s240-16 400-4 300 14 460 2 400 0 800 10v40H-940z', '#cdd49a') + P('M-940 80C-560 62-180 78 80 72s240-16 380-8 620 14 1200 12v30H-940z', '#b5c97e') + P('M-940 88C-520 78-140 86 120 83s280 5 400 1 680 2 1140 2v20H-940z', '#9dbf6a')
    # San Gimignano
    s += P('M372 87q40-34 96-34t96 34z', '#8fb46a') + R(404, 52, 112, 7, '#c9b596') + case(406, 512, 53, 8, 5, 12)
    for x, top, w, c in ((410, 24, 7, '#cdbba0'), (424, 32, 6, '#bfae93'), (437, 16, 8, '#cdbba0'), (452, 28, 6, '#b9a88c'), (465, 20, 7, '#cdbba0'), (480, 34, 6, '#bfae93'), (493, 24, 7, '#c4b295'), (506, 36, 5, '#bfae93')):
        s += R(x, top, w, 52 - top, c) + quadri(x + w / 2 - 1, top + 4, 1, 0, 2, 2.600, F1) + quadri(x + w / 2 - 1, top + 12, 1, 0, 2, 2.600, F2)
    # il casale sul poggio, la strada bianca e i cipressi
    s += P('M186 87q30-30 70-30t70 30z', '#a9c46f') + S('M204 87q34-8 26-16t18-13', '#f3ead0', 2.4)
    s += R(246, 46, 26, 13, '#e9b98a') + P('M244.500 46h29l-4-4.500h-21z', TEGOLA) + quadri(249, 50, 3, 7.500, 2.600, 3.500, F1) + R(272, 40, 9, 19, '#dca878') + P('M271 40h11l-5.500-5z', TEGOLA) + archi(275, 59, 1, 0, 3.400, 4, F2)
    s += ''.join(cipresso(x, y, h) for x, y, h in ((212, 84, 15), (223, 80, 16), (231, 74, 16), (228, 66, 15), (238, 60, 16), (286, 60, 20), (292, 61, 15)))
    s += vigne(296, 366, 72, 84, '#7aa550', 5, 0) + rotoballe((318, 67), (334, 69), (352, 66)) + ''.join(cipresso(x, y, h) for x, y, h in ((530, 70, 18), (540, 74, 14), (150, 78, 20), (-40, 78, 22), (640, 76, 20), (654, 78, 16)))
    return s
S_('toscana', toscana())

# ---------------------------------------------------------------- ASSISI e l'Umbria: la basilica di San Francesco, la citta' rosa, la Rocca
def assisi():
    s = P('M-940 82L-300 60-20 38 200 20 380 14 560 26 800 52 1200 72 1660 82v30H-940z', '#8fae9a') + P('M-940 88C-500 82-100 86 140 78s200-30 320-36 230 14 330 32 400 10 870 12v20H-940z', '#7fb46b')
    Ro, Ro2 = '#f0dcc8', '#e3c9b0'
    # il Sacro Convento con gli arconi e la basilica
    s += R(192, 58, 80, 29, Ro2) + archi(196, 87, 9, 8.400, 5.600, 17, '#cdb195') + archi(196, 64, 9, 8.400, 3, 2.500, F1)
    s += R(272, 42, 26, 45, Ro) + P('M270 42l15-10 15 10z', Ro2) + C(285, 49, 3.400, F1) + archi(282, 70, 1, 0, 6, 7, F1) + archi(276, 60, 2, 13, 3, 3, F2)
    s += R(258, 22, 11, 36, Ro2) + P('M257 22h13l-6.500-6z', TEGOLA) + archi(260, 34, 2, 4.200, 2.400, 3.500, F1) + archi(260, 46, 2, 4.200, 2.400, 3.500, F2)
    # la citta' che sale e la Rocca Maggiore
    s += case(302, 500, 70, 9, 6, 12, salto=5) + case(326, 480, 54, 8, 5, 12, salto=4) + case(356, 452, 42, 7, 4, 12, salto=3)
    s += R(414, 18, 6, 22, Ro2) + P('M413 18l4-8 4 8z', TEGOLA) + R(392, 30, 16, 8, Ro) + cupola(400, 30, 6, PIOMBO, 1.1)
    s += R(446, 16, 38, 9, PIETRA2) + merli(446, 484, 16, 2.400, 2.200, PIETRA2) + R(458, 4, 10, 21, PIETRA2) + merli(457, 469, 4, 2.400, 2.200, PIETRA2) + R(443, 10, 6, 15, PIETRA2) + merli(442, 450, 10, 2, 2, PIETRA2) + R(481, 11, 6, 14, PIETRA2) + merli(480, 488, 11, 2, 2, PIETRA2)
    s += ''.join(ulivo(x, y, k) for x, y, k in ((514, 86, 1), (530, 84, 1.1), (548, 87, 1), (176, 86, 1), (160, 87, 1.1), (600, 86, 1), (-40, 87, 1.1))) + ''.join(cipresso(x, y, h) for x, y, h in ((300, 86, 16), (506, 80, 14)))
    return s
S_('assisi', assisi())

# ---------------------------------------------------------------- ORVIETO: la rupe di tufo, il Duomo dorato
def orvieto():
    s = colli('#a9c39a', '#8fba6c', 1) + vigne(150, 200, 78, 86) + vigne(516, 580, 78, 86)
    s += P('M190 87l9-32q2-5 9-5h304q7 0 9 5l9 32z', '#cfa868') + S('M212 87l5-34M246 87l2-36M286 87v-36M330 87l-2-36M372 87v-36M414 87l2-36M456 87l-2-36M496 87l-5-34', '#b38a4f', 1) + P('M199 55q2-5 9-5h304q7 0 9 5q-8 4-161 4t-161-4z', '#86ae5c')
    s += case(210, 322, 51, 8, 6, 12) + case(380, 512, 51, 8, 6, 12)
    # il Duomo
    s += R(350, 26, 24, 25, '#e9dcc4') + S('M350 30h24M350 34h24M350 38h24M350 42h24M350 46h24', '#4d4238', .8)
    s += R(328, 24, 30, 27, MARMO) + P('M328 24l5-9 5 9zM338 24l5-13 5 13zM348 24l5-9 5 9z', '#e2b84f') + ''.join(P(f'M{n(x - 1.200)} 24l1.200-15 1.200 15z', MARMO) for x in (328, 338, 348, 358)) + C(343, 31, 3.200, F1) + archi(330.500, 51, 1, 0, 5, 6, F1) + archi(339.500, 51, 1, 0, 7, 8, F1) + archi(350.500, 51, 1, 0, 5, 6, F1) + P('M328 40h30v-1.200h-30z', '#e2b84f')
    # la Torre del Moro
    s += R(420, 20, 8, 31, '#cdbba0') + merli(419, 429, 20, 2, 2.200, '#cdbba0') + C(424, 30, 2.300, '#f3ead6') + ''.join(cipresso(x, 87, h) for x, h in ((176, 22), (184, 16), (540, 20), (548, 26)))
    return s
S_('orvieto', orvieto())

# ---------------------------------------------------------------- ANCONA: il Duomo di San Ciriaco sul colle, il porto, il Conero
def ancona():
    s = P('M330 74q50-40 110-42 60 0 96 26l70 16z', '#5f9470') + P('M520 74l24-16 34 6 28 10z', '#ece7da') + P('M-940 74Q-400 60-100 68t380 6v30H-940z', '#8fae93')
    s += P('M-940 72h2600v36H-940z', '#3f9acb') + P('M-940 72h2600v5H-940z', '#6fb9dc') + S('M330 80h30M400 84h26M470 79h30M520 85h24M650 82h40', '#cbe8f5', 1.2)
    # il colle Guasco, le case e il Duomo
    s += P('M176 84q16-44 74-46 44 0 80 46z', '#7fa873') + case(192, 318, 78, 9, 6, 12, salto=6) + case(206, 300, 62, 8, 5, 12, salto=5)
    s += R(228, 28, 44, 12, MARMO) + R(242, 22, 16, 18, MARMO) + P('M240 22h20l-10-5z', MARMO2) + cupola(250, 22, 7, PIOMBO, 1.1, coste='#7f8e96') + P('M244 40v-8h12v8z', '#e9dcc4') + archi(247, 40, 1, 0, 6, 4, F1) + archi(231, 37, 2, 5, 2.400, 3, F1) + archi(262, 37, 2, 5, 2.400, 3, F1)
    s += R(280, 18, 7, 22, '#e8d6b8') + P('M279 18l4.500-7 4.500 7z', TEGOLA) + archi(281.700, 28, 1, 0, 3.600, 3.500, F1)
    # il molo con l'Arco di Traiano, il faro rosso, il traghetto, la Mole
    s += P('M320 83h74v3h-74z', '#b9b3a6') + R(344, 56, 11, 27, MARMO) + P('M347.500 83V67a2 2 0 0 1 4 0v16z', '#8fc3e3') + P('M343 56h13v-2.500h-13z', MARMO2) + P('M388 83V66h5v17z', '#d6453c') + R(387.500, 61, 6, 5, '#35596f') + P('M386.500 61l4-4 4 4z', '#d6453c')
    s += nave(436, 80, 1.1) + P('M486 82l8-9h24l8 9z', '#c98f6f') + P('M494 73h24v-2h-24z', TEGOLA) + barca(560, 78, .5) + gabbiani(300, 22)
    return s
S_('ancona', ancona())

# ---------------------------------------------------------------- URBINO: il Palazzo Ducale con i torricini
def urbino():
    s = P('M-940 72L-500 52-260 62-40 44 160 60 360 46 560 62 800 46 1100 60 1660 70v40H-940z', '#9fb5b0') + colli('#a9c39a', '#8fba6c', 2)
    s += P('M168 87q50-32 192-34t192 34z', '#86b46b')
    B, B2 = '#d9a680', '#c98f6c'
    s += P('M196 87l7-18h314l7 18z', '#c9a98a') + S('M230 87l3-18M270 87l2-18M450 87l-2-18M490 87l-3-18', '#b3916f', 1)
    s += R(236, 42, 50, 28, B) + R(316, 46, 44, 24, B) + quadri(241, 48, 5, 9, 3.200, 4.500, F1) + quadri(241, 58, 5, 9, 3.200, 4.500, F2) + quadri(321, 52, 4, 10, 3.200, 4.500, F1) + P('M234 42h54l-3-4h-48zM314 46h48l-3-4h-42z', TEGOLA)
    # i torricini con le logge
    s += R(292.500, 28, 17, 42, MARMO) + archi(296, 44, 1, 0, 10, 5, F1) + archi(296, 56, 1, 0, 10, 5, F1) + archi(296, 69, 1, 0, 10, 5, F2) + P('M292.500 28h17l-8.500-5z', TEGOLA)
    for x in (285, 309.500):
        s += R(x, 16, 7.500, 54, B2) + R(x - 1.200, 27, 9.900, 2, MARMO) + R(x - .8, 17, 9.100, 1.600, MARMO) + P(f'M{n(x - .5)} 16l4.250-13 4.250 13z', '#8a5a44') + quadri(x + 2.700, 34, 1, 0, 2, 3, F1) + quadri(x + 2.700, 50, 1, 0, 2, 3, F2)
    # il Duomo
    s += R(372, 44, 30, 26, MARMO) + P('M370 44l17-9 17 9z', MARMO2) + archi(384, 70, 1, 0, 6, 8, F1) + cupola(420, 40, 10, PIOMBO, 1.2, lanterna=MARMO) + R(410, 40, 20, 30, MARMO) + quadri(417, 48, 2, 7, 2.600, 4, F1) + R(436, 22, 8, 48, MARMO) + P('M435 22l5-8 5 8z', PIOMBO) + archi(437.700, 34, 1, 0, 4.600, 4, F1)
    s += case(204, 234, 70, 10, 6, 13) + case(448, 512, 70, 10, 7, 13) + ''.join(cipresso(x, y, h) for x, y, h in ((180, 86, 20), (188, 87, 14), (534, 86, 22), (544, 87, 16)))
    return s
S_('urbino', urbino())

# ---------------------------------------------------------------- BORGO: il paese murato sul colle, i girasoli (centro Italia)
def borgo():
    s = P('M-940 70L-500 48-260 60-40 40 160 58 360 44 560 60 800 42 1100 58 1660 68v40H-940z', '#9fb3c4') + P('M-940 80C-560 62-180 78 80 72s240-16 380-8 620 14 1200 12v30H-940z', '#c9cf8f') + P('M-940 88C-520 78-140 86 120 83s280 5 400 1 680 2 1140 2v20H-940z', '#a3c46c')
    s += P('M300 87q40-44 110-44t110 44z', '#8fb46a') + case(348, 474, 56, 8, 6, 12, salto=5) + case(364, 458, 44, 7, 5, 12, salto=3)
    s += R(338, 56, 146, 9, '#cdbba0') + merli(338, 484, 56, 2.800, 2.400, '#cdbba0') + R(332, 48, 11, 17, '#bfae93') + merli(331, 344, 48, 2.400, 2.400, '#bfae93') + R(478, 48, 11, 17, '#bfae93') + merli(477, 490, 48, 2.400, 2.400, '#bfae93') + archi(406, 65, 1, 0, 7, 5, F1)
    s += R(404, 14, 9, 30, '#e3cdb4') + P('M403 14l5.500-9 5.500 9z', TEGOLA) + archi(406.200, 26, 1, 0, 4.600, 4, F1) + R(430, 24, 8, 20, '#bfae93') + merli(429, 439, 24, 2, 2.200, '#bfae93') + R(380, 32, 20, 12, '#e8d6b8') + P('M378.500 32l11.500-6 11.500 6z', TEGOLA) + C(390, 37, 2, F1)
    s += S('M340 87q30-6 50-22', '#f3ead0', 2.2) + ''.join(cipresso(x, y, h) for x, y, h in ((318, 84, 16), (326, 80, 18), (496, 80, 18), (506, 84, 14)))
    s += P('M184 87v-13q50-6 104 0v13z', '#7aa550') + girasoli(190, 286, 74, 8) + rotoballe((520, 80), (538, 82), (556, 79)) + girasoli(-60, 140, 76, 12) + rotoballe((620, 80), (660, 82))
    return s
S_('borgo', borgo())

# ---------------------------------------------------------------- L'AQUILA: il Gran Sasso, Collemaggio, il Forte Spagnolo
def laquila():
    s = monti([(-600, 52), (-320, 30), (-120, 48), (80, 26), (210, 42), (318, 6), (372, 26), (436, 14), (540, 40), (700, 22), (1000, 46)], '#9fb0c2', neve=[1, 3, 5, 7, 9], d=18)
    s += P('M-940 84C-500 66-100 80 100 72s160-10 260-2 200 12 320 4 500 6 980 8v30H-940z', '#86ae7a') + P('M-940 88C-520 80-140 86 120 84s280 4 400 0 680 2 1140 2v20H-940z', '#79b266')
    # la basilica di Collemaggio
    s += R(222, 44, 66, 43, '#f6e9e2') + croce_linee(222, 44, 288, 87, 5.500, '#e0a39a', .9) + P('M220 44h70v-3h-70z', MARMO) + R(288, 54, 11, 33, '#e8d6c0') + P('M287 54h13l-6.500-4z', TEGOLA)
    s += C(255, 57, 5.500, '#f6e9e2') + C(255, 57, 4.300, F1) + C(235, 63, 3.400, '#f6e9e2') + C(235, 63, 2.500, F1) + C(275, 63, 3.400, '#f6e9e2') + C(275, 63, 2.500, F1)
    s += P('M249 87V76a6 6 0 0 1 12 0v11z', '#f6e9e2') + archi(251, 87, 1, 0, 8, 8, F1) + archi(232, 87, 1, 0, 6, 6, F2) + archi(272, 87, 1, 0, 6, 6, F2)
    # la citta' e il Forte Spagnolo
    s += case(306, 396, 87, 14, 8, 13) + R(340, 40, 7, 30, '#e8d6b8') + P('M339 40l4.500-8 4.500 8z', TEGOLA) + cupola(372, 62, 7, PIOMBO, 1.2)
    s += P('M404 87l8-17h84l8 17z', PIETRA2) + P('M400 87l4-14 12 6zM508 87l-4-14-12 6z', PIETRA) + R(440, 62, 28, 8, PIETRA) + archi(450.500, 87, 1, 0, 7, 7, F1) + quadri(444, 64.500, 4, 6, 2.400, 3, F2)
    s += ''.join(abete(x, y, k) for x, y, k in ((190, 87, 1.1), (204, 86, 1), (524, 86, 1.1), (540, 87, 1.2), (150, 87, 1.2), (590, 86, 1.1)))
    return s
S_('laquila', laquila())

# ---------------------------------------------------------------- COSTA DEI TRABOCCHI (Pescara, Chieti): il trabocco, il Ponte del Mare, la Majella
def trabocchi():
    s = monti([(-600, 56), (-340, 34), (-140, 50), (40, 24), (150, 20), (240, 30), (330, 52), (500, 60), (900, 64)], '#a7b8c9', neve=[3, 4, 5], d=14)
    s += P('M-940 78Q-300 60 60 66t360 8v30H-940z', '#86ae7a') + P('M-940 72h2600v12H-940z', '#3f9acb') + P('M-940 72h2600v4H-940z', '#6fb9dc') + P('M-940 82C-400 78 100 84 360 83s700-3 1300 0v22H-940z', '#f1dca6')
    # il Ponte del Mare
    s += S('M190 80q44-12 92 0', '#f6f8f9', 2.4) + S('M240 80L231 32', '#f6f8f9', 2.6) + S('M231.500 34L198 78M231.500 34L212 76M231.500 34L262 76M231.500 34L276 78', '#e7ecef', .8)
    # il trabocco
    s += S('M338 68h42', '#7b5236', 2.4) + S('M341 68v18M352 68v18M364 68v18M376 68v18M341 78l11-10M364 78l12-10M380 70h62', '#7b5236', 1.3) + S('M388 70v14M404 70v14M420 70v14M436 70v14', '#7b5236', 1)
    s += R(346, 59, 14, 9, '#a97e4d') + P('M344.500 59l8.500-5 8.500 5z', '#7b5236') + R(350, 62, 3, 3.500, F1) + S('M356 60L300 42M356 60L410 38M356 60V28', '#7b5236', 1.2) + S('M300 43q28 26 56 2M356 45q28 22 54-6', '#fff', .8) + S('M300 43q28 12 56 2', '#fff', .6)
    # il paese sulla scogliera
    s += P('M440 80q10-30 50-32t70 32z', '#7fa873') + case(452, 540, 58, 8, 5, 12, salto=4) + R(492, 26, 7, 22, '#e8d6b8') + P('M491 26l4.500-8 4.500 8z', TEGOLA) + ''.join(ulivo(x, y) for x, y in ((456, 76), (474, 72), (530, 74), (548, 78)))
    s += ombrelloni(196, 79, 2, 24) + ombrelloni(288, 80, 2, 22) + barca(318, 76, .45) + barca(600, 78, .6) + ombrelloni(-180, 80, 7, 48) + ombrelloni(590, 80, 6, 48)
    return s
S_('trabocchi', trabocchi())

# ---------------------------------------------------------------- MOLISE: il castello Monforte, il paese, le pecore sul tratturo
def molise():
    s = monti([(-600, 56), (-320, 36), (-120, 52), (80, 32), (220, 46), (340, 28), (460, 44), (600, 30), (800, 48), (1100, 38)], '#9fb3c4', neve=[1, 3, 5, 7], d=10)
    s += P('M-940 84C-500 70-100 82 100 76s160-10 260-2 200 10 320 2 500 6 980 8v30H-940z', '#a9c78a') + P('M-940 88C-520 80-140 86 120 84s280 4 400 0 680 2 1140 2v20H-940z', '#93bd6c')
    s += P('M196 87q44-62 112-62t112 62z', '#7fa873') + case(232, 384, 70, 9, 6, 12, salto=6) + case(254, 362, 54, 8, 5, 12, salto=4)
    # il castello in cima
    s += R(284, 24, 48, 16, PIETRA2) + merli(284, 332, 24, 2.600, 2.400, PIETRA2) + ''.join(R(x, 20, 9, 20, PIETRA) + merli(x - 1, x + 10, 20, 2.200, 2.400, PIETRA) for x in (280, 327)) + R(302, 10, 12, 30, PIETRA) + merli(301, 315, 10, 2.400, 2.400, PIETRA) + quadri(306.500, 18, 1, 0, 3, 4, F1) + archi(304.500, 40, 1, 0, 7, 6, F2) + S('M308 7.500V0', '#8a6a4a', 1) + P('M308 0h6v3.500h-6z', '#5fae6a')
    # la chiesa romanica e il campanile
    s += R(338, 44, 22, 14, MARMO) + P('M336.500 44l12.500-7 12.500 7z', MARMO2) + C(349, 48, 2.200, F1) + R(362, 30, 7, 28, '#e3cdb4') + P('M361 30l4.500-7 4.500 7z', TEGOLA) + archi(363.700, 40, 1, 0, 3.600, 3.500, F1)
    # il tratturo con le pecore
    s += P('M420 87q60-10 140-6v6z', '#c9d58f') + pecora(444, 82) + pecora(460, 80, .9) + pecora(476, 83) + pecora(494, 81, .9) + pecora(512, 83) + pecora(530, 81, .85) + ''.join(ulivo(x, y) for x, y in ((186, 86), (170, 87), (560, 78), (590, 86)))
    return s
S_('molise', molise())

BIANCHE = ['#fbf8f1', '#f3ead6', '#fff', '#f6efe4']
def cubi(pt, w=11, base=None, porte=True):
    """Case bianche a cubo (paesi del sud): elenco di (x, y della base, altezza)."""
    m, f = {}, ''
    for i, (x, y, h) in enumerate(pt):
        c = BIANCHE[i % 4]; m[c] = m.get(c, '') + f'M{n(x)} {n(y - h)}h{n(w)}v{n(h + (base - y if base else 0))}h{n(-w)}z'
        f += f'M{n(x + 2)} {n(y - h + 3)}h2v2.600h-2zM{n(x + w - 4)} {n(y - h + 3)}h2v2.600h-2z' + (f'M{n(x + w / 2 - 1.2)} {n(y)}v-4h2.400v4z' if porte and h > 9 else '')
    return ''.join(P(d, c) for c, d in m.items()) + P(f, F1)

# ---------------------------------------------------------------- CASERTA: la Reggia e la cascata del parco
def caserta():
    s = monti([(-600, 60), (-300, 44), (-80, 56), (120, 36), (260, 46), (360, 26), (470, 44), (620, 34), (860, 54)], '#7fa58a')
    s += S('M360 28q4 14 0 26', '#eaf6fc', 2.6) + S('M360 54v20', '#bfe3f2', 4) + P('M-940 80h2600v30H-940z', '#93c46f') + P('M344 74h32v13h-32z', '#bfe3f2') + ''.join(cipresso(x, 80, 14) for x in (330, 338, 382, 390))
    # la Reggia
    Y = '#f1d9a8'
    s += R(196, 56, 328, 31, Y) + P('M194 56h332v-2.500H194z', MARMO) + P('M194 70h332v-1.300H194z', MARMO)
    for x in (196, 340, 500): s += R(x, 50, 24 if x != 340 else 40, 37, '#f6e3b8') + P(f'M{x - 2} 50h{28 if x != 340 else 44}v-2.500h-{28 if x != 340 else 44}z', MARMO)
    s += P('M340 47.500l20-9 20 9z', MARMO) + colonne(344, 70, 6, 6.400, 2, 14, MARMO)
    s += quadri(224, 59, 14, 8.200, 3, 4.500, F1) + quadri(384, 59, 14, 8.200, 3, 4.500, F1) + quadri(224, 73, 14, 8.200, 3, 4.500, F2) + quadri(384, 73, 14, 8.200, 3, 4.500, F2) + quadri(200, 54, 3, 7, 3, 4.500, F1) + quadri(504, 54, 3, 7, 3, 4.500, F1) + archi(355, 87, 1, 0, 10, 9, F1) + quadri(346, 73, 5, 6.400, 2.600, 4, F2)
    s += R(120, 62, 60, 25, Y) + quadri(126, 66, 6, 9, 3, 4.500, F1) + R(540, 62, 60, 25, Y) + quadri(546, 66, 6, 9, 3, 4.500, F1) + ''.join(T(x, 88, .5, PINO) for x in (100, 620, -40, 700))
    return s
S_('caserta', caserta())

# ---------------------------------------------------------------- COSTIERA AMALFITANA (Salerno, Sorrento, Capri): il paese sulla scogliera, il Duomo, i Faraglioni
def amalfi():
    s = P('M-940 74L-600 40-400 20-240 10 60 6 200 14 300 30 370 50 420 66 470 74z', '#6f9f78') + P('M-940 80L-500 50-200 30 60 22 200 30 290 46 350 62 400 76z', '#5f9470')
    s += P('M-940 72h2600v36H-940z', '#2f8fbf') + P('M-940 72h2600v5H-940z', '#5fb0d8') + S('M430 80h30M470 84h26M520 79h30M650 82h40', '#cbe8f5', 1.2)
    # le case che scendono verso il mare
    s += cubi([(x, y, h) for i, (x, y, h) in enumerate(((184, 44, 12), (196, 40, 13), (209, 38, 12), (222, 42, 14), (236, 46, 12), (190, 58, 12), (203, 56, 13), (217, 54, 12), (300, 52, 12), (313, 56, 12), (327, 60, 13), (341, 64, 12), (354, 68, 11), (288, 66, 12), (301, 70, 12), (316, 74, 12), (330, 78, 11), (196, 72, 12), (184, 80, 10), (210, 76, 12), (368, 76, 10), (344, 80, 9), (226, 80, 9)))], 12, None)
    s += ''.join(cupola(x, y, 4.500, c, 1) for x, y, c in ((215, 26, '#f0c94a'), (333, 47, '#f0c94a'), (203, 43, '#fbf8f1')))
    # il Duomo con la scalinata e il campanile
    s += P('M240 87l6-22h30l6 22z', MARMO2) + S('M243 80h36M244.500 75h33M246 70h30', '#b9b3a6', .8) + R(244, 42, 34, 23, '#f3ead6') + S('M244 46h34M244 50h34M244 54h34M244 58h34M244 62h34', '#4d4238', .9)
    s += P('M242 42l19-13 19 13z', '#e2b84f') + archi(247, 65, 5, 6.200, 3.800, 6, F1) + R(280, 26, 9, 39, '#f3ead6') + S('M280 34h9M280 44h9M280 54h9', '#4d4238', .9) + archi(282.200, 40, 1, 0, 4.600, 4, F1) + cupola(284.500, 26, 5, '#5fae6a', 1.3) + C(284.500, 19, 1.200, ORO)
    s += ''.join(C(x, y, 1.500, '#f2c230') for x, y in ((262, 76, ), (268, 80), (258, 82), (374, 70), (380, 73), (176, 66), (180, 70))) + ''.join(macchia(x, y, 3.400, '#4f9a5c') for x, y in ((264, 79), (377, 72), (178, 68)))
    # la torre saracena, le barche, i Faraglioni
    s += R(396, 62, 9, 12, PIETRA) + merli(395, 406, 62, 2.200, 2, PIETRA) + barca(440, 80, .7) + barca(468, 78, .45, '#2f86c6') + P('M506 76l4-22q4-6 9 0l5 22zM532 76l3-14q3-4 7 0l4 14z', '#8fa58c') + P('M512 76v-6a2.500 2.500 0 0 1 5 0v6z', '#2f8fbf') + nave(610, 80, .8) + gabbiani(430, 30)
    return s
S_('amalfi', amalfi())

# ---------------------------------------------------------------- BENEVENTO e il Sannio: l'Arco di Traiano, Santa Sofia, il Taburno («la Dormiente»)
def benevento():
    s = P('M-940 70L-500 60-200 64 60 54 150 50l22-12q8-4 14 2l10 8q10-16 26-18 12 0 22 10 14-10 34-8 24 4 40 16l30 4q14-8 30-4l24 10 60 14 200 12 900 10v40H-940z', '#8ea4b8')
    s += P('M-940 82C-560 66-180 80 80 74s240-14 380-6 620 12 1200 10v30H-940z', '#9dc07c') + P('M-940 88C-520 80-140 86 120 84s280 4 400 0 680 2 1140 2v20H-940z', '#88b866')
    # l'Arco di Traiano
    s += R(228, 38, 44, 49, MARMO) + P('M240 87V64a10 10 0 0 1 20 0v23z', '#9cc9e6') + R(226, 36, 48, 3, MARMO2) + R(226, 48, 48, 2.200, MARMO2) + R(230, 40, 40, 7, '#e3d7c6') + S('M234 43.500h32', '#b9a58c', 1.2)
    s += R(230.500, 52, 3, 35, MARMO2) + R(236, 52, 2.400, 35, MARMO2) + R(261.600, 52, 2.400, 35, MARMO2) + R(266.500, 52, 3, 35, MARMO2) + quadri(231, 56, 1, 0, 6.500, 8, '#ddd0be') + quadri(262.500, 56, 1, 0, 6.500, 8, '#ddd0be') + quadri(231, 70, 1, 0, 6.500, 8, '#ddd0be') + quadri(262.500, 70, 1, 0, 6.500, 8, '#ddd0be')
    # Santa Sofia e il suo campanile
    s += R(366, 64, 40, 23, '#e3cdb4') + P('M362 64q24-14 48 0z', TEGOLA) + R(378, 52, 16, 8, '#e3cdb4') + P('M376 52l10-7 10 7z', TEGOLA) + archi(382, 87, 1, 0, 8, 9, F1) + quadri(370, 70, 2, 28, 3, 4, F2)
    s += R(412, 34, 10, 53, '#e9dcc4') + S('M412 46h10M412 60h10', '#cdb9a0', 1.2) + P('M411 34l6-9 6 9z', TEGOLA) + archi(414.300, 44, 1, 0, 5.400, 4, F1) + archi(414.300, 58, 1, 0, 5.400, 4, F2)
    # la Rocca dei Rettori, case, ulivi e vigne
    s += R(300, 50, 18, 37, PIETRA2) + merli(299, 319, 50, 2.600, 2.600, PIETRA2) + quadri(307.500, 58, 1, 0, 3, 4, F1) + case(322, 362, 87, 14, 7, 13) + case(428, 500, 87, 14, 7, 13) + case(196, 224, 87, 13, 5, 13) + case(276, 298, 87, 13, 5, 11)
    s += vigne(506, 560, 74, 84, '#6fa052', 4) + ''.join(ulivo(x, y) for x, y in ((180, 86), (166, 87), (574, 86), (590, 87), (620, 86), (-40, 87)))
    return s
S_('benevento', benevento())

# ---------------------------------------------------------------- BARI: la basilica di San Nicola, il Castello Svevo, il lungomare
def bari():
    s = P('M-940 72h2600v36H-940z', '#3f9acb') + P('M-940 72h2600v5H-940z', '#6fb9dc') + S('M-200 80h40M40 82h30M640 80h36M820 79h30', '#cbe8f5', 1.2)
    s += P('M176 78h380v9H176z', '#e9e1cf') + P('M176 78h380v1.500H176z', '#fff')
    Bn = '#f6f0e2'
    # San Nicola
    s += R(236, 46, 40, 32, Bn) + P('M236 46l20-14 20 14z', Bn) + R(222, 30, 14, 48, '#efe6d2') + R(276, 38, 14, 40, '#efe6d2') + P('M221 30h16v-2.500h-16zM275 38h16v-2.500h-16z', MARMO2) + archi(225.500, 40, 2, 4.400, 2.600, 3, F1) + archi(279.500, 48, 2, 4.400, 2.600, 3, F1)
    s += C(256, 44, 2.600, F1) + archi(247, 60, 3, 6.500, 3.400, 4, F2) + archi(252, 78, 1, 0, 8, 9, F1) + archi(240, 78, 1, 0, 5, 6, F1) + archi(267, 78, 1, 0, 5, 6, F1) + S('M246 78V50M266 78V50', '#e3d9c4', 1.6)
    # la citta' vecchia e il Castello Svevo
    s += cubi([(x, 78, h) for x, h in ((186, 12), (198, 16), (210, 13), (294, 14), (306, 18), (318, 13), (330, 16))], 11.500)
    s += P('M348 78l5-18h68l5 18z', '#d9c9a8') + R(356, 50, 62, 12, '#e3d3b2') + merli(356, 418, 50, 2.600, 2.200, '#e3d3b2') + ''.join(R(x, 42, 12, 20, '#d9c9a8') + merli(x - 1, x + 13, 42, 2.400, 2.200, '#d9c9a8') for x in (350, 412)) + R(380, 40, 12, 22, '#d9c9a8') + merli(379, 393, 40, 2.400, 2.200, '#d9c9a8') + quadri(362, 54, 2, 34, 3, 4, F1)
    # il lungomare con i lampioni, il teatro sull'acqua, le barche
    s += ''.join(S(f'M{x} 78v-14', '#3c4350', 1.3) + C(x, 62.500, 1.600, '#fff3c4') + C(x - 3, 65, 1.300, '#fff3c4') + C(x + 3, 65, 1.300, '#fff3c4') for x in (436, 458, 480))
    s += R(494, 60, 44, 18, '#e9b98a') + cupola(516, 60, 10, RAME, .9) + archi(498, 78, 5, 8.200, 5, 6, F1) + R(494, 56, 6, 22, '#e9b98a') + R(532, 56, 6, 22, '#e9b98a') + P('M493 56l4-5 4 5zM531 56l4-5 4 5z', RAME)
    s += barca(590, 80, .6, '#2f86c6') + ''.join(T(x, 86, .6, f'<path d="M-9 0h18l-3 4H-6z" fill="{c}"/>') for x, c in ((200, '#2f86c6'), (430, '#d6453c'), (466, '#2f86c6'))) + gabbiani(310, 24) + palma(184, 79, .7) + palma(546, 79, .7)
    return s
S_('bari', bari())

# ---------------------------------------------------------------- TRULLI (Alberobello, Valle d'Itria): trulli, ulivi, muretti a secco, il paese bianco
def trulli():
    s = P('M-940 74C-560 60-180 72 80 66s240-12 380-6 620 10 1200 10v40H-940z', '#b7c98c') + P('M-940 84C-520 76-140 82 120 80s280 4 400 0 680 2 1140 2v26H-940z', '#c98f5c') + P('M-940 86.500h2600v20H-940z', '#9dbf6a')
    # il paese bianco sul colle (Ostuni, Locorotondo)
    s += P('M400 80q40-40 90-40t90 40z', '#9ab873') + cubi([(x, y, h) for x, y, h in ((440, 52, 9), (452, 48, 10), (464, 44, 10), (476, 46, 10), (488, 44, 11), (500, 48, 10), (512, 52, 9), (446, 62, 9), (458, 60, 10), (470, 58, 10), (482, 58, 10), (494, 60, 10), (506, 62, 9), (434, 70, 8), (520, 70, 8))], 11.500, None, False) + R(484, 22, 6, 12, '#fbf8f1') + cupola(476, 34, 5, '#e2b84f', 1.1) + P('M483 22l4-6 4 6z', '#d9cdbd')
    # i trulli
    for x, w, y, h in ((204, 26, 87, 15), (236, 22, 86, 13), (262, 30, 87, 17), (298, 22, 86, 13), (326, 26, 87, 15), (358, 20, 86, 12)):
        s += R(x, y - h, w, h, '#fbf8f1') + P(f'M{n(x - 2)} {n(y - h)}Q{n(x + w / 2 - 3)} {n(y - h - w * .55)} {n(x + w / 2)} {n(y - h - w * .95)}Q{n(x + w / 2 + 3)} {n(y - h - w * .55)} {n(x + w + 2)} {n(y - h)}z', '#8f9aa0')
        s += P(f'M{n(x + w / 2 - 2.500)} {n(y - h - w * .78)}l2.500 {n(-w * .17)} 2.500 {n(w * .17)}z', '#fbf8f1') + C(x + w / 2, y - h - w * .99, 1.500, '#fbf8f1') + archi(x + w / 2 - 2.500, y, 1, 0, 5, 5, F1) + quadri(x + 3.500, y - h + 4, 1, 0, 2.600, 3, F2)
        s += S(f'M{n(x + w / 2 - 3)} {n(y - h - w * .32)}h6M{n(x + w / 2)} {n(y - h - w * .5)}v{n(w * .3)}', '#fbf8f1', 1)
    # muretti a secco, ulivi, fichi d'India
    s += S('M182 84q40-3 80 0t80-1 60 1', '#d9d2c0', 2, ' stroke-dasharray="4 1"') + ''.join(ulivo(x, y, k) for x, y, k in ((190, 84, 1.2), (384, 85, 1.3), (402, 82, 1.1), (540, 84, 1.2), (560, 86, 1.1), (160, 86, 1.2), (130, 84, 1.1), (600, 85, 1.2), (-40, 86, 1.2))) + fico(420, 87, 1) + fico(176, 87, .9)
    return s
S_('trulli', trulli())

# ---------------------------------------------------------------- CASTEL DEL MONTE e la cattedrale di Trani (Murge, Bari nord)
def casteldelmonte():
    s = P('M-940 76C-560 62-180 74 80 68s240-12 380-6 620 10 1200 10v40H-940z', '#c9cf8f') + P('M-940 84C-520 76-140 82 120 80s280 4 400 0 680 2 1140 2v26H-940z', '#e2cf7a') + P('M-940 87h2600v20H-940z', '#b5c97e')
    s += P('M186 87q50-48 124-48t124 48z', '#a9bf6f')
    Pc, Pc2, Pc3 = '#ecdfc2', '#d9c9a6', '#c9b792'
    # il castello a otto lati con le otto torri
    s += P('M266 44h88v-1.500h-88z', Pc2) + R(266, 14, 30, 30, Pc2) + R(296, 14, 28, 30, Pc) + R(324, 14, 30, 30, Pc3)
    for x, w, c in ((258, 12, Pc2), (290, 11, Pc), (319, 11, Pc), (350, 12, Pc3)): s += R(x, 10, w, 34, c) + P(f'M{x - .5} 10h{w + 1}v-1.500h-{w + 1}z', '#f6efe0')
    s += archi(306.500, 44, 1, 0, 7, 7, F1) + archi(308, 26, 1, 0, 4, 3.500, F1) + quadri(278, 24, 1, 0, 3, 4, F2) + quadri(337, 24, 1, 0, 3, 4, F2) + S('M301 44V14M319 44V14', Pc2, .8)
    s += ''.join(T(x, y, k, PINO) for x, y, k in ((226, 70, .42), (392, 70, .42), (244, 62, .36), (376, 62, .36)))
    # la cattedrale di Trani sul mare
    s += P('M440 80h220v30H440z', '#3f9acb') + P('M440 80h220v3H440z', '#6fb9dc') + P('M436 82h80v5h-80z', '#e9e1cf')
    s += R(452, 52, 38, 30, '#f6f0e2') + P('M450 52l21-11 21 11z', '#efe6d2') + archi(457, 64, 4, 8, 3.200, 4, F1) + archi(467, 82, 1, 0, 8, 8, F2) + R(492, 20, 11, 62, '#f6f0e2') + P('M491 20l6.500-12 6.500 12z', '#e3d9c4') + archi(495, 32, 1, 0, 5, 4, F1) + archi(495, 46, 1, 0, 5, 4, F1) + archi(495.700, 60, 1, 0, 3.600, 3, F2) + archi(494.500, 82, 1, 0, 6, 7, '#9cc9e6')
    s += ''.join(ulivo(x, y) for x, y in ((176, 86), (160, 87), (420, 86), (540, 78), (600, 87))) + rotoballe((204, 82), (410, 83)) + barca(540, 84, .45)
    return s
S_('casteldelmonte', casteldelmonte())

# ---------------------------------------------------------------- LECCE e il Salento: il barocco di Santa Croce, la colonna, la torre sul mare
def lecce():
    s = P('M-940 78h2600v30H-940z', '#c9cf8f') + P('M-940 84h2600v24H-940z', '#c98f5c') + P('M430 74h1230v36H430z', '#2fa3c4') + P('M430 74h1230v4H430z', '#6fc7dc') + P('M410 87q20-12 60-11v11z', '#f1dca6')
    Pl, Pl2 = '#ecd29a', '#d9ba7c'
    # Santa Croce
    s += R(220, 38, 62, 49, Pl) + P('M214 38h74l-6-12h-62z', Pl) + P('M226 26l25-10 25 10z', Pl2) + R(216, 56, 70, 3, Pl2) + R(218, 36, 66, 2.600, Pl2)
    s += C(251, 46, 6.500, Pl2) + C(251, 46, 5, F1) + C(251, 46, 2, Pl) + colonne(224, 87, 6, 11, 2.600, 28, Pl2) + archi(246, 87, 1, 0, 10, 12, F1) + archi(230, 87, 1, 0, 6, 7, F2) + archi(266, 87, 1, 0, 6, 7, F2) + ''.join(C(x, 53, 1.300, Pl2) for x in range(222, 284, 6)) + quadri(228, 42, 1, 0, 4, 6, F3) + quadri(270, 42, 1, 0, 4, 6, F3)
    # il campanile del Duomo, la colonna di Sant'Oronzo, l'anfiteatro
    s += R(300, 20, 12, 67, Pl) + S('M300 34h12M300 48h12M300 62h12', Pl2, 1.6) + archi(303.300, 30, 1, 0, 5.400, 4, F1) + archi(303.300, 44, 1, 0, 5.400, 4, F1) + archi(303.300, 58, 1, 0, 5.400, 4, F2) + R(302, 12, 8, 8, Pl2) + cupola(306, 12, 4, '#5fae6a', 1.3) + C(306, 5.500, 1.100, ORO)
    s += R(338.500, 40, 3, 47, MARMO) + R(336.500, 37, 7, 3, MARMO2) + P('M338 37v-7h4v7z', '#7a8a92') + C(340, 28.500, 1.700, '#7a8a92') + P('M352 87q4-16 28-16t28 16z', Pl2) + archi(358, 87, 5, 9, 5, 5, F1)
    s += case(196, 218, 87, 14, 5, 11) + cubi([(x, 87, h) for x, h in ((316, 12), (326, 15))], 10)
    # la torre costiera, la pajara, ulivi e fichi d'India
    s += P('M470 76l3-22h14l3 22z', Pl2) + merli(472, 488, 54, 2.400, 2, Pl2) + quadri(478.500, 60, 1, 0, 3, 4, F1) + P('M512 87l6-12h14l6 12z', '#d9d2c0') + archi(522.500, 87, 1, 0, 5, 4, F1)
    s += barca(560, 82, .6) + ''.join(ulivo(x, y, k) for x, y, k in ((422, 86, 1.2), (440, 84, 1), (184, 86, 1.2), (150, 86, 1.2), (-40, 86, 1.2))) + fico(456, 80, 1) + fico(500, 86, .9) + palma(398, 87, .8) + gabbiani(520, 40)
    return s
S_('lecce', lecce())

# ---------------------------------------------------------------- GARGANO (Foggia): le scogliere bianche, Vieste, il Pizzomunno, il trabucco
def gargano():
    s = P('M-940 70C-500 40-100 60 160 44s240-20 340-6 140 30 200 34 300 2 900 2v40H-940z', '#4f8f5c')
    s += P('M-940 72h2600v36H-940z', '#2f9fc4') + P('M-940 72h2600v5H-940z', '#6fc3dc') + S('M440 80h30M470 84h26M530 79h30M650 82h40', '#cbe8f5', 1.2)
    # la scogliera bianca con l'arco, il paese sul promontorio
    s += P('M-940 86L-300 80 100 74 176 52h130l26 6 30 4 20 12 16 13H-940z', '#f1ece0') + P('M176 52h130l26 6 30 4q-90 6-186-6z', '#8fb46a') + S('M196 87V58M224 87V58M256 87V60M290 87V60M326 87V64', '#dcd5c6', 1) + P('M352 87V78a6 6 0 0 1 12 0v9z', '#2f9fc4')
    s += cubi([(x, y, h) for x, y, h in ((196, 52, 10), (208, 52, 13), (220, 52, 11), (232, 52, 14), (244, 52, 10), (256, 52, 12), (268, 53, 10), (280, 53, 12), (292, 54, 9))], 11.500, None, False) + R(246, 26, 7, 14, '#fbf8f1') + P('M245 26l4.500-7 4.500 7z', TEGOLA) + R(300, 44, 22, 12, PIETRA) + merli(300, 322, 44, 2.400, 2, PIETRA)
    # il Pizzomunno sulla spiaggia, il trabucco
    s += P('M380 87q20-8 60-6v6z', '#f1dca6') + P('M404 84l2-28q3-6 7 0l3 28z', '#f6f1e6') + ombrelloni(424, 78, 1, 20)
    s += S('M470 70h30', '#7b5236', 2.2) + S('M473 70v16M484 70v16M496 70v16M446 70h24', '#7b5236', 1.2) + R(476, 62, 11, 8, '#a97e4d') + S('M484 62L530 44M484 62L536 58M484 62V36', '#7b5236', 1.1) + S('M530 45q-4 22 6 14', '#fff', .7)
    s += barca(560, 80, .7) + barca(600, 78, .45) + ''.join(T(x, y, k, PINO) for x, y, k in ((190, 50, .32), (332, 60, .3), (150, 62, .4), (100, 70, .4))) + gabbiani(440, 30)
    return s
S_('gargano', gargano())

# ---------------------------------------------------------------- TARANTO: il Castello Aragonese, il ponte girevole, le colonne doriche
def taranto():
    s = P('M-940 70h2600v40H-940z', '#3f9acb') + P('M-940 70h2600v5H-940z', '#6fb9dc') + S('M-200 82h40M40 84h30M640 82h36M820 80h30', '#cbe8f5', 1.2)
    s += P('M-940 72L-200 66 100 70 176 72V87H-940z', '#9ab873') + P('M176 76h170v11H176z', '#e9e1cf') + P('M420 76h240v11H420z', '#e9e1cf')
    C1, C2 = '#d9c39a', '#c9b086'
    # il castello con i torrioni rotondi
    s += R(206, 50, 120, 26, C1) + merli(206, 326, 50, 2.800, 2.400, C1) + quadri(232, 58, 5, 16, 3, 4, F1)
    for x, w, y in ((196, 22, 44), (254, 18, 46), (312, 26, 42)): s += P(f'M{x} 76V{y}q{w / 2}-4 {w} 0v{76 - y}z', C2) + merli(x, x + w, y - 1, 2.600, 2.400, C2) + quadri(x + w / 2 - 1.5, y + 8, 1, 0, 3, 4, F2) + S(f'M{x} {y + 18}h{w}', C1, 1)
    s += S('M266 41.500V30', '#8a6a4a', 1) + P('M266 30h7v4h-7z', '#5fae6a')
    # il ponte girevole sul canale
    s += S('M340 76q20-16 42-4M424 76q-20-16-42-4', '#59656e', 2.2) + S('M346 76v-5M354 76v-9M362 76v-11M370 76v-10M378 76v-6M418 76v-5M410 76v-9M402 76v-11M394 76v-10M386 76v-6', '#59656e', 1) + S('M338 76.500h88', '#3c4350', 2.4)
    # le colonne doriche, il lungomare, le case
    s += colonne(446, 76, 2, 9, 4.400, 26, '#e3d3b2') + P('M444.500 50h7.400v-2.500h-7.400zM453.500 50h7.400v-2.500h-7.400z', '#d9c9a6') + case(470, 556, 76, 14, 8, 13) + palma(432, 76, .8) + palma(566, 76, .8)
    s += nave(388, 86, .9).replace('#2d4b5f', '#8a9299') + barca(610, 84, .6) + barca(150, 84, .5) + gabbiani(340, 28)
    return s
S_('taranto', taranto())

# ---------------------------------------------------------------- MATERA: i Sassi, il campanile del Duomo, la gravina
def matera():
    s = P('M-940 70C-560 56-180 68 80 62s240-10 380-4 620 8 1200 8v40H-940z', '#c9c79a') + P('M470 87l14-44q30-10 80-6l80 10 200 30v10z', '#bfb08a') + ''.join(archi(x, y, 1, 0, 4, 3, F2) for x, y in ((500, 62), (516, 70), (540, 58), (560, 72), (584, 64)))
    T1, T2, T3 = '#ecdcb8', '#dcc89e', '#f3e6c8'
    s += P('M176 87l20-40q40-24 110-24t110 24l30 40z', '#cdb98f')
    pt = []
    for r, (y, x0, x1) in enumerate(((36, 240, 372), (46, 220, 396), (56, 206, 412), (66, 194, 428), (76, 186, 438), (87, 180, 446))):
        x, i = x0 + (r % 2) * 5, 0
        while x + 12 <= x1:
            pt.append((x, y, 8 + (i * 5 + r * 3) % 5, [T1, T2, T3][(i + r) % 3])); x += 13; i += 1
    m, f1, f2 = {}, '', ''
    for i, (x, y, h, c) in enumerate(pt):
        m[c] = m.get(c, '') + f'M{n(x)} {n(y - h)}h12v{n(h)}h-12z'
        if i % 3 == 0: f1 += f'M{n(x + 4)} {n(y)}v-3.500a2 2 0 0 1 4 0v3.500z'
        else: f2 += f'M{n(x + 2)} {n(y - h + 2.500)}h2.200v2.600h-2.200zM{n(x + 7.500)} {n(y - h + 2.500)}h2.200v2.600h-2.200z'
    s += ''.join(P(d, c) for c, d in m.items()) + P(f1, F1) + P(f2, F2)
    # il Duomo in cima con il campanile
    s += R(286, 16, 30, 12, T3) + P('M284 16l17-8 17 8z', T2) + C(301, 21, 2.400, F1) + R(318, 0, 9, 28, T3) + P('M317 0l5.500-8 5.500 8z', T2) + archi(320.200, 10, 1, 0, 4.600, 4, F1) + archi(320.200, 22, 1, 0, 4.600, 4, F2) + R(262, 24, 12, 8, T3) + cupola(268, 24, 5, T2, 1)
    s += ''.join(fico(x, y, k) for x, y, k in ((470, 86, 1), (176, 86, 1), (458, 80, .8)))
    return s
S_('matera', matera())

# ---------------------------------------------------------------- TROPEA e la Calabria tirrenica: la rupe, Santa Maria dell'Isola, lo Stromboli
def tropea():
    s = P('M-940 70C-500 46-100 60 100 50s140-10 220-6v30H-940z', '#5f9470')
    s += P('M-940 72h2600v36H-940z', '#22a6c4') + P('M-940 72h2600v5H-940z', '#6fd0dc') + S('M440 80h30M470 84h26M530 79h30M650 82h40', '#d3f0f4', 1.2)
    s += P('M560 72l22-22q5-4 10 0l24 22z', '#8ea4b8') + fumo(587, 47, .5)                                              # lo Stromboli all'orizzonte
    # la rupe con le case a filo
    s += P('M-940 87L60 84 170 80 180 46h160l8 12 6 29z', '#d9b98a') + S('M200 87V50M228 87V50M258 87V50M290 87V50M320 87V52', '#c2a172', 1.2) + P('M180 46h160l8 12q-88 6-170-4z', '#8fb46a')
    s += case(186, 338, 47, 12, 8, 12) + R(250, 14, 7, 20, '#e8d6b8') + P('M249 14l4.500-7 4.500 7z', TEGOLA) + cupola(290, 34, 6, PIOMBO, 1.1)
    # la spiaggia e lo scoglio con il santuario
    s += P('M340 87q30-10 110-8v8z', '#fbf3dc') + ombrelloni(360, 78, 2, 22)
    s += P('M430 86l6-36q6-10 34-10t34 10l8 36z', '#c9a877') + P('M436 50q6-10 34-10t34 10q-34 8-68 0z', '#7fae62') + S('M442 86l30-30', '#f3ead6', 1.6, ' stroke-dasharray="2 1.400"')
    s += R(458, 26, 26, 14, '#f6f1e6') + P('M456 26l15-8 15 8z', TEGOLA) + archi(467.500, 40, 1, 0, 7, 6, F1) + R(484, 18, 7, 22, '#f6f1e6') + P('M483 18l4.500-6 4.500 6z', TEGOLA) + archi(485.700, 28, 1, 0, 3.600, 3, F2) + fico(446, 48, .8) + palma(500, 42, .5)
    s += barca(534, 82, .6) + barca(400, 84, .45, '#2f86c6') + gabbiani(380, 26)
    return s
S_('tropea', tropea())

# ---------------------------------------------------------------- LO STRETTO (Reggio Calabria, Messina): il traghetto, il pilone, la Madonnina, l'Etna lontano
def stretto():
    s = P('M300 74L420 50 470 30q8-6 16 0L540 52 660 60 900 74z', '#9fb0c2') + P('M462 36l8-6q8-6 16 0l10 8-8 4-10-4-10 4z', '#fff') + fumo(478, 27, .5)
    s += P('M250 74Q380 56 500 62t400 12z', '#7fa58a')
    s += P('M-940 70h2600v40H-940z', '#2f8fbf') + P('M-940 70h2600v5H-940z', '#5fb0d8') + S('M300 80h30M330 85h26M440 82h34M650 82h40', '#cbe8f5', 1.2)
    # il lungomare di Reggio con le palme e il castello
    s += P('M-940 87L60 80 176 76h124l10 11z', '#e9e1cf') + case(186, 290, 76, 14, 8, 13) + R(226, 44, 26, 12, PIETRA2) + ''.join(P(f'M{x} 56V40q6-3 12 0v16z', PIETRA) + merli(x, x + 12, 39.500, 2.400, 2.200, PIETRA) for x in (220, 246)) + palma(196, 78, .9) + palma(300, 80, .9) + palma(274, 78, .7)
    # il traghetto e la barca del pescespada
    s += nave(366, 84, 1.2) + T(318, 84, 1, '<path d="M-12 0h24l-4 4H-8z" fill="#2f86c6"/><path d="M0 0v-26M0-26h6M-18-3h18" stroke="#7b5236" stroke-width="1.200" fill="none"/><path d="M0-24L-10-1M0-24L9-1" stroke="#7b5236" stroke-width=".6" fill="none"/>')
    # la riva siciliana: il pilone e la Madonnina del porto
    s += P('M430 87l12-9h220v9z', '#e9e1cf') + S('M452 78L457 24l5 54M454 62h7M455 46h5M456 32h3', '#d6453c', 1.2) + S('M449 30h17M451 38h13', '#d6453c', 1)
    s += P('M490 78l4-10h20l4 10z', PIETRA2) + R(502.500, 42, 3, 26, MARMO) + C(504, 38.500, 2.600, ORO) + P('M502 42l2-4 2 4z', ORO) + case(524, 600, 78, 12, 7, 13) + gabbiani(350, 30)
    return s
S_('stretto', stretto())

def fenicottero(x, y, s=1, specchio=False):
    return T(x, y, s, '<path d="M0-9v9M1.500-9v9" stroke="#e9a0b4" stroke-width=".8" fill="none"/><ellipse cx="1" cy="-11" rx="4.200" ry="2.600" fill="#f4b6c6"/><path d="M-2.500-12q-3-4-1-8 1.500-2 3 0" stroke="#f4b6c6" stroke-width="1.300" fill="none"/><path d="M-.5-20l2.200 1.300-2 .8z" fill="#3c4350"/>')
def mandorlo(x, y, s=1):
    return S(f'M{n(x)} {n(y)}q{n(-1 * s)} {n(-4 * s)} {n(1 * s)} {n(-8 * s)}', '#6b5a48', 1.5 * s) + E(x + s, y - 11 * s, 7 * s, 5 * s, '#f6dbe2') + E(x - 3 * s, y - 9.5 * s, 4 * s, 3 * s, '#fbeef1') + E(x + 4 * s, y - 12.5 * s, 3.500 * s, 2.600 * s, '#fff')
def tempio(x, y, q, passo, h, c, c2, frontone=True, cw=2.600):
    """Tempio dorico visto di fronte: x del bordo sinistro, y della base, q colonne."""
    W = (q - 1) * passo + cw
    s = P(f'M{n(x - 2.500)} {n(y)}h{n(W + 5)}v-2.500h{n(-W - 5)}z', c2) + colonne(x, y - 2.5, q, passo, cw, h, c) + P(f'M{n(x - 1.500)} {n(y - 2.5 - h)}h{n(W + 3)}v-3.500h{n(-W - 3)}z', c2)
    if frontone: s += P(f'M{n(x - 2.500)} {n(y - 6 - h)}h{n(W + 5)}l{n(-W / 2 - 2.5)} {n(-W * .16)}z', c)
    return s

# ---------------------------------------------------------------- PALERMO: la Cattedrale, Monte Pellegrino, le cupole rosse, le palme
def palermo():
    s = P('M-940 72L60 70 120 58 170 34q30-16 90-14t80 14l40 30 100 10 1200 2v30H-940z', '#9a8fa3') + P('M170 34q30-16 90-14t80 14l-20 6q-60-8-130 0z', '#b3a8ba')
    s += P('M-940 72h2600v36H-940z', '#3f9acb') + P('M-940 72h2600v5H-940z', '#6fb9dc') + P('M-940 77h2600v30H-940z', '#c9cf8f')
    Tu, Tu2 = '#ecd9ad', '#d9c08a'
    # la Cattedrale
    s += R(212, 56, 150, 31, Tu) + merli(212, 362, 56, 2.800, 2.400, Tu) + archi(222, 70, 9, 15, 4, 4, F1) + S('M212 74h150', Tu2, 1.2)
    for x in (206, 356): s += R(x, 34, 9, 53, Tu) + archi(x + 2.500, 46, 1, 0, 4, 3.500, F1) + archi(x + 2.500, 58, 1, 0, 4, 3.500, F2) + P(f'M{x - .5} 34l5-13 5 13z', Tu2) + R(x + 1, 30, 7, 4, Tu2)
    for x in (236, 328): s += R(x, 40, 6, 16, Tu) + P(f'M{x - .5} 40l3.500-10 3.500 10z', Tu2)
    s += R(274, 44, 26, 12, '#f3ead6') + cupola(287, 44, 11, PIOMBO, 1.25, coste='#7f8e96', lanterna='#f3ead6') + R(268, 62, 38, 25, Tu) + archi(271.500, 87, 3, 12, 8, 12, F1) + P('M266 62h42l-21-9z', Tu2)
    # San Giovanni degli Eremiti con le cupole rosse
    s += R(412, 62, 58, 25, '#e3cfa6') + R(440, 50, 18, 12, '#e3cfa6') + ''.join(cupola(x, y, r, '#c4443a', 1) for x, y, r in ((422, 62, 7), (449, 50, 8), (464, 62, 6))) + archi(418, 78, 3, 16, 4, 4, F1) + R(474, 40, 12, 47, '#d9c08a') + cupola(480, 40, 5.500, '#c4443a', 1) + archi(477.200, 54, 1, 0, 5.600, 4, F1) + archi(477.200, 68, 1, 0, 5.600, 4, F2)
    s += palma(380, 87, 1.1) + palma(396, 87, .8) + palma(196, 87, 1) + palma(500, 87, .9) + palma(540, 87, 1.1) + fico(520, 87, 1) + palma(140, 87, 1) + palma(600, 87, 1) + gabbiani(360, 20)
    return s
S_('palermo', palermo())

# ---------------------------------------------------------------- ETNA: Catania con l'elefante e il Duomo, il teatro di Taormina
def etna():
    s = P('M-940 80L-200 74 60 64 220 34q30-18 52-20 12-2 26 0 22 4 50 22L560 64l300 10 800 6v30H-940z', '#6f6672') + P('M246 22q14-7 26-8 12-2 26 0 12 2 26 10l-10 4-9-5-9 6-11-7-10 7-9-6-9 5z', '#fff') + fumo(284, 13, .55)
    s += P('M-940 84C-520 74-140 82 120 79s280 5 400 1 680 2 1140 2v26H-940z', '#7fae6a') + P('M470 76h1190v32H470z', '#2f8fbf') + P('M470 76h1190v4H470z', '#5fb0d8')
    N, Bc = '#4a4650', '#f3ead6'
    # il Duomo di Catania
    s += R(204, 48, 50, 39, Bc) + P('M202 48h54v-3h-54zM202 64h54v-2.500h-54z', N) + colonne(208, 87, 6, 8.400, 2.400, 22, N) + colonne(212, 62, 5, 8.400, 2, 13, N) + P('M214 45l15-10 15 10z', Bc) + archi(225.500, 87, 1, 0, 7, 9, F1) + quadri(213, 70, 2, 30, 3, 5, F2)
    s += R(258, 52, 22, 35, Bc) + cupola(269, 52, 9, PIOMBO, 1.25, lanterna=Bc) + R(260, 56, 18, 2, N) + archi(266, 70, 1, 0, 6, 6, F1)
    # la fontana dell'Elefante
    s += R(316, 76, 18, 11, Bc) + P('M313 76h24v-2h-24z', MARMO2) + T(325, 74, 1, f'<ellipse cx="0" cy="-5" rx="7" ry="4.500" fill="{N}"/><path d="M-5-2v4M-2-1v3M3-1v3M6-2v4" stroke="{N}" stroke-width="1.800"/><circle cx="7" cy="-8" r="3.400" fill="{N}"/><path d="M9.500-7q4 2 2 8" stroke="{N}" stroke-width="1.600" fill="none"/><path d="M5-11l-2-3" stroke="{N}" stroke-width="1.400"/>') + P('M323.500 64L324.500 46h1l1 18z', '#d9b283') + C(325, 44.500, 1.300, ORO)
    s += case(338, 392, 87, 14, 7, 13) + palma(300, 87, .8) + palma(296, 87, .6)
    # il teatro greco di Taormina
    Bk = '#c98f6f'
    s += P('M400 87q30-16 80-16v16z', '#8fb46a') + R(412, 54, 20, 22, Bk) + R(456, 50, 22, 26, Bk) + P('M412 54l4-4 4 4 4-5 4 3 4 2zM456 50l5-4 4 3 5-4 4 4 4 1z', Bk) + archi(416, 76, 2, 8, 4, 8, '#9cc9e6') + archi(460, 76, 2, 9, 5, 9, '#9cc9e6')
    s += colonne(434, 76, 4, 5.500, 2, 16, MARMO) + P('M433 60h20v-2h-20z', MARMO2) + P('M404 87q24-12 76-11v2q-50 0-72 11z', MARMO2)
    s += fico(490, 80, 1) + fico(500, 84, .8) + fico(190, 87, 1) + barca(540, 84, .6) + barca(580, 82, .4) + gabbiani(380, 30)
    return s
S_('etna', etna())

# ---------------------------------------------------------------- AGRIGENTO: la Valle dei Templi, i mandorli in fiore
def agrigento():
    s = P('M-940 70h2600v40H-940z', '#3f9acb') + P('M-940 70h2600v4H-940z', '#6fb9dc') + P('M-940 80C-560 60-180 70 80 62s240-12 380-6 620 14 1200 18v30H-940z', '#c9c78a') + P('M-940 88C-520 78-140 86 120 83s280 5 400 1 680 2 1140 2v20H-940z', '#a9c46f')
    Te, Te2 = '#e6b877', '#cf9c58'
    s += P('M196 87q20-22 80-24h110q40 2 60 24z', '#c9b27a')
    # il tempio della Concordia
    s += tempio(232, 63, 6, 9.500, 22, Te, Te2) + R(236, 44, 44, 16, '#b9864a') + colonne(232, 60.500, 6, 9.500, 2.600, 22, Te)
    s += P('M284 60.500h60v-2.500h-60z', Te2) + colonne(290, 58, 6, 9.500, 2.200, 20, '#d9a866') + P('M284 38h60v-3h-60z', Te2) + P('M282 63h64v-2.500h-64z', Te2)
    # le colonne dei Dioscuri
    s += P('M420 76h34v-2.500h-34z', Te2) + colonne(423, 73.500, 3, 8, 2.600, 20, Te) + P('M421.500 53.500h23v-3.500h-23z', Te2) + P('M421.500 50h23l-4-5h-12z', Te) + R(447, 62, 2.600, 11.500, Te) + P('M456 76l3-5h8l2 5zM470 77l2-3h6l1 3z', Te2)
    s += mandorlo(200, 84, 1) + mandorlo(374, 80, 1.1) + mandorlo(396, 84, .9) + mandorlo(490, 82, 1.1) + mandorlo(516, 85, 1) + ''.join(ulivo(x, y, k) for x, y, k in ((182, 86, 1.1), (540, 86, 1.2), (560, 84, 1), (150, 86, 1.2), (600, 86, 1.2)))
    s += fico(470, 86, 1) + fico(216, 87, .9) + T(352, 62, .9, '<path d="M0 0q-7-6-8-13M0 0q-2-9 0-15M0 0q6-6 8-13M0 0q-10-2-13-6M0 0q10-2 13-6" stroke="#5f9a70" stroke-width="2" fill="none" stroke-linecap="round"/>') + gabbiani(380, 26)
    return s
S_('agrigento', agrigento())

# ---------------------------------------------------------------- BAROCCO di Sicilia (Ragusa, Noto, Siracusa, Modica)
def barocco():
    s = P('M-940 76C-560 60-180 72 80 66s240-12 380-6 620 10 1200 10v40H-940z', '#c9c98f') + P('M-940 88C-520 80-140 86 120 84s280 4 400 0 680 2 1140 2v20H-940z', '#a9c46f')
    Mi, Mi2 = '#f0d9a6', '#dcc088'
    # Ragusa Ibla: la collina di case e San Giorgio
    s += P('M176 87q30-50 110-52t120 52z', '#b9b07a')
    pt = [(x, y, 9 + (i * 3) % 4) for i, (x, y) in enumerate(((196, 82), (209, 78), (222, 74), (235, 70), (210, 87), (224, 86), (238, 84), (330, 70), (343, 74), (356, 78), (369, 82), (344, 86), (358, 87), (372, 87), (250, 87), (316, 87), (196, 70), (322, 60), (248, 60)))]
    s += cubi(pt, 12.500, None, False).replace('#fbf8f1', Mi).replace('#f3ead6', '#ecd29a').replace('#fff', '#f6e6bf').replace('#f6efe4', Mi2)
    s += R(264, 42, 40, 45, Mi) + R(270, 26, 28, 16, Mi) + R(276, 12, 16, 14, Mi) + P('M262 42h44v-2.500h-44zM268 26h32v-2.500h-32zM274 12h20v-2h-20z', Mi2) + colonne(266, 87, 6, 7, 2.200, 30, Mi2) + colonne(271.500, 42, 5, 6, 2, 13, Mi2)
    s += archi(280, 87, 1, 0, 8, 12, F1) + archi(281, 22, 1, 0, 6, 5, F1) + quadri(281.500, 32, 1, 0, 5, 6, F2) + P('M278 10q6-9 12 0z', Mi2) + C(284, 3.500, 1.200, ORO)
    s += R(304, 34, 22, 12, '#f3ead6') + cupola(315, 34, 10, '#7fa9c4', 1.3, coste='#f3ead6', lanterna='#f3ead6') + colonne(306, 46, 6, 3.600, 1.200, 10, '#f3ead6')
    # Noto: la cattedrale con la scalinata
    s += P('M420 87l6-18h100l6 18z', MARMO2) + S('M423 81h106M425 76h102M427 72h98', '#b9b3a6', .8) + R(436, 42, 80, 27, Mi) + P('M434 42h84v-2.500h-84z', Mi2) + P('M462 39.500l14-8 14 8z', Mi) + colonne(440, 69, 8, 10.400, 2.400, 26, Mi2) + archi(471, 69, 1, 0, 10, 12, F1) + archi(446, 69, 1, 0, 6, 7, F2) + archi(499, 69, 1, 0, 6, 7, F2)
    for x in (436, 500): s += R(x, 24, 16, 18, Mi) + archi(441, 38, 1, 0, 6, 6, F1).replace('M441', f'M{x + 5}') + P(f'M{x - 1} 24h18l-3-4h-12z', Mi2)
    s += cupola(476, 31.500, 9, Mi2, 1.2, lanterna=Mi) + ''.join(fico(x, y, k) for x, y, k in ((412, 86, 1), (186, 86, 1), (540, 86, 1))) + palma(548, 87, .8) + ''.join(ulivo(x, y) for x, y in ((160, 86), (584, 86), (-40, 86)))
    return s
S_('barocco', barocco())

# ---------------------------------------------------------------- SALINE di Trapani e Marsala: i mulini, il sale, Erice sul monte, i fenicotteri
def saline():
    s = P('M-940 70L60 68 200 60 300 28q10-8 26-8t24 8l80 34 200 8 900 2v30H-940z', '#8f9fb3') + R(310, 13, 16, 7, PIETRA2) + merli(310, 326, 13, 2.200, 2, PIETRA2) + R(328, 9, 5, 11, PIETRA2) + merli(327.500, 333.500, 9, 1.600, 1.600, PIETRA2)
    s += P('M520 70l30-8 40 4 30 4z', '#9fb0c2') + P('M-940 68h2600v40H-940z', '#7fc1d8') + P('M-940 68h2600v3H-940z', '#b3dde8')
    s += P('M176 74h150v13H176zM336 76h110v11H336zM456 74h120v13H456z', '#f2c7c9', ' opacity=".75"') + S('M176 74h400M330 74v13M450 74v13M176 80h150M456 81h120', '#c9b596', 1.6)
    # i mucchi di sale con le tegole
    for x in (350, 376, 402): s += P(f'M{x} 76l10-9h8l10 9z', '#fff') + P(f'M{x + 4} 72.500l6-5.500h8l6 5.500z', '#c9714f')
    # i mulini a vento
    for x, y, k, rot in ((228, 74, 1, 18), (500, 74, .85, 50)):
        s += T(x, y, k, '<path d="M-8 0l3-30h10l3 30z" fill="#f3ead6"/><path d="M-6.500-30l6.500-9 6.500 9z" fill="#c4443a"/><path d="M-1.500-14v-5a1.500 1.500 0 0 1 3 0v5z" fill="#5b4438"/><path d="M-2 0v-5h4v5z" fill="#6d4b36"/>' + T(0, -33, 1, ''.join(f'<path d="M0 0L{n(18 * c)} {n(18 * d)}" stroke="#7b5236" stroke-width="1"/><path d="M{n(6 * c)} {n(6 * d)}L{n(18 * c)} {n(18 * d)}l{n(-4.500 * d)} {n(4.500 * c)}L{n(6 * c - 4.500 * d)} {n(6 * d + 4.500 * c)}z" fill="#fff" opacity=".9"/>' for c, d in ((1, 0), (.5, .866), (-.5, .866), (-1, 0), (-.5, -.866), (.5, -.866))), rot=rot))
    s += fenicottero(286, 86, 1) + fenicottero(298, 87, .85) + fenicottero(472, 87, .9) + fenicottero(540, 86, 1) + R(262, 66, 22, 8, '#f3ead6') + P('M260.500 66h25l-3-4h-19z', '#c9714f') + quadri(266, 68.500, 3, 6, 2.400, 3, F1) + barca(600, 80, .5) + gabbiani(400, 26)
    return s
S_('saline', saline())

# ---------------------------------------------------------------- CAGLIARI: il Bastione, la Torre dell'Elefante, la Sella del Diavolo, i fenicotteri
def cagliari():
    s = P('M380 72l40-14 36-22q8-4 14 2l10 10q12-12 26-6l24 16 80 14z', '#b9a98a') + P('M456 36q8-4 14 2l10 10q12-12 26-6l10 7q-30 8-60-13z', '#cdbfa0')
    s += P('M-940 72h2600v36H-940z', '#27a2c4') + P('M-940 72h2600v5H-940z', '#6fcbdc') + P('M-940 80Q-300 70 0 72t330 8v30H-940z', '#c9cf8f') + P('M330 80q60-8 240-4v12H330z', '#fbf3dc')
    Cl, Cl2 = '#f6efdc', '#e3d6b8'
    # il quartiere di Castello sul colle
    s += P('M176 87q16-40 96-42t110 42z', '#d9cfae') + case(206, 352, 48, 12, 8, 12)
    # la Torre dell'Elefante e la Torre di San Pancrazio
    for x, y in ((214, 12), (330, 16)): s += R(x, y, 11, 48 - y + 12, Cl) + merli(x - 1, x + 12, y, 2.400, 2.400, Cl) + R(x + 3, y + 5, 5, 26, Cl2) + S(f'M{x + 3} {y + 12}h5M{x + 3} {y + 19}h5M{x + 3} {y + 26}h5', '#8a6a4a', 1)
    # il Bastione di Saint Remy
    s += R(238, 56, 84, 31, Cl) + P('M236 56h88v-3h-88z', Cl2) + P('M266 87V70a14 14 0 0 1 28 0v17z', '#9cc9e6') + P('M270 87V71a10 10 0 0 1 20 0v16z', F1) + archi(243, 87, 2, 10, 6, 10, F2) + archi(299, 87, 2, 10, 6, 10, F2) + colonne(262, 87, 2, 34, 2.400, 30, Cl2) + P('M256 53l24-11 24 11z', Cl) + S('M226 87l14-14M334 87l-14-14', Cl2, 2.4)
    s += R(292, 30, 22, 18, '#f3ead6') + cupola(303, 30, 7, PIOMBO, 1.2) + palma(196, 87, 1) + palma(360, 87, .9) + palma(374, 87, .7)
    # lo stagno con i fenicotteri, le barche
    s += P('M398 78q40-5 90 0q-40 5-90 0z', '#8fd3e0') + fenicottero(420, 80, 1) + fenicottero(434, 81, .85) + fenicottero(456, 80, .95) + fenicottero(470, 81, .8) + barca(540, 80, .7) + barca(576, 78, .45) + gabbiani(390, 24)
    return s
S_('cagliari', cagliari())

# ---------------------------------------------------------------- NURAGHE (Nuoro, Oristano, il centro della Sardegna): il nuraghe, le sughere, le pecore
def nuraghe():
    s = monti([(-600, 56), (-320, 38), (-120, 52), (80, 30), (220, 46), (360, 24), (480, 44), (620, 32), (820, 50), (1100, 40)], '#93a5ae')
    s += P('M-940 82C-560 66-180 80 80 74s240-14 380-6 620 12 1200 10v30H-940z', '#b9c784') + P('M-940 88C-520 80-140 86 120 84s280 4 400 0 680 2 1140 2v20H-940z', '#9dbd68')
    Ba, Ba2 = '#8f8478', '#7a6f64'
    # il nuraghe con il bastione
    s += P('M236 87l6-22q20-8 76 0l6 22z', Ba2) + P('M262 87l8-52q10-5 24 0l8 52z', Ba) + P('M270 35q12-5 24 0l-1 3q-11-4-22 0z', '#a99d8f') + archi(278.500, 87, 1, 0, 7, 7, F2) + quadri(280, 50, 1, 0, 4, 3.500, F1)
    s += S('M266 76h32M267 67h30M268.500 58h27M270 49h24M271 42h22M240 80h22M302 80h20M242 73h20M302 73h18', '#6d6258', .9) + P('M226 87l4-14q8-3 14 0l4 14zM310 87l4-15q9-3 16 0l4 15z', Ba)
    # il villaggio di capanne, le sughere, le pecore, i massi di granito
    s += ''.join(P(f'M{x} 87v-5q5-3 10 0v5z', Ba2) + P(f'M{x - 1.500} 82l6.500-7 6.500 7z', '#b09a6a') for x in (346, 362, 378))
    for x, y, k in ((196, 87, 1.1), (420, 86, 1.2), (446, 87, 1), (526, 86, 1.2)):
        s += S(f'M{n(x)} {n(y)}q{n(-1.5 * k)} {n(-6 * k)} {n(1 * k)} {n(-12 * k)}', '#a8552f', 2.6 * k) + E(x + k, y - 17 * k, 11 * k, 7 * k, '#4f8552') + E(x - 5 * k, y - 15 * k, 6 * k, 4.500 * k, '#5f9a5c') + E(x + 7 * k, y - 19 * k, 6 * k, 4 * k, '#5f9a5c')
    s += pecora(470, 84) + pecora(486, 82, .9) + pecora(502, 85) + pecora(404, 84, .9) + P('M540 87q4-10 14-10t14 10zM556 87q3-6 10-6t10 6z', '#cdbfb2') + P('M176 87q3-7 10-7t10 7z', '#cdbfb2') + ''.join(macchia(x, y, 3.200, '#6f9a52') for x, y in ((330, 84), (212, 85), (576, 84)))
    return s
S_('nuraghe', nuraghe())

# ---------------------------------------------------------------- SARDEGNA, il mare (Olbia, Costa Smeralda, Alghero): le rocce di granito, la torre, il faro
def sardegnamare():
    s = P('M400 72l50-12 40-24 30-4 24 14 30 26z', '#c9b9a0') + P('M520 32l24 14 30 26h-44z', '#b9a98e') + P('M-940 72L-300 64-100 68 60 70z', '#9fb0a8')
    s += P('M-940 70h2600v40H-940z', '#1fb5c9') + P('M-940 70h2600v6H-940z', '#7fe0e0') + P('M-940 76h2600v4H-940z', '#3fc7d3') + S('M330 82h30M400 85h26M450 81h30M650 83h40', '#d3f5f4', 1.2)
    Gr, Gr2 = '#d9b9a8', '#c29f8e'
    # la spiaggia e le rocce di granito, con la roccia dell'orso
    s += P('M-940 88L60 84 176 80h140q20 0 30 7z', '#fbf3dc') + P('M186 82q-4-16 8-22 6-12 20-10 6-8 16-4 10 4 8 14 12 2 14 12 2 8-6 12z', Gr) + P('M214 50q6-8 16-4 10 4 8 14-10-6-24-10z', Gr2) + C(226, 56, 1.800, '#27a2c4')
    s += P('M250 84q0-10 12-12 10-8 20 0 10 2 10 12z', Gr2) + P('M300 86q2-8 12-8t12 8z', Gr) + ''.join(macchia(x, y, 3.400, '#4f8f5c') for x, y in ((200, 80), (246, 82), (322, 82), (180, 78)))
    # la torre aragonese, il faro sul promontorio
    s += P('M346 84l3-22h16l3 22z', '#e3cfa6') + merli(348, 366, 62, 2.600, 2.200, '#e3cfa6') + quadri(355.500, 68, 1, 0, 3, 4, F1)
    s += R(503, 14, 6, 20, '#fff') + R(502, 9, 8, 5, '#35596f') + P('M501 9l5-4 5 4z', '#d6453c') + R(491, 26, 12, 8, '#f3ead6') + P('M490 26h14l-2-3h-10z', TEGOLA)
    s += barca(400, 84, .9) + barca(436, 80, .55) + barca(470, 84, .7, '#2d4b5f') + T(506, 86, 1, '<path d="M-16 0h32l-5 5h-22z" fill="#fff"/><path d="M-8 0v-4h14l4 4z" fill="#f3ead6"/><path d="M-16 1.200h32" stroke="#2c4a5e" stroke-width="1"/>') + gabbiani(380, 26) + ''.join(T(x, y, k, PINO) for x, y, k in ((150, 84, .5), (100, 86, .5), (-40, 86, .6)))
    return s
S_('sardegnamare', sardegnamare())

# ---------------------------------------------------------------- ALPI (Sondrio, Verbania, Cuneo, Belluno...): cime, ghiacciaio, rifugio, funivia
def alpi():
    s = monti([(-600, 44), (-380, 18), (-200, 40), (-40, 14), (100, 38), (200, 16), (270, 36), (340, 8), (410, 34), (480, 18), (560, 42), (680, 16), (860, 40), (1100, 20)], '#9fb6c9', neve=[1, 3, 5, 7, 9, 11, 13], d=20)
    s += P('M-940 80L-300 60-100 70 60 50 180 66 300 48 420 68 560 52 700 68 1000 56 1660 78v30H-940z', '#5f8f74') + P('M-940 88C-500 72-100 84 100 76s160-10 260-2 200 10 320 2 500 6 980 10v20H-940z', '#7fb46b')
    # la chiesa con il campanile a punta e il paese
    s += R(232, 60, 24, 16, '#f6f1e6') + P('M230 60l14-10 14 10z', '#6b7780') + archi(236, 74, 2, 10, 3, 4, F1) + R(256, 40, 8, 36, '#e9e1d2') + P('M255 40l5-18 5 18z', '#6b7780') + archi(258, 52, 1, 0, 4, 4, F1)
    for x, y in ((276, 78), (300, 80), (200, 80), (326, 79)): s += R(x, y - 8, 20, 8, '#f6f1e6') + R(x, y - 14, 20, 6, '#8a5a44') + P(f'M{x - 3} {y - 14}l13-7 13 7z', '#5c4539') + quadri(x + 3, y - 6.500, 3, 6, 2.400, 3, F1)
    # il rifugio in alto, la funivia
    s += R(450, 46, 18, 8, '#d6453c') + P('M448 46l11-6 11 6z', '#59656e') + quadri(453, 48.500, 3, 5, 2, 2.600, F1) + S('M459 40v-8', '#8a6a4a', 1) + P('M459 32h6v3.500h-6z', '#fff')
    s += S('M350 76L448 44', '#59656e', .9) + R(392, 60, 9, 6.500, '#f0a92e', 1.500) + S('M396.500 60v-3', '#59656e', .9) + S('M360 87V72', '#59656e', 1.6)
    s += ''.join(abete(x, y, k) for x, y, k in ((190, 86, 1.2), (350, 86, 1.1), (372, 84, 1.2), (388, 87, 1), (420, 84, 1.2), (486, 80, 1.1), (506, 84, 1.2), (526, 86, 1), (544, 84, 1.2), (150, 86, 1.2), (110, 84, 1.1), (600, 86, 1.2), (-60, 86, 1.2)))
    return s
S_('alpi', alpi())

# ---------------------------------------------------------------- LANGHE e Monferrato (Cuneo, Asti, Alessandria): vigne, il castello sul colle
def langhe():
    s = monti([(-600, 50), (-340, 30), (-140, 44), (40, 26), (180, 40), (330, 22), (460, 40), (620, 28), (860, 46), (1100, 32)], '#a9bccb', neve=[1, 3, 5, 7, 9], d=12)
    s += P('M-940 74C-600 56-300 70-60 62s240-16 400-4 300 14 460 2 400 0 800 10v40H-940z', '#a9c47c') + P('M-940 82C-560 66-180 80 80 74s240-14 380-6 620 12 1200 10v30H-940z', '#93b866') + P('M-940 88C-520 80-140 86 120 84s280 4 400 0 680 2 1140 2v20H-940z', '#7fa954')
    s += vigne(180, 300, 70, 84, '#5f8f3f', 6, -6) + vigne(380, 552, 72, 86, '#5f8f3f', 6, 4)
    # il castello (alto e stretto) e il paese sul colle
    s += P('M270 87q30-44 80-44t80 44z', '#8fb060') + case(300, 404, 50, 9, 6, 12, salto=3)
    B = '#c98f6c'
    s += R(334, 12, 26, 32, B) + merli(334, 360, 12, 2.600, 2.600, B) + R(329, 8, 7, 36, '#b9805c') + R(358, 8, 7, 36, '#b9805c') + P('M328.500 8l4-7 4 7zM357.500 8l4-7 4 7z', '#8a5a44') + quadri(339, 18, 3, 6, 2.600, 3.500, F1) + quadri(339, 28, 3, 6, 2.600, 3.500, F2)
    s += R(386, 22, 7, 22, '#e3cdb4') + P('M385 22l4.500-8 4.500 8z', '#8a5a44') + archi(387.700, 32, 1, 0, 3.600, 3.500, F1)
    # la cascina e i noccioli
    s += R(202, 56, 26, 12, '#e9b98a') + P('M200.500 56h29l-4-4.500h-21z', TEGOLA) + quadri(205, 60, 3, 7.500, 2.600, 3.500, F1) + ''.join(macchia(x, y, 4, '#5f9a4a') for x, y in ((238, 66), (248, 64), (194, 67), (470, 68), (482, 66), (494, 69)))
    s += R(508, 56, 22, 11, '#e3b9a0') + P('M506.500 56h25l-4-4.500h-17z', TEGOLA) + quadri(511, 60, 3, 6.500, 2.600, 3.500, F1)
    return s
S_('langhe', langhe())

# ---------------------------------------------------------------- CINQUE TERRE e la Riviera di Levante (La Spezia): il paese colorato sulla scogliera
def cinqueterre():
    s = P('M-940 74L-600 44-360 26-100 16 120 10 300 18 420 40 480 60 520 74z', '#5f9470') + vigne(200, 420, 22, 46, '#7fb46b', 5, 14)
    s += P('M-940 72h2600v36H-940z', '#2496c4') + P('M-940 72h2600v5H-940z', '#5fb8dc') + S('M470 80h30M520 84h26M560 79h30M650 82h40', '#cbe8f5', 1.2)
    s += P('M176 87l14-34q60-10 140-6l60 10 30 30z', '#7d7468') + S('M210 87l6-30M250 87l4-32M300 87l2-36M350 87l-4-32', '#6b6258', 1)
    # le case-torri colorate
    col = ['#e2574c', '#f0a92e', '#f3d37a', '#e9a0b4', '#f3ead6', '#e98a5c', '#c9d68f']
    m, f = {}, ''
    for i, (x, y, h) in enumerate(((196, 52, 16), (207, 50, 22), (218, 48, 18), (229, 46, 24), (240, 46, 19), (251, 44, 26), (262, 46, 20), (273, 46, 24), (284, 48, 18), (295, 48, 22), (306, 50, 17), (317, 52, 20), (328, 54, 15), (339, 56, 18), (350, 58, 14), (212, 66, 14), (224, 64, 16), (238, 62, 15), (254, 62, 16), (270, 64, 15), (286, 66, 15), (302, 68, 14), (320, 70, 13))):
        c = col[(i * 3) % 7]; m[c] = m.get(c, '') + f'M{x} {y - h}h10.500v{h + 2}h-10.500z'
        f += ''.join(f'M{x + 1.800} {n(y - h + 3 + j * 5)}h2v2.600h-2zM{x + 6.400} {n(y - h + 3 + j * 5)}h2v2.600h-2z' for j in range(max(1, h // 6)))
    s += ''.join(P(d, c) for c, d in m.items()) + P(f, F1)
    s += R(360, 44, 14, 18, '#f3ead6') + P('M358.500 44l8.500-6 8.500 6z', TEGOLA) + C(367, 50, 2, F1) + R(374, 32, 6, 30, '#e8d6b8') + P('M373 32l4-7 4 7z', TEGOLA) + R(384, 60, 10, 10, PIETRA) + merli(383, 395, 60, 2.400, 2, PIETRA)
    # il porticciolo, le barche
    s += P('M400 86h40v2h-40z', '#b9b3a6') + ''.join(T(x, y, .6, f'<path d="M-9 0h18l-3 4H-6z" fill="{c}"/>') for x, y, c in ((412, 84, '#2f86c6'), (426, 86, '#d6453c'), (444, 84, '#f3ead6'), (396, 82, '#5fae6a'))) + barca(480, 80, .7) + barca(524, 78, .45) + P('M540 76l4-16q4-5 8 0l4 16z', '#7d8a80') + gabbiani(440, 30)
    return s
S_('cinqueterre', cinqueterre())

# ---------------------------------------------------------------- FERRARA: il Castello Estense con il fossato
def ferrara():
    s = P('M-940 78h2600v30H-940z', '#a9c88a') + P('M-940 84h2600v24H-940z', '#8fbf6f')
    B, B2 = '#b5693f', '#a0582f'
    s += P('M186 80h340v8H186z', '#5fa8d3') + P('M186 80h340v2H186z', '#8fc8e6')
    s += R(240, 46, 150, 34, B) + merli(240, 390, 46, 3, 2.600, B) + quadri(250, 54, 9, 15, 3.400, 4.500, F1) + quadri(250, 66, 9, 15, 3.400, 4.500, F2) + P('M240 76l-6 4h162l-6-4z', B2)
    for x, y in ((226, 26), (298, 30), (340, 30), (386, 26)):
        w = 22 if x in (226, 386) else 16
        s += R(x, y + 8, w, 72 - y - 8, B2) + P(f'M{x - 2} {y + 8}h{w + 4}v-3h-{w + 4}z', MARMO) + R(x + 2, y - 2, w - 4, 7, MARMO) + archi(x + 3.500, y + 5, (w - 6) // 4, 4, 2.400, 3, F1) + P(f'M{x + 1} {y - 2}h{w - 2}l-3-4h-{w - 8}z', TEGOLA) + quadri(x + w / 2 - 1.5, y + 18, 1, 0, 3, 4.500, F1) + quadri(x + w / 2 - 1.5, y + 32, 1, 0, 3, 4.500, F2) + P(f'M{x - 3} 80l3-6h{w}l3 6z', B)
    s += R(308, 76, 14, 6, '#8a6a4a') + archi(311, 80, 1, 0, 8, 8, F1)
    # il Duomo con il campanile, le case
    s += R(440, 50, 34, 30, ROSA) + P('M438 50l6-7 5.500 7 5.500-10 5.500 10 5.500-7 6 7z', MARMO) + archi(443, 66, 5, 6, 3, 3, F3) + archi(452, 80, 1, 0, 9, 9, F1) + R(478, 28, 11, 52, ROSA) + S('M478 40h11M478 52h11M478 64h11', MARMO, 1.6) + archi(481, 38, 1, 0, 5, 4, F1) + archi(481, 50, 1, 0, 5, 4, F1) + archi(481, 62, 1, 0, 5, 4, F2)
    s += case(194, 222, 80, 14, 6, 13) + case(494, 546, 80, 14, 7, 13) + ''.join(pioppo(x, 80, h) for x, h in ((176, 28), (166, 24), (560, 28), (570, 24), (120, 28), (620, 28)))
    return s
S_('ferrara', ferrara())

# ---------------------------------------------------------------- EMILIA (Parma, Reggio, Modena, Piacenza): il Battistero, il Duomo, la Ghirlandina
def emilia():
    s = monti([(-600, 60), (-300, 46), (-60, 58), (120, 44), (260, 54), (380, 42), (500, 54), (680, 44), (900, 58)], '#a9c1b4') + piana('#a9c88a', '#8fbf6f', 79)
    Rs = '#e9b8a8'
    # il Battistero di Parma
    s += P('M214 87V40l4-4h28l4 4v47z', Rs) + S('M214 50h36M214 59h36M214 68h36M214 77h36', '#d39a88', .9) + ''.join(archi(217, y, 6, 5.200, 3, 2.500, F3) for y in (48, 57, 66, 75)) + archi(227.500, 87, 1, 0, 9, 8, F1)
    s += ''.join(P(f'M{x} 36l2-7 2 7z', Rs) for x in (214, 224, 236, 246)) + P('M222 36h20l-10-6z', '#d39a88')
    # il Duomo di Parma con il campanile e l'angelo d'oro
    s += P('M262 87V58l24-12 24 12v29z', '#e3cdb4') + archi(266, 60, 9, 4.800, 2.800, 2.500, F3).replace('M266 60', 'M266 62') + archi(266, 72, 9, 4.800, 2.800, 2.500, F3) + archi(281.500, 87, 1, 0, 9, 9, F1) + archi(267, 87, 1, 0, 5, 6, F2) + archi(300, 87, 1, 0, 5, 6, F2)
    s += R(312, 26, 11, 61, '#d9a680') + archi(314.500, 40, 1, 0, 6, 4.500, F1) + P('M311 26l6.500-13 6.500 13z', RAME) + C(317.500, 11.500, 1.500, ORO) + cupola(296, 52, 8, PIOMBO, 1.2)
    # la Ghirlandina di Modena
    s += R(404, 34, 13, 53, MARMO) + S('M404 46h13M404 58h13M404 70h13', MARMO2, 1.2) + archi(406, 44, 2, 5, 2.600, 3, F1) + archi(406, 56, 2, 5, 2.600, 3, F1) + R(402.500, 30, 16, 4, MARMO2) + P('M405 30v-8h11v8z', MARMO) + P('M403.500 22h14v-2.500h-14z', MARMO2) + P('M406 19.500l4.500-18 4.500 18z', MARMO) + C(410.500, 1.500, 1.200, ORO)
    s += R(420, 56, 46, 31, MARMO) + P('M418 56l25-11 25 11z', MARMO2) + C(443, 62, 4, F1) + archi(438.500, 87, 1, 0, 9, 9, F1) + archi(424, 74, 2, 30, 4, 4, F2)
    s += case(330, 398, 87, 15, 8, 13) + case(472, 540, 87, 14, 8, 13) + ''.join(pioppo(x, 87, h) for x, h in ((192, 30), (202, 24), (556, 28), (566, 24), (150, 28), (600, 28)))
    return s
S_('emilia', emilia())

# ---------------------------------------------------------------- RAVENNA: il mausoleo di Teodorico, i campanili rotondi, la pineta
def ravenna():
    s = P('M-940 78h2600v30H-940z', '#a9c88a') + P('M-940 84h2600v24H-940z', '#8fbf6f')
    # il mausoleo di Teodorico
    s += P('M214 87V62l6-4h40l6 4v25z', MARMO) + archi(219, 87, 4, 11.600, 7, 11, MARMO2) + archi(235, 87, 1, 0, 7, 9, F1) + R(220, 44, 40, 14, MARMO) + quadri(226, 49, 4, 9, 2.400, 3, F2) + P('M216 44q24-16 48 0z', '#d6cdbd') + ''.join(P(f'M{x} 40l2-3 2 3z', '#c4baa8') for x in (224, 238, 252))
    # Sant'Apollinare con il campanile rotondo
    B = '#c98f6c'
    s += R(318, 58, 70, 29, B) + P('M316 58h74l-4-5h-66z', TEGOLA) + R(332, 44, 42, 14, B) + P('M330 44h46l-4-4h-38z', TEGOLA) + archi(336, 54, 6, 6.400, 3, 3, F1) + archi(323, 80, 9, 7.400, 3.600, 6, F2)
    s += P('M398 87V28q7-3 14 0v59z', '#b9805c') + ''.join(archi(400.500, y, 2, 5, 3, 3, F1) for y in (40, 52, 64)) + P('M397 28q8-12 16 0z', TEGOLA)
    # San Vitale
    s += P('M452 87V62l8-8h28l8 8v25z', B) + P('M460 54V40h28v14z', '#d39a78') + P('M458 40l16-9 16 9z', TEGOLA) + archi(464, 52, 3, 8, 4, 4, F1) + archi(456, 76, 4, 10, 5, 6, F2)
    s += ''.join(T(x, 88, k, PINO) for x, k in ((190, .6), (286, .55), (300, .7), (430, .6), (520, .7), (544, .55), (140, .7), (600, .7), (-40, .7)))
    return s
S_('ravenna', ravenna())

# ---------------------------------------------------------------- GARDA (Brescia, Verona ovest): il castello di Sirmione nel lago, ulivi e limoni
def garda():
    s = monti([(-600, 50), (-320, 26), (-120, 46), (80, 20), (220, 44), (340, 30), (470, 12), (600, 40), (800, 24), (1100, 44)], '#9fb6c9', neve=[1, 3, 6, 8], d=13)
    s += P('M-940 76L-300 62-60 40 120 64 240 74H-940z', '#5f9470') + P('M360 74L470 50 560 34 680 56 1100 74z', '#6a9f78')
    s += P('M-940 72h2600v36H-940z', '#4a9bc6') + P('M-940 72h2600v5H-940z', '#7cc0de') + S('M196 84h30M352 85h26M430 81h34M640 83h40', '#d3ecf6', 1.2)
    B = '#d9cdb8'
    # il castello scaligero nell'acqua
    s += R(232, 56, 96, 24, B) + merli(232, 328, 56, 2.800, 3, B, coda=True) + quadri(244, 64, 5, 17, 3, 4.500, F1)
    for x, y, w in ((226, 44, 13), (322, 44, 13), (262, 50, 10)): s += R(x, y, w, 80 - y, '#cdbfa8') + merli(x - 1, x + w + 1, y, 2.600, 3, '#cdbfa8', coda=True) + quadri(x + w / 2 - 1.5, y + 8, 1, 0, 3, 4, F2)
    s += R(286, 22, 14, 58, '#c4b59c') + merli(285, 301, 22, 2.600, 3.200, '#c4b59c', coda=True) + quadri(291.500, 32, 1, 0, 3, 4.500, F1) + quadri(291.500, 48, 1, 0, 3, 4.500, F2) + archi(288, 80, 1, 0, 9, 8, F1) + S('M292.500 80v6', '#8a6a4a', 5)
    # il paese, la limonaia, gli ulivi
    s += P('M380 82q30-10 180-8v13H380z', '#7fb46b') + case(392, 470, 76, 11, 7, 12) + R(482, 60, 44, 14, '#f6f1e6') + colonne(484, 74, 9, 5, 1.400, 12, '#d9cdbd') + ''.join(C(x, y, 1.400, '#f2c230') for x, y in ((488, 66), (498, 64), (508, 67), (518, 65), (493, 70), (513, 71)))
    s += ''.join(ulivo(x, y) for x, y in ((536, 76), (552, 78), (384, 80))) + ''.join(cipresso(x, y, h) for x, y, h in ((474, 74, 16), (530, 72, 18))) + barca(206, 82, .7) + barca(350, 80, .5) + gabbiani(360, 28)
    return s
S_('garda', garda())
