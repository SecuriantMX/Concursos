"""
Progol 2363. Entradas del modelo, modo ligero (tope de 10% del usuario).

Lista: captura de la app de Lotería Nacional que mandó el usuario el 10-dic-2026 (bolsa $5,000,000).
Fuente oficial web: la mascarilla del 7-dic (leída el 8-dic, ver BASE_PROGOL.md) dice "2363 a la venta del
7 al 11-dic hasta las 21:00, partidos del 12 y 13-dic, bolsa garantizada de 5 millones". La imagen
"Quiniela de la semana" no se pudo leer como texto en esta sesión, así que la lista se confirma con la
app y con que cada partido existe en esas fechas en las páginas de momios. Quiniela sencilla $15.

Momios: promedio de betexplorer por partido (columna 1-X-2 de la página de fixtures de cada liga), leído
el 10-dic-2026 por la tarde (CDMX). Es una sola fila por partido: el número de casas del promedio va en el
comentario. No se leyeron filas por casa ni hubo segundo lector, para no pasar del tope. Excepción: P11
(final del Clausura argentino) no aparece en betexplorer; se usa Betano según lapaginamillonaria.com
(9-dic 13:05 ART). 1xBet en 0223.com.ar da 2.09 al local y 3.59 a la visita pero no publica el empate:
no entra.

Horarios: betexplorer muestra la hora en UTC+1 (deducido: Guadalajara-Cruz Azul aparece a las 03:07 del
14-dic, que son las 20:07 del 13-dic en CDMX, el horario habitual de Liga MX). Abajo van ya en CDMX.

Sin xG ni Elo en este concurso: el estimado es el mercado. Porcentajes del público: al armar el boleto
quedaron como NO ENCONTRADO (la imagen oficial porce.jpg no se pudo leer como texto). Se leyeron después,
el 15-dic-2026 a las 18:18 CDMX, de una captura ampliada de loterianacional.gob.mx/Progol/Momios (imagen
porce.jpg?v=09122026115331, "acumulados al martes 08 de diciembre"): las 14 filas suman 100.00. Son de
antes del primer partido, pero no entraron al estimado ni al boleto; se guardan solo para que la
auditoría compare al público contra el mercado.
"""
BX = "https://www.betexplorer.com/football/"

PARTIDOS = [
    # P1: Liga MX Apertura 2026, final (las semifinales de vuelta fueron el 6-dic; ida o vuelta no verificado). 13-dic 20:07 CDMX
    dict(id='P1', local='Guadalajara', visita='Cruz Azul', tipo='club', neutral=False, casas=2,
         fuente=BX + "mexico/liga-mx/guadalajara-chivas-cruz-azul/fBf70i1D/",
         publico=[42.24, 28.96, 28.80],
         momios=[[2.13, 3.20, 3.45, 'betexplorer promedio (2 casas)']]),
    # P2: LaLiga. 12-dic 07:00 CDMX
    dict(id='P2', local='Levante', visita='Alavés', tipo='club', neutral=False, casas=4,
         fuente=BX + "spain/laliga/levante-alaves/0ffsKi7r/",
         publico=[31.34, 24.26, 44.40],
         momios=[[2.63, 3.34, 2.60, 'betexplorer promedio (4 casas)']]),
    # P3: LaLiga. 13-dic 09:15 CDMX
    dict(id='P3', local='Dep. Coruña', visita='Athletic Bilbao', tipo='club', neutral=False, casas=4,
         fuente=BX + "spain/laliga/dep-a-coruna-ath-bilbao/SOQJJNe2/",
         publico=[26.01, 22.51, 51.48],
         momios=[[3.28, 3.38, 2.17, 'betexplorer promedio (4 casas)']]),
    # P4: Premier League. 12-dic 09:00 CDMX
    dict(id='P4', local='Fulham', visita='Brentford', tipo='club', neutral=False, casas=16,
         fuente=BX + "england/premier-league/fulham-brentford/0pkBTumC/",
         publico=[31.27, 20.32, 48.41],
         momios=[[3.06, 3.46, 2.28, 'betexplorer promedio (16 casas)']]),
    # P5: Premier League. 13-dic 08:00 CDMX (corregido el 13-dic: la página del partido dice 13-dic 15:00 UTC+1; la fila sin hora del listado no era del sábado)
    dict(id='P5', local='Sunderland', visita='Nottingham Forest', tipo='club', neutral=False, casas=15,
         fuente=BX + "england/premier-league/sunderland-nottingham/jHSjtJWH/",
         publico=[33.92, 26.12, 39.96],
         momios=[[3.58, 3.11, 2.20, 'betexplorer promedio (15 casas)']]),
    # P6: Serie A. 12-dic 11:00 CDMX
    dict(id='P6', local='Lecce', visita='Sassuolo', tipo='club', neutral=False, casas=8,
         fuente=BX + "italy/serie-a/lecce-sassuolo/nH19Eixp/",
         publico=[51.63, 25.63, 22.74],
         momios=[[2.57, 3.46, 2.66, 'betexplorer promedio (8 casas)']]),
    # P7: Serie A. 13-dic 05:30 CDMX
    dict(id='P7', local='Lazio', visita='Roma', tipo='club', neutral=False, casas=8,
         fuente=BX + "italy/serie-a/lazio-as-roma/GUvxXahB/",
         publico=[39.03, 28.69, 32.28],
         momios=[[3.55, 3.57, 2.03, 'betexplorer promedio (8 casas)']]),
    # P8: Serie A. 13-dic 13:45 CDMX
    dict(id='P8', local='Napoli', visita='Milan', tipo='club', neutral=False, casas=8,
         fuente=BX + "italy/serie-a/napoli-ac-milan/fs5HCV6d/",
         publico=[28.28, 21.90, 49.82],
         momios=[[2.25, 3.41, 3.14, 'betexplorer promedio (8 casas)']]),
    # P9: Ligue 1. 13-dic 08:00 CDMX
    dict(id='P9', local='Lorient', visita='Lille', tipo='club', neutral=False, casas=16,
         fuente=BX + "france/ligue-1/lorient-lille/Ig9SDlEN/",
         publico=[31.07, 24.81, 44.12],
         momios=[[2.99, 3.14, 2.47, 'betexplorer promedio (16 casas)']]),
    # P10: Ligue 1. 13-dic 13:45 CDMX
    dict(id='P10', local='Lyon', visita='Marsella', tipo='club', neutral=False, casas=16,
         fuente=BX + "france/ligue-1/lyon-marseille/n9ab8Syo/",
         publico=[48.64, 23.30, 28.06],
         momios=[[2.17, 3.57, 3.16, 'betexplorer promedio (16 casas)']]),
    # P11: Argentina, final del Torneo Clausura 2026, partido único en el Estadio Único de La Plata (sede neutral).
    #   12-dic 19:00 ART = 16:00 CDMX. Cuenta el marcador a 90 minutos; si hay alargue o penales, en Progol es empate.
    dict(id='P11', local='River Plate', visita='Rosario Central', tipo='club', neutral=True, casas=1,
         fuente="https://lapaginamillonaria.com/apuestas/pronosticos/ponzio-quiere-hacer-historia-cuanto-paga-la-victoria-de-river-ante-rosario-central-en-la-final-del-torneo-clausura",
         fuente2="https://www.0223.com.ar/nota/2026-12-10-16-1-0-river-plate-vs-rosario-central-quien-ganara-la-final-del-clausura",
         publico=[61.28, 21.05, 17.67],
         momios=[[2.05, 3.20, 3.80, 'Betano']]),
    # P12: Liga Portugal. 13-dic 09:30 CDMX
    dict(id='P12', local='Casa Pia', visita='Nacional', tipo='club', neutral=False, casas=10,
         fuente=BX + "portugal/liga-portugal/casa-pia-nacional/IHoDArxq/",
         publico=[38.14, 31.10, 30.76],
         momios=[[2.25, 3.21, 3.26, 'betexplorer promedio (10 casas)']]),
    # P13: Super League de Grecia. 13-dic 11:30 CDMX
    dict(id='P13', local='PAOK', visita='Panathinaikos', tipo='club', neutral=False, casas=3,
         fuente=BX + "greece/super-league/paok-panathinaikos/Sfc18RVP/",
         publico=[33.06, 20.58, 46.36],
         momios=[[2.81, 3.37, 2.32, 'betexplorer promedio (3 casas)']]),
    # P14: Jupiler Pro League (Bélgica). 12-dic 13:45 CDMX
    dict(id='P14', local='Beveren', visita='Cercle Brugge', tipo='club', neutral=False, casas=15,
         fuente=BX + "belgium/jupiler-pro-league/sk-beveren-cercle-brugge/AeG5jbVN/",
         publico=[36.54, 25.13, 38.33],
         momios=[[2.37, 3.43, 2.78, 'betexplorer promedio (15 casas)']]),
]

PESOS_SELECCION = {"mercado": 0.75, "elo": 0.25}
PESOS_CLUB = {"mercado": 0.80, "poisson": 0.20}
GOLES_ELO = 2.81
MIN_XG = 8
TOPE = 1100        # pesos, fijado por el usuario
