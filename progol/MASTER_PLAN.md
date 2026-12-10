# Plan maestro: el master prompt aplicado a Progol

Alcance fijado por el usuario el 10-dic-2026: solo Progol (incluye Media Semana porque comparte el
historial), con un tope de 10% de tokens y sin saltarse ningún punto. Lo que no cabe en el tope o no
aplica a Progol queda registrado en `MODEL_COVERAGE_MATRIX.csv` con su estado y su razón. No se
borra ningún registro.

## Qué hay y cómo se corre

| Archivo | Qué hace |
|---|---|
| `cuant.py` | Motor numérico, solo con numpy y scipy. Cubre margen y cinco métodos para quitarlo, reglas de puntaje, calibración, pruebas de comparación, bootstrap, MCMC, conformal, Monte Carlo con reducción de varianza, cópula, economía del boleto, riesgo, ensambles, información y deriva. |
| `pruebas_cuant.py` | 21 pruebas del motor contra valores conocidos, enumeración exhaustiva o el cálculo exacto. También corren desde `pruebas.py`, así que entran en la auditoría diaria. |
| `experimentos.py` | Validación walk-forward con los 90 partidos cerrados. Escribe `experimentos.json` y `REPORTE_CUANTITATIVO.md`. |
| `matriz.py` | Genera `MODEL_COVERAGE_MATRIX.csv` desde `MASTER_PROMPT.md`, con 828 registros. Los estados de calibración salen de los experimentos. |
| `correr_2363.py` | Arma el concurso 2363 con todo lo anterior y escribe `salida_2363.json`. |

Orden: `python3 pruebas.py`, después `python3 experimentos.py`, después `python3 matriz.py`, y al final `python3 correr_<n>.py`.

## Fases del documento (sección 31) y dónde quedaron

| Fase | Estado en Progol |
|---|---|
| 0. Inventario y plan | Hecho: este archivo y la matriz. |
| 1. Datos | Sigue el flujo de siempre: momios y resultados con fuente y fecha en `concurso_<n>.py` y `resultados_<n>.json`. No se agregaron fuentes nuevas. |
| 2. Modelos clásicos | Poisson, Dixon-Coles, Skellam, Elo, logística y multinomial: hechos. Los modelos de jugador (xA, xT, RAPM) no se hicieron por falta de datos. |
| 3. Bayes | Posterior de la temperatura por Metropolis (R-hat y ESS), tasas L/E/V con Dirichlet, BMA y stacking. Los jerárquicos no: no hay grupos con muestra y PyMC/Stan no están instalados. |
| 4. Procesos y series | No aplican. Progol se apuesta antes del partido y no hay series por equipo. Solo el CUSUM como detector de cambio. |
| 5. Dependencia | Prueba de dispersión de aciertos y sensibilidad con cópula gaussiana. |
| 6. Monte Carlo | Simple, antitético, Sobol, hipercubo latino y muestreo de importancia, comparados contra el exacto con su MCSE. |
| 7. ML y deep learning | No hechos. Con 90 partidos y sin GPU no se pueden defender. |
| 8. Mercado | Margen, cinco métodos para quitarlo, consenso, limpieza de filas y sesgo favorito-tirón largo. Sin liquidez ni movimiento de precios porque no hay datos. |
| 9. Ensambles | Pool lineal y logarítmico, BMA y stacking. Elegir pesos con la muestra da PBO de 70%, así que se mantienen fijos. |
| 10. Riesgo | Kelly (0 sin valor esperado validado), VaR, CVaR y ruina en papel. |
| 11. Validación | Walk-forward por concurso, DM con HLN, bootstrap por bloques, estacionario y bayesiano, permutación, BH, Bonferroni, Reality Check, SPA, PBO, PIT, Hosmer-Lemeshow, AUC y MCC. |
| 12. Interfaz | No hecha (fuera del tope). La salida es texto y JSON. |
| 13. Producción | Nada se marca como Production ready. |

## Decisiones

1. Las probabilidades no se recalibran. Los ocho calibradores salen peores fuera de muestra (sección 3 del reporte) y la posterior de la temperatura incluye a = 1.
2. Los pesos del pool siguen fijos. El PBO al elegirlos con la muestra es 70%, y Reality Check y SPA no rechazan.
3. El valor esperado del boleto no se da como un número. El número esperado de combinaciones con j aciertos es exacto, pero el premio por quiniela es pari-mutuel. Baja cuando ganan los favoritos, que es justo cuando este boleto acierta, y con 4 concursos no se puede estimar. Por eso Kelly queda en 0 por regla.
4. Ninguna regla nueva sale de un solo caso. Una observación pasa a regla después de verse en 3 concursos (`BASE_PROGOL.md`).

## Limitaciones

- Hay 90 partidos en 7 concursos. Una diferencia de log-loss de 0.01 queda dentro del ruido.
- En el 2363 los momios son el promedio de betexplorer: una fila por partido, sin segundo lector. Se leyeron así para no pasar del tope.
- No hay GPU (nvidia-smi no existe) y sklearn y statsmodels no están instalados.
- Las referencias de la matriz son bibliografía estándar citada de memoria. No se releyeron en línea en esta sesión.
- Seguridad: no hay credenciales en el código, no se mueve dinero y no se usan servicios de pago. El boleto es una sugerencia; lo compra el usuario.
