# Base Progol

Bitácora de lo que el modelo propuso contra lo que pasó. Se actualiza con cada auditoría diaria.

## Límite de consumo

Fijado por el usuario el 2026-11-19: como máximo 5% de su cuota de uso por día. El medidor no se puede ver desde la sesión, así que se trabaja en modo ligero por omisión: sin flujos de agentes ni subagentes, pocas búsquedas web (seis en la auditoría diaria) y respuestas cortas. Un trabajo grande, como armar una quiniela con investigación completa, se avisa antes con su costo aproximado y se hace solo si el usuario lo pide.

## Cómo se audita

1. Buscar en la web los marcadores de los partidos ya jugados y guardarlos con fuente en `resultados_<concurso>.json`. Cuenta el marcador a 90 minutos más compensación.
2. Correr `python3 auditoria.py <concurso>`. Calcula Brier y log-loss del modelo final, del mercado, del Elo, del Poisson y del público, cuenta aciertos por boleto y reescribe `historial.csv`.
3. Anotar aquí lo observado.

Cómo leer la tabla de `auditoria.py`:
- `final` es el modelo en todos los partidos jugados; `final*` es el modelo solo en los partidos que tienen mercado. Para comparar contra el mercado se usa `final*` o la línea "Modelo final contra mercado", que es pareada.
- El "acierto del favorito" no cuenta los partidos donde el estimador empata en el máximo (por ejemplo, un partido sin estimación con 1/3 para cada resultado).
- El público solo se califica cuando el porcentaje es el oficial de Lotería Nacional. Si no se publicó, queda vacío en `historial.csv`.
- Los aciertos de cada boleto se cuentan con los ids de la salida, así que sirve igual para Progol (P, R) y para Media Semana (M).
- `python3 pruebas.py` corre las pruebas del modelo, del armado y de la auditoría. Deben pasar antes de cada commit que toque código.

Notas prácticas:
- Una tarea programada puede llegar con horas o días de retraso si la sesión está caída. Pasó el 17-nov: la revisión de las 11:15 llegó el 19, dos días después del cierre. El boleto que vale es el último entregado con margen; una revisión de último minuto es un extra, no una garantía. Al despertar, lo primero es ver si se pasó algún cierre y decirlo.
- Los porcentajes de venta de Media Semana 822 se publicaron el martes a las 12:23, 37 minutos antes del cierre. No se puede contar con ellos para armar el boleto con tiempo. Para leerlos: captura de la página oficial, ampliar los renglones y comprobar que cada uno suma 100.
- Las páginas de resultados de temporada completa de betexplorer son enormes. Para marcadores conviene la nota de resumen de la jornada (UEFA, medios) o una búsqueda por partido.

## Cuándo se cambia un valor del modelo

- Los pesos de la mezcla (hoy 75% mercado y 25% Elo en selecciones; 80% mercado y 20% Poisson en clubes con xG) solo se mueven cuando el historial tiene al menos 60 partidos con ambos estimadores y la mejora en log-loss supera dos errores estándar. `auditoria.py` hace esa prueba sola.
- Una regla nueva entra a "Reglas vigentes" solo si el mismo patrón aparece en al menos tres concursos distintos. Antes de eso vive en "Observaciones".
- Un solo resultado no cambia nada.

## Reglas vigentes

Ninguna estadística todavía.

Decisión de diseño del 2026-11-16: el xG solo entra al Poisson de clubes cuando cada equipo tiene al menos 8 partidos en su corte (casa para el local, visita para el visitante) de la misma liga. Con menos, el partido se queda con el mercado. No sale de resultados; es para no meter al modelo muestras de 2 partidos.

Decisión de diseño aprobada por el usuario el 2026-11-15, a partir de Media Semana 822: si se juegan varios boletos en un concurso, deben diferir en los sencillos más inciertos. Se arma con `boletos.mejor_complemento`, que busca combinaciones que los boletos anteriores no cubren y exige al menos 2 partidos con picks sin traslape. No es una regla sobre probabilidades; es sobre cómo repartir el riesgo entre boletos.

## Observaciones (candidatas, sin confirmar)

| Fecha | Concurso | Observación | Veces vista |
|---|---|---|---|
| 2026-11-14 | 2359 | Amistoso de selecciones en sede neutral (Japón 3-2 Brasil): cayó el favorito del mercado, del Elo y del público. Brasil llegó sin jugadores de Flamengo ni Palmeiras y con cinco debutantes. Pregunta abierta: ¿en amistosos el mercado sobrevalora al favorito con plantel recortado? | 1 |
| 2026-11-15 | 2359 | Los tres boletos de Progol compartían el mismo pick sencillo en 8 de 14 partidos (P3, P4, P7, P8, P9, P10, P11, P13). Cuando fallaron P3, P11 y P13 cayeron los tres a la vez. No es un patrón estadístico sino de diseño: los boletos no estaban diversificados entre sí. Aprobado por el usuario el 15-nov; ver Reglas vigentes. | 1 |
| 2026-11-15 | 2359 | Los picks contra el público del boleto agresivo (P1 local o empate, P5 empate) fallaron los dos: ganaron los que el público prefería. Dos casos no dicen nada sobre la estrategia; se sigue midiendo. | 1 |
| 2026-11-17 | 2359 | Al cierre, en los 19 partidos con mercado, el porcentaje de venta del público tuvo mejor log-loss (0.931) que el mercado (0.973) y que el modelo (0.983). La ventaja pareada del público sobre el mercado es 0.041 ± 0.052: dentro del ruido. Un concurso no basta; si se repite en tres, probar el público como tercer estimador de la mezcla. | 1 |
| 2026-11-19 | 2359 y MS 822 | Los dobles L/V perdieron contra el empate en 3 de 5 partidos distintos (P14 y R5 en el 2359, M4 en Media Semana 822; ganaron P6 y M3). El modelo daba al empate entre 25% y 28% en cada uno, así que se esperaban 1.3. No es señal de que el modelo subestime el empate: en los 26 partidos con estimación hubo 4 empates contra 6.4 ± 2.2 esperados. Por ahora es mala suerte en dónde cayeron; se sigue contando. Actualización 26-nov: en el 2360 los tres dobles L/V entraron y en Media Semana 823 cayó uno de tres (M9, Sp. Lisboa 2-2 Man. United). Total: 4 de 11 perdidos por empate contra 2.9 esperados. Empates en todos los partidos con estimación: 11 contra 12.4 ± 3.0 en 50. Ya se vio en tres concursos, pero los números no muestran que el empate esté subestimado, así que no sube a regla. Actualización 30-nov: en el 2361 cayó uno de tres (P9, Friburgo 2-2 Leipzig). Total: 5 de 14 contra 3.6 esperados; empates en general 15 contra 16.4 ± 3.5 en 66 partidos. Sigue dentro del azar. | 4 |

## Bitácora

### 2026-11-14, concurso 2359, corte 11:15 CDMX (1 de 21 partidos)

- P3 Japón 3-2 Brasil, salió L. El modelo le daba 23.6% a Japón; el favorito era Brasil con 52%.
- Los tres boletos de Progol llevaban V fijo en este partido, así que el máximo posible ya es 13 aciertos.
- Log-loss en ese partido: modelo 1.442, mercado 1.426, Elo 1.493, público 1.598. Con un partido no se concluye nada.
- Pesos: sin cambio (1 partido en el historial, mínimo 60).

### 2026-11-15, concurso 2359, corte 08:00 CDMX (13 de 21 partidos)

Resultados nuevos (12): P1 Querétaro 0-1 Monterrey (V), P2 Red Bulls 1-0 América (L), P5 Irlanda del Norte 1-0 Ucrania (L), P11 Mirassol 0-0 Atlético Mineiro (E), P12 Criciúma 0-1 Novorizontino (V), P13 Sport 3-0 Goiás (L), P14 Cerezo 1-1 Urawa (E), R1 Jamaica 3-2 México (L), R2 Georgia 0-2 Hungría (V), R3 Noruega 3-1 Gales (L), R4 Suecia 3-2 Bosnia (L), R7 Kashima 3-2 Yokohama (L).

Aciertos por boleto, sobre lo jugado:

| Boleto | Progol (8 jugados) | Máximo posible | Revancha (5 jugados) | Máximo posible |
|---|---|---|---|---|
| Conservador | 4 | 10 | 4 | 6 |
| Balanceado | 3 | 9 | 3 | 5 |
| Agresivo | 2 | 8 | 3 | 5 |

Modelo contra mercado (12 partidos con momios): log-loss 1.043 del modelo contra 1.026 del mercado; diferencia -0.012 ± 0.008 a favor del mercado. Brier 0.620 contra 0.609. El público sacó 1.003 de log-loss, mejor que ambos en esta muestra. Con 13 partidos ninguna de estas diferencias es concluyente.

Qué falló:
- P3, P11, P13: sencillos al favorito en los tres boletos; salió otro resultado. En P13 Goiás era favorito del mercado (49%) y perdió 3-0 ante un Sport que no se jugaba nada.
- R1: México era favorito con 64% y perdió 3-2 en Kingston; fallaron los tres boletos de Revancha.
- P14: el empate (25%) quedó fuera incluso del doble L/V del conservador.
- P1 y P5: el agresivo fue contra el público y ganó el favorito del público.

Qué funcionó: el triple en P2 y P12 cubrió dos resultados que no eran el más probable; R3, R4 y R7 salieron con el favorito.

Pesos: sin cambio (6 partidos con mercado y Elo en el historial, mínimo 60).

### 2026-11-16, concurso 2359, corte 07:50 CDMX (19 de 21 partidos)

Resultados nuevos (6): P4 Panamá 2-0 Curazao (L), P6 Chipre 1-4 Montenegro (V), P7 Bélgica 4-1 Italia (L), P8 España 2-3 Inglaterra (V), R5 Letonia 0-0 Armenia (E), R6 Croacia 2-1 Chequia (L). Faltan P9 y P10 (lunes).

| Boleto | Progol (12 jugados) | Máximo posible | Revancha (final, 7) |
|---|---|---|---|
| Conservador | 7 | 9 | 6 |
| Balanceado | 6 | 8 | 4 |
| Agresivo | 5 | 7 | 4 |

Ningún boleto de Progol puede llegar a 10 aciertos, que fue el último nivel premiado en el 2358. La Revancha quedó en 6 de 7 para el conservador; solo cobra si nadie hizo 7 (premios aún no publicados).

Modelo contra mercado (18 partidos): log-loss 1.003 contra 0.991, diferencia -0.007 ± 0.011, dentro del ruido. Público 0.961: sigue por delante de ambos en este concurso. Acierto del favorito: modelo 11 de 19, público 10 de 19.

Qué falló hoy: P8, España era favorita con 60% y perdió en casa; iba sencilla en los tres boletos. R5, el empate (28%) quedó fuera del doble L/V de dos boletos.
Qué funcionó: P4, P6 y P7 con el favorito; R6 Croacia.

Pesos: sin cambio (12 partidos con mercado y Elo, mínimo 60).

### 2026-11-16, revisión del código (sin resultados nuevos)

Dos revisores leyeron `modelo.py`, `boletos.py` y `auditoria.py`, y un segundo agente intentó refutar cada hallazgo. Quedaron seis defectos confirmados, ya corregidos. Ninguno cambiaba un boleto entregado.

| Archivo | Defecto | Efecto |
|---|---|---|
| `auditoria.py` | El renglón `final` incluía a P2 (sin momios, 1/3 parejo) y lo contaba como favorito acertado porque ganó el local | Cifras de la bitácora infladas, ver abajo |
| `auditoria.py` | Buscaba resultados con prefijos fijos P y R | El boleto de Media Semana (M1 a M9) habría salido con 0 aciertos |
| `auditoria.py` | Calificaba como "público" el relleno de 33/33/33 | Habría ensuciado la observación abierta sobre el público |
| `auditoria.py` | Un resultado vacío o mal escrito contaba como victoria local | Latente |
| `boletos.py` | `mejor_complemento` devolvía un boleto que no cumplía la separación mínima cuando no había ninguno válido | Latente (hoy nadie la llama) |
| `modelo.py` | `elo_1x2` se pegaba al borde con más de 558 puntos de diferencia de rating | Latente (el máximo usado es 363) |

Correcciones a cifras ya escritas en esta bitácora, concurso 2359:
- Corte del 16-nov: en los 18 partidos con mercado el modelo tuvo log-loss 0.998 (no 1.003, que era sobre 19) contra 0.991 del mercado. La diferencia pareada, -0.007 ± 0.011, estaba bien. Acierto del favorito: modelo 10 de 18, mercado 11 de 18, público 10 de 19.
- Corte del 15-nov: en los 12 partidos con mercado el modelo tuvo 1.038 (no 1.043, que era sobre 13).
- Las conclusiones no cambian: la diferencia con el mercado sigue dentro del ruido.

Segunda pasada, sobre las propias correcciones: otros dos revisores intentaron romperlas y recalcularon aparte el boleto de Media Semana 822. No hallaron ningún número equivocado ni regresión; `historial.csv` quedó idéntico byte a byte. Sí dejaron nueve hallazgos menores, todos atendidos:
- Cinco eran pruebas que no detectaban lo que decían probar. `pruebas.py` ahora afirma valores concretos (Shin contra un valor resuelto aparte, Elo hasta 600 puntos, aciertos de favorito, Brier a mano, Revancha, auditoría del 2359) y detecta 24 regresiones sembradas a propósito.
- `auditoria.py` avisa cuando un resultado está mal capturado o su clave no es un partido de la salida, en vez de ignorarlo en silencio; un público en ceros se trata como dato faltante; la etiqueta "sin favorito" distingue entre partido sin estimación y empate en el máximo.
- `boletos.py`: la búsqueda ya encuentra boleto cuando los triples obligados no coinciden con los partidos más parejos (antes devolvía None). No afectaba a ningún boleto entregado.

### 2026-11-17, concurso 2359, cierre (21 de 21 partidos)

Resultados nuevos (2): P9 Islas Feroe 1-0 Moldavia (L) y P10 Alemania 5-0 Países Bajos (L), cada uno con dos fuentes y confirmado por un segundo agente. Las 21 letras registradas coinciden con la combinación oficial de Lotería Nacional: Progol V L L L L V L V L L E V L E; Revancha L V L L E L L.

| Boleto | Progol: aciertos (esperados) | Revancha: aciertos (esperados) | ¿Cobró? |
|---|---|---|---|
| Conservador | 9 de 14 (8.9) | 6 de 7 (5.5) | No |
| Balanceado | 8 de 14 (8.7) | 4 de 7 (5.2) | No |
| Agresivo, el recomendado | 7 de 14 (8.5) | 4 de 7 (5.2) | No |

Premios oficiales (mascarilla del 16-nov, por quiniela sencilla):

| Juego | Aciertos | Quinielas ganadoras | Premio |
|---|---|---|---|
| Progol | 14 | 1 | $9,028,361.25 |
| Progol | 13 | 16 | $87,208.87 |
| Progol | 12 | 231 | $5,285.38 |
| Progol | 11 | 1,991 | $613.22 |
| Progol | 10 | 11,306 | $123.41 |
| Revancha | 7 | 3,748 | $859.54 |

Ningún boleto cobró: Progol paga desde 10 aciertos y el mejor hizo 9; Revancha solo paga 7 y el mejor hizo 6. Bolsa garantizada del Progol 2360: 5 millones.

Modelo contra mercado, en los 19 partidos con momios: log-loss 0.983 contra 0.973, diferencia pareada -0.010 ± 0.011; Brier 0.577 contra 0.572. Público en esos mismos 19: 0.931. Elo 0.951 y Poisson 0.923, los dos sobre 14 partidos. Acierto del favorito: modelo 11 de 19, mercado 12 de 19, público 12 de 21.

Calibración del modelo en los 20 partidos con estimación (esperado ± una desviación):
- Ganó el favorito en 12; se esperaban 10.4 ± 2.2.
- Salió el resultado menos probable en 5; se esperaban 4.4 ± 1.8.
- Hubo 3 empates; se esperaban 4.9 ± 1.9.
Nada se sale de lo esperable.

Qué falló:
- P3, P8, P11 y P13 iban en sencillo y con el mismo pick en los tres boletos; fallaron los cuatro. P14 llevaba doble L/V y salió empate.
- El agresivo quedó 1.5 aciertos por debajo de lo esperado: sus dos apuestas contra el público (P1 y P5) fallaron, además de las cinco casillas anteriores.
- En Revancha, México (64%) perdió en Kingston y tumbó a los tres boletos.

Qué dice el propio modelo sobre el perfil: la probabilidad de llegar a 10 aciertos era 37% para el conservador y 28% para el agresivo. El agresivo cambia unos 9 puntos de probabilidad de cobrar algo por una parte mayor de la bolsa de primer lugar. Es el costo conocido del perfil, no un error; queda anotado para decidir con ese número delante.

Pesos: sin cambio (13 partidos con mercado y Elo en el historial, mínimo 60).

### 2026-11-19, Media Semana 822, corte 07:55 CDMX (6 de 9 partidos)

Falla de proceso, antes que nada: la revisión final programada para el martes 17 a las 11:15 no se ejecutó. La sesión no procesó nada entre el martes 17 hacia las 08:00 y el jueves 19 a las 07:44, y el aviso llegó con casi dos días de retraso, así que el usuario no recibió la confirmación prometida antes del cierre de las 13:00. El boleto vigente era el de la relectura del lunes a las 20:00. La auditoría del martes (cierre del 2359) también quedó a medias y se terminó hoy.

Resultados (cada uno con dos fuentes): M1 México 1-0 Jamaica (L; sin tiempo extra, global 3-3 y pasó México por goles de visitante), M3 Dinamarca 2-3 Noruega (V), M4 Polonia 1-1 Suecia (E), M5 Rep. Irlanda 3-0 Kosovo (L), M6 Cruzeiro 2-1 Palmeiras (L), M7 Corinthians 4-0 Botafogo (L). Faltan M2, M8 y M9, que se juegan hoy.

Boleto (1 L, 2 V, 3 LV, 4 LV, 5 L, 6 LEV, 7 L, 8 LEV, 9 LV; $1,080): 5 de 6. Falló M4: llevaba doble L/V y salió el empate, al que el modelo daba 26.2%. Ya no puede hacer 9; el máximo es 8, y 8 solo cobra si nadie hace 9.

Qué falló y por qué:
- La casilla 4 se decidió por un margen que no distingue nada: el boleto elegido tenía 4.11% de probabilidad de 9 aciertos y el segundo, con triple en el 4 y doble L/V en el 6, tenía 4.07%. El segundo va 6 de 6.
- ¿Habría cambiado algo la revisión del martes? Por lo que se puede reconstruir, no en esa casilla. Pinnacle alargó el empate de Polonia-Suecia de 3.71 (lunes 20:10) a 3.95-3.99 (martes entre 11:09 y 12:15), es decir, lo hizo menos probable (de 25.8% a 24.1% sin margen), mientras el empate de Cruzeiro-Palmeiras se quedó en 3.41-3.42. Aplicando ese movimiento a los dos partidos, el mismo boleto sube a 4.19% y la alternativa se queda en 4.07%: el triple seguía en el 6. Fuentes: steamwatch.io (historial de Pinnacle de Polonia-Suecia) y titan007 (historial de Pinnacle de Cruzeiro-Palmeiras), leídas el 19-nov. No se reconstruyeron los otros siete partidos.
- No hubo error de datos ni de cálculo: salió un resultado de 26%.

Estimadores en los 6 partidos: modelo 0.858 y mercado 0.858 de log-loss (diferencia +0.000 ± 0.023); público 0.847. Acumulado de los dos concursos, 25 partidos con mercado y público: público 0.911, mercado 0.945, modelo 0.953. La ventaja del público sobre el mercado es 0.034 ± 0.044 y la del mercado sobre el modelo 0.007 ± 0.010: las dos dentro del ruido. La observación sobre el público se contará como segunda vez cuando cierre el 822.

Público del 822 (oficial, acumulado al 16-nov): el boleto iba contra el público en la casilla 2 (Lyonnes: 34.5% del público contra 48.7% del modelo).

Idea para decidir cuando dos boletos empatan, pendiente de que el usuario la apruebe: si la diferencia en probabilidad de acertar todo es menor que el margen de error y ya hay porcentajes del público, desempatar por el que cubre resultados menos jugados (comparte la bolsa con menos gente). En este concurso el empate del partido 4 lo llevaba 20.2% del público y el del partido 6, 25.5%: el desempate habría elegido el triple en el 4. No se podía aplicar: los porcentajes salieron 37 minutos antes del cierre. Antes de usarla hay que fijar qué diferencia cuenta como empate.

Concursos a la venta: Progol 2360 (hasta el viernes 20-nov a las 21:00, bolsa garantizada de 5 millones). La página oficial de Media Semana sigue mostrando el 822; el 823 no está publicado.

Pesos: sin cambio (17 partidos con mercado y Elo en el historial, mínimo 60).

### 2026-11-20, Media Semana 822, cierre de partidos (9 de 9)

Resultados nuevos (3, dos fuentes cada uno): M2 Arsenal F 0-2 Lyonnes F (V), M8 São Paulo 0-1 Fluminense (V), M9 Orlando 1-3 Cincinnati (V).

Boleto: 8 de 9. El único fallo fue M4 (doble L/V, salió empate). La apuesta contra el público en la casilla 2 (Lyonnes) acertó. Combinación oficial y premios: NO ENCONTRADOS todavía; el 20-nov a las 07:45 la página oficial seguía mostrando el 821. Falta saber si hubo ganadores de 9; si no los hubo, 8 aciertos cobra.

Estimadores en los 9 partidos: modelo 0.895 y mercado 0.892 de log-loss (diferencia -0.003 ± 0.015); público 0.933. En este concurso el público quedó peor que el mercado, al revés que en el 2359, así que la observación sobre el público no se repite y se queda en 1. Acumulado de 28 partidos con mercado: modelo 0.954, mercado 0.947.

Pesos: sin cambio (17 partidos con mercado y Elo, mínimo 60).

### 2026-11-21, cierre oficial de Media Semana 822 y primer partido del 2360

Media Semana 822: la combinación oficial (L V V E L L L V V, mascarilla del 20-nov) coincide con las 9 letras registradas. Hubo 36 quinielas con 9 aciertos, $63,577.70 cada una (dato de Reporte Índigo; el bloque de premios de la mascarilla no salió en la lectura). El boleto hizo 8 y no cobró: Media Semana solo paga el mayor número de aciertos.

Progol 2360 (boleto ligero de $1,080, solo mercado): P1 Juárez 3-3 Atlas (E). Llevaba V sencillo con 49.8%; el empate tenía 25.6%. Ya no puede hacer 14. Faltan 13 partidos.

Pesos: sin cambio.

### 2026-11-22, Progol 2360 con 12 de 14 partidos

Marcadores del viernes y sábado leídos de quinielaganadora.com (una sola fuente, marcador de partido completo; se cotejan con la combinación oficial al cierre). P14 fue final de copa: si hubo tiempo extra, el 0-2 puede no ser el de 90 minutos. Faltan P6 y P12, que se juegan hoy.

El boleto de $1,080 lleva 6 de 12. Fallos: P1, P7 y P13 (puse V, salió E), P5 (puse V, salió L), P10 y P11 (puse L, salió V). Los tres dobles (P2, P3, P4) y el triple de P8 entraron; los seis fallos fueron sencillos. Tope alcanzable: 8, así que ya no llega a 10 y no cobra. El boleto hipotético de $4,860 iría en 7 de 12.

El favorito del mercado ganó 3 de 11 y el log-loss del mercado fue 1.119, peor que tirar al azar (1.099). Es una jornada de 12 partidos y no alcanza para concluir nada: el acumulado del mercado sigue en 0.998 sobre 40 partidos. Este boleto fue solo mercado (modo ligero), así que modelo y mercado son el mismo número y la jornada no aporta a la comparación entre ellos.

Pesos: sin cambio (17 partidos con mercado y Elo, mínimo 60). Sin regla nueva.

### 2026-11-22, diagnóstico del 2360 (lo pidió el usuario)

Tres comprobaciones, ninguna encontró un error que corregir:

1. Entradas. Los momios que usé (betexplorer, 20-nov 13:55) contra el cierre de la misma página (leído hoy) en los cinco partidos de Liga MX ya jugados: Juárez–Atlas 3.67/3.55/1.89 contra 3.64/3.66/1.93; Pachuca–Toluca 2.63/3.84/2.22 contra 2.61/3.88/2.32; Santos–León 2.31/3.59/2.64 contra 2.22/3.55/2.97; Pumas–Monterrey 2.50/3.46/2.50 contra 2.62/3.39/2.56; Tigres–América 3.29/3.51/2.00 contra 3.28/3.65/2.04. Mismo local, mismo favorito, ningún pick cambia. Los otros siete jugados no se cotejaron contra el cierre (habría costado cinco lecturas más). Palmeiras–Flamengo: dos páginas confirman a Flamengo como favorito; la magnitud (54% en mi lectura de 3 casas) queda sin verificar.
2. Armado. Busqué el boleto que maximiza llegar a 10, a 11 y a 12 aciertos en vez de a 14. En el 2360 y en el 2359 sale exactamente el mismo boleto que el entregado. No hay otro objetivo que hubiera dado otra combinación.
3. Azar. Con mis propias probabilidades el boleto esperaba 6.9 aciertos en estos 12 partidos; hizo 6. Quedar en 6 o menos tenía 39% de probabilidad. Log-loss observado 1.119 contra 1.067 esperado, z = 0.71.

Lo que sí explica el resultado es la jornada: el favorito promedió 43.4% (47.8% en el 2359) y con $1,080 la probabilidad de cobrar algo era 24.8% desde antes de jugar. Referencia de premios (2359, oficial): 10 aciertos pagaron $123.41 y 11 pagaron $613.22 por quiniela sencilla.

Rendimiento por peso en el 2360: P(14) por cada $1,000 gastados fue 0.053% con una sencilla de $15, 0.039% con $480, 0.033% con $1,080 y 0.024% con $4,860. Cada doble o triple adicional compra menos probabilidad que el anterior.

Sin cambio de pesos ni de código. Sin regla nueva.

### 2026-11-23, Progol 2360 con los 14 partidos

Entraron los dos que faltaban: P6 Guadalajara 1-0 Cruz Azul (L, lo llevaba sencillo) y P12 Lorient 1-1 Rennes (E, lo llevaba triple). El boleto de $1,080 terminó en 8 de 14 y no cobra (el premio empieza en 10). Los seis fallos fueron sencillos: tres empates (P1, P7, P13) y tres favoritos que perdieron (P5, P10, P11).

Mercado en los 14 partidos: log-loss 1.113, favorito 4 de 13. Acumulado del mercado: 1.002 en 42 partidos. El boleto fue solo mercado, así que no hay comparación modelo contra mercado en este concurso.

Pendiente: la mascarilla oficial del 23-nov no estaba publicada a las 07:45 (404). Falta cotejar combinación y premios, y confirmar P14 a 90 minutos.

Pesos: sin cambio (17 partidos con mercado y Elo, mínimo 60). Sin regla nueva.

### 2026-11-23, boleto de Media Semana 823 (versión ligera)

Lo pidió el usuario con captura de la boleta el 22-nov. Los partidos 1 a 4 venían sin equipos; se llenaron con la tabla final del Apertura 2026 (El Financiero, ESPN y Mediotiempo coinciden): Pachuca–Guadalajara, León–Cruz Azul, Monterrey–América, Toluca–Atlas. No se leyó Lotería Nacional: el número 823 y las fechas vienen de quinielaganadora.com y la hora de cierre quedó sin verificar.

Momios: promedio de betexplorer con 4 casas por partido, una lectura el 23-nov a las 12:05. Solo mercado.

Boleto de $1,080 (2 triples, 3 dobles): 1:LEV 2:LEV 3:LV 4:L 5:L 6:LV 7:V 8:V 9:LV. P(9) = 5.47%, P(8) = 20.6%. Comprobado por fuerza bruta sobre todas las combinaciones válidas.

### 2026-11-23 (22:08), relectura de Media Semana 823

El usuario mandó otra captura de la app con los equipos de los partidos 1 a 4 ya escritos; coinciden con lo deducido de la tabla, mismo local y visitante. Se releyeron los momios (betexplorer, 3 casas en Liga MX y 4 en Champions) y se usó esa lectura en los nueve partidos. El mayor cambio fue Monterrey–América: Monterrey pasó de 38.7% a 41.0% y América de 36.0% a 32.5%.

Boleto con la lectura nueva ($1,080): 1:LEV 2:V 3:LEV 4:L 5:L 6:LV 7:LV 8:V 9:LV, P(9) = 5.22%. El boleto del mediodía, evaluado con los momios nuevos, da 5.12%. Los cuatro mejores boletos quedan entre 5.15% y 5.22%: la diferencia es menor que el error de los momios, así que los dos boletos son equivalentes.

### 2026-11-24, cierre oficial del Progol 2360

Combinación oficial (mascarilla del 23-nov): E L V V L L E L V V V E E V. Coincide con las 14 letras registradas, incluido P14. El boleto quedó en 8 de 14, sin premio.

Premios oficiales: nadie hizo 14; 13 aciertos, 1 quiniela, $1,436,803.20; 12 aciertos, 26 quinielas, $48,353.95; 11 aciertos, 248, $5,069.35; 10 aciertos, 1,740, $825.74. Revancha 7 aciertos: 5,966 quinielas, $595.75. Bolsa garantizada del siguiente concurso: 8.9 millones.

Dato para tener en cuenta: 10 aciertos pagaron $825.74 aquí y $123.41 en el 2359. En la jornada difícil hubo 1,740 quinielas con 10; en la fácil, 11,306. El premio chico depende mucho de qué tan pareja es la jornada (dos concursos; es observación, no regla).

Media Semana 823: sin partidos jugados todavía (el primero es hoy a las 14:00). Pesos: sin cambio.

### 2026-11-25, Media Semana 823: primer resultado

M5 Arsenal 1-1 Dortmund (E; ESPN, NBC Sports y Bundesliga.com coinciden). El boleto llevaba L sencillo con 68%; el empate tenía 19%. Ya no puede hacer 9. Lo mismo le pasa al boleto del mediodía del 23-nov, que también llevaba L.

M6 Feyenoord–Porto: NO ENCONTRADO en las seis lecturas del día (Firecrawl se quedó sin créditos diarios; las búsquedas devolvieron partidos de otros años y la página de UEFA no trae marcador). Se busca mañana.

Nota práctica: Firecrawl respondió sin créditos diarios a las 07:45, aunque esta sesión no lo había usado desde el corte de las 13:24 del día anterior. La causa no la conozco. Si se repite, la auditoría de la mañana necesita otra vía de lectura. Pesos: sin cambio.

### 2026-11-26, Media Semana 823 con 7 de 9 partidos

Marcadores nuevos (quinielaganadora.com, una sola fuente): M3 Monterrey 0-0 América (E), M4 Toluca 2-0 Atlas (L), M6 Feyenoord 0-1 Porto (V), M7 Slavia Praga 0-1 Villarreal (V), M8 Brujas 0-3 Liverpool (V), M9 Sp. Lisboa 2-2 Man. United (E).

El boleto de la relectura (23-nov 22:08) lleva 5 de 7. Fallos: M5 (L sencillo, salió E) y M9 (doble L/V, salió E). M1 va con triple y M2 con Cruz Azul sencillo; lo más que puede hacer es 7. El boleto del mediodía del 23-nov llevaría 4 de 7, porque su doble L/V en M3 perdió con el 0-0 que el triple de la relectura sí cubrió.

Mercado en los 7 partidos: log-loss 0.989, favorito 4 de 7. Acumulado: 1.000 en 49 partidos. Sin comparación modelo contra mercado (boleto solo mercado). Pesos: sin cambio. Sin regla nueva.

### 2026-11-26 (19:40), revisión de calibración (la pidió el usuario)

Pregunta: si las predicciones empeoran conforme avanza el trabajo. Medido con las probabilidades propias de cada concurso:

| Concurso | Modo | Aciertos del boleto | Esperados | Log-loss observado / esperado |
|---|---|---|---|---|
| 2359 (conservador) | completo | 9 de 14 | 8.9 | 0.956 / 0.994 |
| MS 822 | completo | 8 de 9 | 6.6 | 0.895 / 1.011 |
| 2360 | ligero | 8 de 14 | 8.4 | 1.113 / 1.069 |
| MS 823 (7 jugados) | ligero | 5 de 7 | 5.2 | 0.989 / 0.992 |

Total en 50 partidos: log-loss 0.994 contra 1.018 esperado (z = -0.45); el favorito ganó 24 de 49 contra 24.1 esperados. No hay deterioro: cada boleto hizo lo que sus probabilidades anunciaban. El único resultado fuera de lo normal fue el 8 de 9 de Media Semana 822, que estuvo por encima (percentil 96).

Lo que sí cambió desde el 19-nov es que cada boleto lleva menos trabajo (modo ligero: solo mercado, promedio de 3 o 4 casas, sin porcentajes del público). Ningún peso se ha movido desde el inicio porque la muestra no lo permite (17 partidos con mercado y Elo, mínimo 60).

### 2026-11-27, Media Semana 823 con los 9 partidos

M1 Pachuca 2-1 Guadalajara (L, iba con triple) y M2 León 0-4 Cruz Azul (V, iba sencillo). Telemundo, Claro Sports y Milenio coinciden. El boleto de la relectura terminó en 7 de 9; fallos M5 y M9, los dos por empate. El del mediodía del 23-nov habría hecho 6.

Pendiente: combinación oficial y premios. La mascarilla del 27-nov no se pudo leer a las 07:50 (Firecrawl sin créditos, el otro lector la devolvió vacía). Media Semana solo paga al mayor número de aciertos; sin el dato oficial no se sabe si 7 alcanzó.

Mercado en los 9 partidos: log-loss 0.974, favorito 5 de 9. Sin comparación modelo contra mercado (boleto solo mercado). Pesos: sin cambio. Sin regla nueva.

### 2026-11-27, boleto del Progol 2361 (modo completo)

El usuario mandó la captura de la boleta a las 19:03 y activó los flujos de agentes para este boleto. La auditoría diaria sigue en modo ligero mientras no diga otra cosa.

Oficial (mascarilla de Lotería Nacional del 22-nov y su cuenta de Facebook): concurso 2361, venta hasta el viernes 27 a las 21:00, sencilla $15, bolsa 8.9 millones. La lista coincide con la captura en los 14 partidos. Los porcentajes de venta del público están publicados como imagen y no se pudieron leer.

Momios: una fila por casa, leídos entre las 19:10 y las 19:16; entre 9 y 14 casas válidas en doce partidos, 5 en La Paz–Morelia y 3 en México Femenil–Haití Femenil. Un segundo agente releyó las filas y confirmó local y horario con otra fuente en los 14: sin diferencias. Se quitaron tres filas de Fulham–Bournemouth y tres de Arsenal–Man. City porque venían de una página con sello de las 16:50.

xG (footystats) con muestra suficiente solo en cuatro partidos: P1, P2, P13 y P14. En las ligas europeas van 5 a 7 partidos por lado y el Poisson no entra.

Boleto de $1,080 (2 triples, 3 dobles): 1:L 2:V 3:L 4:L 5:LEV 6:LEV 7:L 8:L 9:LV 10:LV 11:L 12:L 13:L 14:LV. P(14) = 0.060%, P(10 o más) = 31.2%, aciertos esperados 8.69. Con solo mercado sale el mismo boleto.

Nota práctica: esta máquina deja correr 2 agentes a la vez por flujo (4 procesadores). Para llegar al cierre se repartió el trabajo en cinco flujos simultáneos; todo quedó listo en 15 minutos. Consumo de los agentes: unos 4.6 millones de tokens.

### 2026-11-28, cierre oficial de Media Semana 823

Combinación oficial (mascarilla del 27-nov): L V E L E V V V E. Coincide con las 9 letras registradas. Hubo 53 quinielas con 9 aciertos, $49,721.46 cada una. El boleto hizo 7 y no cobró.

Progol 2361: ningún partido jugado todavía; el primero es hoy a las 11:30.

Nota práctica: con Firecrawl sin créditos, la mascarilla oficial en PDF sí se deja leer con TinyFish fetch_content sobre loterianacional.gob.mx (sin "www"). El texto sale sin maquetación; la fila de premios se reconoce multiplicando ganadores por premio contra el total.

Pesos: sin cambio.

### 2026-11-29, Progol 2361 con 5 de 14 partidos

Marcadores del sábado: P1 América 0-2 Monterrey (V), P2 Atlas 2-2 Toluca (E), P3 La Paz 3-1 Morelia (L), P4 México Femenil 4-2 Haití Femenil (L, confirmado en ESPN: sin tiempo extra) y P14 Charlotte 2-1 Chicago (L). Los otros cuatro vienen de quinielaganadora.com, una sola fuente.

El boleto lleva 3 de 5. Fallos: P1 (América sencillo con 44%, ganó Monterrey, que tenía 27%) y P2 (Toluca sencillo con 42%, empataron, 25%). Lo más que puede hacer es 12. Faltan los nueve del domingo.

Modelo contra mercado en estos 5: +0.008 ± 0.004 de log-loss a favor del modelo; es muy poca muestra: solo P1, P2 y P14 llevan Poisson; en P3 y P4 el modelo es el mercado. Acumulado: modelo 0.987 y mercado 0.992. Pesos: sin cambio (mínimo 60 partidos con los dos estimadores).

### 2026-11-30, Progol 2361 con los 14 partidos

Marcadores del domingo (quinielaganadora.com, una sola fuente; jornadas de liga): P5 Celta 1-2 Villarreal (V), P6 Fulham 1-2 Bournemouth (V), P7 Arsenal 2-2 Man. City (E), P8 Como 3-0 Juventus (L), P9 Friburgo 2-2 Leipzig (E), P10 Toulouse 3-2 Rennes (L), P11 Lyon 1-3 Mónaco (V), P12 Feyenoord 1-1 Ajax (E), P13 Mirassol 3-0 Paranaense (L).

El boleto terminó en 8 de 14 y no cobra. Esperaba 8.69; quedar en 8 o menos tenía 45% de probabilidad. Fallos: P1 y P11 (el favorito perdió), P2, P7 y P12 (sencillos que salieron empate) y P9 (doble L/V que salió empate). Los dos triples y dos de los tres dobles entraron.

Modelo contra mercado en los 14: +0.0025 ± 0.0017 de log-loss a favor del modelo (solo cuatro partidos llevan Poisson). Acumulado: modelo 1.000 y mercado 1.004 en 65 partidos; el favorito del mercado ganó 7 de 14 aquí y 32 de 64 en total. Pesos: sin cambio (17 partidos con mercado y Elo, mínimo 60). Sin regla nueva.

Pendiente: combinación oficial y premios. La mascarilla del 30-nov no estaba publicada a las 07:47 y la del 29-nov no trae el concurso 2361.

### 2026-11-30, boleto de Media Semana 824 (modo completo)

El usuario mandó la captura de la boleta a las 16:55; los flujos de agentes siguen activados.

Oficial (mascarilla del 26-nov, imagen "Quiniela de la Semana" y portada de Lotería Nacional): concurso 824, venta hasta el martes 1-dic a las 21:00, sencilla $15, juegos del 2 y 3 de diciembre. La lista coincide con la captura en los 9 partidos. Bolsa: no encontrada. Esta vez sí se leyeron los porcentajes de venta del público (imagen oficial, "acumulados al domingo 29 de noviembre"; cada fila suma 100).

Momios: una fila por casa, leídos a las 16:58; entre 12 y 14 casas válidas por partido. El segundo lector confirmó local, horario y competencia en los 9. En M3 a M9 releyó las filas en su página y coinciden. En M1 y M2 no pudo abrir la misma página: comparó contra otras fuentes, coincidieron 3 de 8 y el resto eran fotos de la mañana; encontró además Pinnacle para M2 (2.04/3.79/3.40), coherente con las 13 casas leídas. M8 y M9 son de copa alemana: mercado a 90 minutos.

xG: footystats, la fuente de siempre; entra solo en M1 y M2 (9 y 10 partidos por lado). El agente propuso statz.ai con solo la fase regular; no se usó para no mezclar modelos de xG entre concursos. Queda anotado como contraste en concurso_ms824.py.

Boleto de $1,080 (2 triples, 3 dobles): 1:LEV 2:LV 3:V 4:L 5:L 6:LEV 7:LV 8:L 9:LV. P(9) = 4.88%, P(8) = 19.3%. Con solo mercado sale el mismo. El segundo mejor (doble en M8 en lugar de M9) da 4.85%: empate técnico; se entrega el primero y no se cambia por diferencias de ese tamaño.

Contra el público: el boleto cubre combinaciones que juntan 7.7% de lo que marca el público, contra 4.9% de probabilidad propia. El público carga más que el mercado a Real Madrid (79% contra 67%), Dortmund (61% contra 49%) y Leverkusen (57% contra 49%).

Código: la estimación por partido pasó a estimacion.py, con una prueba que la amarra a lo guardado del 2361. Consumo de los agentes: unos 2.6 millones de tokens.

### 2026-12-01, cierre oficial del Progol 2361

Combinación oficial (mascarilla del 30-nov): V E L L V V E L E L V E L L. Coincide con las 14 letras registradas. El boleto quedó en 8 de 14, sin premio.

Premios oficiales: 14 aciertos, 2 quinielas, $4,475,409.37; 13 aciertos, 20, $71,372.94; 12 aciertos, 138, $9,050.91; 11 aciertos, 1,078, $1,158.65; 10 aciertos, 6,360, $224.44. Revancha 7 aciertos: 269 quinielas, $12,836.48. Bolsa garantizada del siguiente: 5 millones.

Referencia para lo que paga cada jornada con 10 aciertos: $123.41 en el 2359, $825.74 en el 2360 y $224.44 en el 2361.

Media Semana 824: sin partidos jugados (empiezan el miércoles 2). Progol 2362 ya está a la venta hasta el viernes 4 a las 21:00. Pesos: sin cambio.

### 2026-12-03, Media Semana 824 con 8 de 9 partidos

Marcadores del miércoles: M2 Toluca 2-1 Cruz Azul (L), M3 R. Sociedad 0-4 Real Madrid (V), M4 Barcelona 2-1 Atl. Madrid (L), M5 Aston Villa 2-1 Everton (L), M6 Bournemouth 0-0 Brighton (E), M7 Newcastle 2-1 Man. United (L), M8 Leverkusen 3-3 Leipzig a los 90 minutos (E; Leipzig ganó 4-5 en tiempo extra) y M9 Frankfurt 5-2 Dortmund (L). M8 y M9 confirmados en ESPN con los minutos de los goles; el resto, de quinielaganadora.com.

El boleto lleva 7 de 8. Único fallo: M8, Leverkusen sencillo con 49%; el empate tenía 23%. M1 va con triple, así que termina en 8 de 9 y ya no puede hacer 9.

Estimadores en los 8: modelo 0.901 y mercado 0.899 de log-loss (diferencia -0.001 ± 0.001); público 0.951. El público volvió a quedar peor que el mercado, como en el 822; la observación del 2359 sigue en 1. Acumulado: modelo 0.989 y mercado 0.992 en 73 partidos.

Nota práctica: en partidos de copa, quinielaganadora.com mostró el marcador a 90 minutos (3-3) y no el final (4-5); aun así conviene confirmar con los minutos de los goles.

Pesos: sin cambio. Sin regla nueva.

### 2026-12-04, Media Semana 824 con los 9 partidos

M1 Monterrey 0-0 Guadalajara (E, iba con triple; quinielaganadora.com). El boleto terminó en 8 de 9. Único fallo: M8, Leverkusen sencillo con 49%, que iba 3-3 a los 90 minutos. Esperaba 6.6 aciertos; llegar a 8 o más tenía 24% de probabilidad.

Estimadores en los 9: modelo 0.943 y mercado 0.941 de log-loss (diferencia -0.002 ± 0.001); público 0.993. Acumulado: modelo 0.993 y mercado 0.996 en 74 partidos; público 0.952 en 39. Empates: 18 contra 18.5 ± 3.7 esperados en 75 partidos.

Pendiente: combinación oficial y premios. La mascarilla del 4-dic no estaba publicada a las 07:47 y la del 3-dic no trae el 824. Media Semana solo paga al mayor número de aciertos; sin el dato oficial no se sabe si 8 alcanzó.

A la venta: Progol 2362 hasta hoy viernes a las 21:00 y Media Semana 825 hasta el martes 8 a las 13:00. Pesos: sin cambio. Sin regla nueva.

### 2026-12-04, boleto del Progol 2362 (modo completo)

El usuario mandó la captura de la boleta a las 18:12; venta hasta hoy a las 21:00.

Oficial (mascarilla del 30-nov, imagen "Quiniela de la semana" e imagen de porcentajes): concurso 2362, sencilla $15, bolsa garantizada 5 millones, juegos del 5 al 7 de diciembre. La lista coincide con la captura en los 14 partidos. Porcentajes del público leídos de la imagen oficial ("acumulados al martes 1-dic"; cada fila suma 100). La fuente oficial solo dice "EVERTON" en el 14; que sea el de Viña del Mar se deduce del rival y lo confirman las casas y ESPN.

Momios: una fila por casa, leídos entre las 18:16 y las 18:20; entre 11 y 14 casas válidas por partido. El segundo lector confirmó local, horario y competencia en los 14. Correcciones: en P7 y P8 se quitaron BetVictor y Betano porque otra fuente (oddsforge) les daba otro precio; en P14 se agregó Pinnacle (2.65/3.74/2.45), que encontró el segundo lector. En P5 a P8 y P14 el segundo lector no pudo releer la vista británica de betexplorer (Firecrawl sin créditos) y dejó "dudoso"; Pinnacle sí quedó confirmado en todos.

xG (footystats): entra en P1, P2, P12 y P14. En P2 el Poisson da 46% a Cruz Azul y el mercado 65%: Toluca ganó la ida 2-1 y Cruz Azul está obligado a ganar, algo que el xG de la temporada no ve y el mercado sí. La mezcla deja 61%. El boleto es el mismo con o sin Poisson.

Boleto de $1,080 (2 triples, 3 dobles): 1:L 2:L 3:L 4:LEV 5:V 6:V 7:LEV 8:L 9:L 10:V 11:LV 12:LV 13:L 14:LV. P(14) = 0.059%, P(10 o más) = 29.9%, aciertos esperados 8.61.

Contra el público: el boleto cubre combinaciones que juntan 0.058% de lo que marca el público, contra 0.059% de probabilidad propia; de los cinco mejores boletos es el menos compartido. Va contra el público en P8 (Venezia; el público prefiere Sassuolo) y P13 (Akhmat; el público prefiere Lokomotiv).

Consumo de los agentes: unos 4.6 millones de tokens.

### 2026-12-05, cierre oficial de Media Semana 824

Combinación oficial (mascarilla del 4-dic): E L V L L E L E L. Coincide con las 9 letras registradas. Hubo 71 quinielas con 9 aciertos, $43,692.67 cada una. El boleto hizo 8 y no cobró.

Ganadores con 9 en Media Semana: 36 en el 822, 53 en el 823 y 71 en el 824. Con tantos 9, hacer 8 no alcanza; un boleto solo cobra si acierta los 9.

Progol 2362: ningún partido terminado a las 07:45. Pesos: sin cambio.

### 2026-12-06, Progol 2362 a mitad de fin de semana

Van 10 de 14 partidos (quinielaganadora, cotejado con el marcador de ESPN del 5-dic; P7 solo con quinielaganadora, P13 solo con ESPN porque quinielaganadora no lo traía). El boleto lleva 6 de 10; con las probabilidades del boleto se esperaban 5.94 en esos 10. Fallos: P5 (Chelsea 3-0 Liverpool, puse V), P6 (Brentford 1-1 City, puse V), P9 (Estrasburgo 0-2 Lorient, puse L) y P13 (Akhmat 2-2 Lokomotiv, puse L).

En quinielaganadora el renglón 8 decía "Juventus 2-1 Sassuolo". La boleta dice Venezia–Sassuolo y ese partido se juega el lunes 7-dic, así que no se registró nada en P8.

Modelo contra mercado en estos 10: −0.0096 ± 0.0067 de log-loss (el mercado solo, un poco mejor). Acumulado: final 0.998 en 86 partidos, mercado 0.999 en 84. Pesos: sin cambio (Elo con mercado: 17 partidos de 60).

Pendientes: P1, P4 y P12 hoy; P8 el lunes.

### 2026-12-07, Progol 2362 con 13 de 14

Domingo (quinielaganadora y marcador de ESPN del 6-dic, coinciden): P1 Guadalajara 1-1 Monterrey (E), P4 Getafe 0-3 Valencia (V), P12 Charlotte 3-1 Cincinnati (L, decidido en 90 minutos). ESPN confirma también P7 Génova 2-2 Torino.

El boleto lleva 8 de 13; con sus probabilidades se esperaban 8.17 en esos 13. Fallos: P1 (puse L), P5, P6, P9 y P13. Cuatro empates en 13 partidos (P1, P6, P7, P13); el boleto solo cubría el empate en los triples (P4 y P7).

quinielaganadora sigue mostrando "Juventus 2-1 Sassuolo" en el renglón 8, pero ESPN del 6-dic da Juventus 4-0 Udinese. Ese renglón está mal en esa página; P8 (Venezia–Sassuolo) se juega hoy lunes a las 11:30 CDMX.

Modelo contra mercado en 13: −0.0082 ± 0.0051 de log-loss (mercado solo, ligeramente mejor; menos de dos errores estándar). Acumulado: final 1.002 en 89, mercado 1.004 en 87. Pesos: sin cambio (Elo con mercado: 17 de 60).

### 2026-12-08, cierre oficial de Progol 2362

P8 Venezia 2-1 Sassuolo (L, ESPN Serie A del 7-dic). Combinación oficial (mascarilla del 7-dic): E L L V L E E L V V V L E V; coincide con las 14 letras registradas. Premios: 1 quiniela con 14 ($5,000,000, la bolsa garantizada), 13 con 13 ($102,284.86), 137 con 12 ($8,492.62), 1,207 con 11 ($963.95), 6,454 con 10 ($206.02). Revancha: 94 con 7, $34,972.71.

El boleto hizo 9 de 14 (esperados 8.61) y no cobró; el último premio pedía 10. Fallos: P1 (L, salió E), P5 (V, salió L), P6 (V, salió E), P9 (L, salió V) y P13 (L, salió E). Tres de los cinco fallos fueron empates en partidos jugados como sencillos.

Modelo contra mercado en los 14: −0.0076 ± 0.0048 de log-loss (el mercado solo un poco mejor, sin llegar a dos errores estándar). Acumulado: final 1.000 en 90 partidos, mercado 1.002 en 88. Pesos: sin cambio (Elo con mercado: 17 de 60).

quinielaganadora tuvo mal el renglón 8 todo el fin de semana ("Juventus 2-1 Sassuolo"). Primera vez que se ve; queda como nota, no como regla.

Siguiente: Progol 2363 a la venta del 7 al 11-dic (hasta 21:00), partidos del 12 y 13-dic, bolsa garantizada de 5 millones.

### 2026-12-10, Progol 2363 y motor cuantitativo

Pedido del usuario: aplicar el master prompt solo a Progol, con tope de 10%. Quedó en `cuant.py`, `pruebas_cuant.py` (21 pruebas), `experimentos.py`, `matriz.py` (828 registros), `MASTER_PLAN.md` y `REPORTE_CUANTITATIVO.md`.

Lo que dijo la validación walk-forward con los 90 partidos:
- Ningún calibrador mejora fuera de muestra. Temperatura: +0.003 de log-loss, sin significancia. Los otros siete empeoran entre 0.04 y 0.17.
- El conformal LAC cubre lo prometido: 92% contra 90% y 78% contra 80%, en 60 partidos.
- Los cinco métodos para quitar el margen quedan a milésimas de Shin. Se sigue con Shin.
- Elegir el peso mercado/público con la muestra da PBO de 70%. Se mantienen los pesos fijos.
- Los aciertos de los boletos jugados no se apartan de lo esperado con partidos independientes (χ² p 0.80).

Lista del 2363 confirmada con la captura de la app. La imagen oficial "Quiniela de la semana" no se pudo leer como texto. Momios: promedio de betexplorer por partido, una fila, leídos el 10-dic por la tarde. P11 (final del Clausura argentino, sede neutral) se tomó de Betano vía lapaginamillonaria. No hubo xG, Elo ni porcentajes del público, así que el estimado es el mercado.

Concurso muy parejo: ningún resultado pasa de 47.3%.

Boleto ($1,080, 3 dobles y 2 triples): 1:L 2:LEV 3:V 4:V 5:V 6:LV 7:V 8:L 9:LEV 10:L 11:L 12:L 13:LV 14:LV. P(14) = 0.024% exacta, confirmada con 10^7 simulaciones. P(≥10) = 21%. Aciertos esperados: 8.15.

El valor esperado con premios históricos no se reporta como dato. El premio es pari-mutuel y baja cuando ganan los favoritos.

Siguiente: resultados del 12 y 13-dic.

### 2026-12-13, Progol 2363 a mitad de fin de semana

Resultados, corte 07:50 CDMX:
- P2: Levante 3-3 Alavés (E).
- P4: Fulham 0-2 Brentford (V).
- P6: Lecce 0-1 Sassuolo (V).
- P14: Beveren 3-0 Cercle Brugge (L).
- P11: River 0-0 Rosario Central (E). Fue 0-0 en 90 y en 120 minutos y River ganó 4-2 en penales; en Progol cuenta el empate. Fuentes: ligaprofesional.ar y AP.

Los primeros cuatro salen de las páginas de resultados de betexplorer.

P7 Lazio–Roma: NO ENCONTRADO; todavía no aparecía en betexplorer.

Boleto: 4 de 5 jugados. Falló P11: puse L y salió E, en una final a partido único.

Modelo contra mercado: idénticos, porque en este concurso el estimado es el mercado.

Corrección: P5 Sunderland–Nottingham se juega el 13-dic, no el 12. La fila del listado venía sin hora y supuse que era la del renglón anterior; la página del partido dice 13-dic. También se agregaron a `salida_2363.json` las llaves que espera `auditoria.py` (revancha vacía, público marcado como no encontrado). El boleto no cambia.

### 2026-12-14, Progol 2363 cerrado en cancha

Resultados del domingo, corte 07:55 CDMX, de la página de resultados por día de betexplorer (13-dic):
- P3: Coruña 1-1 Athletic (E).
- P5: Sunderland 2-2 Nottingham (E).
- P7: Lazio 2-1 Roma (L).
- P8: Napoli 1-1 Milan (E).
- P9: Lorient 2-0 Lille (L).
- P10: Lyon 1-2 Marsella (V).
- P12: Casa Pia 0-1 Nacional (V).
- P13: PAOK 1-2 Panathinaikos (V).
- P1: Chivas 1-0 Cruz Azul a 90 minutos (L). Hubo alargue 1-1 y Cruz Azul ganó 5-4 en penales. Betexplorer pone de titular "2:2 AfP", que no cuadra con nada. Sus parciales (0:0, 1:0, 1:1, 4:5) sí coinciden con la crónica minuto a minuto de TUDN (goles al 50, 93 y 107), y son los que uso.

Combinación en cancha: L E E V E V L E L V E V V L.

Fuente oficial: NO ENCONTRADO. El PDF de resultados del 14-dic no respondió a las 07:55. Queda pendiente cotejar la combinación y los premios.

Boleto: 7 de 14, sin premio (el mínimo es 10). Fallaron P3, P5, P8 y P11, donde salió empate sin tenerlo cubierto, además de P7, P10 y P12.

Modelo contra mercado: idénticos (Brier 0.689, log-loss 1.126), los dos peores que el azar (0.667, 1.099). El favorito del mercado acertó 4 de 14.

Qué falló: hubo 5 empates en 14 (36%). La tasa histórica de la base es 24.6%. Solo P2, que iba con triple, tenía el empate cubierto. Lo anoto como observación de un concurso, no como regla.

En el acumulado, el final lleva log-loss 1.017 en 104 partidos y el mercado 1.019 en 102. Los pesos no cambian: auditoria.py marca 17 de 60.

Nota de entorno: el contenedor nuevo no traía scipy. Lo instalé con pip para que `pruebas.py` cargue `cuant.py`; pasan 30 de 30.

### 2026-12-15, Progol 2363 cotejado con la fuente oficial

Leí el PDF de resultados del 14-dic de Lotería Nacional a las 07:46 CDMX.

La combinación oficial, L E E V E V L E L V E V V L, coincide en los 14 partidos con la registrada en cancha. Esto incluye P1 (Chivas 1-0 a 90 minutos) y P11 (0-0 con penales), que eran los dos casos con alargue.

Premios Progol:

| Aciertos | Quinielas | Premio por quiniela |
|---|---|---|
| 14 | sin ganador | — |
| 13 | 1 | $1,260,751.20 |
| 12 | 30 | $36,771.91 |
| 11 | 368 | $2,997.71 |
| 10 | 2,200 | $573.05 |

Las cifras cuadran con los totales del PDF: 2,599 ganadores y $4,727,775.78.

Revancha: L V V E V L L, con 2,364 ganadores de 7 a $1,338.48. No se jugó.

La bolsa garantizada del siguiente concurso es de 7.9 millones.

El boleto se queda en 7 de 14, sin premio. No cambia nada del modelo ni de los pesos (17 de 60).

### 2026-12-15 (18:45), boleto del Progol 2364 (modo completo)

El usuario mandó la captura de la app: bolsa de $7,900,000 y 14 partidos.

Oficial (imagen "Quiniela de la semana", leída a las 18:18): concurso 2364, a la venta del lunes 14 al viernes 18 de diciembre hasta las 21:00, juegos del 19 al 21, sencilla $15. La lista coincide con la captura en los 14 partidos, orden y local. La bolsa de 7.9 millones viene del PDF de resultados del 14-dic. Porcentajes del público: NO ENCONTRADO; a las 18:18 la imagen oficial seguía siendo la del 2363.

Momios: una fila por casa. Betexplorer enseña casas distintas según el país desde el que se consulta, así que se leyó la tabla de cada partido desde Reino Unido, Canadá y Estados Unidos (18:20 a 18:23). A eso se suma el precio vigente de Pinnacle según oddshistory.io, un rastreador con la hora de cada movimiento (18:36 a 18:38), en 11 partidos; para P11, P12 y P14 no está en ese sitio. Quedan entre 17 y 25 casas válidas por partido. Pinnacle mueve el consenso menos de 0.05 puntos en los 11 partidos donde está: las dos lecturas dicen lo mismo.

Fuentes que se contradicen: la tabla de footballnation.eu también trae una columna de Pinnacle, pero no tiene hora de actualización y difiere de oddshistory.io en 9 de 11 partidos. En Roma-Juventus da 1.99/3.55/4.04 contra 1.909/3.63/4.31; la línea de tiempo del rastreador muestra que el precio se movió hacia Roma el 15-dic. Se usa oddshistory.io; footballnation.eu queda anotado en cada partido y no entra al cálculo.

Segundo lector (cuatro agentes, uno por grupo de ligas): los 14 confirmados en local, fecha, hora y estadio contra calendarios oficiales. Dos notas: P4 se movió del sábado 19 al domingo 20 porque Everton juega la EFL Cup el jueves 17 (comunicado de la Premier del 4-nov); en P13 un aviso del Gil Vicente escribe "domingo 19" y el 19 es sábado, vale el calendario de la Liga Portugal. Los horarios coinciden además en betexplorer, en footballnation.eu y, para los 11 partidos que tiene, en oddshistory.io.

xG (footystats): solo LaLiga llega a 8 partidos por lado, así que el Poisson entra en P1, P2 y P3. En P1 da 38/27/35 contra 44/28/27 del mercado y en P2 da 38/27/34 contra 31/26/42; con peso de 20% la mezcla se mueve hasta 1.6 puntos. En P3 coincide con el mercado.

Boleto de $1,080 (2 triples, 3 dobles): 1:L 2:LV 3:L 4:L 5:LV 6:L 7:L 8:LV 9:L 10:V 11:V 12:L 13:LEV 14:LEV. P(14) = 0.038%, P(10 o más) = 25.3%, aciertos esperados 8.38. Ningún favorito llega a 55%. Con el mercado solo, el tercer doble va en P9 (Leipzig-Dortmund) en vez de P2; la diferencia de P(14) entre los dos boletos es de 0.0004 puntos, un empate práctico.

Cambios de base hechos en esta sesión:

- `experimentos.py` tenía el orden de los concursos escrito a mano y dejó de cargar cuando la auditoría del 14-dic agregó el 2363 a `historial.csv`. Ahora el orden sale de la fecha del primer partido en cada `resultados_<n>.json`. Hay una prueba que lo cubre.
- `correr.py <n>` es el corredor único: lee el formato ligero y el completo, calibra solo con concursos anteriores al que corre y toma los premios de los Progol ya cerrados. Reproduce `salida_2363.json` cifra por cifra.
- Público del 2363: se leyó de la imagen oficial antes de que la reemplacen (captura ampliada, las 14 filas suman 100.00) y quedó en `concurso_2363.py`. No entró al boleto de ese concurso. En esos 14 partidos el público tuvo log-loss 1.195 contra 1.126 del mercado; acumulado, 1.032 en 67 partidos contra 1.019 del mercado en 102.
- `REPORTE_CUANTITATIVO.md` regenerado con ocho concursos. Ningún calibrador pasa la validación y los pesos no cambian.

Observación de un solo concurso, no regla: un comparador sin hora de actualización puede traer precios de hace horas aunque nombre a la casa.

Consumo de los agentes: unos 1.4 millones de tokens (6 agentes).

### 2026-12-20, Progol 2364 a mitad de fin de semana

Resultados, corte 07:50 CDMX (8 de 14):
- P1: Valencia 0-2 Espanyol (V).
- P2: Osasuna 1-3 Villarreal (V).
- P5: Milan 1-1 Como (E).
- P6: Roma 0-3 Juventus (V).
- P7: Fiorentina 1-3 Bologna (V).
- P9: RB Leipzig 2-0 Dortmund (L).
- P13: Alverca 0-1 Gil Vicente (V).
- P14: Volos 2-2 Levadiakos (E).

Todos salen de la página de resultados por día de betexplorer, leída el 20-dic a las 07:47 CDMX. Cruce con segunda fuente en P1 (Mundo Deportivo), P5 y P6 (RaiNews) y P2 (resumen de jornada en redes, de menor calidad). P7, P9, P13 y P14 quedan con una sola fuente hasta el cotejo oficial.

Boleto: 4 de 8 jugados. Fallaron P1, P6 y P7 (sencillos al local, ganó la visita) y P5 (doble LV, salió empate). Con cuatro fallos el máximo posible ya es 10 de 14.

Modelo contra mercado: log-loss 1.160 contra 1.162, diferencia de +0.002 ± 0.009, o sea nada. Los dos quedaron peor que tirar al azar (1.099) en estos ocho: un solo triunfo local, cinco visitas y dos empates, y el favorito acertó 2 de 8. El Poisson entró en P1 y P2 y ahí le fue un poco mejor que al mercado (1.054 contra 1.077); con dos partidos no dice nada.

Qué falló: nada del proceso que se pueda señalar todavía; fue una tanda de visitantes contra favoritos locales de 43% a 51%. Queda como observación de un concurso, no como regla. Pesos sin cambio (17 de 60 partidos para revisarlos).

### 2026-12-21, Progol 2364 con 13 de 14 jugados

Resultados nuevos, corte 07:50 CDMX:
- P4: Nottingham Forest 2-1 Everton (L).
- P8: Atalanta 2-2 Napoli (E).
- P10: Union Berlin 1-5 Hoffenheim (V).
- P11: Standard Lieja 0-2 Anderlecht (V).
- P12: Union SG 2-2 Club Brujas (E).

Salen de la página de resultados por día de betexplorer, leída el 21-dic a las 07:46 CDMX. Cruce con prensa en P8 (Gazzetta) y con publicaciones en redes, de menor calidad, en P11 y P12. P4 y P10 quedan con una sola fuente hasta el cotejo oficial. Falta P3 (Athletic–Betis, hoy a las 14:00 CDMX).

Boleto: 7 de 13. Fallos nuevos: P8 (doble LV, salió empate) y P12 (sencillo L, salió empate). Con P3 pendiente termina en 7 u 8, dentro del intervalo de 90% que se dio antes del cierre (6 a 11) y abajo del esperado (8.4).

Modelo contra mercado en 13 partidos: log-loss 1.098 contra 1.100, diferencia de +0.001 ± 0.006. Los dos quedaron al nivel del azar (1.099). El favorito acertó 5 de 13.

Qué falló: la jornada salió con 2 triunfos locales, 4 empates y 7 visitas. Los cuatro fallos en sencillo fueron locales favoritos de 43% a 51%, y los dos dobles LV cayeron en empate. Sigue siendo una observación de un concurso; no se toca nada. Pesos sin cambio (17 de 60).

### 2026-12-22, Progol 2364 cerrado y cotejado con la fuente oficial

Último resultado: P3 Athletic Bilbao 2-1 Betis (L), jugado el 21-dic; página de resultados por día de betexplorer, leída el 22-dic a las 07:45 CDMX.

Fuente oficial: PDF de resultados del 21-dic de loterianacional.gob.mx, leído el 22-dic a las 07:47 CDMX. Combinación oficial V V L L E V V E L V V E V E; coincide con la registrada en cancha en los 14 partidos, así que los marcadores que tenían una sola fuente quedan confirmados en su signo.

Premios oficiales: sin ganador de 14 y sin fila de 13. 2° lugar, 12 aciertos: 34 quinielas a $38,793.60. 3°, 11 aciertos: 447 a $2,581.90. 4°, 10 aciertos: 2,910 a $396.60. 5°, 9 aciertos: 13,858 a $95.17. Total repartido $4,946,063.56 (las filas suman exactamente ese total). La bolsa del siguiente concurso no salió en el texto del PDF: NO ENCONTRADO.

Boleto: 8 de 14, sin premio; se perdieron los $1,080. Cae dentro del intervalo de 90% que se dio antes del cierre (6 a 11) y un poco abajo del esperado (8.4). Fallos: P1, P6 y P7 (sencillos al local, ganó la visita), P12 (sencillo al local, empate) y P5 y P8 (dobles LV, empate). Acertaron los dos triples y el doble de P2. El boleto alterno de mercado solo (doble en P9 en vez de P2) habría quedado igual, en 8.

Modelo contra mercado en 14 partidos: log-loss 1.073 contra 1.074, diferencia de +0.001 ± 0.005; Brier 0.643 los dos. Apenas mejor que el azar (1.099). El favorito acertó 6 de 14. En los tres partidos con Poisson: 0.950 contra 0.964 del mercado; tres partidos no dicen nada. Acumulado: final 1.024 en 118 partidos, mercado 1.025 en 116.

Qué falló: la jornada salió con 3 locales, 4 empates y 7 visitas. No hay un error de proceso identificado; es una observación de un concurso y no sube a regla. Pesos sin cambio (17 de 60 partidos para revisarlos).

PENDIENTE antes del próximo boleto: en este concurso los lugares de premio se recorrieron. Como nadie hizo 14 ni 13, el 2° lugar fue 12 aciertos y se pagó hasta 9. En los concursos 2360 a 2363 los lugares fueron 14, 13, 12, 11 y 10, y la parte de economía de `correr.py` supone eso mismo: premio por número fijo de aciertos y nada por debajo de 10. Con un solo caso no se cambia código; hay que leer la regla oficial de Progol sobre lugares de premio y entonces modelar por lugar. Mientras tanto la cifra de "probabilidad de no cobrar nada" debe leerse como "probabilidad de hacer menos de 10". Ojo también con que el premio de 12 aciertos de este concurso es de 2° lugar y no es comparable con los de 12 aciertos de concursos anteriores, que eran de 3° lugar.

Concurso nuevo: Progol 2365, a la venta del lunes 21 al viernes 25 de diciembre de 2026 hasta las 17:00 horas (no las 21:00 de costumbre); juegos del sábado 26 al lunes 28. Imagen oficial de loterianacional.gob.mx/Progol/Quiniela leída el 22-dic a las 07:48 CDMX. No se armó boleto.
