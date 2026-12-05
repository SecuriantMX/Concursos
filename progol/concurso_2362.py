"""
Progol 2362. Entradas del modelo, modo completo.

Concurso, lista y cierre (oficial, leido el 4-dic-2026 a las 18:16 CDMX): mascarilla de Loteria
Nacional del 30-nov ("Proximo concurso No. 2362, a la venta del lunes 30 de noviembre al viernes 4
de diciembre de 2026 hasta las 21:00 horas; juegos del sabado 5 al lunes 7 de diciembre"), la imagen
"Quiniela de la semana" y la imagen de porcentajes. La lista coincide con la captura de la app que
mando el usuario el 4-dic a las 18:12: mismos 14 partidos, mismo orden y mismo local. Quiniela
sencilla $15. Bolsa garantizada: 5 millones.

Momios: una fila por casa, mercado 1X2 a 90 minutos, leidos el 4-dic-2026 alrededor de las 18:16
CDMX por un agente por cada par de partidos. Un segundo agente releyo filas, local y horario de cada
lectura; su veredicto y su precio de referencia van en el comentario de cada partido. Se descartan
promedios de comparador, intercambios, margenes fuera de 1% a 15%, casas repetidas y ternas
identicas a la de otra casa.

xG: footystats.org, columnas At Home / At Away, la fuente de todos los concursos anteriores. Solo
entra al Poisson cuando cada lado tiene al menos MIN_XG partidos en su corte: P1 y P2 (Liga MX, 9 y
10 partidos por lado con liguilla), P12 (MLS, 18 y 19, con playoffs) y P14 (Chile, 14 y 14). En las
ligas europeas y en Rusia van 5 a 8 partidos por lado: los valores quedan guardados pero no se usan
donde no alcanzan.

Porcentajes de venta del publico: imagen oficial de loterianacional.gob.mx/Progol/Momios,
"acumulados al martes 01 de diciembre", leida de una captura ampliada; las 14 filas suman 100.00.

Particularidades (segun las fuentes de calendario de cada lectura):
  P1 y P2 son la vuelta de las semifinales de Liga MX (idas: Monterrey 0-0 Guadalajara, Toluca 2-1
  Cruz Azul).
  P12 es de los playoffs de MLS a partido unico; P14 es el Everton de Vina del Mar (Chile).
En todos cuenta solo el marcador a 90 minutos.
"""

PARTIDOS = [
    # P1: Liga MX Apertura 2026 / Semifinal, vuelta. 2026-12-06 20:07. Estadio Akron, Guadalajara (tvazteca.com: https://tvazteca.com/aztecadeportes/liga-mx/cuando-son-las-semifinales-de-vuelta-del-apertura-2026-fechas-y-horarios-del-cruz-azul-vs-toluca-y-chivas-vs-rayados). Lectura: 2026-12-04 18:16-18:18
    #   promedio del comparador (no entra al calculo): 1.94/3.43/3.64 con 11 casas
    #   referencia del segundo lector: 1.95/3.4/3.6 (Hard Rock Bet en GoldEdge (https://www.goldedge.net/odds/football/mexi)
    #   fila descartada: BetMGM: terna identica a otra casa
    #   fila descartada: BetVictor: terna identica a otra casa
    #   fuente: https://www.betexplorer.com/football/mexico/liga-mx/guadalajara-chivas-monterrey/lnuBRO7c/
    #   fuente: https://www.totalcorner.com/odds/chivas-guadalajara-vs-monterrey/205500071
    dict(id='P1', local='Guadalajara', visita='Monterrey', tipo='club', neutral=False,
         xg=(1.87, 1.28, 1.43, 1.42), xg_n=(10, 10),  # https://footystats.org/clubs/cd-guadalajara-1431 ; https://footystats.org/clubs/cf-monterrey-1430
         publico=[64.63, 20.74, 14.63],
         momios=[
             [1.94, 3.54, 3.97, 'Pinnacle'],
             [1.96, 3.5, 3.4, 'bet365'],
             [1.93, 3.48, 3.66, '1xBet'],
             [2, 3.3, 3.6, 'bwin'],
             [1.95, 3.5, 3.6, 'Unibet'],
             [1.92, 3.5, 3.65, 'Stake.com'],
             [1.95, 3.4, 3.6, 'Betano'],
             [1.96, 3.45, 3.7, '10bet'],
             [1.9, 3.25, 3.5, 'Betfred'],
             [2, 3.35, 3.6, 'Interwetten'],
             [1.95, 3.35, 3.55, 'bet-at-home'],
             [1.9, 3.45, 3.85, 'Cloudbet'],
         ]),
    # P2: Liga MX Apertura 2026 / Semifinal, vuelta. 2026-12-05 21:00. Estadio Banorte, Ciudad de Mexico (tvazteca.com y ESPN; una linea de la nota de tvazteca lo llama por su nombre anterior, Estadio Azteca). Lectura: 2026-12-04 18:16-18:18
    #   promedio del comparador (no entra al calculo): 1.46/4.48/5.59 con 16 casas
    #   referencia del segundo lector: 1.42/4.5/6 (Hard Rock Bet en GoldEdge (https://www.goldedge.net/odds/football/mexi)
    #   fila descartada: Betway: terna identica a otra casa
    #   fila descartada: 888sport: terna identica a otra casa
    #   fuente: https://www.betexplorer.com/football/mexico/liga-mx/cruz-azul-toluca/nJ6g9shT/
    #   fuente: https://www.totalcorner.com/odds/cruz-azul-vs-toluca/205500065
    dict(id='P2', local='Cruz Azul', visita='Toluca', tipo='club', neutral=False,
         xg=(2.04, 1.51, 1.58, 1.8), xg_n=(9, 10),  # https://footystats.org/clubs/cruz-azul-fc-1432 ; https://footystats.org/clubs/deportivo-toluca-fc-1424
         publico=[63.35, 20.89, 15.76],
         momios=[
             [1.51, 4.65, 5.69, 'Pinnacle'],
             [1.42, 4.75, 6.25, 'bet365'],
             [1.46, 4.45, 5.87, '1xBet'],
             [1.47, 4.6, 5.5, 'Betfair Sportsbook'],
             [1.44, 4, 5, 'William Hill'],
             [1.48, 4.75, 5.5, 'Unibet'],
             [1.5, 4.5, 5.5, 'bwin'],
             [1.45, 4.55, 5.9, 'Betsson'],
             [1.5, 4.55, 5.7, 'Betano'],
             [1.45, 4.7, 5.6, 'Stake.com'],
             [1.48, 4.65, 5.5, '10bet'],
             [1.5, 4.4, 5.75, 'Interwetten'],
         ]),
    # P3: LaLiga 2026-27 / Jornada 15 (betexplorer '15. Round'). 2026-12-05 11:30. Estadio de la Ceramica, Villarreal (JSON-LD de la ficha betexplorer). Lectura: 2026-12-04 18:16-18:17
    #   promedio del comparador (no entra al calculo): 1.88/4.06/3.5 con 15 casas
    #   referencia del segundo lector: 1.86/4.2/3.74 (Marathonbet via oddsrun.com https://oddsrun.com/match/football/es/3822)
    #   fila descartada: BetMGM (US): terna identica a otra casa
    #   fuente: https://pinnradar.com/pinnacle-odds/soccer/la-liga
    #   fuente: https://www.betexplorer.com/football/spain/laliga/villarreal-real-sociedad/IVYXSRYF/
    dict(id='P3', local='Villarreal', visita='R. Sociedad', tipo='club', neutral=False,
         xg=(2.09, 1.09, 1.83, 1.98), xg_n=(6, 7),  # https://footystats.org/clubs/real-sociedad-de-futbol-290 ; https://footystats.org/clubs/villarreal-cf-76
         publico=[61.22, 19.11, 19.67],
         momios=[
             [1.917, 4.29, 3.59, 'Pinnacle'],
             [1.9, 4.2, 3.6, 'bet365'],
             [1.85, 3.9, 3.6, 'William Hill'],
             [1.88, 4, 3.5, 'Unibet (UK)'],
             [1.83, 4.33, 3.6, 'bwin'],
             [1.91, 4.1, 3.5, 'FanDuel'],
             [1.9, 4, 3.6, 'Betfred'],
             [1.88, 4.2, 3.5, 'Betway'],
             [1.83, 4, 3.4, 'BetVictor'],
             [1.9, 4, 3.4, 'Paddy Power'],
             [1.93, 4.1, 3.6, '10bet'],
             [1.9, 4.1, 3.55, 'Interwetten'],
             [1.82, 4.1, 3.6, 'Stake.com'],
         ]),
    # P4: LaLiga 2026-27 / Jornada 15 (betexplorer '15. Round'). 2026-12-06 11:30. Coliseum, Getafe (JSON-LD de la ficha betexplorer). Lectura: 2026-12-04 18:16-18:17
    #   promedio del comparador (no entra al calculo): 2.45/2.88/3.17 con 15 casas
    #   referencia del segundo lector: 2.48/3.16/3.38 (1xBet via oddsrun.com https://oddsrun.com/match/football/es/38223/1213)
    #   fila descartada: BetMGM (US): terna identica a otra casa
    #   fila descartada: Betway: terna identica a otra casa
    #   fuente: https://pinnradar.com/pinnacle-odds/soccer/la-liga
    #   fuente: https://www.betexplorer.com/football/spain/laliga/getafe-valencia/tltgGlkA/
    dict(id='P4', local='Getafe', visita='Valencia', tipo='club', neutral=False,
         xg=(1.36, 1.53, 0.95, 1.78), xg_n=(7, 6),  # https://footystats.org/clubs/getafe-club-de-futbol-293 ; https://footystats.org/clubs/valencia-cf-288
         publico=[30.89, 32.46, 36.65],
         momios=[
             [2.6, 2.92, 3.3, 'Pinnacle'],
             [2.45, 2.9, 3.25, 'bet365'],
             [2.4, 2.9, 3.1, 'William Hill'],
             [2.5, 2.9, 3.25, 'Unibet (UK)'],
             [2.4, 3, 3.2, 'bwin'],
             [2.6, 2.9, 3.2, 'FanDuel'],
             [2.5, 2.88, 3.2, 'Betfred'],
             [2.38, 2.88, 3.1, 'BetVictor'],
             [2.5, 2.8, 3.1, 'Paddy Power'],
             [2.44, 2.98, 3.4, '10bet'],
             [2.5, 2.95, 3.2, 'Interwetten'],
             [2.35, 2.95, 3.2, 'Stake.com'],
         ]),
    # P5: Premier League 2026-27 / Jornada 14 (14. Round segun betexplorer fixtures). 2026-12-05 06:30. No confirmada en una fuente leida en esta sesion (Chelsea es local). Lectura: 2026-12-04 18:17
    #   promedio del comparador (no entra al calculo): 3.31/3.78/2.02 con 12 casas
    #   referencia del segundo lector: 3.48/3.82/2.07 (Pinnacle segun steamwatch.io (comparador que el lector no uso), https:)
    #   fuente: https://pinnradar.com/pinnacle-odds/soccer/premier-league
    #   fuente: https://www.betexplorer.com/football/england/premier-league/chelsea-liverpool/YwsJMXZR/
    dict(id='P5', local='Chelsea', visita='Liverpool', tipo='club', neutral=False,
         xg=(1.74, 1.51, 1.93, 1.42), xg_n=(7, 6),  # https://footystats.org/clubs/chelsea-fc-152 ; https://footystats.org/clubs/liverpool-fc-151
         publico=[25.89, 21.99, 52.12],
         momios=[
             [3.48, 3.82, 2.07, 'Pinnacle'],
             [3.4, 3.75, 2, 'bet365'],
             [3.4, 3.82, 2.01, '1xBet (1xBet.es)'],
             [3.3, 3.7, 2, 'William Hill'],
             [3.3, 3.8, 2.05, 'FanDuel'],
             [3.1, 3.9, 2, 'BetMGM (BetMGM.us)'],
             [3.4, 3.9, 2.05, 'Codere'],
             [3.3, 3.6, 2, '888sport'],
             [3.3, 3.8, 2.07, 'Betano (Betano.de)'],
             [3.35, 3.75, 2.05, 'Interwetten'],
             [3.3, 3.7, 2.1, 'bet-at-home (bet-at-home.de)'],
             [3.35, 3.8, 1.97, 'Stake.com'],
             [3.15, 3.8, 1.98, 'Winamax (Winamax.es)'],
             [3.35, 3.81, 2.09, 'Retabet'],
         ]),
    # P6: Premier League 2026-27 / Jornada 14 (14. Round segun betexplorer fixtures). 2026-12-05 14:00. Brentford Community Stadium (Gtech Community Stadium), Londres, segun snippets de squawka.com, elofoot.com y sportbotai.com. Lectura: 2026-12-04 18:18
    #   promedio del comparador (no entra al calculo): 3.26/3.84/2.03 con 12 casas
    #   referencia del segundo lector: 3.33/3.94/2.1 (Pinnacle segun steamwatch.io (comparador que el lector no uso), https:)
    #   fila descartada: 888sport: terna identica a otra casa
    #   fuente: https://pinnradar.com/pinnacle-odds/soccer/premier-league
    #   fuente: https://www.betexplorer.com/football/england/premier-league/brentford-manchester-city/0QrBOg5F/
    dict(id='P6', local='Brentford', visita='Man. City', tipo='club', neutral=False,
         xg=(1.57, 1.45, 1.65, 1.25), xg_n=(7, 6),  # https://footystats.org/clubs/brentford-fc-218 ; https://footystats.org/clubs/manchester-city-fc-93
         publico=[18.34, 15.74, 65.92],
         momios=[
             [3.33, 3.94, 2.1, 'Pinnacle'],
             [3.3, 3.9, 2, 'bet365'],
             [3.26, 3.86, 2.05, '1xBet (1xBet.es)'],
             [3.2, 3.75, 2.05, 'William Hill'],
             [3.2, 3.8, 2.05, 'FanDuel'],
             [3.1, 4, 1.98, 'BetMGM (BetMGM.us)'],
             [3.4, 3.9, 2.05, 'Codere'],
             [3.35, 3.9, 2.12, 'Betano (Betano.de)'],
             [3.25, 3.85, 2.05, 'Interwetten'],
             [3.15, 3.95, 2.1, 'bet-at-home (bet-at-home.de)'],
             [3.3, 3.9, 1.97, 'Stake.com'],
             [3.15, 3.9, 1.96, 'Winamax (Winamax.es)'],
             [3.29, 3.89, 2.09, 'Retabet'],
         ]),
    # P7: Serie A 2026-27 (Italia) / Jornada 14 (betexplorer: '14. Round'). 2026-12-06 05:30. . Lectura: 2026-12-04 18:17
    #   promedio del comparador (no entra al calculo): 2.23/3.09/3.39 con 15 casas
    #   referencia del segundo lector: 2.25/3.1/3.6 (Betfair Sportsbook en oddsforge.co.uk (el lector no uso esta casa ni e)
    #   fila descartada: BetVictor: el segundo lector la vio distinta en oddsforge (P7 2.10/3.12/3.10, P8 2.00/3.50/2.80); se quita por contradiccion
    #   fila descartada: Betano (Betano.co.uk): el segundo lector la vio distinta en oddsforge (P7 2.10/3.12/3.10, P8 2.00/3.50/2.80); se quita por contradiccion
    #   fila descartada: BetMGM (BetMGM.us): terna identica a otra casa
    #   fuente: https://www.betexplorer.com/football/italy/serie-a/genoa-torino/hfAwFRWP/
    #   fuente: https://www.steamwatch.io/match/388c70bbc3bc49af4a2245b4caebd730
    dict(id='P7', local='Genova', visita='Torino', tipo='club', neutral=False,
         xg=(1.27, 1.81, 1.15, 1.96), xg_n=(7, 6),  # https://footystats.org/clubs/genoa-cfc-460 ; https://footystats.org/clubs/torino-fc-456
         publico=[59.9, 25.14, 14.96],
         momios=[
             [2.29, 3.16, 3.59, 'Pinnacle'],
             [2.2, 3.1, 3.6, 'bet365'],
             [2.2, 3, 3.3, 'William Hill'],
             [2.25, 3.1, 3.4, 'Unibet (Unibetuk)'],
             [2.25, 3.1, 3.3, 'bwin'],
             [2.2, 3.1, 3.5, 'Betway'],
             [2.25, 3.1, 3.5, 'Betfred'],
             [2.2, 3, 3.5, 'Paddy Power'],
             [2.28, 3.15, 3.5, '10bet'],
             [2.25, 3, 3.5, 'FanDuel'],
             [2.13, 3.15, 3.4, 'Stake.com'],
         ]),
    # P8: Serie A 2026-27 (Italia) - confirmado Serie A, no Serie B / Jornada 14 (betexplorer: '14. Round'). 2026-12-07 11:30. . Lectura: 2026-12-04 18:17
    #   promedio del comparador (no entra al calculo): 2.16/3.43/3.17 con 15 casas
    #   referencia del segundo lector: 2.2/3.4/3.4 (Betfair Sportsbook en oddsforge.co.uk (el lector no uso esta casa ni e)
    #   fila descartada: BetVictor: el segundo lector la vio distinta en oddsforge (P7 2.10/3.12/3.10, P8 2.00/3.50/2.80); se quita por contradiccion
    #   fila descartada: Betano (Betano.co.uk): el segundo lector la vio distinta en oddsforge (P7 2.10/3.12/3.10, P8 2.00/3.50/2.80); se quita por contradiccion
    #   fuente: https://www.betexplorer.com/football/italy/serie-a/venezia-sassuolo/YkqkMrvg/
    #   fuente: https://www.steamwatch.io/match/b179b898dfd55412a2e75dfe42752adc
    dict(id='P8', local='Venezia', visita='Sassuolo', tipo='club', neutral=False,
         xg=(1.52, 1.82, 1.52, 2.08), xg_n=(7, 6),  # https://footystats.org/clubs/us-sassuolo-calcio-469 ; https://footystats.org/clubs/venezia-fc-1047
         publico=[30.77, 27.41, 41.82],
         momios=[
             [2.2, 3.57, 3.39, 'Pinnacle'],
             [2.15, 3.4, 3.3, 'bet365'],
             [2.15, 3.3, 3.1, 'William Hill'],
             [2.2, 3.4, 3.1, 'Unibet (Unibetuk)'],
             [2.2, 3.5, 3.1, 'bwin'],
             [2.1, 3.4, 3.25, 'Betway'],
             [2.2, 3.5, 3.2, 'Betfred'],
             [2.1, 3.3, 3.3, 'Paddy Power'],
             [2.24, 3.55, 3.2, '10bet'],
             [2.25, 3.45, 3.2, 'Interwetten'],
             [2.2, 3.4, 3.2, 'bet-at-home'],
             [2.15, 3.6, 3.2, 'Neobet'],
         ]),
    # P9: Ligue 1 2026/2027 (Francia) / Temporada regular, jornada 13 ('13. Round' en la pagina de fixtures de betexplorer). 2026-12-05 13:45. Stade de la Meinau, Strasbourg, Francia (ld+json de la ficha de betexplorer). Lectura: 2026-12-04 18:17
    #   promedio del comparador (no entra al calculo): 2.05/3.36/3.52 con 15 casas
    #   referencia del segundo lector: 2.05/3.48/3.74 (Marathonbet via oddsrun.com https://oddsrun.com/match/football/fr/99/1)
    #   fila descartada: BetMGM (BetMGM.us): invalida segun el segundo lector: Possible feed duplicate. The reader says it has the same prices and the same timestamps as bwin (Entain feed) a
    #   fila descartada: Paddy Power: terna identica a otra casa
    #   fila descartada: Betano (Betano.co.uk): terna identica a otra casa
    #   fuente: https://pinnradar.com/pinnacle-odds/soccer
    #   fuente: https://www.betexplorer.com/football/france/ligue-1/strasbourg-lorient/QL9X4gVh/
    dict(id='P9', local='Estrasburgo', visita='Lorient', tipo='club', neutral=False,
         xg=(1.71, 1.51, 0.93, 1.85), xg_n=(5, 6),  # https://footystats.org/clubs/fc-lorient-448 ; https://footystats.org/clubs/rc-strasbourg-alsace-480
         publico=[54.09, 23.84, 22.07],
         momios=[
             [2.1, 3.46, 3.75, 'Pinnacle'],
             [2.05, 3.4, 3.7, 'bet365'],
             [2, 3.3, 3.5, 'William Hill'],
             [2.05, 3.4, 3.5, 'Unibet (Unibetuk)'],
             [2.05, 3.4, 3.6, 'bwin'],
             [2.05, 3.3, 3.6, 'FanDuel'],
             [2, 3.4, 3.6, 'Betway'],
             [2, 3.3, 3.4, 'BetVictor'],
             [2, 3.25, 3.5, 'Betfred'],
             [2.12, 3.45, 3.6, '10bet'],
             [1.99, 3.45, 3.6, 'Stake.com'],
         ]),
    # P10: Eredivisie 2026/2027 (Paises Bajos) / Temporada regular, jornada 15 ('15. Round' en la pagina de fixtures de betexplorer). 2026-12-05 11:45. Sparta Stadion Het Kasteel, Rotterdam, Paises Bajos (ld+json de la ficha de betexplorer). Lectura: 2026-12-04 18:18
    #   promedio del comparador (no entra al calculo): 3.2/3.96/1.97 con 15 casas
    #   referencia del segundo lector: 3.2/3.84/1.99 (Marathonbet via oddsrun.com https://oddsrun.com/match/football/nl/66/1)
    #   fila descartada: bwin: terna identica a otra casa
    #   fila descartada: BetMGM (BetMGM.us): terna identica a otra casa
    #   fila descartada: Betano (Betano.co.uk): terna identica a otra casa
    #   fuente: https://pinnradar.com/pinnacle-odds/soccer
    #   fuente: https://www.betexplorer.com/football/netherlands/eredivisie/sparta-rotterdam-nijmegen/EH2o8SVb/
    dict(id='P10', local='Sparta', visita='Nijmegen', tipo='club', neutral=False,
         xg=(1.52, 1.79, 1.52, 1.3), xg_n=(7, 6),  # https://footystats.org/clubs/nijmegen-eendracht-combinatie-379 ; https://footystats.org/clubs/sparta-rotterdam-371
         publico=[41.26, 27.95, 30.79],
         momios=[
             [3.27, 4.3, 2, 'Pinnacle'],
             [3.3, 4.1, 1.95, 'bet365'],
             [3.2, 3.6, 2, 'William Hill'],
             [3.25, 4, 2, 'Unibet (Unibetuk)'],
             [3.1, 4.2, 1.95, 'Betway'],
             [3.1, 3.8, 1.95, 'Paddy Power'],
             [3.25, 4, 1.95, 'BetVictor'],
             [3.2, 3.75, 1.95, 'Betfred'],
             [3.3, 3.85, 1.97, '10bet'],
             [3.25, 3.95, 1.94, 'Stake.com'],
             [3.2, 3.9, 1.95, 'Midnite'],
         ]),
    # P11: Eredivisie 2026-27 / Jornada 15 (betexplorer: '15. Round'). 2026-12-05 13:00 (sabado). Casa de AZ Alkmaar (nombre del estadio no verificado en esta sesion). Lectura: 2026-12-04 18:16-18:18
    #   promedio del comparador (no entra al calculo): 2.65/3.81/2.33 con 16 casas
    #   referencia del segundo lector: 2.7/3.9/2.37 (Tonybet via sportytrader.com (comparador que el lector no uso): https:)
    #   fila descartada: BetMGM: terna identica a otra casa
    #   fila descartada: 888sport: terna identica a otra casa
    #   fuente: https://pinnradar.com/pinnacle-odds/soccer
    #   fuente: https://www.betexplorer.com/football/netherlands/eredivisie/az-alkmaar-psv/j73EgTG5/
    dict(id='P11', local='AZ Alkmaar', visita='PSV', tipo='club', neutral=False,
         xg=(1.94, 1.02, 1.94, 1.31), xg_n=(6, 7),  # https://footystats.org/clubs/alkmaar-zaanstreek-378 ; https://footystats.org/clubs/psv-eindhoven-121
         publico=[23.11, 18.92, 57.97],
         momios=[
             [2.75, 4.01, 2.37, 'Pinnacle'],
             [2.8, 3.8, 2.35, 'bet365'],
             [2.71, 3.92, 2.39, '1xBet'],
             [2.63, 3.8, 2.3, 'Betfair Sportsbook'],
             [2.6, 3.6, 2.3, 'William Hill'],
             [2.65, 3.85, 2.28, 'Unibet'],
             [2.6, 3.9, 2.37, 'bwin'],
             [2.7, 3.85, 2.37, 'Betano (.de)'],
             [2.65, 3.85, 2.38, 'Betsson'],
             [2.6, 3.8, 2.3, 'Betway'],
             [2.65, 3.75, 2.4, 'Interwetten'],
             [2.5, 3.7, 2.3, 'Paddy Power'],
         ]),
    # P12: MLS Cup Playoffs 2026 (Audi 2026 MLS Cup Playoffs) / Semifinal de la Conferencia Este, partido unico (betexplorer la llama 'Quarter-finals'). 2026-12-06 11:00 (domingo). Bank of America Stadium, Charlotte. Lectura: 2026-12-04 18:17-18:20
    #   promedio del comparador (no entra al calculo): 2.16/3.84/2.92 con 5 casas
    #   referencia del segundo lector: 2.14/3.8/2.9 (Roobet via sportytrader.com (comparador que el lector no uso): https:/)
    #   fila descartada: BetMGM: terna identica a otra casa
    #   fila descartada: FanDuel: terna identica a otra casa
    #   fila descartada: Paddy Power: terna identica a otra casa
    #   fuente: https://www.betexplorer.com/football/usa/mls/charlotte-fc-fc-cincinnati/QiUEAMo3/
    #   fuente: https://www.oddsmath.com/football/usa/major-league-soccer-1176/2026-12-06/charlotte-fc-vs-fc-cincinnati-5166358/
    dict(id='P12', local='Charlotte', visita='Cincinnati', tipo='club', neutral=False,
         xg=(1.56, 1.53, 1.42, 1.87), xg_n=(18, 19),  # https://footystats.org/clubs/charlotte-fc-711351 ; https://footystats.org/clubs/fc-cincinnati-8043
         publico=[59.37, 19.37, 21.26],
         momios=[
             [2.1, 3.8, 3, 'bet365'],
             [2.21, 3.92, 3.09, '1xBet'],
             [2.12, 3.76, 2.96, 'Marathonbet'],
             [2.15, 3.8, 3, 'Betfair Sportsbook'],
             [2.1, 3.8, 2.8, 'William Hill'],
             [2.1, 3.8, 2.95, 'Unibet'],
             [2.15, 3.75, 2.87, 'bwin'],
             [2.25, 3.6, 2.95, 'Betsson'],
             [2.15, 3.75, 2.9, 'Betway'],
             [2.1, 3.8, 2.88, '888sport'],
             [2.2, 3.9, 2.95, 'Betano (.de)'],
         ]),
    # P13: Liga Premier de Rusia 2026-27 / Jornada 17 (betexplorer: '17. Round'). 2026-12-05 10:45. . Lectura: 2026-12-04 18:17
    #   promedio del comparador (no entra al calculo): 2.18/3.5/3.28 con 2 casas
    #   referencia del segundo lector: 2.26/3.61/3.39 (1xBet segun sportytrader, 'Full Time Result', texto: 'best odds on Akh)
    #   fuente: https://oddsrun.com/match/football/ru/153/12101870/russia-premier-league/fc-akhmat-grozny-vs-lokomotiv-moscow
    #   fuente: https://www.betexplorer.com/football/russia/premier-league/akhmat-grozny-lokomotiv-moscow/OCBh2u1C/
    dict(id='P13', local='Akhmat', visita='Lokomotiv', tipo='club', neutral=False,
         xg=(1.41, 1.29, 1.22, 2.05), xg_n=(7, 8),  # https://footystats.org/clubs/fk-akhmat-grozny-923 ; https://footystats.org/clubs/fk-lokomotiv-moskva-920
         publico=[26.7, 30.1, 43.2],
         momios=[
             [2.21, 3.44, 3.42, 'Pinnacle'],
             [2.2, 3.52, 3.3, 'Marathonbet'],
             [2.2, 3.45, 3.3, 'Fonbet'],
             [2.17, 3.48, 3.26, 'Melbet'],
             [2.16, 3.31, 3.29, 'Vbet'],
             [2.2, 3.4, 3, 'Mansion'],
             [2.17, 3.09, 2.96, 'Sbobet'],
             [2.1, 3.41, 2.82, 'Macauslot'],
             [2.2, 3.3, 3.25, 'bet-at-home.de'],
             [2.15, 3.7, 3.3, 'Neobet'],
             [2.15, 3.25, 3.1, 'Stake.com'],
             [2.05, 3.14, 3.2, 'AllBritishCasino'],
         ]),
    # P14: Liga de Primera de Chile 2026 (Campeonato Nacional) / Fecha 30 (ultima fecha). 2026-12-05 15:00. Estadio Municipal de La Cisterna, Santiago. Lectura: 2026-12-04 18:17
    #   promedio del comparador (no entra al calculo): 2.54/3.47/2.44 con 15 casas
    #   referencia del segundo lector: 2.65/3.74/2.45 (Pinnacle ('Pinnaclesports') en oddsrun (https://oddsrun.com/match/foot)
    #   fila descartada: Betano (UK): terna identica a otra casa
    #   fila descartada: bet-at-home.de: terna identica a otra casa
    #   fuente: https://www.betexplorer.com/football/chile/liga-de-primera/palestino-everton/rR8TacBc/
    dict(id='P14', local='Palestino', visita='Everton (Chile)', tipo='club', neutral=False,
         xg=(1.74, 1.21, 1.58, 1.56), xg_n=(14, 14),  # https://footystats.org/clubs/cd-palestino-2193 ; https://footystats.org/clubs/everton-de-vina-del-mar-2187
         publico=[40.08, 24.24, 35.68],
         momios=[
             [2.55, 3.5, 2.45, 'bet365'],
             [2.5, 3.4, 2.38, 'William Hill'],
             [2.55, 3.5, 2.5, 'Unibet (UK)'],
             [2.6, 3.5, 2.45, 'bwin'],
             [2.6, 3.75, 2.4, 'Betway'],
             [2.5, 3.5, 2.4, 'Paddy Power'],
             [2.5, 3.3, 2.38, 'Betfred'],
             [2.5, 3.5, 2.45, 'BetVictor'],
             [2.56, 3.5, 2.42, '10bet'],
             [2.45, 3.45, 2.4, 'LeoVegas (UK)'],
             [2.6, 3.4, 2.4, 'Midnite'],
             [2.5, 3.35, 2.5, 'Interwetten'],
             [2.65, 3.74, 2.45, 'Pinnacle'],
         ]),
]

PESOS_SELECCION = {"mercado": 0.75, "elo": 0.25}
PESOS_CLUB = {"mercado": 0.80, "poisson": 0.20}
GOLES_ELO = 2.81   # no se usa en este concurso: no hay selecciones con rating Elo
MIN_XG = 8         # partidos minimos por lado para que el xG entre al Poisson
TOPE = 1100        # pesos, fijado por el usuario
