"""
Matriz de cobertura del master prompt (seccion 30), solo para Progol.

Uso: python3 matriz.py  ->  MODEL_COVERAGE_MATRIX.csv
Lee la lista de metodos de MASTER_PROMPT.md: cada vineta de las secciones 1 a 28 y 32, mas los
objetivos (2), los modulos de interfaz (24) y las reglas (29). Ningun registro se borra: lo que no se
implemento lleva su estado y la razon. Los veredictos de calibracion salen de experimentos.json.

Estados: Tested = codigo con prueba unitaria que pasa; Validated = ademas evaluado fuera de muestra con
datos reales y con resultado a favor; Rejected by validation = evaluado fuera de muestra y salio peor que
no usarlo; Implemented = en uso o como control, sin prueba unitaria propia; Not implemented y Not
applicable llevan la razon. No se marca nada como Production ready.
"""
import csv
import json
import re

CAMPOS = ["Model ID", "Nombre", "Categoría", "Descripción matemática", "Ecuaciones", "Hipótesis",
          "Requisitos de datos", "Deportes compatibles", "Mercados compatibles", "Complejidad computacional",
          "Consumo de memoria", "Implementación", "Pruebas unitarias", "Pruebas estadísticas", "Métricas",
          "Limitaciones", "Referencias científicas", "Estado"]

T, I, NI, NA = "Tested", "Implemented", "Not implemented", "Not applicable"
EXP = "experimentos.py"

# (patron sobre el nombre en minusculas, estado, implementacion, prueba unitaria, nota). Gana el primero que encaje.
REGLAS = [
    # ---- mercado
    (r"^implied probability|^fair odds", T, "cuant.margen, cuant.momio_justo", "prueba_devig", ""),
    (r"overround|vig analysis", T, "cuant.margen", "prueba_devig", "margen medio de las filas guardadas en experimentos.json"),
    (r"no-vig|multiplicative method|additive method|power method|odds ratio method", T, "cuant.DEVIG", "prueba_devig",
     "comparados fuera de muestra contra Shin: diferencias de milésimas, ninguna significativa"),
    (r"^shin model", T, "cuant.devig_shin, modelo.shin", "prueba_devig", "método en uso desde 2359"),
    (r"^market consensus", T, "cuant.consenso, modelo.mercado", "prueba_devig", "media de casas sin margen"),
    (r"market efficiency", T, f"{EXP}: exp_estimadores", "prueba_comparacion", "modelo contra mercado con DM, bootstrap y permutación"),
    (r"favourite-longshot", T, f"{EXP}: exp_devig (pendiente de Platt)", "prueba_calibradores", "pendiente no distinta de 1 con esta muestra"),
    (r"market anomaly", T, "cuant.limpiar_filas", "prueba_limpieza", "descarta promedios, márgenes fuera de 1-15%, casas y ternas repetidas"),
    (r"cross-market discrepancy", I, "cuant.kl, cuant.js (mercado contra público)", "prueba_informacion", "solo entre mercado de casas y porcentajes del público"),
    (r"^expected value$", T, "cuant.valor_esperado_boleto", "prueba_economia_boleto", "pago pari-mutuel: el premio por acierto es estimado"),
    (r"closing line|opening line|odds movement|variaciones en las cuotas", NI, "", "", "se guarda una sola lectura de momios por concurso; sin serie de precios"),
    (r"liquidity|microstructure|price discovery|arbitrage|cointegration|market volatility|market regime|information asymmetry|bayesian market consensus",
     NI, "", "", "no hay datos de volumen, liquidez ni series de precios; no se inventan"),
    # ---- distribuciones y modelos clasicos
    (r"^logistic regression|^maximum likelihood", T, "cuant.logistica, cuant.calibrar", "prueba_calibradores", ""),
    (r"^multinomial logistic", T, "cuant.calibrar(modo='matriz')", "prueba_calibradores", "regresión multinomial sobre log-probabilidades"),
    (r"maximum a posteriori", T, "cuant.calibrar(l2>0)", "prueba_calibradores", "prior gaussiano centrado en la identidad"),
    (r"^poisson distribution|homogeneous poisson process", T, "modelo.p1x2, modelo.pois", "pruebas.py", "goles a 90 minutos; solo con xG de al menos 8 partidos por lado"),
    (r"^dixon-coles model", T, "modelo.p1x2 (rho = -0.10)", "pruebas.py", "rho fijo, no estimado con datos propios"),
    (r"^skellam", T, "cuant.skellam_1x2", "prueba_skellam", "coincide con Dixon-Coles con rho = 0"),
    (r"^elo rating", I, "modelo.elo_1x2", "", "solo selecciones, con el rating publicado en eloratings.net"),
    (r"^expected goals", I, "estimacion.estimar (xG de footystats)", "", "dato externo; no se calcula xG propio"),
    (r"^bernoulli|^binomial distribution", T, "cuant.poisson_binomial, boletos.dist_aciertos", "prueba_simulacion", "aciertos del boleto como suma de Bernoulli"),
    (r"^multinomial distribution|^dirichlet distribution", T, "cuant.dirichlet_posterior", "prueba_mcmc", "resultado L/E/V multinomial con prior Dirichlet"),
    (r"^mixture distributions", T, "cuant.pool_lineal", "prueba_ensambles", "el pool lineal es una mezcla finita"),
    (r"^beta distribution", T, "cuant.beta_cal", "prueba_calibradores", "a través de la calibración beta"),
    # ---- bayes
    (r"^bayesian inference|^bayesian parameter estimation|^posterior (distribution|mean|median|variance)|^credible intervals|bayesian credible|bayesian posterior sampling",
     T, "cuant.metropolis, cuant.resumen_posterior, cuant.dirichlet_posterior", "prueba_mcmc", "posterior de la temperatura y de las tasas L/E/V"),
    (r"^bayesian model averaging", T, "cuant.pesos_bma", "prueba_ensambles", "evaluado; no fija pesos (ver reporte)"),
    (r"posterior predictive distribution", T, "correr_2363.py (aciertos integrando la posterior de la temperatura)", "prueba_simulacion", ""),
    (r"probability of model misspecification|posterior predictive checks", I, "cuant.pit, cuant.hosmer_lemeshow, cuant.dispersion", "prueba_calibracion_medidas",
     "se reporta como chequeo (valor p), no como probabilidad posterior"),
    (r"aleatoric uncertainty|incertidumbre inherente", I, "cuant.entropia, cuant.poisson_binomial", "prueba_informacion", "entropía por partido y distribución de aciertos"),
    (r"epistemic uncertainty|incertidumbre del modelo", I, "estimacion.estimar (ic), posterior de la temperatura", "prueba_mcmc", ""),
    # ---- montecarlo
    (r"^standard monte carlo|^quasi-monte carlo|^latin hypercube|^antithetic|^importance sampling|^rare event|^\d[\d,]* (de )?simulaciones|sampling efficiency",
     T, "cuant.mc_aciertos, cuant.p_todos_is", "prueba_simulacion", "contra el cálculo exacto dentro de 5 MCSE"),
    (r"^markov chain monte carlo|^metropolis-hastings", T, "cuant.metropolis", "prueba_mcmc", ""),
    (r"monte carlo standard error|effective sample size|gelman-rubin|^autocorrelation|convergence diagnostics", T,
     "cuant.mc_aciertos (mcse), cuant.ess, cuant.rhat, cuant.autocorrelacion", "prueba_mcmc", ""),
    (r"^numerical stability", T, "cuant (log-espacio, pisos de probabilidad)", "pruebas_cuant.py", ""),
    (r"^bootstrap simulation|block bootstrap|stationary bootstrap|bayesian bootstrap", T,
     "cuant.bootstrap_grupos, cuant.bootstrap_estacionario, cuant.bootstrap_bayesiano", "prueba_comparacion", ""),
    # ---- dependencia
    (r"^gaussian copulas", T, "cuant.copula_gauss", "prueba_copula", "sensibilidad con rho supuesto; no estimado"),
    (r"resultados de diferentes partidos|correlation risk|concentration risk", T, "cuant.dispersion, cuant.copula_gauss", "prueba_copula",
     "independencia no rechazada con los boletos jugados"),
    (r"^mutual information|information gain|conditional entropy", T, "cuant.informacion_mutua", "prueba_discriminacion", ""),
    (r"mercados del mismo partido", NA, "", "", "Progol solo usa 1X2"),
    # ---- informacion
    (r"^shannon entropy|^cross-entropy|kullback|jensen-shannon|wasserstein|optimal transport", T, "cuant.entropia, cuant.kl, cuant.js, cuant.wasserstein_ordinal",
     "prueba_informacion", ""),
    (r"^fisher information", T, "cuant.logistica (errores estándar)", "prueba_calibradores", ""),
    # ---- incertidumbre
    (r"frequentist confidence", T, "cuant.bootstrap_*, cuant.logistica", "prueba_comparacion", ""),
    (r"^prediction intervals", T, "cuant.intervalo_prediccion", "prueba_simulacion", "intervalo de aciertos del boleto"),
    (r"^conformal prediction", "Validated", "cuant.conformal_umbral, cuant.conformal_conjuntos", "prueba_conformal",
     "walk-forward: cobertura cerca de la nominal en 60 partidos"),
    (r"model disagreement|desacuerdo entre modelos", T, "estimacion.estimar (ic), cuant.js", "prueba_informacion", ""),
    (r"distribution shift|data drift|population stability|riesgo de cambio", T, "cuant.psi", "prueba_deriva", ""),
    (r"concept drift|change point detection|structural break", T, "cuant.cusum", "prueba_deriva", "CUSUM de Page; no bayesiano"),
    (r"probability bounds|sensibilidad a información faltante", I, "correr_2363.py (P(14) con cada partido en el borde de su intervalo)", "", ""),
    (r"robust probability", T, "cuant.consenso(agregado='mediana')", "prueba_devig", ""),
    (r"incertidumbre de los datos|calidad de la evidencia", I, "estimacion.estimar (conf por número de casas)", "", ""),
    # ---- ensambles
    (r"^stacking|^bayesian stacking", T, "cuant.pesos_stacking", "prueba_ensambles", "solo en muestra; no fija pesos"),
    (r"^weighted ensembles|^forecast combination", T, "cuant.pool_lineal, cuant.pool_log, modelo.mezclar", "prueba_ensambles", ""),
    (r"champion-challenger", I, "auditoria.revisar_pesos", "", "cambia pesos solo con 60 partidos y evidencia"),
    (r"dynamic weighted|online model weighting|dynamic model selection", "Rejected by validation", f"{EXP}: exp_pbo", "prueba_pbo",
     "elegir pesos con la muestra da PBO alto: se mantienen pesos fijos"),
    # ---- optimizacion
    (r"^convex optimization|^nonlinear programming", T, "cuant.calibrar, cuant.logistica (L-BFGS-B / BFGS)", "prueba_calibradores", ""),
    (r"^dynamic programming", T, "cuant.poisson_binomial, cuant.combinaciones_esperadas", "prueba_economia_boleto", ""),
    (r"^mixed-integer", I, "boletos.mejor_por_probabilidad", "pruebas.py", "búsqueda exhaustiva exacta sobre las tablas de múltiples"),
    # ---- riesgo
    (r"^kelly criterion|^fractional kelly", T, "cuant.kelly", "prueba_riesgo", "da 0 con valor esperado negativo"),
    (r"value at risk|conditional value at risk|expected shortfall", T, "cuant.var_cvar", "prueba_riesgo", ""),
    (r"maximum drawdown|risk of ruin|drawdown duration", T, "cuant.ruina", "prueba_riesgo", "simulación de papel"),
    (r"stress testing|scenario analysis|tail risk", I, "correr_2363.py (cópula y bordes de intervalo)", "prueba_copula", ""),
    (r"^model risk", I, f"{EXP} (calibradores rechazados, PBO)", "", ""),
    # ---- validacion
    (r"^brier score|^brier skill|^log loss|cross-entropy loss|ranked probability|continuous ranked", T, "cuant.brier, cuant.logloss, cuant.rps, cuant.skill",
     "prueba_puntajes", "CRPS en versión discreta (RPS)"),
    (r"expected calibration|maximum calibration|calibration curves|reliability diagrams", T, "cuant.confiabilidad, cuant.ece_top", "prueba_calibracion_medidas", "tabla, sin gráfica"),
    (r"probability integral|hosmer-lemeshow", T, "cuant.pit, cuant.hosmer_lemeshow", "prueba_calibracion_medidas", ""),
    (r"roc-auc|precision-recall|matthews|confusion matrix", T, "cuant.auc, cuant.pr_auc, cuant.mcc, cuant.confusion", "prueba_discriminacion", ""),
    (r"walk-forward|expanding window|out-of-sample|out-of-time", I, f"{EXP}: walk_forward", "", "por concurso, en el orden en que se jugaron"),
    (r"permutation tests|diebold-mariano|mcnemar|white's reality|superior predictive|false discovery|bonferroni|benjamini", T,
     "cuant.permutacion_signos, cuant.diebold_mariano, cuant.mcnemar, cuant.reality_check, cuant.benjamini_hochberg, cuant.bonferroni",
     "prueba_comparacion, prueba_multiples, prueba_reality_check", ""),
    (r"backtest overfitting", T, "cuant.pbo", "prueba_pbo", ""),
    (r"ablation", I, "correr_2363.py (boleto solo mercado contra final)", "", ""),
    (r"look-ahead|data leakage|data snooping|multiple testing bias|overfitting$|hindsight|recency bias|selection bias|gambler", I,
     f"{EXP} (walk-forward, BH, PBO, RC/SPA) y regla de 3 concursos en BASE_PROGOL.md", "", "control, no modelo"),
    (r"purged|embargoed|combinatorial purged|nested temporal|survivorship", NA, "", "",
     "cada partido es una observación sin etiquetas solapadas; no hay nada que purgar"),
    (r"sharpe|sortino|calmar|omega ratio|gain-to-pain", NA, "", "", "un boleto semanal pari-mutuel no es una cartera con rendimientos continuos"),
    (r"mean absolute error|root mean squared", NA, "", "", "para probabilidades se usa Brier (error cuadrático medio)"),
]

DEFECTO = {
    1: (NA, "describe el equipo y la misión, no un método"),
    2: (I, "objetivo general; ver MASTER_PLAN.md"),
    3: (NI, "sin datos para ajustarlo en Progol: ~90 partidos de decenas de ligas y sin variables por equipo o jugador guardadas"),
    4: (NI, "requiere datos por equipo y temporada o librerías (PyMC/Stan) que no están en el entorno; con ~90 partidos no hay grupos con muestra"),
    5: (NA, "Progol se apuesta antes del partido y solo cuenta el resultado a 90 minutos; no hay datos dentro del partido"),
    6: (NA, "no hay series de tiempo por equipo guardadas; la muestra es de ~90 partidos de ligas distintas"),
    7: (NI, "sin datos para estimar dependencias; la prueba de dispersión no rechaza independencia y la cópula gaussiana cubre la sensibilidad"),
    8: (NI, "la distribución de aciertos se calcula exacta; esta variante no mejora una verificación que ya cuadra"),
    9: (NI, "con ~90 partidos y solo probabilidades como variables no hay con qué superar al mercado; sklearn no está instalado"),
    10: (NI, "sin GPU en este contenedor y ~90 partidos: entrenar una red no es defendible; fuera del tope de 10%"),
    11: (NA, "no hay decisiones secuenciales que aprender; la apuesta autónoma está prohibida por el propio documento"),
    12: (NI, "sin intervención ni serie temporal para inferencia causal; se registra para no confundir correlación con causalidad"),
    13: (NI, "sin datos para este análisis"),
    14: (NI, "depende de modelos profundos o de datos que no hay"),
    15: (NI, "con ~90 partidos un ensamble más complejo no se puede validar (PBO alto al elegir pesos)"),
    16: (NI, "el único problema de optimización (el boleto) es pequeño y se resuelve exacto"),
    17: (NA, "un boleto semanal de $1,080 con pago pari-mutuel no es una cartera"),
    18: (NI, "no implementado en esta fase"),
    19: (NI, "no implementado en esta fase"),
    20: (NA, "el alcance pedido es solo Progol (fútbol, 1X2)"),
    21: (NA, "el alcance pedido es solo Progol (fútbol, 1X2)"),
    22: (NI, "XAI de modelos de ML; aquí la explicación es la tabla de componentes por partido"),
    23: (NI, "fuera del tope de 10% de esta fase"),
    24: (NI, "interfaz gráfica fuera del alcance y del tope de 10%; la salida es texto y JSON"),
    25: (I, "campo del reporte por partido en correr_2363.py"),
    26: (NI, "arquitectura de plataforma (servicios, bases, contenedores) fuera del tope de 10%; aquí son scripts de Python"),
    27: (NA, "no hay GPU en este contenedor (nvidia-smi no existe); 4 CPU"),
    28: (I, "política aplicada: sin credenciales en código, sin dinero real, sin servicios de pago"),
    29: (I, "regla de implementación; ver MASTER_PLAN.md"),
    32: (I, "entregable; ver MASTER_PLAN.md"),
}

# detalle matematico y referencias solo para lo implementado
DETALLE = {
    "cuant.devig_shin": ("Probabilidad sin margen bajo información privilegiada de una fracción z de apostadores",
                         "p_i = (sqrt(z^2 + 4(1-z) q_i^2 / S) - z) / (2(1-z)), con S = sum q_i y z tal que sum p_i = 1",
                         "Shin (1993), Economic Journal 103; Štrumbelj (2014), International Journal of Forecasting 30"),
    "cuant.DEVIG": ("Cinco maneras de repartir el margen entre los tres resultados",
                    "mult: q/S; adit: q - (S-1)/3; potencia: q^k con sum = 1; odds ratio: q/(c(1-q)+q) con sum = 1",
                    "Clarke, Kovalchik e Ingram (2017), American Journal of Sports Science 5(6)"),
    "cuant.brier": ("Reglas de puntaje propias", "Brier = sum_k (p_k - o_k)^2; LL = -ln p_y; RPS = 1/2 sum_{k<3} (P_k - O_k)^2",
                    "Brier (1950); Epstein (1969); Gneiting y Raftery (2007), JASA 102"),
    "cuant.diebold_mariano": ("Pruebas de igualdad de pronósticos y control de comparaciones múltiples",
                              "DM = mean(d) / sqrt(var(d)/n), corrección HLN sqrt((n-1)/n), t(n-1)",
                              "Diebold y Mariano (1995); Harvey, Leybourne y Newbold (1997); White (2000); Hansen (2005); Benjamini y Hochberg (1995)"),
    "cuant.calibrar": ("Escalado sobre log-probabilidades", "p' = softmax(W ln p + b); temperatura W = aI; vector W diagonal; matriz W completa",
                       "Guo et al. (2017), ICML; Kull et al. (2019), NeurIPS"),
    "cuant.conformal_umbral": ("Conjuntos con cobertura marginal 1 - alfa sin supuestos de distribución",
                               "s = 1 - p_y; q = cuantil ceil((n+1)(1-alfa))/n; C = {k: p_k >= 1 - q}",
                               "Vovk, Gammerman y Shafer (2005); Sadinle, Lei y Wasserman (2019), JASA; Romano, Sesia y Candès (2020)"),
    "cuant.metropolis": ("Muestreo de la posterior y diagnóstico de convergencia", "aceptar con prob min(1, pi(x')/pi(x)); R-hat de cadenas partidas; ESS de Geyer",
                         "Metropolis et al. (1953); Hastings (1970); Gelman et al., BDA3 (2013); Geyer (1992)"),
    "cuant.mc_aciertos": ("Distribución de aciertos por simulación con reducción de varianza", "X = sum 1{U_i < c_i}; MCSE = sqrt(p(1-p)/n)",
                          "Owen (2013), Monte Carlo theory, methods and examples; McKay, Beckman y Conover (1979); Sobol (1967)"),
    "cuant.copula_gauss": ("Dependencia entre partidos con marginales fijas", "Z_i = sqrt(rho) W + sqrt(1-rho) e_i; acierto si Z_i < Phi^-1(c_i)",
                           "Nelsen (2006), An Introduction to Copulas"),
    "cuant.kelly": ("Fracción que maximiza el crecimiento logarítmico", "f* = argmax E[ln(1 + f R)]; 0 si E[R] <= 0", "Kelly (1956), Bell System Technical Journal 35"),
    "cuant.pbo": ("Probabilidad de que la mejor configuración dentro de muestra quede bajo la mediana fuera", "lambda = logit(rango OOS / (N+1)); PBO = P(lambda <= 0)",
                  "Bailey, Borwein, López de Prado y Zhu (2017), Journal of Computational Finance 20"),
    "cuant.pesos_stacking": ("Pesos que maximizan la log-verosimilitud de la mezcla", "w = argmax sum ln sum_m w_m p_m(y)",
                             "Yao, Vehtari, Simpson y Gelman (2018), Bayesian Analysis 13; Hoeting et al. (1999), Statistical Science 14"),
    "cuant.cusum": ("Detección de cambio sostenido", "S_t = max(0, S_{t-1} + z_t - k); alarma si S_t > h", "Page (1954), Biometrika 41"),
    "cuant.poisson_binomial": ("Suma de Bernoulli con probabilidades distintas", "convolución sucesiva de [1-c_i, c_i]",
                               "Hong (2013), Computational Statistics & Data Analysis 59"),
    "cuant.pit": ("Calibración probabilística de un pronóstico discreto", "u = F(y-1) + V p(y), V ~ U(0,1); KS contra U(0,1)",
                  "Czado, Gneiting y Held (2009), Biometrics 65; Hosmer y Lemeshow (1980)"),
    "modelo.p1x2": ("Goles de cada equipo Poisson con corrección de marcadores bajos", "P(x,y) = tau(x,y) Pois(x; lh) Pois(y; la)",
                    "Dixon y Coles (1997), Applied Statistics 46"),
    "cuant.dirichlet_posterior": ("Posterior conjugada de las tasas L/E/V", "Dir(n + 1/2)", "Gelman et al., BDA3 (2013)"),
    "cuant.platt": ("Recalibración logística", "logit p' = a + b logit p", "Platt (1999); Thaler y Ziemba (1988), Journal of Economic Perspectives 2"),
    "cuant.var_cvar": ("Riesgo de cola", "VaR = cuantil; CVaR = E[pérdida | pérdida >= VaR]", "Rockafellar y Uryasev (2000), Journal of Risk 2"),
}


# reglas por seccion para lo que no es un metodo numerico (reporte, XAI, datos, plataforma, entregables)
EXTRA = {
    25: [(r"alineaciones|factores positivos", NI, "", "no se recolectan alineaciones ni factores cualitativos; el mercado ya los incorpora"),
         (r"cuotas de mercado verificadas", I, "concurso_2363.py", "una lectura por partido con fuente; esta vez sin segundo lector"),
         (r"^(evidence insufficient|high uncertainty|market efficient|potential statistical|hypothesis under|historically validated|prediction rejected)",
          T, "cuant.estado_partido", "nunca se usa 'segura' ni 'garantizada'; 'Historically validated model' no se asigna: ningún modelo propio está validado"),
         (r".", I, "correr_2363.py (reporte por partido)", "")],
    28: [(r"api key|input validation|audit logs|immutable experiment|model versioning|data lineage|backup", I,
          "git (historial de commits), fuentes con URL en concurso_<n>.py, cuant.limpiar_filas", "sin credenciales en el código"),
         (r".", NA, "", "no hay servicio expuesto ni usuarios: son scripts locales")],
    32: [(r"código fuente|documentación matemática|documentación estadística|scripts de backtesting|scripts de validación|pipelines de datos|model validation|risk analysis|scientific references|roadmap|coverage matrix|experiment registry|dataset registry",
          I, "cuant.py, experimentos.py, REPORTE_CUANTITATIVO.md, MODEL_COVERAGE_MATRIX.csv, MASTER_PLAN.md, historial.csv", ""),
         (r"test suite", T, "pruebas.py, pruebas_cuant.py", ""),
         (r".", NI, "", "fuera del tope de 10% de esta fase")],
    27: [(r"vectorized|streaming|out-of-core", I, "numpy; cuant.mc_aciertos por lotes", ""),
         (r".", NA, "", "no hay GPU en este contenedor (nvidia-smi no existe); 4 CPU")],
    26: [(r"^(python|numpy|scipy)$", I, "entorno actual", ""),
         (r"multiprocessing", NI, "", "la simulación vectorizada tarda segundos; no hace falta"),
         (r".", NI, "", "no instalado o fuera del tope de 10%; aquí son scripts de Python con numpy y scipy")],
    22: [(r"modelos están de acuerdo|modelos discrepan|información falta|limitaciones presenta|contribuye cada factor|cambios podrían",
          I, "correr_2363.py (componentes, pesos, ic y sensibilidad por partido)", ""),
         (r".", NI, "", "técnicas para modelos de ML; aquí no hay modelo de ML que explicar")],
    23: [(r"rechazar hipótesis|comparar resultados|modelos degradados|diseñar experimentos|ejecutar experimentos|formular hipótesis|contradicciones|errores matemáticos",
          I, "experimentos.py, pruebas_cuant.py, bitácora de BASE_PROGOL.md (regla de 3 concursos)", ""),
         (r".", NI, "", "fuera del tope de 10% de esta fase")],
    20: [(r"cuotas históricas", I, "momios guardados en concurso_<n>.py", ""),
         (r"calendarios", I, "fecha y hora por partido en concurso_<n>.py", ""),
         (r"tenis|baloncesto|nfl|béisbol|hockey|fórmula|mma|boxeo|rugby|cricket|golf|voleibol|esports", NA, "", "el alcance pedido es solo Progol (fútbol)"),
         (r".", NI, "", "no se recolecta: costo de lectura fuera del tope; el mercado ya incorpora esta información")],
    18: [(r"underfitting", I, "experimentos.exp_estimadores (BSS contra 1/3 y contra tasa base)", ""),
         (r".", NI, "", "con 90 partidos en 7 concursos no aporta todavía; queda para cuando haya más concursos")],
    14: [(r"adaptive conformal", NI, "", "con 60 partidos evaluados no se distingue de la versión fija"),
         (r".", NI, "", "requiere modelos profundos que no hay")],
}

CALIB = {"temperature scaling": "temperatura", "vector scaling": "vector", "matrix scaling": "matriz_dirichlet",
         "dirichlet calibration": "matriz_dirichlet", "platt scaling": "platt_ovr", "beta calibration": "beta_ovr",
         "isotonic regression": "isotonica_ovr", "histogram binning": "histograma_ovr", "venn-abers": "venn_abers_ovr"}


def items():
    L = open("MASTER_PROMPT.md", encoding="utf-8").read().splitlines()
    sec, sub, out = None, "", []
    for l in L:
        s = l.strip()
        m = re.match(r"^(\d+)\.\s+[A-Z][A-Z ,\-/&]+$", s)
        if m:
            sec, sub = int(m.group(1)), ""
            continue
        m = re.match(r"^(\d+\.\d+)\s+(.+)$", s)
        if m:
            sub = m.group(2)
            continue
        if sec is None or sec in (30, 31, 33, 34):
            continue
        if s.startswith("- "):
            out.append((sec, sub, s[2:].rstrip(".")))
        elif sec in (2, 24, 29) and re.match(r"^\d+\.\s+\S", s):
            out.append((sec, sub, re.sub(r"^\d+\.\s+", "", s).rstrip(".")))
    return out


def clasificar(sec, nombre, cal):
    n = nombre.lower()
    for k, v in CALIB.items():
        if k in n and v in cal:
            r = cal[v]
            return (r["veredicto"], "cuant.calibrar / cuant.ovr", "prueba_calibradores",
                    f"walk-forward en {r['n']} partidos: log-loss {r['logloss_sin_calibrar']:.4f} sin y {r['logloss_calibrado']:.4f} con")
    if sec in (3, 4, 5, 6, 7, 8, 12, 13, 14, 15, 16, 17, 18, 19):
        for pat, est, imp, pru, nota in REGLAS:
            if re.search(pat, n):
                return est, imp, pru, nota
    for pat, est, imp, nota in EXTRA.get(sec, []):
        if re.search(pat, n):
            return est, imp, ("pruebas_cuant.py" if est == T else ""), nota
    if sec in (20, 21) and re.search(r"f[úu]tbol|football|soccer", n):
        return I, "concurso_<n>.py, resultados_<n>.json", "", "único deporte de Progol"
    if sec == 28 and re.search(r"credencial|credential|dinero|money|pago|paid|autónom|autonom", n):
        return I, "política del repositorio", "", "sin credenciales en código, sin dinero real, sin servicios de pago"
    if n.startswith("bayesian calibration"):
        return T, "experimentos.exp_bayes (posterior de la temperatura)", "prueba_mcmc", "el IC 95% incluye a = 1: no se recalibra"
    est, razon = DEFECTO.get(sec, (NI, ""))
    return est, "", "", razon


def main():
    try:
        exp = json.load(open("experimentos.json"))
        cal = exp["calibracion"]
    except FileNotFoundError:
        cal = {}
    filas = []
    for i, (sec, sub, nombre) in enumerate(items(), 1):
        est, imp, pru, nota = clasificar(sec, nombre, cal)
        det = next((v for k, v in DETALLE.items() if k in imp), None) if est not in (NI, NA) else None
        filas.append({
            "Model ID": f"S{sec:02d}-{i:03d}", "Nombre": nombre, "Categoría": f"{sec} {sub}".strip(),
            "Descripción matemática": det[0] if det else ("ver docstring de " + imp if imp else "—"),
            "Ecuaciones": det[1] if det else "—",
            "Hipótesis": "probabilidades de mercado sin margen como punto de partida; partidos independientes salvo sensibilidad" if imp else "—",
            "Requisitos de datos": "momios por casa y resultados a 90 minutos (historial.csv)" if imp else "—",
            "Deportes compatibles": "fútbol" if imp else "—",
            "Mercados compatibles": "1X2 de Progol y Media Semana" if imp else "—",
            "Complejidad computacional": "segundos en 4 CPU" if imp else "—",
            "Consumo de memoria": "bajo; la simulación va por lotes" if imp else "—",
            "Implementación": imp or "—", "Pruebas unitarias": pru or "—",
            "Pruebas estadísticas": "experimentos.py (walk-forward)" if est in ("Validated", "Rejected by validation") else "—",
            "Métricas": "log-loss, Brier, RPS, ECE" if imp else "—",
            "Limitaciones": nota or "—", "Referencias científicas": det[2] if det else "—", "Estado": est})
    with open("MODEL_COVERAGE_MATRIX.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS)
        w.writeheader()
        w.writerows(filas)
    return filas


if __name__ == "__main__":
    from collections import Counter
    filas = main()
    print(len(filas), "registros")
    for k, v in Counter(f["Estado"] for f in filas).most_common():
        print(f"  {k}: {v}")
