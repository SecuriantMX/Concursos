"""
Motor cuantitativo de Progol (solo numpy y scipy).

Alcance: Progol y Progol Media Semana, mercado 1X2. Cada funcion tiene prueba en pruebas_cuant.py.
Los experimentos con datos reales estan en experimentos.py y su salida en REPORTE_CUANTITATIVO.md.
Indices de resultado: 0 = L, 1 = E, 2 = V.
"""
from itertools import combinations
from math import ceil, log, sqrt

import numpy as np
from scipy import optimize, stats
from scipy.stats import qmc

import modelo as M

PISO = 1e-6  # mismo piso que auditoria.py para el log-loss
NO_CASA = ("exchange", "kalshi", "polymarket", "smarkets", "matchbook", "promedio", "average", "mejor", "best",
           "betexplorer", "oddsportal", "consenso", "media ")


def _rng(semilla):
    return np.random.default_rng(semilla)


def _y(y):
    return np.asarray(y, dtype=int)


def _uno(y):
    o = np.zeros((len(y), 3))
    o[np.arange(len(y)), _y(y)] = 1.0
    return o


def _lp(P):
    return np.log(np.clip(np.asarray(P, float), PISO, 1.0))


def _softmax(Z):
    Z = Z - Z.max(axis=1, keepdims=True)
    E = np.exp(Z)
    return E / E.sum(axis=1, keepdims=True)


def _logit(p):
    p = np.clip(np.asarray(p, float), PISO, 1 - PISO)
    return np.log(p / (1 - p))


# ---------------------------------------------------------------- mercado: margen y probabilidad sin margen

def _q(momios):
    return 1.0 / np.asarray(momios[:3], dtype=float)


def margen(momios):
    """Sobreprecio: suma de probabilidades implicitas menos 1."""
    return float(_q(momios).sum() - 1.0)


def momio_justo(p):
    return 1.0 / np.asarray(p, dtype=float)


def devig_multiplicativo(momios):
    q = _q(momios)
    return q / q.sum()


def devig_aditivo(momios):
    q = _q(momios)
    p = np.clip(q - (q.sum() - 1.0) / 3.0, PISO, None)  # con un favorito muy claro el metodo da negativos
    return p / p.sum()


def devig_shin(momios):
    return np.asarray(M.shin([float(x) for x in momios[:3]])[0])


def devig_potencia(momios):
    q = _q(momios)
    if q.sum() <= 1.0:
        return q / q.sum()
    k = optimize.brentq(lambda k: (q ** k).sum() - 1.0, 1.0, 50.0)
    p = q ** k
    return p / p.sum()


def devig_odds_ratio(momios):
    q = _q(momios)
    if q.sum() <= 1.0:
        return q / q.sum()
    c = optimize.brentq(lambda c: (q / (c * (1 - q) + q)).sum() - 1.0, 1.0, 1e3)
    p = q / (c * (1 - q) + q)
    return p / p.sum()


DEVIG = {"multiplicativo": devig_multiplicativo, "aditivo": devig_aditivo, "shin": devig_shin,
         "potencia": devig_potencia, "odds_ratio": devig_odds_ratio}


def consenso(filas, metodo="shin", agregado="media"):
    """Consenso de varias casas. Devuelve (p, desviacion estandar entre casas por resultado)."""
    m = np.array([DEVIG[metodo](f) for f in filas])
    p = np.median(m, axis=0) if agregado == "mediana" else m.mean(axis=0)
    return p / p.sum(), (m.std(axis=0, ddof=1) if len(m) > 1 else np.zeros(3))


def limpiar_filas(filas):
    """Reglas de limpieza del armado de concursos. filas: [L, E, V, 'Casa']. Devuelve (validas, descartadas)."""
    ok, fuera, casas, ternas = [], [], set(), set()
    for f in filas:
        casa = str(f[3]) if len(f) > 3 else ""
        n = "".join(ch for ch in casa.lower() if ch.isalnum())
        t = tuple(round(float(x), 3) for x in f[:3])
        if any(x in casa.lower() for x in NO_CASA):
            fuera.append((casa, "no es casa (promedio, comparador o intercambio)"))
        elif min(t) <= 1.0:
            fuera.append((casa, "momio imposible"))
        elif not 1.01 <= sum(1 / x for x in t) <= 1.15:
            fuera.append((casa, "margen fuera de 1% a 15%"))
        elif n and n in casas:
            fuera.append((casa, "casa repetida"))
        elif t in ternas:
            fuera.append((casa, "terna identica a otra casa"))
        else:
            casas.add(n)
            ternas.add(t)
            ok.append(list(t) + [casa])
    return ok, fuera


# ---------------------------------------------------------------- puntajes

def logloss(P, y):
    P = np.asarray(P, float)
    return -np.log(np.clip(P[np.arange(len(y)), _y(y)], PISO, 1.0))


def brier(P, y):
    return ((np.asarray(P, float) - _uno(y)) ** 2).sum(axis=1)


def rps(P, y):
    """Ranked probability score con el orden L < E < V; es la version discreta del CRPS."""
    d = np.cumsum(np.asarray(P, float), axis=1)[:, :2] - np.cumsum(_uno(y), axis=1)[:, :2]
    return (d ** 2).sum(axis=1) / 2.0


def skill(puntaje_modelo, puntaje_ref):
    """1 - media(modelo) / media(referencia). Con brier es el Brier Skill Score."""
    return float(1.0 - np.mean(puntaje_modelo) / np.mean(puntaje_ref))


def confiabilidad(p, o, bins=5):
    """Tabla de confiabilidad, ECE y MCE con cubetas de ancho fijo. p: probabilidad, o: 0/1."""
    p, o = np.asarray(p, float), np.asarray(o, float)
    cub = np.clip((p * bins).astype(int), 0, bins - 1)
    ece, mce, tabla = 0.0, 0.0, []
    for b in range(bins):
        m = cub == b
        if m.any():
            gap = abs(p[m].mean() - o[m].mean())
            ece += m.mean() * gap
            mce = max(mce, gap)
            tabla.append((b / bins, (b + 1) / bins, int(m.sum()), float(p[m].mean()), float(o[m].mean())))
    return float(ece), float(mce), tabla


def ece_top(P, y, bins=5):
    P = np.asarray(P, float)
    return confiabilidad(P.max(axis=1), (P.argmax(axis=1) == _y(y)).astype(float), bins)


def ece_por_clase(P, y, bins=5):
    P, O = np.asarray(P, float), _uno(y)
    return float(np.mean([confiabilidad(P[:, k], O[:, k], bins)[0] for k in range(3)]))


def hosmer_lemeshow(p, o, grupos=5):
    p, o = np.asarray(p, float), np.asarray(o, float)
    h = 0.0
    for g in np.array_split(np.argsort(p, kind="stable"), grupos):
        n, e, obs = len(g), p[g].sum(), o[g].sum()
        h += (obs - e) ** 2 / max(e * (1 - e / n), 1e-12)
    return float(h), float(stats.chi2.sf(h, grupos - 2))


def auc(p, o):
    p, o = np.asarray(p, float), np.asarray(o, bool)
    r = stats.rankdata(p)
    n1, n0 = o.sum(), (~o).sum()
    return float((r[o].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def pr_auc(p, o):
    """Precision promedio (area bajo la curva precision-recall en escalera)."""
    p, o = np.asarray(p, float), np.asarray(o, float)
    orden = np.argsort(-p, kind="stable")
    precision = np.cumsum(o[orden]) / np.arange(1, len(p) + 1)
    return float((precision * o[orden]).sum() / o.sum())


def confusion(P, y):
    """Filas: resultado real; columnas: favorito del estimador."""
    c = np.zeros((3, 3), int)
    for a, b in zip(_y(y), np.asarray(P).argmax(axis=1)):
        c[a, b] += 1
    return c


def mcc(c):
    """Coeficiente de Matthews multiclase (Gorodkin 2004)."""
    c = np.asarray(c, float)
    t, p, s, ok = c.sum(axis=1), c.sum(axis=0), c.sum(), np.trace(c)
    den = sqrt((s * s - (p * p).sum()) * (s * s - (t * t).sum()))
    return float((ok * s - (t * p).sum()) / den) if den > 0 else 0.0


def pit(P, y, semilla=0):
    """PIT aleatorizado para un resultado ordinal (Czado, Gneiting y Held 2009) y valor p de KS contra uniforme."""
    P, y = np.asarray(P, float), _y(y)
    i = np.arange(len(y))
    alto = np.cumsum(P, axis=1)[i, y]
    u = alto - P[i, y] + _rng(semilla).random(len(y)) * P[i, y]
    return u, float(stats.kstest(u, "uniform").pvalue)


def mcnemar(acierto_a, acierto_b):
    a, b = np.asarray(acierto_a, bool), np.asarray(acierto_b, bool)
    n01, n10 = int((a & ~b).sum()), int((~a & b).sum())
    p = float(stats.binomtest(min(n01, n10), n01 + n10, 0.5).pvalue) if n01 + n10 else 1.0
    return n01, n10, p


# ---------------------------------------------------------------- comparacion de estimadores

def diebold_mariano(perdida_a, perdida_b):
    """DM a un paso con la correccion de Harvey, Leybourne y Newbold (1997). d = a - b; negativo favorece a A."""
    d = np.asarray(perdida_a, float) - np.asarray(perdida_b, float)
    n = len(d)
    if d.var(ddof=1) == 0:
        return float(d.mean()), 0.0, 1.0
    hln = d.mean() / sqrt(d.var(ddof=1) / n) * sqrt((n - 1) / n)
    return float(d.mean()), float(hln), float(2 * stats.t.sf(abs(hln), n - 1))


def bootstrap_grupos(d, grupos, B=20000, semilla=1):
    """Bootstrap por bloques: remuestrea concursos completos. Devuelve (media, IC 95%)."""
    d, g = np.asarray(d, float), np.asarray(grupos)
    ids = np.unique(g)
    S = np.array([d[g == i].sum() for i in ids])
    N = np.array([(g == i).sum() for i in ids])
    k = _rng(semilla).integers(0, len(ids), (B, len(ids)))
    m = S[k].sum(axis=1) / N[k].sum(axis=1)
    return float(d.mean()), tuple(float(x) for x in np.quantile(m, [0.025, 0.975]))


def bootstrap_estacionario(d, p=0.125, B=20000, semilla=2):
    """Politis y Romano (1994): bloques de largo geometrico con media 1/p."""
    d = np.asarray(d, float)
    n, rng = len(d), _rng(semilla)
    idx = np.empty((B, n), int)
    idx[:, 0] = rng.integers(0, n, B)
    nuevo, salto = rng.random((B, n)) < p, rng.integers(0, n, (B, n))
    for t in range(1, n):
        idx[:, t] = np.where(nuevo[:, t], salto[:, t], (idx[:, t - 1] + 1) % n)
    m = d[idx].mean(axis=1)
    return float(d.mean()), tuple(float(x) for x in np.quantile(m, [0.025, 0.975]))


def bootstrap_bayesiano(d, B=20000, semilla=3):
    """Rubin (1981): pesos Dirichlet(1, ..., 1). Devuelve (media, IC 95%, P(media < 0))."""
    m = _rng(semilla).dirichlet(np.ones(len(d)), B) @ np.asarray(d, float)
    return float(m.mean()), tuple(float(x) for x in np.quantile(m, [0.025, 0.975])), float((m < 0).mean())


def permutacion_signos(d, B=20000, semilla=4):
    """Prueba de permutacion pareada (cambio de signo) para media de diferencias igual a cero."""
    d = np.asarray(d, float)
    nulo = (_rng(semilla).choice([-1.0, 1.0], (B, len(d))) * d).mean(axis=1)
    return float((1 + (np.abs(nulo) >= abs(d.mean()) - 1e-15).sum()) / (B + 1))


def benjamini_hochberg(pvalores, q=0.10):
    p = np.asarray(pvalores, float)
    m = len(p)
    orden = np.argsort(p)
    aj = np.minimum.accumulate((p[orden] * m / np.arange(1, m + 1))[::-1])[::-1]
    ajustado = np.empty(m)
    ajustado[orden] = np.minimum(aj, 1.0)
    return ajustado, ajustado <= q


def bonferroni(pvalores):
    p = np.asarray(pvalores, float)
    return np.minimum(p * len(p), 1.0)


def reality_check(D, grupos, B=5000, semilla=5):
    """Reality Check de White (2000) y SPA consistente de Hansen (2005), con bootstrap por concursos.
    D: n x k con perdida(referencia) - perdida(retador); positivo = gano el retador.
    H0: ningun retador supera a la referencia. Devuelve (p_white, p_spa)."""
    D, g = np.asarray(D, float), np.asarray(grupos)
    n = len(D)
    ids = np.unique(g)
    filas = [np.where(g == i)[0] for i in ids]
    rng = _rng(semilla)
    media, sd = D.mean(axis=0), D.std(axis=0, ddof=1) + 1e-12
    v_white = sqrt(n) * media.max()
    v_spa = max(0.0, (sqrt(n) * media / sd).max())
    centro = np.where(media >= -sd * sqrt(2 * log(log(n)) / n), media, 0.0)  # recentrado de Hansen
    w = s = 0
    for _ in range(B):
        mb = D[np.concatenate([filas[j] for j in rng.integers(0, len(ids), len(ids))])].mean(axis=0)
        w += sqrt(n) * (mb - media).max() >= v_white
        s += max(0.0, (sqrt(n) * (mb - centro) / sd).max()) >= v_spa
    return w / B, s / B


# ---------------------------------------------------------------- calibracion

def _armar(modo, th):
    if modo == "temperatura":
        return np.exp(th[0]) * np.eye(3), np.zeros(3)
    if modo == "vector":
        return np.diag(th[:3]), np.r_[th[3:5], 0.0]
    return th[:9].reshape(3, 3), np.r_[th[9:11], 0.0]  # "matriz": calibracion Dirichlet sobre log-probabilidades


def _inicio(modo):
    return {"temperatura": np.zeros(1), "vector": np.r_[np.ones(3), 0.0, 0.0],
            "matriz": np.r_[np.eye(3).ravel(), 0.0, 0.0]}[modo]


def calibrar(P, y, modo="temperatura", l2=0.0):
    """p' = softmax(W log p + b). Maxima verosimilitud; con l2 > 0 es MAP con prior gaussiano en la identidad.
    temperatura: W = a I (a = 1/T); vector: W diagonal; matriz: W completa (Kull et al. 2019)."""
    L, y = _lp(P), _y(y)
    th0 = _inicio(modo)

    def nll(th):
        W, b = _armar(modo, th)
        Q = _softmax(L @ W.T + b)
        return -np.log(np.clip(Q[np.arange(len(y)), y], PISO, 1)).mean() + l2 * ((th - th0) ** 2).sum()

    r = optimize.minimize(nll, th0, method="L-BFGS-B")
    return {"modo": modo, "th": r.x, "nll": float(r.fun)}


def aplicar(cal, P):
    W, b = _armar(cal["modo"], cal["th"])
    return _softmax(_lp(P) @ W.T + b)


def logistica(X, o, l2=0.0):
    """Regresion logistica binaria por maxima verosimilitud. Devuelve (coeficientes con constante, errores
    estandar de la informacion de Fisher)."""
    X = np.column_stack([np.ones(len(o)), np.asarray(X, float)])
    o = np.asarray(o, float)

    def f(b):
        z = X @ b
        return (np.logaddexp(0, z) - o * z).sum() + l2 * (b[1:] ** 2).sum()

    b = optimize.minimize(f, np.zeros(X.shape[1]), method="BFGS").x
    pi = 1 / (1 + np.exp(-X @ b))
    info = X.T @ (X * (pi * (1 - pi))[:, None])
    return b, np.sqrt(np.diag(np.linalg.inv(info)))


def aplicar_logistica(b, X):
    X = np.column_stack([np.ones(len(X)), np.asarray(X, float)])
    return 1 / (1 + np.exp(-X @ b))


def platt(p, o):
    """logit(p') = a + b logit(p). b > 1: el pronostico es demasiado timido; b < 1: demasiado extremo."""
    return logistica(_logit(p)[:, None], o)


def beta_x(p):
    p = np.clip(np.asarray(p, float), PISO, 1 - PISO)
    return np.column_stack([np.log(p), -np.log(1 - p)])


def beta_cal(p, o):
    """Calibracion beta (Kull, Silva Filho y Flach 2017)."""
    return logistica(beta_x(p), o)


def isotonica(p, o):
    """Regresion isotonica por PAV. Devuelve (limite superior de cada bloque, valor del bloque)."""
    orden = np.argsort(p, kind="stable")
    bloques = []  # [suma, peso, x_max]
    for xi, vi in zip(np.asarray(p, float)[orden], np.asarray(o, float)[orden]):
        bloques.append([vi, 1.0, xi])
        while len(bloques) > 1 and bloques[-2][0] / bloques[-2][1] >= bloques[-1][0] / bloques[-1][1]:
            s, w, xm = bloques.pop()
            bloques[-1][0] += s
            bloques[-1][1] += w
            bloques[-1][2] = xm
    return np.array([b[2] for b in bloques]), np.array([b[0] / b[1] for b in bloques])


def aplicar_isotonica(cal, p):
    xs, vals = cal
    return vals[np.clip(np.searchsorted(xs, p, side="left"), 0, len(vals) - 1)]


def histograma(p, o, bins=5):
    cub = np.clip((np.asarray(p) * bins).astype(int), 0, bins - 1)
    o = np.asarray(o, float)
    return bins, np.array([o[cub == b].mean() if (cub == b).any() else (b + 0.5) / bins for b in range(bins)])


def aplicar_histograma(cal, p):
    bins, v = cal
    return v[np.clip((np.asarray(p) * bins).astype(int), 0, bins - 1)]


def venn_abers(p_cal, o_cal, p_nuevo):
    """Venn-Abers inductivo (Vovk y Petej 2014). Devuelve (p0, p1, p1 / (1 - p0 + p1))."""
    p0, p1 = [], []
    for x in np.atleast_1d(p_nuevo):
        for etiqueta, dest in ((0.0, p0), (1.0, p1)):
            cal = isotonica(np.r_[p_cal, x], np.r_[o_cal, etiqueta])
            dest.append(float(aplicar_isotonica(cal, np.array([x]))[0]))
    p0, p1 = np.array(p0), np.array(p1)
    return p0, p1, p1 / (1 - p0 + p1)


def ovr(ajustar, aplicar_uno, P_cal, y_cal, P_nuevo, piso=0.01):
    """Calibrador binario aplicado resultado por resultado y renormalizado. El piso evita probabilidad cero."""
    P_cal, P_nuevo, O = np.asarray(P_cal, float), np.asarray(P_nuevo, float), _uno(y_cal)
    Q = np.column_stack([aplicar_uno(ajustar(P_cal[:, k], O[:, k]), P_nuevo[:, k]) for k in range(3)])
    Q = np.clip(Q, piso, 1.0)
    return Q / Q.sum(axis=1, keepdims=True)


# ---------------------------------------------------------------- inferencia bayesiana y MCMC

def metropolis(logpost, iniciales, n=4000, paso=0.1, semilla=6):
    """Metropolis-Hastings de caminata aleatoria en una dimension. Devuelve (cadenas C x n, tasa de aceptacion)."""
    rng = _rng(semilla)
    cad, acept = np.empty((len(iniciales), n)), 0
    for c, x in enumerate(iniciales):
        lp = logpost(x)
        for t in range(n):
            prop = x + paso * rng.standard_normal()
            lq = logpost(prop)
            if np.log(rng.random()) < lq - lp:
                x, lp = prop, lq
                acept += 1
            cad[c, t] = x
    return cad, acept / (len(iniciales) * n)


def rhat(cad):
    """R-hat con cadenas partidas a la mitad (Gelman et al., BDA3)."""
    m = cad.shape[1] // 2
    s = np.vstack([cad[:, :m], cad[:, m:2 * m]])
    W = s.var(axis=1, ddof=1).mean()
    B = m * s.mean(axis=1).var(ddof=1)
    return float(sqrt(((m - 1) / m * W + B / m) / W))


def autocorrelacion(x, max_lag=200):
    x = np.asarray(x, float) - np.mean(x)
    v = (x * x).mean()
    return np.array([1.0] + [(x[:-k] * x[k:]).mean() / v for k in range(1, min(max_lag, len(x) - 1))])


def ess(cad):
    """Tamano efectivo de muestra con la secuencia inicial positiva de Geyer."""
    C, n = cad.shape
    rho = np.mean([autocorrelacion(c) for c in cad], axis=0)
    suma = 0.0
    for t in range(1, len(rho) - 1, 2):
        par = rho[t] + rho[t + 1]
        if par < 0:
            break
        suma += par
    return float(C * n / (1 + 2 * suma))


def resumen_posterior(m):
    m = np.asarray(m, float).ravel()
    q = np.quantile(m, [0.005, 0.025, 0.05, 0.5, 0.95, 0.975, 0.995])
    return {"media": float(m.mean()), "mediana": float(q[3]), "varianza": float(m.var()),
            "ic90": (float(q[2]), float(q[4])), "ic95": (float(q[1]), float(q[5])), "ic99": (float(q[0]), float(q[6]))}


def dirichlet_posterior(conteos, prior=0.5, n=100000, semilla=7):
    """Posterior Dirichlet de las tasas L/E/V con prior de Jeffreys. Un resumen por resultado."""
    m = _rng(semilla).dirichlet(np.asarray(conteos, float) + prior, n)
    return [resumen_posterior(m[:, k]) for k in range(3)]


# ---------------------------------------------------------------- prediccion conformal

def puntaje_conformal(P, y, puntaje="lac"):
    P, y = np.asarray(P, float), _y(y)
    py = P[np.arange(len(y)), y]
    if puntaje == "lac":
        return 1 - py
    return np.where(P >= py[:, None], P, 0).sum(axis=1)  # aps sin aleatorizar


def conformal_umbral(P_cal, y_cal, alfa, puntaje="lac"):
    s = np.sort(puntaje_conformal(P_cal, y_cal, puntaje))
    k = ceil((len(s) + 1) * (1 - alfa))
    return np.inf if k > len(s) else float(s[k - 1])


def conformal_conjuntos(P, q, puntaje="lac"):
    P = np.asarray(P, float)
    if puntaje == "lac":
        C = P >= 1 - q
    else:
        C = np.array([[P[i][P[i] >= P[i, k]].sum() <= q for k in range(3)] for i in range(len(P))])
    C[np.arange(len(P)), P.argmax(axis=1)] = True  # nunca vacio
    return C


# ---------------------------------------------------------------- simulacion

def poisson_binomial(c):
    d = np.array([1.0])
    for ci in c:
        d = np.convolve(d, [1 - ci, ci])
    return d


def intervalo_prediccion(dist, nivel=0.90):
    F = np.cumsum(dist)
    a = (1 - nivel) / 2
    return int(np.searchsorted(F, a - 1e-12)), int(np.searchsorted(F, 1 - a - 1e-12))


def mc_aciertos(c, n=10**6, semilla=8, metodo="simple", lote=10**6):
    """Distribucion de aciertos de un boleto por simulacion. metodo: simple, antitetico, sobol o lhs.
    Trabaja por lotes, asi 10^7 o 10^8 simulaciones caben en memoria. El mcse por resultado usa la formula
    de muestras independientes: exacto para simple, conservador para sobol y lhs; con antitetico usar se_media."""
    c = np.asarray(c, float)
    k, rng = len(c), _rng(semilla)
    if metodo == "sobol":
        lote = 2 ** int(np.log2(lote))  # Sobol pide bloques de tamano potencia de 2
    cuenta, s1, s2, hechos = np.zeros(k + 1), 0.0, 0.0, 0
    while hechos < n:
        m = min(lote, n - hechos)
        if metodo == "sobol":
            U = qmc.Sobol(k, scramble=True, rng=rng).random(m)
        elif metodo == "lhs":
            U = qmc.LatinHypercube(k, rng=rng).random(m)
        else:
            U = rng.random((m, k))
        X = (U < c).sum(axis=1)
        cuenta += np.bincount(X, minlength=k + 1)
        if metodo == "antitetico":
            X2 = ((1 - U) < c).sum(axis=1)
            cuenta += np.bincount(X2, minlength=k + 1)
            X = (X + X2) / 2.0
        s1 += X.sum()
        s2 += (X.astype(float) ** 2).sum()
        hechos += m
    dist = cuenta / cuenta.sum()
    media = s1 / hechos
    return {"dist": dist, "mcse": np.sqrt(dist * (1 - dist) / cuenta.sum()), "media": media,
            "se_media": sqrt(max(s2 / hechos - media ** 2, 0.0) / hechos)}


def p_todos_is(c, n=10**5, semilla=9, gamma=0.5):
    """P(cubrir todos los partidos) por muestreo de importancia (propuesta c**gamma) contra Monte Carlo simple.
    Devuelve (IS, mcse IS, simple, mcse simple, exacto)."""
    c = np.asarray(c, float)
    q, rng = c ** gamma, _rng(semilla)
    X = rng.random((n, len(c))) < q
    with np.errstate(divide="ignore", invalid="ignore"):
        w = np.where(X, c / q, (1 - c) / (1 - q)).prod(axis=1) * X.all(axis=1)
    Y = (rng.random((n, len(c))) < c).all(axis=1).astype(float)
    return (float(w.mean()), float(w.std(ddof=1) / sqrt(n)), float(Y.mean()), float(Y.std(ddof=1) / sqrt(n)),
            float(np.prod(c)))


def copula_gauss(c, rho, n=10**6, semilla=10, lote=10**6):
    """Aciertos con dependencia por copula gaussiana equicorrelacionada. Cada partido conserva su probabilidad
    marginal; rho = 0 es el supuesto de independencia que usa el resto del sistema."""
    c = np.asarray(c, float)
    k, rng = len(c), _rng(semilla)
    corte = stats.norm.ppf(np.clip(c, 1e-12, 1 - 1e-12))
    cuenta, hechos = np.zeros(k + 1), 0
    while hechos < n:
        m = min(lote, n - hechos)
        Z = sqrt(rho) * rng.standard_normal((m, 1)) + sqrt(1 - rho) * rng.standard_normal((m, k))
        cuenta += np.bincount((Z < corte).sum(axis=1), minlength=k + 1)
        hechos += m
    return cuenta / cuenta.sum()


def dispersion(obs, medias, varianzas):
    """Suma de (x - mu)^2 / s^2 ~ chi2(K) si los partidos son independientes y las probabilidades correctas.
    Devuelve (chi2, p, z del total, p del z)."""
    x, m, v = (np.asarray(a, float) for a in (obs, medias, varianzas))
    chi = float(((x - m) ** 2 / v).sum())
    z = float((x.sum() - m.sum()) / sqrt(v.sum()))
    return chi, float(stats.chi2.sf(chi, len(x))), z, float(2 * stats.norm.sf(abs(z)))


# ---------------------------------------------------------------- economia del boleto y riesgo

def combinaciones_esperadas(c, n_opciones):
    """E[numero de combinaciones del boleto con j aciertos]: coeficientes de prod_i (c_i x + n_i - c_i)."""
    pol = np.array([1.0])
    for ci, ni in zip(c, n_opciones):
        pol = np.convolve(pol, [ni - ci, ci])
    return pol


def combinaciones_reales(pega, n_opciones):
    """Numero de combinaciones con j aciertos dado que se sabe que partidos se cubrieron."""
    pol = np.array([1.0])
    for h, ni in zip(pega, n_opciones):
        pol = np.convolve(pol, [ni - 1, 1] if h else [ni])
    return np.r_[pol, np.zeros(len(n_opciones) + 1 - len(pol))]


def valor_esperado_boleto(c, n_opciones, premios, costo):
    """premios: {aciertos: pago por combinacion}. Devuelve pago esperado, rendimiento y P(cobrar algo)."""
    e = combinaciones_esperadas(c, n_opciones)
    pago = float(sum(e[j] * v for j, v in premios.items()))
    return {"pago_esperado": pago, "costo": costo, "rendimiento": pago / costo - 1,
            "p_cobrar": float(poisson_binomial(c)[min(premios):].sum())}


def pagos_simulados(c, n_opciones, premios, n=10**5, semilla=11):
    c, nop = np.asarray(c, float), np.asarray(n_opciones, float)
    k, rng = len(c), _rng(semilla)
    pega = rng.random((n, k)) < c
    coef = np.zeros((n, k + 1))
    coef[:, 0] = 1.0
    for i in range(k):
        h = pega[:, i]
        nuevo = coef * np.where(h, nop[i] - 1, nop[i])[:, None]
        nuevo[:, 1:] += coef[:, :-1] * h[:, None]
        coef = nuevo
    tabla = np.zeros(k + 1)
    for j, v in premios.items():
        tabla[j] = v
    return coef @ tabla


def kelly(prob, rend, fraccion=1.0):
    """Fraccion de Kelly: max E[log(1 + f R)]. Con E[R] <= 0 es 0. rend: rendimiento neto por peso (-1 = todo)."""
    prob, rend = np.asarray(prob, float), np.asarray(rend, float)
    if (prob * rend).sum() <= 0:
        return 0.0
    tope = 1.0 / -rend.min() if rend.min() < 0 else 1.0
    f = optimize.minimize_scalar(lambda f: -(prob * np.log1p(f * rend)).sum(), bounds=(0, tope * (1 - 1e-9)),
                                 method="bounded").x
    return float(fraccion * f)


def var_cvar(perdidas, nivel=0.95):
    x = np.asarray(perdidas, float)
    v = float(np.quantile(x, nivel))
    return v, float(x[x >= v].mean())


def ruina(pagos, costo, capital, semanas=52, n=20000, semilla=12):
    """Juego de papel: cada semana se compra un boleto si el capital alcanza. Devuelve
    (P(ruina), capital final mediano, caida maxima mediana)."""
    rng = _rng(semilla)
    cap = np.full(n, float(capital))
    pico, caida = cap.copy(), np.zeros(n)
    for _ in range(semanas):
        cap = cap + (cap >= costo) * (rng.choice(pagos, n) - costo)
        pico = np.maximum(pico, cap)
        caida = np.maximum(caida, (pico - cap) / pico)
    return float((cap < costo).mean()), float(np.median(cap)), float(np.median(caida))


# ---------------------------------------------------------------- ensambles

def pool_lineal(Ps, w):
    return sum(wi * np.asarray(P, float) for wi, P in zip(w, Ps))


def pool_log(Ps, w):
    return _softmax(sum(wi * _lp(P) for wi, P in zip(w, Ps)))


def pesos_bma(logliks):
    """Pesos posteriores con priors iguales: proporcionales a exp(log-verosimilitud)."""
    l = np.asarray(logliks, float)
    w = np.exp(l - l.max())
    return w / w.sum()


def pesos_stacking(Ps, y):
    """Stacking de distribuciones predictivas (Yao, Vehtari, Simpson y Gelman 2018)."""
    def f(z):
        w = np.exp(z - z.max())
        return logloss(pool_lineal(Ps, w / w.sum()), y).mean()

    z = optimize.minimize(f, np.zeros(len(Ps)), method="Nelder-Mead").x
    w = np.exp(z - z.max())
    return w / w.sum()


def pbo(R, bloques=6):
    """Probabilidad de sobreajuste del backtest por CSCV (Bailey, Borwein, Lopez de Prado y Zhu 2017).
    R: T x N, desempeno por periodo (mayor = mejor) de N configuraciones, en orden temporal."""
    R = np.asarray(R, float)
    N = R.shape[1]
    partes = np.array_split(np.arange(len(R)), bloques)
    lam = []
    for dentro_ids in combinations(range(bloques), bloques // 2):
        dentro = np.concatenate([partes[i] for i in dentro_ids])
        fuera = np.concatenate([partes[i] for i in range(bloques) if i not in dentro_ids])
        w = stats.rankdata(R[fuera].mean(axis=0))[R[dentro].mean(axis=0).argmax()] / (N + 1)
        lam.append(log(w / (1 - w)))
    lam = np.array(lam)
    return float((lam <= 0).mean()), lam


# ---------------------------------------------------------------- teoria de la informacion

def entropia(P):
    P = np.clip(np.asarray(P, float), 1e-15, 1)
    return -(P * np.log(P)).sum(axis=-1)


def kl(P, Q):
    P, Q = np.clip(np.asarray(P, float), 1e-15, 1), np.clip(np.asarray(Q, float), 1e-15, 1)
    return (P * np.log(P / Q)).sum(axis=-1)


def js(P, Q):
    Mm = (np.asarray(P, float) + np.asarray(Q, float)) / 2
    return 0.5 * kl(P, Mm) + 0.5 * kl(Q, Mm)


def wasserstein_ordinal(P, Q):
    """W1 entre distribuciones sobre L < E < V con distancia 1 entre categorias vecinas."""
    return np.abs(np.cumsum(np.asarray(P, float), axis=-1) - np.cumsum(np.asarray(Q, float), axis=-1))[..., :2].sum(axis=-1)


def informacion_mutua(c):
    """(informacion mutua, H(resultado), H(resultado | favorito)) en nats, desde la matriz de confusion."""
    J = np.asarray(c, float) / np.sum(c)
    pr, pf = J.sum(axis=1), J.sum(axis=0)
    with np.errstate(divide="ignore", invalid="ignore"):
        mi = float(np.nansum(J * np.log(J / np.outer(pr, pf))))
    h = float(entropia(pr))
    return mi, h, h - mi


# ---------------------------------------------------------------- deriva

def cusum(x, k=0.5, h=4.0):
    """CUSUM de Page (1954) para un aumento sostenido de x, escalado por su desviacion estandar.
    Devuelve (serie, indice de la primera alarma o None)."""
    z = np.asarray(x, float) / (np.std(x, ddof=1) + 1e-12)
    S, s, alarma = [], 0.0, None
    for t, v in enumerate(z):
        s = max(0.0, s + v - k)
        S.append(s)
        if alarma is None and s > h:
            alarma = t
    return np.array(S), alarma


def psi(a, b, bins=5):
    """Indice de estabilidad poblacional de b contra la base a (cortes por cuantiles de a)."""
    cortes = np.quantile(a, np.linspace(0, 1, bins + 1))[1:-1]
    pa = np.clip(np.bincount(np.searchsorted(cortes, a), minlength=bins) / len(a), 1e-4, None)
    pb = np.clip(np.bincount(np.searchsorted(cortes, b), minlength=bins) / len(b), 1e-4, None)
    return float(((pb - pa) * np.log(pb / pa)).sum())


# ---------------------------------------------------------------- distribuciones de goles y estado del reporte

def skellam_1x2(lh, la):
    """1X2 de dos Poisson independientes por la distribucion de Skellam (sin correccion de Dixon-Coles)."""
    d = stats.skellam(lh, la)
    return np.array([d.sf(0), d.pmf(0), d.cdf(-1)])


ESTADOS = ("Evidence insufficient", "High uncertainty", "Market efficient", "Potential statistical discrepancy",
           "Hypothesis under validation", "Historically validated model", "Prediction rejected")


def estado_partido(e, modelo_validado=False, umbral_ic=0.10):
    """Etiqueta del reporte por partido a partir de la salida de estimacion.estimar. umbral_ic es una
    convencion, no un valor validado."""
    p = np.asarray(e["p"], float)
    if p.min() < 0 or abs(p.sum() - 1) > 1e-6:
        return "Prediction rejected"
    if e["conf"] == "nula":
        return "Evidence insufficient"
    if e["ic"] >= umbral_ic:
        return "High uncertainty"
    mercado = e["comp"].get("mercado")
    if mercado is not None and list(e["pesos"]) == ["mercado"]:
        return "Market efficient"
    if modelo_validado:
        return "Historically validated model"
    if mercado is not None and np.abs(p - np.asarray(mercado)).max() >= e["ic"]:
        return "Potential statistical discrepancy"
    return "Hypothesis under validation"
