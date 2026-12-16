# Reporte cuantitativo de Progol

Generado por `experimentos.py` con los concursos cerrados 2359, ms822, 2360, ms823, 2361, ms824, 2362, 2363. Todo lo que se ajusta usa solo concursos anteriores al evaluado. Cifras en log-loss natural por partido; menos es mejor. Con esta muestra, diferencias de una o dos centésimas no son concluyentes.

## 1. Margen y métodos para quitarlo

102 partidos con momios guardados; margen medio 6.7% (685 filas de casa).

| Método | log-loss | Brier | RPS | diferencia contra Shin | IC 95% por concursos |
|---|---|---|---|---|---|
| multiplicativo | 1.0203 | 0.6111 | 0.2098 | +0.0015 (p=0.36) | -0.0001 a +0.0038 |
| aditivo | 1.0183 | 0.6100 | 0.2093 | -0.0005 (p=0.44) | -0.0013 a +0.0001 |
| shin | 1.0188 | 0.6102 | 0.2094 | referencia | |
| potencia | 1.0179 | 0.6097 | 0.2092 | -0.0009 (p=0.20) | -0.0021 a +0.0001 |
| odds_ratio | 1.0186 | 0.6101 | 0.2094 | -0.0002 (p=0.59) | -0.0007 a +0.0003 |

Sesgo favorito-tirón largo (Platt sobre la probabilidad multiplicativa): pendiente 1.26 ± 0.26. Una pendiente mayor que 1 diría que los favoritos están baratos y los tirones largos caros; aquí no se distingue de 1.

## 2. Estimadores

| Estimador | n | log-loss | Brier | RPS | BSS contra 1/3 | acierto del favorito |
|---|---|---|---|---|---|---|
| final | 104 | 1.0171 | 0.6086 | 0.2098 | +0.087 | 46% |
| mercado | 102 | 1.0188 | 0.6103 | 0.2094 | +0.085 | 47% |
| publico | 67 | 1.0319 | 0.6208 | 0.2195 | +0.069 | 43% |
| elo | 18 | 0.9446 | 0.5378 | 0.2156 | +0.193 | 61% |
| poisson | 28 | 0.9759 | 0.5788 | 0.2138 | +0.132 | 54% |

Comparaciones pareadas (Diebold-Mariano con corrección HLN, bootstrap por concursos, bootstrap bayesiano y permutación de signos; p ajustado por Benjamini-Hochberg):

- final_vs_mercado: +0.0030 en 102 partidos, p DM 0.24, p BH 0.31, IC 95% por concursos -0.0003 a +0.0062, P(primero mejor) 10%.
- publico_vs_mercado: +0.0283 en 65 partidos, p DM 0.31, p BH 0.31, IC 95% por concursos -0.0145 a +0.0629, P(primero mejor) 15%.
- final_vs_publico: -0.0307 en 67 partidos, p DM 0.27, p BH 0.31, IC 95% por concursos -0.0609 a +0.0023, P(primero mejor) 87%.

## 3. Calibración fuera de muestra

| Calibrador | n evaluado | log-loss sin | log-loss con | diferencia | IC 95% | veredicto |
|---|---|---|---|---|---|---|
| temperatura | 74 | 1.0473 | 1.0519 | +0.0045 | -0.0047 a +0.0141 | Rejected by validation |
| vector | 74 | 1.0473 | 1.0830 | +0.0356 | +0.0068 a +0.0709 | Rejected by validation |
| matriz_dirichlet | 74 | 1.0473 | 1.0965 | +0.0492 | +0.0093 a +0.1226 | Rejected by validation |
| platt_ovr | 74 | 1.0473 | 1.0882 | +0.0408 | +0.0074 a +0.0850 | Rejected by validation |
| beta_ovr | 74 | 1.0473 | 1.1358 | +0.0885 | +0.0071 a +0.2274 | Rejected by validation |
| isotonica_ovr | 74 | 1.0473 | 1.1374 | +0.0901 | +0.0176 a +0.1758 | Rejected by validation |
| histograma_ovr | 74 | 1.0473 | 1.1863 | +0.1389 | +0.0213 a +0.3110 | Rejected by validation |
| venn_abers_ovr | 74 | 1.0473 | 1.1060 | +0.0587 | +0.0075 a +0.1226 | Rejected by validation |

Diagnóstico del modelo final: ECE 0.048, MCE 0.182, Hosmer-Lemeshow p 0.42, PIT con KS p 0.37, AUC del favorito 0.660, AUC del empate 0.602, MCC 0.147.

## 4. Bayes

Temperatura a (p' ∝ p^a), Metropolis con 4 cadenas: media 1.10, IC 95% 0.61 a 1.67, R-hat 1.002, ESS 2770, P(a<1) 37%.

Tasas L/E/V (Dirichlet con prior de Jeffreys): L 41.2% (IC 95% 32.1 a 50.7), E 26.1% (IC 95% 18.2 a 34.8), V 32.7% (IC 95% 24.1 a 41.8).

Pesos BMA entre final, mercado y público en 65 partidos: final 0.38, mercado 0.53, publico 0.08. Con pocas decenas de partidos el BMA casi siempre se va a un solo modelo; no sirve para fijar pesos.

## 5. Conformal

| Puntaje y alfa | n | cobertura | objetivo | tamaño medio | sencillos/dobles/triples |
|---|---|---|---|---|---|
| lac_0.1 | 74 | 93% | 90% | 2.62 | [7, 14, 53] |
| lac_0.2 | 74 | 82% | 80% | 2.23 | [11, 35, 28] |
| lac_0.33 | 74 | 65% | 67% | 1.72 | [24, 47, 3] |
| aps_0.1 | 74 | 96% | 90% | 2.86 | [0, 10, 64] |
| aps_0.2 | 74 | 88% | 80% | 2.62 | [0, 28, 46] |
| aps_0.33 | 74 | 69% | 67% | 1.88 | [9, 65, 0] |

## 6. Boletos jugados

| Concurso | aciertos | esperados | P(igual o menos) |
|---|---|---|---|
| ms822 | 8 de 9 | 6.55 | 96% |
| 2360 | 8 de 14 | 8.36 | 53% |
| ms823 | 7 de 9 | 6.66 | 75% |
| 2361 | 8 de 14 | 8.69 | 45% |
| ms824 | 8 de 9 | 6.62 | 95% |
| 2362 | 9 de 14 | 8.61 | 70% |
| 2363 | 7 de 14 | 8.15 | 35% |

Dispersión: χ² 3.56 con 7 gl (p 0.83); total z +0.35 (p 0.73). Sin evidencia de que los aciertos se aparten de lo que dan las probabilidades con partidos independientes.

## 7. Sobreajuste

PBO (CSCV, 6 bloques) al elegir el peso del mercado contra el público: 45%. Reality Check de White p 0.62, SPA de Hansen p 1.00.

## 8. Deriva

CUSUM de (log-loss final − mercado): primera alarma en el partido 6 (concurso 2359); valor actual 0.00 contra umbral 4. PSI de la confianza entre mitades 0.232; JS medio mercado-público 0.0074 nats.
