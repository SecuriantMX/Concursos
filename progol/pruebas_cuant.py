"""
Pruebas de cuant.py. Cada prueba compara contra un valor conocido, una enumeracion exhaustiva o el
calculo exacto. Corre sola (python3 pruebas_cuant.py) y tambien desde pruebas.py.
"""
from itertools import product

import numpy as np

import boletos as B
import cuant as Q
import modelo as M

R = np.random.default_rng(2024)


def _sintetico(n=4000, semilla=0):
    """Probabilidades verdaderas y resultados sacados de ellas: un pronostico bien calibrado por construccion."""
    rng = np.random.default_rng(semilla)
    P = rng.dirichlet([3, 2, 2.5], n)
    y = np.array([rng.choice(3, p=p) for p in P])
    return P, y


def prueba_devig():
    m = [2.10, 3.40, 3.60]
    for nombre, f in Q.DEVIG.items():
        p = f(m)
        assert abs(p.sum() - 1) < 1e-9 and (p > 0).all(), nombre
        assert p[0] > p[1] and p[0] > p[2], nombre
    assert np.allclose(Q.devig_shin(m), M.shin(m)[0])
    justo = [2.0, 4.0, 4.0]  # sin margen: todos los metodos devuelven 1/momio
    for f in Q.DEVIG.values():
        assert np.allclose(f(justo), [0.5, 0.25, 0.25])
    assert abs(Q.margen(m) - (1 / 2.1 + 1 / 3.4 + 1 / 3.6 - 1)) < 1e-12
    # el aditivo quita lo mismo a cada resultado; el multiplicativo, en proporcion
    q = 1 / np.array(m)
    assert np.allclose(q - Q.devig_aditivo(m), (q.sum() - 1) / 3)
    p, sd = Q.consenso([m, [2.0, 3.5, 3.7]])
    assert abs(p.sum() - 1) < 1e-12 and sd.shape == (3,)


def prueba_limpieza():
    filas = [[2.1, 3.4, 3.6, "Bet365"], [2.1, 3.4, 3.6, "Unibet"], [2.0, 3.3, 3.5, "Average"],
             [2.0, 3.3, 3.5, "bet365"], [1.5, 2.0, 3.0, "Mala"], [2.05, 3.45, 3.55, "Pinnacle"]]
    ok, fuera = Q.limpiar_filas(filas)
    assert [f[3] for f in ok] == ["Bet365", "Pinnacle"], ok
    assert len(fuera) == 4


def prueba_puntajes():
    y = np.array([0, 1])
    P = np.array([[1.0, 0, 0], [1 / 3, 1 / 3, 1 / 3]])
    assert np.allclose(Q.brier(P, y), [0, 2 / 3])
    assert np.allclose(Q.rps(P, y), [0, 1 / 9])
    assert np.allclose(Q.logloss(P, y), [0, np.log(3)])
    # el RPS castiga mas fallar por dos categorias que por una
    assert Q.rps(np.array([[0, 0, 1.0]]), [0])[0] > Q.rps(np.array([[0, 1.0, 0]]), [0])[0]
    assert abs(Q.skill([0.5], [1.0]) - 0.5) < 1e-12


def prueba_calibracion_medidas():
    P, y = _sintetico()
    ece, mce, tabla = Q.ece_top(P, y, bins=10)
    assert ece < 0.04 and sum(t[2] for t in tabla) == len(y)
    o = (y == 0).astype(float)
    assert Q.hosmer_lemeshow(P[:, 0], o, 10)[1] > 0.001
    assert Q.pit(P, y)[1] > 0.001
    # pronostico malo: todo al local con 0.9
    Pm = np.tile([0.9, 0.05, 0.05], (len(y), 1))
    assert Q.ece_top(Pm, y)[0] > 0.3 and Q.pit(Pm, y)[1] < 1e-6


def prueba_discriminacion():
    p = np.array([0.1, 0.4, 0.35, 0.8])
    o = np.array([0, 0, 1, 1])
    pares = [(a, b) for a in p[o == 1] for b in p[o == 0]]
    bruto = np.mean([1.0 if a > b else 0.5 if a == b else 0.0 for a, b in pares])
    assert abs(Q.auc(p, o) - bruto) < 1e-12
    assert abs(Q.pr_auc(np.array([0.9, 0.8, 0.1]), np.array([1, 1, 0])) - 1.0) < 1e-12
    c = Q.confusion(np.eye(3)[[0, 1, 2, 0]], [0, 1, 2, 0])
    assert Q.mcc(c) == 1.0 and np.trace(c) == 4
    mi, h, h_cond = Q.informacion_mutua(c)
    assert abs(mi - h) < 1e-9 and abs(h_cond) < 1e-9
    assert Q.mcnemar([1, 1, 0, 1], [1, 1, 0, 1])[2] == 1.0


def prueba_comparacion():
    d0 = R.normal(0, 1, 300)
    assert Q.diebold_mariano(d0, d0)[2] == 1.0
    a, b = R.normal(0, 1, 300), R.normal(0, 1, 300)
    media, hln, p = Q.diebold_mariano(a - 0.5, b)
    assert media < 0 and hln < 0 and p < 0.01
    g = np.repeat(np.arange(30), 10)
    m, (lo, hi) = Q.bootstrap_grupos(a, g, B=3000)
    assert lo < m < hi
    m, (lo, hi) = Q.bootstrap_estacionario(a, B=3000)
    assert lo < m < hi
    m, (lo, hi), pneg = Q.bootstrap_bayesiano(a - 1, B=3000)
    assert hi < 0 and pneg > 0.99
    assert Q.permutacion_signos(R.normal(1, 1, 50), B=3000) < 0.01
    assert Q.permutacion_signos(R.normal(0, 1, 50), B=3000) > 0.001


def prueba_multiples():
    p = np.array([0.01, 0.04, 0.03, 0.2])
    aj, rech = Q.benjamini_hochberg(p, q=0.05)
    # a mano: ordenados 0.01, 0.03, 0.04, 0.2 -> p*4/k = 0.04, 0.06, 0.0533, 0.2 -> minimo acumulado desde arriba
    assert np.allclose(aj, [0.04, 0.16 / 3, 0.16 / 3, 0.2]) and list(rech) == [True, False, False, False]
    assert np.allclose(Q.bonferroni(p), [0.04, 0.16, 0.12, 0.8])


def prueba_reality_check():
    g = np.repeat(np.arange(40), 5)
    nulo = R.normal(0, 1, (200, 3))
    bueno = nulo.copy()
    bueno[:, 0] += 0.6
    assert Q.reality_check(bueno, g, B=1500)[0] < 0.05
    assert Q.reality_check(nulo - 0.3, g, B=1500)[1] > 0.2


def prueba_calibradores():
    P, y = _sintetico(3000)
    Pt = Q._softmax(np.log(P) * 2.0)  # demasiado extremo: la temperatura debe salir cerca de 1/2
    cal = Q.calibrar(Pt, y, "temperatura")
    assert abs(np.exp(cal["th"][0]) - 0.5) < 0.08
    for modo in ("vector", "matriz"):
        c = Q.calibrar(Pt, y, modo)
        assert c["nll"] <= Q.logloss(Pt, y).mean() + 1e-9
        assert np.allclose(Q.aplicar(c, Pt).sum(axis=1), 1)
    # con l2 grande la matriz no se mueve de la identidad
    c = Q.calibrar(Pt, y, "matriz", l2=1e4)
    assert np.allclose(Q.aplicar(c, Pt), Pt, atol=1e-3)
    xs, v = Q.isotonica(np.array([0.1, 0.2, 0.3, 0.4]), np.array([0, 1, 0, 1.0]))
    assert np.allclose(v, [0, 0.5, 1]) and np.all(np.diff(v) >= 0)
    p0, p1, pva = Q.venn_abers(P[:500, 0], (y[:500] == 0).astype(float), np.array([0.2, 0.6]))
    assert (p0 <= p1 + 1e-12).all() and ((pva >= 0) & (pva <= 1)).all()
    b, se = Q.platt(P[:, 0], (y == 0).astype(float))
    assert abs(b[1] - 1) < 3 * se[1] + 0.05  # calibrado: pendiente cerca de 1
    Qo = Q.ovr(Q.beta_cal, lambda b, p: Q.aplicar_logistica(b[0], Q.beta_x(p)), P[:2000], y[:2000], P[2000:])
    assert np.allclose(Qo.sum(axis=1), 1)
    Qh = Q.ovr(Q.histograma, Q.aplicar_histograma, P[:2000], y[:2000], P[2000:])
    assert np.allclose(Qh.sum(axis=1), 1)


def prueba_mcmc():
    cad, acept = Q.metropolis(lambda x: -0.5 * x * x, [-3, -1, 1, 3], n=4000, paso=2.0)
    s = cad[:, 1000:]
    assert abs(s.mean()) < 0.15 and abs(s.std() - 1) < 0.1 and 0.2 < acept < 0.7
    assert Q.rhat(s) < 1.05 and Q.ess(s) > 500
    malo = np.vstack([R.normal(0, 1, 1000), R.normal(5, 1, 1000)])
    assert Q.rhat(malo) > 1.5
    r = Q.dirichlet_posterior([40, 25, 25])
    assert abs(r[0]["media"] - 40.5 / 91.5) < 0.005 and r[0]["ic99"][0] < r[0]["ic95"][0] < r[0]["ic90"][0]


def prueba_conformal():
    P, y = _sintetico(6000, semilla=3)
    for punt in ("lac", "aps"):
        q = Q.conformal_umbral(P[:3000], y[:3000], 0.2, punt)
        C = Q.conformal_conjuntos(P[3000:], q, punt)
        cob = C[np.arange(3000), y[3000:]].mean()
        assert cob >= 0.8 - 0.025 and C.any(axis=1).all(), (punt, cob)
    assert Q.conformal_umbral(P[:5], y[:5], 0.01) == np.inf


def prueba_simulacion():
    c = np.array([0.55, 0.6, 0.7, 0.45, 0.9, 0.8, 0.5, 0.65, 0.75, 0.6, 0.85, 0.5, 0.7, 0.6])
    exacta = Q.poisson_binomial(c)
    assert np.allclose(exacta, B.dist_aciertos(list(c)))
    simple = None
    for metodo in ("simple", "antitetico", "sobol", "lhs"):
        r = Q.mc_aciertos(c, n=2 ** 17, metodo=metodo, lote=2 ** 15)
        assert (np.abs(r["dist"] - exacta) <= 5 * r["mcse"] + 1e-4).all(), metodo
        assert abs(r["media"] - c.sum()) < 5 * r["se_media"] + 1e-3, metodo
        if metodo == "simple":
            simple = r["se_media"]
        if metodo == "antitetico":
            assert r["se_media"] < simple
    lo, hi = Q.intervalo_prediccion(exacta, 0.9)
    assert exacta[lo:hi + 1].sum() >= 0.9
    est, se, mc, se_mc, ex = Q.p_todos_is(c, n=50000)
    assert abs(est - ex) < 5 * se and se < se_mc


def prueba_copula():
    c = np.array([0.6, 0.7, 0.5, 0.8, 0.65])
    d0 = Q.copula_gauss(c, 0.0, n=200000)
    assert np.abs(d0 - Q.poisson_binomial(c)).max() < 0.005
    d2 = Q.copula_gauss(c, 0.3, n=200000)
    assert d2[-1] > d0[-1] and d2[0] > d0[0]  # la dependencia engorda las dos colas
    assert abs((d2 * np.arange(6)).sum() - c.sum()) < 0.01  # sin cambiar la media
    chi, p, z, pz = Q.dispersion([9, 8], [8.6, 8.4], [2.0, 2.1])
    assert p > 0.5 and pz > 0.5


def prueba_economia_boleto():
    P = [[0.5, 0.3, 0.2], [0.4, 0.35, 0.25], [0.6, 0.25, 0.15], [0.3, 0.3, 0.4]]
    b = [[0], [0, 1], [0, 1, 2], [2]]
    c = B.cobertura(b, P)
    n = [len(x) for x in b]
    esperado = np.zeros(5)
    for res in product(range(3), repeat=4):
        pr = np.prod([P[i][r] for i, r in enumerate(res)])
        for combo in product(*b):
            esperado[sum(r == s for r, s in zip(res, combo))] += pr
    assert np.allclose(Q.combinaciones_esperadas(c, n), esperado)
    # resultado real elegido para que el boleto pegue en 1, 3 y 4 y falle en 2
    res = [0, 2, 1, 2]
    real = np.zeros(5)
    for combo in product(*b):
        real[sum(r == s for r, s in zip(res, combo))] += 1
    assert np.allclose(Q.combinaciones_reales([True, False, True, True], n), real)
    premios = {3: 100.0, 4: 1000.0}
    ve = Q.valor_esperado_boleto(c, n, premios, costo=6 * 15)
    assert abs(ve["pago_esperado"] - (esperado[3] * 100 + esperado[4] * 1000)) < 1e-9
    pagos = Q.pagos_simulados(c, n, premios, n=200000)
    assert abs(pagos.mean() - ve["pago_esperado"]) < 5 * pagos.std() / np.sqrt(len(pagos))


def prueba_riesgo():
    assert Q.kelly([0.4, 0.6], [-1, -0.2]) == 0.0
    assert abs(Q.kelly([0.4, 0.6], [-1, 1]) - 0.2) < 1e-4
    x = np.arange(1, 101, dtype=float)
    v, cv = Q.var_cvar(x, 0.95)
    assert abs(v - 95.05) < 1e-9 and cv > v
    pr, med, caida = Q.ruina(np.array([0.0] * 99 + [50.0]), 15, 100, semanas=20, n=2000)
    assert pr > 0.9 and caida > 0.8


def prueba_ensambles():
    P, y = _sintetico(2000, semilla=5)
    ruido = np.full_like(P, 1 / 3)
    w = Q.pesos_stacking([P, ruido], y)
    assert abs(w.sum() - 1) < 1e-9 and w[0] > 0.8
    wb = Q.pesos_bma([-Q.logloss(P, y).sum(), -Q.logloss(ruido, y).sum()])
    assert wb[0] > 0.999
    assert np.allclose(Q.pool_log([P, P], [0.5, 0.5]), P)
    assert np.allclose(Q.pool_lineal([P, ruido], [1, 0]), P)


def prueba_pbo():
    # con puro ruido el mejor dentro de muestra cae en cualquier lugar fuera: PBO promedio de 1/2
    v = [Q.pbo(np.random.default_rng(s).normal(0, 1, (240, 8)), bloques=8)[0] for s in range(40)]
    assert 0.4 < np.mean(v) < 0.6 and len(Q.pbo(R.normal(0, 1, (240, 8)), bloques=8)[1]) == 70
    ruido = R.normal(0, 1, (240, 8))
    real = ruido.copy()
    real[:, 3] += 1.0
    assert Q.pbo(real, bloques=8)[0] < 0.05


def prueba_informacion():
    p, q = np.array([0.5, 0.3, 0.2]), np.array([0.2, 0.3, 0.5])
    assert abs(Q.kl(p, p)) < 1e-12 and Q.kl(p, q) > 0
    assert abs(Q.js(p, q) - Q.js(q, p)) < 1e-12 and Q.js(p, q) <= np.log(2)
    assert abs(Q.wasserstein_ordinal([1, 0, 0], [0, 0, 1]) - 2) < 1e-12
    assert abs(Q.entropia([1 / 3] * 3) - np.log(3)) < 1e-12


def prueba_deriva():
    x = np.r_[R.normal(0, 1, 60), R.normal(2, 1, 30)]
    S, alarma = Q.cusum(x)
    assert alarma is not None and alarma >= 55
    a = R.normal(0, 1, 2000)
    assert Q.psi(a, R.normal(0, 1, 2000)) < 0.02 and Q.psi(a, R.normal(1, 1, 2000)) > 0.2


def prueba_skellam():
    lh, la = 1.5, 1.1
    assert np.allclose(Q.skellam_1x2(lh, la), M.p1x2(lh, la, 0.0), atol=2e-3)


def prueba_estado():
    base = dict(p=[0.5, 0.3, 0.2], conf="alta", ic=0.03, comp={"mercado": [0.5, 0.3, 0.2]}, pesos={"mercado": 1})
    assert Q.estado_partido(base) == "Market efficient"
    assert Q.estado_partido(dict(base, conf="nula")) == "Evidence insufficient"
    assert Q.estado_partido(dict(base, ic=0.12)) == "High uncertainty"
    assert Q.estado_partido(dict(base, p=[0.6, 0.3, 0.2])) == "Prediction rejected"
    mezcla = dict(base, p=[0.56, 0.26, 0.18], pesos={"mercado": 0.8, "poisson": 0.2})
    assert Q.estado_partido(mezcla) == "Potential statistical discrepancy"
    assert all(e in Q.ESTADOS for e in ("Market efficient", "Prediction rejected"))


if __name__ == "__main__":
    for nombre, f in sorted(globals().items()):
        if nombre.startswith("prueba_"):
            f()
            print("ok ", nombre)
