"""
Progol Media Semana 824. Entradas del modelo, modo completo.

Concurso, lista y cierre (oficial, leido el 30-nov-2026 a las 17:00 CDMX): mascarilla de Loteria
Nacional del 26-nov ("Proximo concurso No. 824, a la venta del viernes 27 de noviembre al martes 1
de diciembre de 2026 hasta las 21:00 horas; juegos del miercoles 2 al jueves 3 de diciembre"), la
imagen "Quiniela de la Semana" y la portada del sitio ("Cierre de venta 01-Dic-2026 | 21:00 h").
La lista coincide con la captura de la app que mando el usuario el 30-nov a las 16:55: mismos 9
partidos, mismo orden y mismo local. Quiniela sencilla $15. Bolsa: NO ENCONTRADA.

Momios: una fila por casa, mercado 1X2 a 90 minutos, leidos el 30-nov-2026 entre las 16:58 y las
16:59 CDMX por un agente por grupo de partidos (steamwatch, pinnradar, oddsrun, oddsmath,
betexplorer). Un segundo agente releyo filas, local y horario de cada lectura; su veredicto y su
precio de referencia van en el comentario de cada partido. Se descartan promedios de comparador,
intercambios, margenes fuera de 1% a 15%, casas repetidas y ternas identicas a la de otra casa.

xG: footystats.org, la misma fuente de todos los concursos anteriores. Solo entra al Poisson cuando
cada lado tiene al menos MIN_XG partidos en su corte, lo que deja M1 y M2 (Liga MX, 9 y 10 partidos
por lado contando los de liguilla, que son de la misma competencia). Contraste: statz.ai, sumando
partido a partido solo la fase regular, da Monterrey en casa 1.885/0.916 (8), Guadalajara fuera
1.42/1.106 (8), Toluca en casa 2.185/1.004 (8) y Cruz Azul fuera 1.922/1.348 (9); es otro modelo de
xG y no se usa para no mezclar fuentes. En LaLiga van 7 partidos en casa de Real Sociedad y de
Barcelona: no alcanza. M8 y M9 son de copa y no llevan xG de liga.

Porcentajes de venta del publico: imagen oficial de loterianacional.gob.mx/ProgolMediaSemana/Momios,
"acumulados al domingo 29 de noviembre", leida de una captura ampliada; las 9 filas suman 100.00.

Particularidades (segun las fuentes de calendario de cada lectura):
  M1 y M2 son la ida de las semifinales de Liga MX.
  M3 y M4 son la jornada 23 de LaLiga, adelantada.
  M5 a M7 son la jornada 13 de la Premier League.
  M8 y M9 son octavos de final de la DFB-Pokal, a partido unico con tiempo extra y penales.
En todos cuenta solo el marcador a 90 minutos.
"""

PARTIDOS = [
    # M1: Liga MX Apertura 2026 / Semifinal, partido de ida. 2026-12-03 21:00. Estadio BBVA (Monterrey). Lectura: 2026-11-30 16:58
    #   promedio del comparador (no entra al calculo): 2.3/3.32/2.9 con 11 casas
    #   referencia del segundo lector: 2.4/3.2/3 (DraftKings via ESPN (provider DraftKings, moneyline home +140 / draw +)
    #   fila descartada: BetMGM: terna identica a otra casa
    #   fuente: https://www.betexplorer.com/football/mexico/liga-mx/monterrey-guadalajara-chivas/rkhP3LFj/
    dict(id='M1', local='Monterrey', visita='Guadalajara', tipo='club', neutral=False,
         xg=(1.94, 1.13, 1.5, 1.27), xg_n=(9, 9),  # https://footystats.org/mexico/liga-mx/xg ; https://footystats.org/mexico/liga-mx/home-away-league-table
         publico=[44.73, 26.5, 28.77],
         momios=[
             [2.25, 3.4, 2.8, 'bet365'],
             [2.32, 3.38, 2.84, '1xBet'],
             [2.38, 3.3, 2.9, 'Betfair Sportsbook'],
             [2.25, 3, 2.8, 'William Hill'],
             [2.28, 3.25, 2.9, 'Unibet'],
             [2.37, 3.1, 2.95, 'bwin'],
             [2.35, 3.3, 2.95, 'FanDuel'],
             [2.38, 3.25, 2.9, 'Betway'],
             [2.32, 3.2, 2.95, 'Betsson'],
             [2.26, 3.45, 2.9, 'Stake.com'],
             [2.25, 3.25, 3.05, 'Cloudbet'],
             [2.3, 3.25, 2.85, 'Interwetten'],
             [2.37, 3.5, 2.92, 'Betano.de'],
         ]),
    # M2: Liga MX Apertura 2026 / Semifinal, partido de ida. 2026-12-02 20:00. Estadio Nemesio Diez (Toluca). Lectura: 2026-11-30 16:58
    #   promedio del comparador (no entra al calculo): 1.95/3.68/3.32 con 13 casas
    #   referencia del segundo lector: 2.04/3.79/3.4 (Pinnacle. L y V en https://agentbets.ai/odds/pinnacle/mexico-ligamx/ ()
    #   fila descartada: BetMGM: terna identica a otra casa
    #   fuente: https://www.betexplorer.com/football/mexico/liga-mx/toluca-cruz-azul/vg3oB3NG/
    #   fuente: https://www.oddsmath.com/football/mexico/primera-division-1438/2026-12-02/toluca-vs-cruz-azul-5164856/
    dict(id='M2', local='Toluca', visita='Cruz Azul', tipo='club', neutral=False,
         xg=(2.3, 1.14, 1.88, 1.47), xg_n=(9, 10),  # https://footystats.org/mexico/liga-mx/xg ; https://footystats.org/mexico/liga-mx/home-away-league-table
         publico=[44.71, 28.75, 26.54],
         momios=[
             [1.9, 3.8, 3.4, 'bet365'],
             [1.93, 3.72, 3.42, '1xBet'],
             [1.91, 3.72, 3.4, 'Marathonbet'],
             [2, 3.75, 3.3, 'Betfair Sportsbook'],
             [1.95, 3.3, 3.1, 'William Hill'],
             [1.94, 3.7, 3.35, 'Unibet'],
             [2, 3.6, 3.3, 'bwin'],
             [2, 3.7, 3.4, 'FanDuel'],
             [2, 3.75, 3.2, 'Betway'],
             [1.98, 3.6, 3.35, 'Betsson'],
             [1.92, 3.8, 3.4, 'Stake.com'],
             [2, 3.7, 3.3, 'Cloudbet'],
             [2, 3.6, 3.35, 'Interwetten'],
         ]),
    # M3: LaLiga EA Sports 2026-27 (liga, no Copa del Rey) / Jornada 23, adelantada (partido intersemanal). 2026-12-02 12:00. Anoeta (San Sebastian). Lectura: 2026-11-30 16:58
    #   promedio del comparador (no entra al calculo): 5.79/5.1/1.45 con 16 casas
    #   referencia del segundo lector: 5.6/5.1/1.46 (Caliente MX citado por Claro Sports (momios americanos +460 / +410 / -)
    #   fila descartada: BetMGM (US): terna identica a otra casa
    #   fila descartada: 888sport: terna identica a otra casa
    #   fuente: https://www.betexplorer.com/football/spain/laliga/real-sociedad-real-madrid/SYXHE5ln/
    #   fuente: https://www.steamwatch.io/match/dc10f5ff4125d724e0fbfe7efe6d86aa
    dict(id='M3', local='R. Sociedad', visita='Real Madrid', tipo='club', neutral=False,
         xg=(1.68, 1.31, 1.96, 1.33), xg_n=(7, 7),  # https://footystats.org/clubs/real-madrid-cf-84?v=2 ; https://footystats.org/clubs/real-sociedad-de-futbol-290
         publico=[10.78, 10.51, 78.71],
         momios=[
             [5.95, 5.23, 1.48, 'Pinnacle'],
             [6, 5.25, 1.44, 'bet365'],
             [6.11, 5.39, 1.5, '1xBet'],
             [6, 5, 1.44, 'Betfair Sportsbook'],
             [5.5, 4.8, 1.44, 'William Hill'],
             [5.75, 5, 1.47, 'Unibet'],
             [5.75, 5.25, 1.46, 'bwin'],
             [6.04, 5.5, 1.44, 'BetInAsia'],
             [6, 5.2, 1.43, 'FanDuel'],
             [5.5, 5, 1.45, 'Betway'],
             [5.9, 5.05, 1.44, 'Betsson'],
             [5.8, 5.2, 1.4, 'Stake.com'],
         ]),
    # M4: LaLiga EA Sports 2026-27 (liga, no Copa del Rey) / Jornada 23, adelantada (partido intersemanal). 2026-12-02 14:30. Spotify Camp Nou (Barcelona). Lectura: 2026-11-30 16:58
    #   promedio del comparador (no entra al calculo): 1.4/5.48/6.3 con 16 casas
    #   referencia del segundo lector: 1.4/5.5/6 (Caliente.mx citado por Claro Sports (momios americanos -250 / +450 / +)
    #   fila descartada: BetMGM (US): terna identica a otra casa
    #   fila descartada: 888sport: terna identica a otra casa
    #   fuente: https://www.betexplorer.com/football/spain/laliga/barcelona-atl-madrid/4v9a9AC6/
    #   fuente: https://www.steamwatch.io/match/b8a455b28ca30fd95640228161c7c5c5
    dict(id='M4', local='Barcelona', visita='Atl. Madrid', tipo='club', neutral=False,
         xg=(2.55, 0.78, 1.77, 1.32), xg_n=(7, 8),  # https://footystats.org/clubs/club-atletico-de-madrid-117 ; https://footystats.org/clubs/fc-barcelona-83
         publico=[73.04, 15.2, 11.76],
         momios=[
             [1.4, 5.76, 6.69, 'Pinnacle'],
             [1.4, 5.75, 6.25, 'bet365'],
             [1.47, 5.54, 6.47, '1xBet'],
             [1.4, 5.5, 6.5, 'Betfair Sportsbook'],
             [1.4, 5, 6, 'William Hill'],
             [1.38, 5.75, 6.4, 'Unibet'],
             [1.41, 5.5, 6.25, 'bwin'],
             [1.41, 5.7, 6.64, 'BetInAsia'],
             [1.4, 5.6, 6.5, 'FanDuel'],
             [1.38, 5.5, 6, 'Betway'],
             [1.39, 5.35, 6.5, 'Betsson'],
             [1.35, 5.6, 6.2, 'Stake.com'],
         ]),
    # M5: Premier League 2026-27 (Inglaterra) / Jornada 13 (betexplorer: '13. Round'), intersemanal. 2026-12-02 14:15. Villa Park, Birmingham (segun previa de squawka leida en buscador: https://squawka.com/en/news/previews/aston-villa-vs-everton-predictions-betting-tips-02-12-26). Lectura: 2026-11-30 16:59
    #   promedio del comparador (no entra al calculo): 1.96/3.68/3.65 con 16 casas
    #   referencia del segundo lector: 1.95/3.7/3.7 (DraftKings (moneyline a 3 vias -105/+270/+270) via feed de ESPN https:)
    #   fuente: https://www.betexplorer.com/football/england/premier-league/aston-villa-everton/vaQbgmlo/
    #   fuente: https://www.steamwatch.io/match/2198fb9aab762e9e1c8c6af4113a1d31
    dict(id='M5', local='Aston Villa', visita='Everton', tipo='club', neutral=False,
         publico=[51.24, 26.83, 21.93],
         momios=[
             [2, 3.79, 3.73, 'Pinnacle'],
             [1.95, 3.75, 3.6, 'bet365'],
             [2.02, 3.87, 3.84, '1xBet'],
             [2, 3.6, 3.75, 'Betfair Sportsbook'],
             [1.95, 3.6, 3.6, 'William Hill'],
             [1.97, 3.65, 3.7, 'Unibet'],
             [1.95, 3.7, 3.6, 'bwin'],
             [1.95, 3.6, 3.7, 'FanDuel'],
             [1.93, 3.8, 3.5, 'BetMGM'],
             [1.98, 3.6, 3.75, 'Betsson'],
             [1.95, 3.6, 3.5, 'Betway'],
             [1.95, 3.5, 3.6, '888sport'],
             [1.98, 3.75, 3.65, 'Cloudbet'],
             [1.87, 3.7, 3.6, 'Stake.com'],
         ]),
    # M6: Premier League 2026-27 (Inglaterra) / Jornada 13 (betexplorer: '13. Round'), intersemanal. 2026-12-02 14:15. Vitality Stadium, Bournemouth (segun previa leida en buscador: https://imjustbrighton.co.uk/brighton-news/bournemouth-v-brighton-albion-preview-vitality-stadium-wednesday-2-december-2026). Lectura: 2026-11-30 16:59
    #   promedio del comparador (no entra al calculo): 2.16/3.57/3.19 con 16 casas
    #   referencia del segundo lector: 2.15/3.6/3.25 (DraftKings (moneyline a 3 vias +115/+260/+225) via feed de ESPN https:)
    #   fuente: https://www.betexplorer.com/football/england/premier-league/bournemouth-brighton/8GZSb9QN/
    #   fuente: https://www.steamwatch.io/match/28546d4aefd5efb320c2d2ceee11b66d
    dict(id='M6', local='Bournemouth', visita='Brighton', tipo='club', neutral=False,
         publico=[44.7, 24.03, 31.27],
         momios=[
             [2.16, 3.67, 3.37, 'Pinnacle'],
             [2.15, 3.5, 3.3, 'bet365'],
             [2.23, 3.74, 3.34, '1xBet'],
             [2.2, 3.5, 3.25, 'Betfair Sportsbook'],
             [2.15, 3.5, 3.1, 'William Hill'],
             [2.23, 3.65, 3.05, 'Unibet'],
             [2.15, 3.6, 3.1, 'bwin'],
             [2.15, 3.5, 3.2, 'FanDuel'],
             [2.1, 3.8, 3, 'BetMGM'],
             [2.15, 3.55, 3.25, 'Betsson'],
             [2.1, 3.6, 3.1, 'Betway'],
             [2.15, 3.4, 3.1, '888sport'],
             [2.13, 3.6, 3.3, 'Cloudbet'],
             [2.06, 3.55, 3.15, 'Stake.com'],
         ]),
    # M7: Premier League 2026-27 (Inglaterra) / Jornada 13 (betexplorer: '13. Round'), intersemanal. 2026-12-02 14:15. St James' Park, Newcastle (segun nota del club visitante leida en buscador: https://www.manutd.com/en/news/team-news-newcastle-v-manchester-united-2-dec). Lectura: 2026-11-30 16:59
    #   promedio del comparador (no entra al calculo): 2.3/3.82/2.79 con 16 casas
    #   referencia del segundo lector: 2.3/3.85/2.85 (DraftKings (moneyline a 3 vias +130/+285/+185) via feed de ESPN https:)
    #   fuente: https://www.betexplorer.com/football/england/premier-league/newcastle-utd-manchester-united/McCuQoPM/
    #   fuente: https://www.steamwatch.io/match/0c405290d0f977236962e55ba90c2c04
    dict(id='M7', local='Newcastle', visita='Man. United', tipo='club', neutral=False,
         publico=[40.48, 20.78, 38.74],
         momios=[
             [2.36, 3.92, 2.84, 'Pinnacle'],
             [2.3, 4, 2.7, 'bet365'],
             [2.39, 3.95, 2.91, '1xBet'],
             [2.3, 3.9, 2.8, 'Betfair Sportsbook'],
             [2.3, 3.7, 2.75, 'William Hill'],
             [2.35, 3.8, 2.8, 'Unibet'],
             [2.25, 3.8, 2.85, 'bwin'],
             [2.3, 3.8, 2.8, 'FanDuel'],
             [2.15, 4, 2.7, 'BetMGM'],
             [2.32, 3.75, 2.85, 'Betsson'],
             [2.25, 3.75, 2.75, 'Betway'],
             [2.3, 3.6, 2.75, '888sport'],
             [2.3, 3.85, 2.8, 'Cloudbet'],
             [2.16, 3.85, 2.8, 'Stake.com'],
         ]),
    # M8: DFB-Pokal 2026/27 (Copa de Alemania), no Bundesliga / Octavos de final (Achtelfinale / Round of 16), partido unico. 2026-12-02 11:00. BayArena, Leverkusen. Lectura: 2026-11-30 16:59
    #   promedio del comparador (no entra al calculo): 1.96/3.88/3.35 con 3 casas
    #   referencia del segundo lector: 1.95/4/3.25 (Bovada, leido en tips.gg (comparador que el lector no uso): https://ti)
    #   fila descartada: BetMGM: terna identica a otra casa
    #   fuente: https://oddsrun.com/match/football/de/2266/13518779/germany-dfb-pokal/bayer-leverkusen-vs-rb-leipzig/
    #   fuente: https://www.betexplorer.com/football/germany/dfb-pokal/bayer-leverkusen-rb-leipzig/tE3Hby6j/
    #   fuente: https://www.oddsmath.com/api/v1/live-odds.json/?event_id=5141955&cat_id=0&include_exchanges=1&language=en&country_code=MX
    dict(id='M8', local='Leverkusen', visita='Leipzig', tipo='club', neutral=False,
         publico=[57.46, 19.93, 22.61],
         momios=[
             [1.94, 4.2, 3.37, 'Pinnacle'],
             [1.95, 3.8, 3.5, 'bet365'],
             [1.96, 4.1, 3.48, '1xBet'],
             [1.94, 4.1, 3.5, 'Marathonbet'],
             [1.87, 4, 3.3, 'Betfair Sportsbook'],
             [1.8, 4.2, 3.55, 'Unibet'],
             [1.98, 4, 3.25, 'bwin'],
             [1.9, 4.1, 3.3, 'DraftKings'],
             [1.909, 4, 3.2, 'Betway'],
             [1.91, 3.75, 3.1, 'Ladbrokes'],
             [2, 3.8, 3.45, 'Interwetten'],
             [1.96, 3.85, 3.3, 'Stake.com'],
             [1.95, 4.15, 3.4, 'Fonbet'],
         ]),
    # M9: DFB-Pokal 2026/27 (Copa de Alemania), no Bundesliga / Octavos de final (Achtelfinale / Round of 16), partido unico. 2026-12-02 13:45. Deutsche Bank Park, Frankfurt. Lectura: 2026-11-30 16:59
    #   promedio del comparador (no entra al calculo): 3.3/3.92/1.97 con 3 casas
    #   referencia del segundo lector: 3.25/3.85/2 (Bovada, leido en tips.gg (comparador que el lector no uso): https://ti)
    #   fuente: https://oddsrun.com/match/football/de/2266/13518778/germany-dfb-pokal/eintracht-frankfurt-vs-borussia-dortmund/
    #   fuente: https://www.betexplorer.com/football/germany/dfb-pokal/eintracht-frankfurt-dortmund/YuCIIdcM/
    #   fuente: https://www.oddsmath.com/api/v1/live-odds.json/?event_id=5141956&cat_id=0&include_exchanges=1&language=en&country_code=MX
    dict(id='M9', local='Frankfurt', visita='Dortmund', tipo='club', neutral=False,
         publico=[19.47, 19.38, 61.15],
         momios=[
             [3.32, 4.01, 2.01, 'Pinnacle'],
             [3.3, 4, 1.95, 'bet365'],
             [3.4, 4.1, 1.99, '1xBet'],
             [3.42, 4.1, 1.97, 'Marathonbet'],
             [3.25, 3.8, 1.91, 'Betfair Sportsbook'],
             [3.65, 3.95, 1.85, 'Unibet'],
             [3.5, 3.9, 1.9, 'bwin'],
             [3.25, 3.9, 2, 'DraftKings'],
             [3.3, 3.9, 2, 'BetMGM'],
             [3.1, 3.8, 1.95, 'Betway'],
             [3.3, 3.7, 1.85, 'Ladbrokes'],
             [3.45, 3.85, 2, 'Interwetten'],
             [3.3, 3.85, 1.95, 'Stake.com'],
             [3.4, 4.05, 1.98, 'Fonbet'],
         ]),
]

PESOS_SELECCION = {"mercado": 0.75, "elo": 0.25}
PESOS_CLUB = {"mercado": 0.80, "poisson": 0.20}
GOLES_ELO = 2.81   # no se usa en este concurso: no hay selecciones con rating Elo
MEDIA_SEMANA = {"precio": 15, "max_dobles": {0: 3, 1: 3, 2: 3}}   # tabla oficial: hasta 3 dobles y 2 triples
MIN_XG = 8         # partidos minimos por lado para que el xG entre al Poisson
TOPE = 1100        # pesos, fijado por el usuario
