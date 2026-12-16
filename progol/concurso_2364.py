"""
Progol 2364. Entradas del modelo, modo completo.

Concurso, lista y cierre (oficial): imagen "Quiniela de la semana" de loterianacional.gob.mx/Progol/Quiniela
(QuinielaProgol.jpg?v=13122026195909), leída como imagen el 15-dic-2026 a las 18:18 CDMX: "Concurso 2364. A la
venta del lunes 14 al viernes 18 de diciembre de 2026 hasta las 21:00 horas. Juegos del sábado 19 al lunes 21
de diciembre de 2026. Quiniela sencilla $15.00". La lista coincide con la captura de la app que mandó el
usuario: mismos 14 partidos, mismo orden y mismo local. Bolsa: 7.9 millones (PDF oficial de resultados del
14-dic y la misma captura). La Revancha no se juega ni se modela.

Momios: una fila por casa, mercado 1X2 a 90 minutos. Dos fuentes:
  betexplorer, tabla por casa de cada partido (match-odds/<id>/1/1x2/odds/), leída el 15-dic-2026 entre las
  18:20 y las 18:23 CDMX desde tres países, porque la página enseña casas distintas según desde dónde se
  consulte: Reino Unido (15 casas; 10 en P14), Canadá (16 o 17, varias repetidas con la británica) y Estados
  Unidos (2 a 4). Cada precio trae la hora en que la casa lo movió por última vez; el resumen va en el
  comentario de cada partido.
  Pinnacle, precio vigente según oddshistory.io ("Current odds / 1X2"), un rastreador que guarda cada
  movimiento con su hora; leído el 15-dic-2026 entre las 18:36 y las 18:38 CDMX. Está en 11 partidos; para
  P11, P12 y P14 (Bélgica y Grecia) NO ENCONTRADO en ese sitio.
Se descartan promedios de comparador, intercambios, márgenes fuera de 1% a 15%, casas repetidas y ternas
idénticas a la de otra casa (cuant.limpiar_filas). Unibet sale con precios distintos en la vista de Reino
Unido y en la de Canadá: cuenta una sola vez, con el de Reino Unido.

Fuente que se leyó y no entra al cálculo: la tabla 1X2 de footballnation.eu (9 casas, entre ellas Pinnacle,
Marathonbet y SBO), leída el 15-dic a las 18:32 CDMX. No trae hora de actualización y su columna de Pinnacle
difiere de la de oddshistory.io en 9 de 11 partidos (ejemplo, P6: 1.99/3.55/4.04 contra 1.909/3.63/4.31, que
es el precio posterior al movimiento del 15-dic según la línea de tiempo del rastreador). Se usa
oddshistory.io. Su columna SBO trae márgenes de 12.6% a 15.3%, que tampoco se pudieron comprobar.

Segundo lector: un agente por grupo de ligas, sin ver los precios de la primera lectura, confirmó local,
fecha, hora y estadio contra calendarios oficiales o de la liga y dio un precio de referencia. Los 14
partidos quedaron confirmados; su fuente de calendario y su referencia van en el comentario de cada uno.

Horarios: betexplorer muestra UTC+1 (deducido en el 2363). footballnation.eu da la hora en UTC y coincide con
esa lectura en los 14 partidos; oddshistory.io, en los 11 que tiene; y los calendarios del segundo lector, en
los 14. CDMX es UTC-6.

xG: footystats.org, columnas At Home / At Away de la liga 2026/27, la fuente de los concursos anteriores;
leído el 15-dic-2026 alrededor de las 18:35 CDMX. Solo entra al Poisson cuando cada lado tiene al menos
MIN_XG partidos en su corte: P1, P2 y P3 (LaLiga, 8 en casa y 8 fuera). En las demás ligas van 6 a 8
partidos por lado: los valores quedan guardados pero no se usan.

Porcentajes de venta del público: NO ENCONTRADO. El 15-dic a las 18:18 CDMX la imagen oficial de
loterianacional.gob.mx/Progol/Momios seguía siendo la del concurso 2363 ("acumulados al martes 08 de
diciembre").

Particularidades (según el segundo lector):
  P4 estaba fijado para el sábado 19 y la Premier League lo pasó al domingo 20 a las 14:00 GMT porque Everton
  juega la EFL Cup el jueves 17 (comunicado del 4-nov-2026). Nottingham Forest sigue de local.
  P13: un aviso de boletos del Gil Vicente escribe "domingo, día 19"; el 19 es sábado. Vale el calendario de
  la Liga Portugal: sábado 19.
Son 14 partidos de liga: cuenta el marcador a 90 minutos.
"""

PARTIDOS = [
    # P1: LaLiga EA Sports 2026/27, jornada 17. 2026-12-19 15:15 UTC (sáb 19-dic 09:15 CDMX). Mestalla (Camp de Mestalla), Valencia.
    #   calendario: https://www.laliga.com/clubes/valencia-cf/proximos-partidos
    #   promedio del comparador (no entra al cálculo): 2.16/3.35/3.39 con 5 casas
    #   segundo lector: confirmado. Referencia Pinnacle (columna 'Pinnacle' de la tabla 1X2 de footballnation.eu, no la pagina propia de la casa): 2.13/3.45/3.68 (https://footballnation.eu/match/la-liga/2026/797856, leído 2026-12-16 00:27 UTC)
    #   Pinnacle según footballnation.eu (no entra, sin hora de actualización): 2.13/3.45/3.68
    #   filas válidas por lectura: betexplorer Reino Unido 13, betexplorer Canadá 9, oddshistory.io 1
    #   último cambio de precio (betexplorer): 13 de 22 filas en las 24 h previas a la lectura; el más viejo, 1xbet, del 12-dic
    #   fila descartada: allbritishcasino: terna identica a otra casa
    #   fila descartada: betvictor: terna identica a otra casa
    #   fila descartada: 888sport: terna identica a otra casa
    #   fila descartada: megapari: terna identica a otra casa
    #   fila descartada: betfair exchange: no es casa (promedio, comparador o intercambio)
    #   fila descartada: betmgm: terna identica a otra casa
    #   fila descartada: fanduel: terna identica a otra casa
    #   misma casa, precio distinto entre vistas (se usa la primera): unibet: RU (2.2, 3.25, 3.4) vs CA (2.18, 3.35, 3.35)
    #   fuente: https://www.betexplorer.com/football/spain/laliga/valencia-espanyol/C8jyoLBb/
    #   fuente: https://oddshistory.io/match/2026-12-19-valencia-vs-rcd-espanyol
    dict(id='P1', local='Valencia', visita='Espanyol', tipo='club', neutral=False,
         xg=(1.21, 1.82, 1.13, 1.86), xg_n=(8, 8),  # https://footystats.org/clubs/valencia-cf-288 ; https://footystats.org/clubs/reial-club-deportiu-espanyol-280
         momios=[
             [2.18, 3.3, 3.25, '10bet'],
             [2.08, 3.25, 3.4, '7bet'],
             [2.15, 3.4, 3.3, 'bet365'],
             [2.1, 3.25, 3.25, 'betano'],
             [2.15, 3.4, 3.4, 'betfred'],
             [2.2, 3.3, 3.35, 'betuk'],
             [2.1, 3.3, 3.3, 'betway'],
             [2.15, 3.3, 3.4, 'bwin'],
             [2.15, 3.2, 3.25, 'leovegas'],
             [2.1, 3.3, 3.4, 'midnite'],
             [2.1, 3.25, 3.4, 'paddy power'],
             [2.2, 3.25, 3.4, 'unibet'],
             [2.15, 3.2, 3.4, 'william hill'],
             [2.27, 3.49, 3.49, '1xbet'],
             [2.15, 3.3, 3.5, 'betfair'],
             [2.1, 3.21, 3.45, 'bets.io'],
             [2.12, 3.3, 3.5, 'betsson'],
             [2.14, 3.35, 3.55, 'cloudbet'],
             [2.16, 3.25, 3.3, 'duelbits'],
             [2.16, 3.35, 3.4, 'rainbet'],
             [2.14, 3.3, 3.35, 'roobet'],
             [2.06, 3.35, 3.4, 'stake.com'],
             [2.17, 3.42, 3.62, 'pinnacle'],
         ]),
    # P2: LaLiga EA Sports 2026/27, jornada 17. 2026-12-19 17:30 UTC (sáb 19-dic 11:30 CDMX). Estadio El Sadar, Pamplona.
    #   calendario: https://www.laliga.com/clubes/c-a-osasuna/proximos-partidos
    #   promedio del comparador (no entra al cálculo): 3/3.56/2.25 con 5 casas
    #   segundo lector: confirmado. Referencia Pinnacle (columna 'Pinnacle' de la tabla 1X2 de footballnation.eu, no la pagina propia de la casa): 3.12/3.7/2.27 (https://footballnation.eu/match/la-liga/2026/797862, leído 2026-12-16 00:27 UTC)
    #   Pinnacle según footballnation.eu (no entra, sin hora de actualización): 3.12/3.7/2.27
    #   filas válidas por lectura: betexplorer Reino Unido 12, betexplorer Canadá 9, oddshistory.io 1
    #   último cambio de precio (betexplorer): 20 de 21 filas en las 24 h previas a la lectura; el más viejo, bet365, del 14-dic
    #   fila descartada: betvictor: terna identica a otra casa
    #   fila descartada: bwin: terna identica a otra casa
    #   fila descartada: unibet: terna identica a otra casa
    #   fila descartada: 888sport: terna identica a otra casa
    #   fila descartada: megapari: terna identica a otra casa
    #   fila descartada: betfair exchange: no es casa (promedio, comparador o intercambio)
    #   fila descartada: betmgm: terna identica a otra casa
    #   fila descartada: fanduel: terna identica a otra casa
    #   misma casa, precio distinto entre vistas (se usa la primera): unibet: RU (3.0, 3.5, 2.3) vs CA (2.95, 3.55, 2.3)
    #   fuente: https://www.betexplorer.com/football/spain/laliga/osasuna-villarreal/rZ9BUaRH/
    #   fuente: https://oddshistory.io/match/2026-12-19-osasuna-vs-villarreal
    dict(id='P2', local='Osasuna', visita='Villarreal', tipo='club', neutral=False,
         xg=(1.42, 1.23, 1.52, 1.51), xg_n=(8, 8),  # https://footystats.org/clubs/ca-osasuna-287 ; https://footystats.org/clubs/villarreal-cf-76
         momios=[
             [2.95, 3.5, 2.24, '10bet'],
             [3, 3.5, 2.17, '7bet'],
             [3, 3.5, 2.16, 'allbritishcasino'],
             [3, 3.5, 2.25, 'bet365'],
             [2.88, 3.5, 2.2, 'betano'],
             [3, 3.5, 2.3, 'betfred'],
             [2.95, 3.5, 2.3, 'betuk'],
             [2.9, 3.5, 2.15, 'betway'],
             [2.88, 3.45, 2.25, 'leovegas'],
             [2.9, 3.5, 2.25, 'midnite'],
             [3, 3.5, 2.2, 'paddy power'],
             [2.9, 3.4, 2.25, 'william hill'],
             [3.1, 3.68, 2.37, '1xbet'],
             [3, 3.6, 2.25, 'betfair'],
             [2.95, 3.47, 2.21, 'bets.io'],
             [3.05, 3.45, 2.25, 'betsson'],
             [3.05, 3.6, 2.25, 'cloudbet'],
             [2.95, 3.5, 2.26, 'duelbits'],
             [3, 3.55, 2.28, 'rainbet'],
             [2.98, 3.5, 2.26, 'roobet'],
             [3, 3.55, 2.16, 'stake.com'],
             [3.12, 3.67, 2.29, 'pinnacle'],
         ]),
    # P3: LaLiga EA Sports 2026/27, jornada 17. 2026-12-21 20:00 UTC (lun 21-dic 14:00 CDMX). San Mames, Bilbao.
    #   calendario: https://www.laliga.com/partido/temporada-2026-2027-laliga-ea-sports-athletic-club-real-betis-17
    #   promedio del comparador (no entra al cálculo): 1.98/3.67/3.49 con 5 casas
    #   segundo lector: confirmado. Referencia Pinnacle (columna 'Pinnacle' de la tabla 1X2 de footballnation.eu, no la pagina propia de la casa): 2.03/3.83/3.54 (https://footballnation.eu/match/la-liga/2026/797855, leído 2026-12-16 00:28 UTC)
    #   Pinnacle según footballnation.eu (no entra, sin hora de actualización): 2.03/3.83/3.54
    #   filas válidas por lectura: betexplorer Reino Unido 13, betexplorer Canadá 8, betexplorer EE.UU. 1, oddshistory.io 1
    #   último cambio de precio (betexplorer): 19 de 22 filas en las 24 h previas a la lectura; el más viejo, bets.io, del 14-dic
    #   fila descartada: allbritishcasino: terna identica a otra casa
    #   fila descartada: betvictor: terna identica a otra casa
    #   fila descartada: 888sport: terna identica a otra casa
    #   fila descartada: betfair: terna identica a otra casa
    #   fila descartada: megapari: terna identica a otra casa
    #   fila descartada: betfair exchange: no es casa (promedio, comparador o intercambio)
    #   fila descartada: betmgm: terna identica a otra casa
    #   misma casa, precio distinto entre vistas (se usa la primera): unibet: RU (1.98, 3.6, 3.5) vs CA (2.07, 3.65, 3.35)
    #   fuente: https://www.betexplorer.com/football/spain/laliga/ath-bilbao-betis/rZkUU8L0/
    #   fuente: https://oddshistory.io/match/2026-12-21-athletic-bilbao-vs-real-betis
    dict(id='P3', local='Athletic Bilbao', visita='Betis', tipo='club', neutral=False,
         xg=(1.75, 0.93, 1.68, 1.82), xg_n=(8, 8),  # https://footystats.org/clubs/athletic-club-bilbao-285 ; https://footystats.org/clubs/real-betis-balompie-284
         momios=[
             [1.99, 3.6, 3.45, '10bet'],
             [1.96, 3.6, 3.4, '7bet'],
             [1.95, 3.6, 3.5, 'bet365'],
             [1.93, 3.6, 3.4, 'betano'],
             [2.05, 3.6, 3.5, 'betfred'],
             [2, 3.65, 3.45, 'betuk'],
             [1.95, 3.6, 3.3, 'betway'],
             [2, 3.7, 3.4, 'bwin'],
             [1.98, 3.6, 3.4, 'leovegas'],
             [2, 3.6, 3.4, 'midnite'],
             [1.91, 3.6, 3.5, 'paddy power'],
             [1.98, 3.6, 3.5, 'unibet'],
             [2.05, 3.5, 3.3, 'william hill'],
             [2.16, 3.76, 3.5, '1xbet'],
             [1.96, 3.65, 3.38, 'bets.io'],
             [1.98, 3.6, 3.6, 'betsson'],
             [2.01, 3.75, 3.5, 'cloudbet'],
             [1.98, 3.6, 3.45, 'duelbits'],
             [2.02, 3.7, 3.45, 'rainbet'],
             [2, 3.65, 3.4, 'roobet'],
             [1.9, 3.7, 3.55, 'stake.com'],
             [1.95, 3.7, 3.5, 'fanduel'],
             [2.04, 3.83, 3.58, 'pinnacle'],
         ]),
    # P4: Premier League 2026/27, jornada (matchweek) 16. 2026-12-20 14:00 UTC (dom 20-dic 08:00 CDMX). The City Ground, Nottingham.
    #   calendario: https://www.premierleague.com/en/news/4756414/nottingham-forest-v-everton-rescheduled-due-to-efl-cup-tie
    #   promedio del comparador (no entra al cálculo): 2.1/3.36/3.52 con 16 casas
    #   segundo lector: confirmado. Referencia Pinnacle (columna 'Pinnacle' de la tabla 1X2 de footballnation.eu, no la pagina propia de la casa): 2.18/3.39/3.61 (https://footballnation.eu/match/premier-league/2026/794074, leído 2026-12-16 00:27 UTC)
    #   particularidad: Reprogramado: estaba fijado para el sabado 19-dic a las 15:00 GMT y pasa al domingo 20-dic a las 14:00 GMT porque Everton juega la quinta ronda de la EFL Cup el jueves 17-dic en Fleetwood Town; sigue siendo Forest el local y va por Sky Sports. La nueva fecha es la que ya usa el primer lector.
    #   Pinnacle según footballnation.eu (no entra, sin hora de actualización): 2.18/3.39/3.61
    #   filas válidas por lectura: betexplorer Reino Unido 12, betexplorer Canadá 8, betexplorer EE.UU. 1, oddshistory.io 1
    #   último cambio de precio (betexplorer): 13 de 21 filas en las 24 h previas a la lectura; el más viejo, betmgm, del 7-dic
    #   fila descartada: allbritishcasino: terna identica a otra casa
    #   fila descartada: betvictor: terna identica a otra casa
    #   fila descartada: betway: terna identica a otra casa
    #   fila descartada: 888sport: terna identica a otra casa
    #   fila descartada: betfair: terna identica a otra casa
    #   fila descartada: megapari: terna identica a otra casa
    #   fila descartada: betfair exchange: no es casa (promedio, comparador o intercambio)
    #   fila descartada: fanduel: terna identica a otra casa
    #   misma casa, precio distinto entre vistas (se usa la primera): unibet: RU (2.15, 3.4, 3.5) vs CA (2.18, 3.3, 3.45)
    #   fuente: https://www.betexplorer.com/football/england/premier-league/nottingham-everton/4b537eVG/
    #   fuente: https://oddshistory.io/match/2026-12-20-nottingham-forest-vs-everton
    dict(id='P4', local='Nottingham Forest', visita='Everton', tipo='club', neutral=False,
         xg=(1.4, 1.22, 1.35, 1.75), xg_n=(7, 8),  # https://footystats.org/clubs/nottingham-forest-fc-211 ; https://footystats.org/clubs/everton-fc-144
         momios=[
             [2.08, 3.3, 3.45, '10bet'],
             [2.05, 3.25, 3.5, '7bet'],
             [2.1, 3.3, 3.6, 'bet365'],
             [2.05, 3.3, 3.4, 'betano'],
             [2.1, 3.4, 3.5, 'betfred'],
             [2.12, 3.3, 3.35, 'betuk'],
             [2.1, 3.4, 3.4, 'bwin'],
             [2.12, 3.25, 3.3, 'leovegas'],
             [2.1, 3.3, 3.4, 'midnite'],
             [2.1, 3.3, 3.5, 'paddy power'],
             [2.15, 3.4, 3.5, 'unibet'],
             [2.05, 3.3, 3.5, 'william hill'],
             [2.13, 3.58, 3.76, '1xbet'],
             [2.06, 3.26, 3.47, 'bets.io'],
             [2.12, 3.4, 3.55, 'betsson'],
             [2.11, 3.35, 3.6, 'cloudbet'],
             [2.15, 3.35, 3.5, 'duelbits'],
             [2.12, 3.35, 3.5, 'rainbet'],
             [2.1, 3.3, 3.45, 'roobet'],
             [2.02, 3.35, 3.45, 'stake.com'],
             [2.05, 3.6, 3.5, 'betmgm'],
             [2.14, 3.43, 3.67, 'pinnacle'],
         ]),
    # P5: Serie A 2026/27 (Italia), jornada 16. 2026-12-19 17:00 UTC (sáb 19-dic 11:00 CDMX). San Siro (Stadio Giuseppe Meazza), Milan.
    #   calendario: https://www.calendarioseriea.org/stagioni/2026-27/giornate/16
    #   promedio del comparador (no entra al cálculo): 2.55/3.48/2.6 con 10 casas
    #   segundo lector: confirmado. Referencia Pinnacle (leido en el rastreador oddshistory.io, no en pinnacle.com): 2.64/3.61/2.67 (https://oddshistory.io/match/2026-12-19-ac-milan-vs-como, leído 2026-12-16 00:30 UTC)
    #   Pinnacle según footballnation.eu (no entra, sin hora de actualización): 2.54/3.61/2.77
    #   filas válidas por lectura: betexplorer Reino Unido 13, betexplorer Canadá 8, betexplorer EE.UU. 1, oddshistory.io 1
    #   último cambio de precio (betexplorer): 18 de 22 filas en las 24 h previas a la lectura; el más viejo, william hill, del 12-dic
    #   fila descartada: betvictor: terna identica a otra casa
    #   fila descartada: unibet: terna identica a otra casa
    #   fila descartada: 888sport: terna identica a otra casa
    #   fila descartada: duelbits: terna identica a otra casa
    #   fila descartada: megapari: terna identica a otra casa
    #   fila descartada: betfair exchange: no es casa (promedio, comparador o intercambio)
    #   fila descartada: betmgm: terna identica a otra casa
    #   misma casa, precio distinto entre vistas (se usa la primera): unibet: RU (2.55, 3.5, 2.65) vs CA (2.55, 3.4, 2.6)
    #   fuente: https://www.betexplorer.com/football/italy/serie-a/ac-milan-como/0bvMuUzq/
    #   fuente: https://oddshistory.io/match/2026-12-19-ac-milan-vs-como
    dict(id='P5', local='Milan', visita='Como', tipo='club', neutral=False,
         xg=(1.39, 1.22, 1.91, 1.52), xg_n=(7, 8),  # https://footystats.org/clubs/ac-milan-461 ; https://footystats.org/clubs/calcio-como-518
         momios=[
             [2.56, 3.45, 2.56, '10bet'],
             [2.55, 3.4, 2.55, '7bet'],
             [2.54, 3.4, 2.54, 'allbritishcasino'],
             [2.6, 3.5, 2.63, 'bet365'],
             [2.5, 3.5, 2.55, 'betano'],
             [2.6, 3.5, 2.6, 'betfred'],
             [2.55, 3.5, 2.65, 'betuk'],
             [2.5, 3.5, 2.5, 'betway'],
             [2.5, 3.5, 2.65, 'bwin'],
             [2.5, 3.45, 2.6, 'leovegas'],
             [2.5, 3.5, 2.6, 'midnite'],
             [2.5, 3.4, 2.63, 'paddy power'],
             [2.5, 3.3, 2.5, 'william hill'],
             [2.7, 3.65, 2.7, '1xbet'],
             [2.55, 3.5, 2.7, 'betfair'],
             [2.52, 3.41, 2.56, 'bets.io'],
             [2.52, 3.45, 2.65, 'betsson'],
             [2.55, 3.5, 2.6, 'cloudbet'],
             [2.58, 3.55, 2.62, 'rainbet'],
             [2.54, 3.5, 2.6, 'roobet'],
             [2.39, 3.55, 2.65, 'stake.com'],
             [2.5, 3.4, 2.65, 'fanduel'],
             [2.64, 3.61, 2.67, 'pinnacle'],
         ]),
    # P6: Serie A 2026/27 (Italia), jornada 16. 2026-12-19 19:45 UTC (sáb 19-dic 13:45 CDMX). Stadio Olimpico, Roma.
    #   calendario: https://www.calendarioseriea.org/stagioni/2026-27/giornate/16
    #   promedio del comparador (no entra al cálculo): 1.9/3.53/3.97 con 10 casas
    #   segundo lector: confirmado. Referencia Pinnacle (leido en el rastreador oddshistory.io, no en pinnacle.com): 1.909/3.63/4.31 (https://oddshistory.io/match/2026-12-19-roma-vs-juventus, leído 2026-12-16 00:30 UTC)
    #   Pinnacle según footballnation.eu (no entra, sin hora de actualización): 1.99/3.55/4.04
    #   filas válidas por lectura: betexplorer Reino Unido 13, betexplorer Canadá 9, betexplorer EE.UU. 1, oddshistory.io 1
    #   último cambio de precio (betexplorer): 20 de 23 filas en las 24 h previas a la lectura; el más viejo, bwin, del 14-dic
    #   fila descartada: allbritishcasino: terna identica a otra casa
    #   fila descartada: betvictor: terna identica a otra casa
    #   fila descartada: 888sport: terna identica a otra casa
    #   fila descartada: megapari: terna identica a otra casa
    #   fila descartada: betfair exchange: no es casa (promedio, comparador o intercambio)
    #   fila descartada: betmgm: terna identica a otra casa
    #   misma casa, precio distinto entre vistas (se usa la primera): unibet: RU (1.88, 3.6, 3.9) vs CA (1.93, 3.65, 3.55)
    #   fuente: https://www.betexplorer.com/football/italy/serie-a/as-roma-juventus/8OsUw85e/
    #   fuente: https://oddshistory.io/match/2026-12-19-roma-vs-juventus
    dict(id='P6', local='Roma', visita='Juventus', tipo='club', neutral=False,
         xg=(2.4, 1.21, 1.81, 1.49), xg_n=(7, 7),  # https://footystats.org/clubs/as-roma-113 ; https://footystats.org/clubs/juventus-fc-90
         momios=[
             [1.9, 3.6, 3.75, '10bet'],
             [1.83, 3.5, 4, '7bet'],
             [1.83, 3.7, 4.2, 'bet365'],
             [1.85, 3.5, 4, 'betano'],
             [1.91, 3.6, 4, 'betfred'],
             [1.91, 3.65, 3.8, 'betuk'],
             [1.85, 3.5, 3.8, 'betway'],
             [1.93, 3.5, 3.9, 'bwin'],
             [1.88, 3.6, 3.7, 'leovegas'],
             [1.91, 3.6, 3.8, 'midnite'],
             [1.87, 3.5, 4, 'paddy power'],
             [1.88, 3.6, 3.9, 'unibet'],
             [1.85, 3.6, 3.6, 'william hill'],
             [1.99, 3.64, 4.22, '1xbet'],
             [1.91, 3.6, 4.2, 'betfair'],
             [1.86, 3.41, 4, 'bets.io'],
             [1.9, 3.55, 4, 'betsson'],
             [1.87, 3.55, 4.2, 'cloudbet'],
             [1.86, 3.6, 3.9, 'duelbits'],
             [1.9, 3.6, 4, 'rainbet'],
             [1.89, 3.55, 3.95, 'roobet'],
             [1.79, 3.7, 4, 'stake.com'],
             [1.83, 3.5, 4.1, 'fanduel'],
             [1.909, 3.63, 4.31, 'pinnacle'],
         ]),
    # P7: Serie A 2026/27 (Italia), jornada 16. 2026-12-20 11:30 UTC (dom 20-dic 05:30 CDMX). Stadio Artemio Franchi, Florencia.
    #   calendario: https://www.calendarioseriea.org/stagioni/2026-27/giornate/16
    #   promedio del comparador (no entra al cálculo): 2.23/3.27/3.25 con 10 casas
    #   segundo lector: confirmado. Referencia Pinnacle (leido en el rastreador oddshistory.io, no en pinnacle.com): 2.27/3.39/3.39 (https://oddshistory.io/match/2026-12-20-fiorentina-vs-bologna, leído 2026-12-16 00:30 UTC)
    #   Pinnacle según footballnation.eu (no entra, sin hora de actualización): 2.36/3.38/3.23
    #   filas válidas por lectura: betexplorer Reino Unido 14, betexplorer Canadá 9, betexplorer EE.UU. 1, oddshistory.io 1
    #   último cambio de precio (betexplorer): 24 de 24 filas en las 24 h previas a la lectura; el más viejo, betway, del 15-dic
    #   fila descartada: betvictor: terna identica a otra casa
    #   fila descartada: 888sport: terna identica a otra casa
    #   fila descartada: megapari: terna identica a otra casa
    #   fila descartada: betfair exchange: no es casa (promedio, comparador o intercambio)
    #   fila descartada: betmgm: terna identica a otra casa
    #   misma casa, precio distinto entre vistas (se usa la primera): unibet: RU (2.3, 3.25, 3.1) vs CA (2.25, 3.3, 3.05)
    #   fuente: https://www.betexplorer.com/football/italy/serie-a/fiorentina-bologna/C0pkRULk/
    #   fuente: https://oddshistory.io/match/2026-12-20-fiorentina-vs-bologna
    dict(id='P7', local='Fiorentina', visita='Bologna', tipo='club', neutral=False,
         xg=(2.16, 1.43, 1.5, 1.26), xg_n=(7, 8),  # https://footystats.org/clubs/acf-fiorentina-471 ; https://footystats.org/clubs/bologna-fc-1909-467
         momios=[
             [2.22, 3.2, 3.3, '10bet'],
             [2.17, 3.2, 3.25, '7bet'],
             [2.16, 3.2, 3.25, 'allbritishcasino'],
             [2.25, 3.3, 3.25, 'bet365'],
             [2.2, 3.3, 3.13, 'betano'],
             [2.25, 3.25, 3.25, 'betfred'],
             [2.3, 3.3, 3.1, 'betuk'],
             [2.15, 3.25, 3.1, 'betway'],
             [2.25, 3.3, 3.2, 'bwin'],
             [2.25, 3.2, 3.05, 'leovegas'],
             [2.25, 3.2, 3.2, 'midnite'],
             [2.2, 3.2, 3.25, 'paddy power'],
             [2.3, 3.25, 3.1, 'unibet'],
             [2.2, 3.1, 3.2, 'william hill'],
             [2.32, 3.44, 3.42, '1xbet'],
             [2.25, 3.3, 3.3, 'betfair'],
             [2.17, 3.21, 3.25, 'bets.io'],
             [2.22, 3.3, 3.3, 'betsson'],
             [2.2, 3.3, 3.3, 'cloudbet'],
             [2.26, 3.25, 3.15, 'duelbits'],
             [2.26, 3.3, 3.25, 'rainbet'],
             [2.24, 3.25, 3.2, 'roobet'],
             [2.15, 3.3, 3.2, 'stake.com'],
             [2.2, 3.2, 3.3, 'fanduel'],
             [2.27, 3.39, 3.39, 'pinnacle'],
         ]),
    # P8: Serie A 2026/27 (Italia), jornada 16. 2026-12-20 19:45 UTC (dom 20-dic 13:45 CDMX). New Balance Arena, Bergamo.
    #   calendario: https://www.calendarioseriea.org/stagioni/2026-27/giornate/16
    #   promedio del comparador (no entra al cálculo): 2.73/3.82/2.31 con 10 casas
    #   segundo lector: confirmado. Referencia Pinnacle (leido en el rastreador oddshistory.io, no en pinnacle.com): 2.76/4.01/2.39 (https://oddshistory.io/match/2026-12-20-atalanta-vs-napoli, leído 2026-12-16 00:30 UTC)
    #   Pinnacle según footballnation.eu (no entra, sin hora de actualización): 2.75/4.02/2.39
    #   filas válidas por lectura: betexplorer Reino Unido 14, betexplorer Canadá 9, betexplorer EE.UU. 1, oddshistory.io 1
    #   último cambio de precio (betexplorer): 20 de 24 filas en las 24 h previas a la lectura; el más viejo, william hill, del 14-dic
    #   fila descartada: betvictor: terna identica a otra casa
    #   fila descartada: 888sport: terna identica a otra casa
    #   fila descartada: megapari: terna identica a otra casa
    #   fila descartada: betfair exchange: no es casa (promedio, comparador o intercambio)
    #   fila descartada: betmgm: terna identica a otra casa
    #   misma casa, precio distinto entre vistas (se usa la primera): unibet: RU (2.7, 3.75, 2.35) vs CA (2.65, 3.85, 2.3)
    #   fuente: https://www.betexplorer.com/football/italy/serie-a/atalanta-napoli/tIgJWjbS/
    #   fuente: https://oddshistory.io/match/2026-12-20-atalanta-vs-napoli
    dict(id='P8', local='Atalanta', visita='Napoli', tipo='club', neutral=False,
         xg=(1.96, 1.64, 1.86, 1.57), xg_n=(8, 7),  # https://footystats.org/clubs/atalanta-bergamasca-calcio-464 ; https://footystats.org/clubs/ssc-napoli-74
         momios=[
             [2.76, 3.7, 2.28, '10bet'],
             [2.63, 3.8, 2.29, '7bet'],
             [2.62, 3.8, 2.28, 'allbritishcasino'],
             [2.7, 3.75, 2.4, 'bet365'],
             [2.7, 3.8, 2.25, 'betano'],
             [2.75, 3.75, 2.38, 'betfred'],
             [2.7, 3.75, 2.38, 'betuk'],
             [2.63, 3.8, 2.25, 'betway'],
             [2.75, 3.8, 2.3, 'bwin'],
             [2.65, 3.7, 2.35, 'leovegas'],
             [2.7, 3.75, 2.3, 'midnite'],
             [2.63, 3.75, 2.3, 'paddy power'],
             [2.7, 3.75, 2.35, 'unibet'],
             [2.7, 3.7, 2.25, 'william hill'],
             [2.92, 4, 2.37, '1xbet'],
             [2.7, 3.9, 2.4, 'betfair'],
             [2.64, 3.77, 2.29, 'bets.io'],
             [2.68, 3.8, 2.35, 'betsson'],
             [2.7, 3.9, 2.3, 'cloudbet'],
             [2.7, 3.7, 2.34, 'duelbits'],
             [2.7, 3.85, 2.36, 'rainbet'],
             [2.68, 3.8, 2.34, 'roobet'],
             [2.75, 3.8, 2.23, 'stake.com'],
             [2.65, 3.8, 2.4, 'fanduel'],
             [2.76, 4.01, 2.39, 'pinnacle'],
         ]),
    # P9: Bundesliga 2026/27, jornada 14 (14. Spieltag). 2026-12-19 17:30 UTC (sáb 19-dic 11:30 CDMX). Red Bull Arena, Leipzig.
    #   calendario: https://datencenter.dfb.de/datencenter/bundesliga/2026-2027/14-spieltag/rb-leipzig-borussia-dortmund-2419480
    #   promedio del comparador (no entra al cálculo): 2.18/4/2.8 con 4 casas
    #   segundo lector: confirmado. Referencia DraftKings (publicado por ESPN): 2.15/3.9/2.7 (https://site.api.espn.com/apis/site/v2/sports/soccer/ger.1/scoreboard?dates=20261219, leído 2026-12-16 00:30 UTC)
    #   Pinnacle según footballnation.eu (no entra, sin hora de actualización): 2.22/4.23/2.9
    #   filas válidas por lectura: betexplorer Reino Unido 13, betexplorer Canadá 9, betexplorer EE.UU. 1, oddshistory.io 1
    #   último cambio de precio (betexplorer): 11 de 23 filas en las 24 h previas a la lectura; el más viejo, william hill, del 12-dic
    #   fila descartada: allbritishcasino: terna identica a otra casa
    #   fila descartada: betvictor: terna identica a otra casa
    #   fila descartada: 888sport: terna identica a otra casa
    #   fila descartada: megapari: terna identica a otra casa
    #   fila descartada: betfair exchange: no es casa (promedio, comparador o intercambio)
    #   fila descartada: betmgm: terna identica a otra casa
    #   misma casa, precio distinto entre vistas (se usa la primera): unibet: RU (2.25, 4.0, 2.75) vs CA (2.2, 3.85, 2.75)
    #   fuente: https://www.betexplorer.com/football/germany/bundesliga/rb-leipzig-dortmund/fBvHwft3/
    #   fuente: https://oddshistory.io/match/2026-12-19-rb-leipzig-vs-borussia-dortmund
    dict(id='P9', local='RB Leipzig', visita='Borussia Dortmund', tipo='club', neutral=False,
         xg=(2.05, 1.51, 1.36, 1.52), xg_n=(6, 6),  # https://footystats.org/clubs/rasen-ballsport-leipzig-46 ; https://footystats.org/clubs/bvb-09-borussia-dortmund-33
         momios=[
             [2.22, 3.95, 2.74, '10bet'],
             [2.14, 4, 2.75, '7bet'],
             [2.2, 4, 2.88, 'bet365'],
             [2.15, 3.9, 2.7, 'betano'],
             [2.2, 4.2, 2.8, 'betfred'],
             [2.25, 4, 2.7, 'betuk'],
             [2.15, 4, 2.7, 'betway'],
             [2.2, 4.1, 2.75, 'bwin'],
             [2.25, 3.9, 2.65, 'leovegas'],
             [2.2, 4, 2.75, 'midnite'],
             [2.2, 3.8, 2.8, 'paddy power'],
             [2.25, 4, 2.75, 'unibet'],
             [2.2, 3.8, 2.75, 'william hill'],
             [2.3, 4.21, 2.92, '1xbet'],
             [2.25, 4, 2.88, 'betfair'],
             [2.15, 3.97, 2.75, 'bets.io'],
             [2.22, 4, 2.78, 'betsson'],
             [2.17, 4.1, 2.8, 'cloudbet'],
             [2.23, 3.95, 2.7, 'duelbits'],
             [2.22, 4, 2.82, 'rainbet'],
             [2.2, 3.95, 2.78, 'roobet'],
             [2.13, 4, 2.75, 'stake.com'],
             [2.2, 3.9, 2.8, 'fanduel'],
             [2.22, 4.23, 2.9, 'pinnacle'],
         ]),
    # P10: Bundesliga 2026/27, jornada 14 (14. Spieltag). 2026-12-20 16:30 UTC (dom 20-dic 10:30 CDMX). Stadion An der Alten Foersterei, Berlin.
    #   calendario: https://datencenter.dfb.de/datencenter/bundesliga/2026-2027/14-spieltag/1-fc-union-berlin-tsg-hoffenheim-2419496
    #   promedio del comparador (no entra al cálculo): 3.86/4.23/1.75 con 4 casas
    #   segundo lector: confirmado. Referencia DraftKings (publicado por ESPN): 3.6/4.1/1.74 (https://site.api.espn.com/apis/site/v2/sports/soccer/ger.1/summary?event=401884694, leído 2026-12-16 00:30 UTC)
    #   Pinnacle según footballnation.eu (no entra, sin hora de actualización): 3.88/4.55/1.8
    #   filas válidas por lectura: betexplorer Reino Unido 14, betexplorer Canadá 8, betexplorer EE.UU. 1, oddshistory.io 1
    #   último cambio de precio (betexplorer): 10 de 23 filas en las 24 h previas a la lectura; el más viejo, bwin, del 13-dic
    #   fila descartada: betvictor: terna identica a otra casa
    #   fila descartada: 888sport: terna identica a otra casa
    #   fila descartada: duelbits: terna identica a otra casa
    #   fila descartada: megapari: terna identica a otra casa
    #   fila descartada: betfair exchange: no es casa (promedio, comparador o intercambio)
    #   fila descartada: betmgm: terna identica a otra casa
    #   misma casa, precio distinto entre vistas (se usa la primera): unibet: RU (3.9, 4.25, 1.78) vs CA (3.9, 4.0, 1.77)
    #   fuente: https://www.betexplorer.com/football/germany/bundesliga/union-berlin-hoffenheim/4OMdjXP8/
    #   fuente: https://oddshistory.io/match/2026-12-20-union-berlin-vs-tsg-hoffenheim
    dict(id='P10', local='Union Berlin', visita='Hoffenheim', tipo='club', neutral=False,
         xg=(1.79, 1.68, 1.72, 1.67), xg_n=(7, 6),  # https://footystats.org/clubs/1-fc-union-berlin-541 ; https://footystats.org/clubs/tsg-1899-hoffenheim-49
         momios=[
             [3.85, 4.1, 1.76, '10bet'],
             [3.67, 4.33, 1.73, '7bet'],
             [3.66, 4.33, 1.73, 'allbritishcasino'],
             [4, 4.33, 1.75, 'bet365'],
             [3.8, 3.9, 1.73, 'betano'],
             [3.75, 4.2, 1.8, 'betfred'],
             [3.85, 4.2, 1.8, 'betuk'],
             [3.6, 4.33, 1.75, 'betway'],
             [3.8, 4.1, 1.8, 'bwin'],
             [3.75, 4.1, 1.77, 'leovegas'],
             [3.8, 4.2, 1.75, 'midnite'],
             [3.75, 4.2, 1.75, 'paddy power'],
             [3.9, 4.25, 1.78, 'unibet'],
             [3.75, 4, 1.75, 'william hill'],
             [4.07, 4.42, 1.84, '1xbet'],
             [3.8, 4.4, 1.8, 'betfair'],
             [3.67, 4.3, 1.74, 'bets.io'],
             [4, 4.15, 1.75, 'betsson'],
             [3.8, 4.45, 1.76, 'cloudbet'],
             [3.9, 4.2, 1.79, 'rainbet'],
             [3.85, 4.2, 1.78, 'roobet'],
             [3.95, 4.2, 1.7, 'stake.com'],
             [3.7, 4.3, 1.74, 'fanduel'],
             [3.88, 4.55, 1.8, 'pinnacle'],
         ]),
    # P11: Jupiler Pro League 2026-27 (Belgica), fase regular, jornada 15. 2026-12-20 12:30 UTC (dom 20-dic 06:30 CDMX). Stade Maurice Dufrasne (Sclessin), Lieja.
    #   calendario: https://oddspedia.com/football/anderlecht-standard-liege-93995
    #   promedio del comparador (no entra al cálculo): 3.19/3.55/2.07 con 16 casas
    #   segundo lector: confirmado. Referencia 1xBet: 3.32/3.68/2.11 (https://bookmakers.market/football/belgium/pro-league/standard-liege-vs-anderlecht-2026-12-20/, leído 2026-12-16 00:30 UTC)
    #   Pinnacle según footballnation.eu (no entra, sin hora de actualización): 3.34/3.62/2.12
    #   filas válidas por lectura: betexplorer Reino Unido 11, betexplorer Canadá 8
    #   último cambio de precio (betexplorer): 8 de 19 filas en las 24 h previas a la lectura; el más viejo, stake.com, del 13-dic
    #   fila descartada: allbritishcasino: terna identica a otra casa
    #   fila descartada: betfred: terna identica a otra casa
    #   fila descartada: betvictor: terna identica a otra casa
    #   fila descartada: betway: terna identica a otra casa
    #   fila descartada: 888sport: terna identica a otra casa
    #   fila descartada: betfair: terna identica a otra casa
    #   fila descartada: roobet: terna identica a otra casa
    #   fila descartada: betfair exchange: no es casa (promedio, comparador o intercambio)
    #   fila descartada: betmgm: terna identica a otra casa
    #   misma casa, precio distinto entre vistas (se usa la primera): unibet: RU (3.25, 3.75, 2.1) vs CA (3.25, 3.6, 2.05)
    #   fuente: https://www.betexplorer.com/football/belgium/jupiler-pro-league/st-liege-anderlecht/WOcs5I1E/
    dict(id='P11', local='Standard Lieja', visita='Anderlecht', tipo='club', neutral=False,
         xg=(1.71, 1.52, 1.47, 1.45), xg_n=(7, 7),  # https://footystats.org/clubs/royal-standard-de-liege-527 ; https://footystats.org/clubs/rsc-anderlecht-61
         momios=[
             [3.25, 3.6, 2.06, '10bet'],
             [3.25, 3.5, 2.05, '7bet'],
             [3.1, 3.5, 2.05, 'bet365'],
             [3.13, 3.5, 2.05, 'betano'],
             [3.05, 3.6, 2.08, 'betuk'],
             [3.2, 3.7, 2.1, 'bwin'],
             [3.05, 3.55, 2.05, 'leovegas'],
             [3.1, 3.6, 2.05, 'midnite'],
             [3.1, 3.4, 2, 'paddy power'],
             [3.25, 3.75, 2.1, 'unibet'],
             [3.1, 3.4, 2.05, 'william hill'],
             [3.33, 3.68, 2.11, '1xbet'],
             [3.23, 3.53, 2.05, 'bets.io'],
             [3.2, 3.55, 2.1, 'betsson'],
             [3.25, 3.5, 2.07, 'cloudbet'],
             [3.15, 3.65, 2.08, 'duelbits'],
             [3.3, 3.64, 2.1, 'megapari'],
             [3.2, 3.55, 2.08, 'rainbet'],
             [3.15, 3.65, 2.04, 'stake.com'],
         ]),
    # P12: Jupiler Pro League 2026-27 (Belgica), fase regular, jornada 15 (MD15). 2026-12-20 17:30 UTC (dom 20-dic 11:30 CDMX). Stade Joseph Marien (Dudenpark), Bruselas.
    #   calendario: https://www.clubbrugge.be/en/news/nieuwe-speeldata-in-de-pro-league-bekendgemaakt
    #   promedio del comparador (no entra al cálculo): 2.17/3.68/2.9 con 16 casas
    #   segundo lector: confirmado. Referencia 1xBet: 2.22/3.82/2.99 (https://bookmakers.market/football/belgium/pro-league/union-st-gilloise-vs-club-brugge-kv-2026-12-20/, leído 2026-12-16 00:30 UTC)
    #   Pinnacle según footballnation.eu (no entra, sin hora de actualización): 2.23/3.77/3
    #   filas válidas por lectura: betexplorer Reino Unido 11, betexplorer Canadá 7
    #   último cambio de precio (betexplorer): 5 de 18 filas en las 24 h previas a la lectura; el más viejo, 10bet, del 14-dic
    #   fila descartada: betano: terna identica a otra casa
    #   fila descartada: betvictor: terna identica a otra casa
    #   fila descartada: betway: terna identica a otra casa
    #   fila descartada: william hill: terna identica a otra casa
    #   fila descartada: 888sport: terna identica a otra casa
    #   fila descartada: betfair: terna identica a otra casa
    #   fila descartada: rainbet: terna identica a otra casa
    #   fila descartada: roobet: terna identica a otra casa
    #   fila descartada: betfair exchange: no es casa (promedio, comparador o intercambio)
    #   fila descartada: betmgm: terna identica a otra casa
    #   misma casa, precio distinto entre vistas (se usa la primera): unibet: RU (2.2, 3.75, 2.9) vs CA (2.2, 3.65, 2.88)
    #   fuente: https://www.betexplorer.com/football/belgium/jupiler-pro-league/royale-union-sg-club-brugge/MyoTeEO0/
    dict(id='P12', local='Union Saint-Gilloise', visita='Club Brujas', tipo='club', neutral=False,
         xg=(2.08, 1.04, 2.1, 1.26), xg_n=(7, 7),  # https://footystats.org/clubs/royal-union-saint-gilloise-2572 ; https://footystats.org/clubs/club-brugge-kv-95
         momios=[
             [2.16, 3.75, 2.95, '10bet'],
             [2.17, 3.67, 2.9, '7bet'],
             [2.16, 3.66, 2.9, 'allbritishcasino'],
             [2.15, 3.6, 2.88, 'bet365'],
             [2.1, 3.6, 2.88, 'betfred'],
             [2.15, 3.7, 2.85, 'betuk'],
             [2.2, 3.8, 2.9, 'bwin'],
             [2.12, 3.65, 2.8, 'leovegas'],
             [2.15, 3.6, 2.9, 'midnite'],
             [2.1, 3.6, 2.8, 'paddy power'],
             [2.2, 3.75, 2.9, 'unibet'],
             [2.22, 3.82, 2.99, '1xbet'],
             [2.16, 3.72, 2.88, 'bets.io'],
             [2.2, 3.55, 3, 'betsson'],
             [2.18, 3.65, 2.9, 'cloudbet'],
             [2.19, 3.75, 2.9, 'duelbits'],
             [2.21, 3.8, 2.98, 'megapari'],
             [2.14, 3.75, 2.9, 'stake.com'],
         ]),
    # P13: Liga Portugal Betclic 2026/27, jornada 15. 2026-12-19 18:00 UTC (sáb 19-dic 12:00 CDMX). Complexo Desportivo FC Alverca, Alverca do Ribatejo.
    #   calendario: https://www.ligaportugal.pt/news/29177/calendario-definido-ate-a-18.a-jornada
    #   promedio del comparador (no entra al cálculo): 2.62/3.13/2.69 con 16 casas
    #   segundo lector: confirmado. Referencia DraftKings (publicado por ESPN): 2.7/3.05/2.6 (https://site.api.espn.com/apis/site/v2/sports/soccer/por.1/summary?event=401885366, leído 2026-12-16 00:30 UTC)
    #   particularidad: Sin aplazamiento, sede neutral ni puerta cerrada encontrados. Unica discrepancia: el aviso de boletos del Gil Vicente (14-dic) dice "marcado para domingo, dia 19 de dezembro, pelas 18.00 horas, no Complexo Desportivo FC Alverca"; el 19-dic-2026 es sabado, asi que el dia de la semana esta mal escrito en esa nota (dia 19, hora y [...]
    #   Pinnacle según footballnation.eu (no entra, sin hora de actualización): 2.78/3.16/2.7
    #   filas válidas por lectura: betexplorer Reino Unido 12, betexplorer Canadá 10, oddshistory.io 1
    #   último cambio de precio (betexplorer): 10 de 22 filas en las 24 h previas a la lectura; el más viejo, bets.io, del 13-dic
    #   fila descartada: betvictor: terna identica a otra casa
    #   fila descartada: midnite: terna identica a otra casa
    #   fila descartada: unibet: terna identica a otra casa
    #   fila descartada: betfair: terna identica a otra casa
    #   fila descartada: betfair exchange: no es casa (promedio, comparador o intercambio)
    #   fila descartada: betmgm: terna identica a otra casa
    #   misma casa, precio distinto entre vistas (se usa la primera): unibet: RU (2.6, 3.25, 2.7) vs CA (2.48, 3.15, 2.9)
    #   fuente: https://www.betexplorer.com/football/portugal/liga-portugal/alverca-gil-vicente/GY4hRkvK/
    #   fuente: https://oddshistory.io/match/2026-12-19-alverca-vs-gil-vicente
    dict(id='P13', local='Alverca', visita='Gil Vicente', tipo='club', neutral=False,
         xg=(1.27, 1.39, 1.26, 1.28), xg_n=(7, 6),  # https://footystats.org/clubs/alverca-10708 ; https://footystats.org/clubs/gil-vicente-fc-183
         momios=[
             [2.56, 3.2, 2.74, '10bet'],
             [2.6, 3, 2.63, '7bet'],
             [2.6, 3, 2.62, 'allbritishcasino'],
             [2.55, 3.25, 2.65, 'bet365'],
             [2.55, 3.13, 2.6, 'betano'],
             [2.5, 3.1, 2.63, 'betfred'],
             [2.6, 3.25, 2.7, 'betuk'],
             [2.6, 3.1, 2.63, 'betway'],
             [2.6, 3.1, 2.65, 'bwin'],
             [2.55, 3.2, 2.65, 'leovegas'],
             [2.7, 3.1, 2.63, 'paddy power'],
             [2.62, 3, 2.62, 'william hill'],
             [2.76, 3.26, 2.76, '1xbet'],
             [2.63, 3, 2.63, '888sport'],
             [2.69, 3.05, 2.63, 'bets.io'],
             [2.62, 3, 2.72, 'betsson'],
             [2.65, 3.1, 2.7, 'cloudbet'],
             [2.6, 3.2, 2.7, 'duelbits'],
             [2.7, 3.19, 2.7, 'megapari'],
             [2.62, 3.15, 2.7, 'rainbet'],
             [2.6, 3.15, 2.7, 'roobet'],
             [2.5, 3.2, 2.7, 'stake.com'],
             [2.73, 3.16, 2.75, 'pinnacle'],
         ]),
    # P14: Stoiximan Super League 2026-27 (Grecia), jornada 15. 2026-12-19 15:00 UTC (sáb 19-dic 09:00 CDMX). Panthessaliko Stadio, Volos.
    #   calendario: https://www.volosfc.com/
    #   promedio del comparador (no entra al cálculo): 2.76/3.11/2.48 con 15 casas
    #   segundo lector: confirmado. Referencia 1xBet: 2.79/3.12/2.53 (https://bookmakers.market/football/greece/super-league-1/volos-nfc-vs-levadiakos-2026-12-19/, leído 2026-12-16 00:30 UTC)
    #   Pinnacle según footballnation.eu (no entra, sin hora de actualización): 2.94/3.2/2.51
    #   filas válidas por lectura: betexplorer Reino Unido 10, betexplorer Canadá 7
    #   último cambio de precio (betexplorer): 3 de 17 filas en las 24 h previas a la lectura; el más viejo, bet365, del 13-dic
    #   fila descartada: 888sport: terna identica a otra casa
    #   fila descartada: megapari: terna identica a otra casa
    #   fila descartada: roobet: terna identica a otra casa
    #   fila descartada: betfair exchange: no es casa (promedio, comparador o intercambio)
    #   fila descartada: betmgm: terna identica a otra casa
    #   misma casa, precio distinto entre vistas (se usa la primera): unibet: RU (2.8, 3.1, 2.45) vs CA (2.65, 3.15, 2.63)
    #   fuente: https://www.betexplorer.com/football/greece/super-league/volos-levadiakos/A1mec1NO/
    dict(id='P14', local='Volos', visita='Levadiakos', tipo='club', neutral=False,
         xg=(0.94, 1.49, 0.95, 1.38), xg_n=(6, 7),  # https://footystats.org/clubs/volos-new-football-club-5199 ; https://footystats.org/clubs/levadiakos-fc-1108
         momios=[
             [2.75, 3.1, 2.48, '10bet'],
             [2.83, 3, 2.43, '7bet'],
             [2.83, 3, 2.42, 'allbritishcasino'],
             [2.65, 3.1, 2.5, 'bet365'],
             [2.75, 3, 2.38, 'betfred'],
             [2.75, 3.1, 2.38, 'betway'],
             [2.75, 3.25, 2.45, 'bwin'],
             [2.63, 3, 2.5, 'paddy power'],
             [2.8, 3.1, 2.45, 'unibet'],
             [2.8, 3, 2.45, 'william hill'],
             [2.79, 3.13, 2.53, '1xbet'],
             [2.63, 3, 2.55, 'betfair'],
             [2.86, 3.11, 2.45, 'bets.io'],
             [2.8, 3.2, 2.48, 'betsson'],
             [2.85, 3.1, 2.45, 'cloudbet'],
             [2.7, 3.05, 2.38, 'duelbits'],
             [2.8, 3.15, 2.5, 'rainbet'],
         ]),
]

PESOS_SELECCION = {"mercado": 0.75, "elo": 0.25}
PESOS_CLUB = {"mercado": 0.80, "poisson": 0.20}
GOLES_ELO = 2.81
MIN_XG = 8
TOPE = 1100
