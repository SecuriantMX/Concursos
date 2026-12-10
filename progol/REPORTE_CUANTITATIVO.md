# Reporte cuantitativo de Progol

Generado por `experimentos.py` con los concursos cerrados 2359, ms822, 2360, ms823, 2361, ms824, 2362. Todo lo que se ajusta usa solo concursos anteriores al evaluado. Cifras en log-loss natural por partido; menos es mejor. Con esta muestra, diferencias de una o dos centésimas no son concluyentes.

## 1. Margen y métodos para quitarlo

88 partidos con momios guardados; margen medio 6.7% (671 filas de casa).

| Método | log-loss | Brier | RPS | diferencia contra Shin | IC 95% por concursos |
|---|---|---|---|---|---|
| multiplicativo | 1.0037 | 0.5990 | 0.2069 | +0.0020 (p=0.29) | +0.0003 a +0.0043 |
| aditivo | 1.0011 | 0.5974 | 0.2062 | -0.0006 (p=0.37) | -0.0015 a -0.0000 |
| shin | 1.0017 | 0.5978 | 0.2064 | referencia | |
| potencia | 1.0005 | 0.5971 | 0.2061 | -0.0012 (p=0.15) | -0.0025 a -0.0001 |
| odds_ratio | 1.0015 | 0.5977 | 0.2064 | -0.0002 (p=0.62) | -0.0008 a +0.0004 |

Sesgo favorito-tirón largo (Platt sobre la probabilidad multiplicativa): pendiente 1.35 ± 0.28. Una pendiente mayor que 1 diría que los favoritos están baratos y los tirones largos caros; aquí no se distingue de 1.

## 2. Estimadores

| Estimador | n | log-loss | Brier | RPS | BSS contra 1/3 | acierto del favorito |
|---|---|---|---|---|---|---|
| final | 90 | 1.0001 | 0.5961 | 0.2068 | +0.106 | 49% |
| mercado | 88 | 1.0017 | 0.5978 | 0.2064 | +0.103 | 50% |
| publico | 53 | 0.9888 | 0.5905 | 0.2138 | +0.114 | 47% |
| elo | 18 | 0.9446 | 0.5378 | 0.2156 | +0.193 | 61% |
| poisson | 28 | 0.9759 | 0.5788 | 0.2138 | +0.132 | 54% |

Comparaciones pareadas (Diebold-Mariano con corrección HLN, bootstrap por concursos, bootstrap bayesiano y permutación de signos; p ajustado por Benjamini-Hochberg):

- final_vs_mercado: +0.0034 en 88 partidos, p DM 0.24, p BH 0.59, IC 95% por concursos -0.0003 a +0.0069, P(primero mejor) 10%.
- publico_vs_mercado: +0.0173 en 51 partidos, p DM 0.59, p BH 0.59, IC 95% por concursos -0.0288 a +0.0562, P(primero mejor) 29%.
- final_vs_publico: -0.0206 en 53 partidos, p DM 0.52, p BH 0.59, IC 95% por concursos -0.0507 a +0.0115, P(primero mejor) 74%.

## 3. Calibración fuera de muestra

| Calibrador | n evaluado | log-loss sin | log-loss con | diferencia | IC 95% | veredicto |
|---|---|---|---|---|---|---|
| temperatura | 60 | 1.0289 | 1.0315 | +0.0026 | -0.0065 a +0.0143 | Rejected by validation |
| vector | 60 | 1.0289 | 1.0709 | +0.0421 | +0.0063 a +0.0822 | Rejected by validation |
| matriz_dirichlet | 60 | 1.0289 | 1.0862 | +0.0573 | +0.0078 a +0.1426 | Rejected by validation |
| platt_ovr | 60 | 1.0289 | 1.0779 | +0.0490 | +0.0087 a +0.0978 | Rejected by validation |
| beta_ovr | 60 | 1.0289 | 1.1356 | +0.1067 | +0.0063 a +0.2669 | Rejected by validation |
| isotonica_ovr | 60 | 1.0289 | 1.1480 | +0.1191 | +0.0493 a +0.2135 | Rejected by validation |
| histograma_ovr | 60 | 1.0289 | 1.1991 | +0.1702 | +0.0306 a +0.3777 | Rejected by validation |
| venn_abers_ovr | 60 | 1.0289 | 1.1082 | +0.0793 | +0.0328 a +0.1333 | Rejected by validation |

Diagnóstico del modelo final: ECE 0.037, MCE 0.182, Hosmer-Lemeshow p 0.23, PIT con KS p 0.55, AUC del favorito 0.669, AUC del empate 0.589, MCC 0.177.

## 4. Bayes

Temperatura a (p' ∝ p^a), Metropolis con 4 cadenas: media 1.15, IC 95% 0.64 a 1.76, R-hat 1.002, ESS 2785, P(a<1) 30%.

Tasas L/E/V (Dirichlet con prior de Jeffreys): L 43.2% (IC 95% 33.2 a 53.4), E 24.6% (IC 95% 16.4 a 33.9), V 32.2% (IC 95% 23.1 a 42.1).

Pesos BMA entre final, mercado y público en 51 partidos: final 0.34, mercado 0.47, publico 0.19. Con pocas decenas de partidos el BMA casi siempre se va a un solo modelo; no sirve para fijar pesos.

## 5. Conformal

| Puntaje y alfa | n | cobertura | objetivo | tamaño medio | sencillos/dobles/triples |
|---|---|---|---|---|---|
| lac_0.1 | 60 | 92% | 90% | 2.55 | [7, 13, 40] |
| lac_0.2 | 60 | 78% | 80% | 2.07 | [11, 34, 15] |
| lac_0.33 | 60 | 63% | 67% | 1.63 | [23, 36, 1] |
| aps_0.1 | 60 | 97% | 90% | 2.85 | [0, 9, 51] |
| aps_0.2 | 60 | 87% | 80% | 2.55 | [0, 27, 33] |
| aps_0.33 | 60 | 68% | 67% | 1.85 | [9, 51, 0] |

## 6. Boletos jugados

| Concurso | aciertos | esperados | P(igual o menos) |
|---|---|---|---|
| ms822 | 8 de 9 | 6.55 | 96% |
| 2360 | 8 de 14 | 8.36 | 53% |
| ms823 | 7 de 9 | 6.66 | 75% |
| 2361 | 8 de 14 | 8.69 | 45% |
| ms824 | 8 de 9 | 6.62 | 95% |
| 2362 | 9 de 14 | 8.61 | 70% |

Dispersión: χ² 3.09 con 6 gl (p 0.80); total z +0.71 (p 0.48). Sin evidencia de que los aciertos se aparten de lo que dan las probabilidades con partidos independientes.

## 7. Sobreajuste

PBO (CSCV, 6 bloques) al elegir el peso del mercado contra el público: 70%. Reality Check de White p 0.44, SPA de Hansen p 0.37.

## 8. Deriva

CUSUM de (log-loss final − mercado): primera alarma en el partido 6 (concurso 2359); valor actual 0.82 contra umbral 4. PSI de la confianza entre mitades 0.137; JS medio mercado-público 0.0078 nats.
