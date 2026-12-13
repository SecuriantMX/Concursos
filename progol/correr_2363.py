"""
Progol 2363 con el motor cuantitativo (cuant.py). Uso: python3 correr_2363.py
Escribe salida_2363.json. Nada de aqui compra boletos ni mueve dinero: el boleto es una sugerencia.
"""
import json

import numpy as np

import boletos as B
import cuant as Q
import estimacion as E
import experimentos as X
import modelo as M
import concurso_2363 as C

LET = "LEV"


def posterior_temperatura(datos, n=4000, quemar=1000):
    P, y = X.matriz([d for d in datos if d["final"] is not None], "final")
    L = Q._lp(P)

    def lp(t):
        return float(-Q.logloss(Q._softmax(np.exp(t) * L), y).sum() - 0.5 * (t / 0.5) ** 2)

    cad, _ = Q.metropolis(lp, [-0.8, -0.3, 0.3, 0.8], n=n, paso=0.35, semilla=21)
    return np.exp(cad[:, quemar:].ravel()), Q.rhat(cad[:, quemar:])


def premios_historicos():
    """Premio promedio por quiniela en cada nivel, de los Progol cerrados. Es una estimacion: Progol es
    pari-mutuel y el premio depende de cuantos aciertan y de la venta."""
    acum = {}
    for n in ("2359", "2360", "2361", "2362"):
        for nivel, ganadores, premio in json.load(open(f"resultados_{n}.json"))["oficial"]["premios_progol"]:
            if premio:
                acum.setdefault(nivel, []).append(premio)
    return acum


if __name__ == "__main__":
    filas = []
    print(f"{'':4}{'partido':30}{'L':>6}{'E':>6}{'V':>6}  margen  ±   momio justo L/E/V      estado")
    for p in C.PARTIDOS:
        e = E.estimar(p, C)
        f = np.asarray(e["p"])
        estado = Q.estado_partido(e)
        mg = Q.margen(p["momios"][0])
        justo = Q.momio_justo(f)
        print(f"{p['id']:4}{(p['local'] + ' - ' + p['visita'])[:29]:30}{f[0]*100:6.1f}{f[1]*100:6.1f}{f[2]*100:6.1f}"
              f"  {mg*100:5.1f}%  {e['ic']*100:2.0f}  {justo[0]:5.2f} {justo[1]:5.2f} {justo[2]:5.2f}   {estado}")
        filas.append(dict(id=p["id"], local=p["local"], visita=p["visita"], p=f.tolist(), ic=e["ic"], conf=e["conf"],
                          comp=e["comp"], pesos=e["pesos"], det=e["det"], estado=estado, casas_promedio=p["casas"], publico=[100 / 3] * 3, publico_real=False,
                          margen=mg, momio_justo=justo.tolist(), entropia=float(Q.entropia(f)), fuente=p["fuente"]))
    P = [f["p"] for f in filas]
    ids = [f["id"][1:] for f in filas]

    # boleto: el de mayor P(14) dentro del tope (exhaustivo sobre las tablas oficiales de multiples)
    b = B.mejor_por_probabilidad(P, B.PROGOL, C.TOPE)
    assert B.valido(b, B.PROGOL, C.TOPE)
    r = B.resumen(b, P, B.PROGOL)
    c = np.array(B.cobertura(b, P))
    nop = [len(x) for x in b]
    d = Q.poisson_binomial(c)
    print(f"\nBoleto: {r['dobles']} dobles, {r['triples']} triples, {r['combinaciones']} combinaciones, ${r['costo']}")
    print("   " + "  ".join(f"{i}:{x}" for i, x in zip(ids, r["picks"])))
    print(f"   exacto: P(14)={d[14]*100:.3f}%  P(13)={d[13]*100:.2f}%  P(12)={d[12]*100:.2f}%  P(>=10)={d[10:].sum()*100:.1f}%"
          f"  aciertos esperados {c.sum():.2f}  intervalo 90% {Q.intervalo_prediccion(d)}")

    # Monte Carlo: verificacion del exacto con 10^7 simulaciones y dos metodos de reduccion de varianza
    mc = {}
    for metodo, n in (("simple", 10**7), ("antitetico", 10**7), ("sobol", 2**20)):
        s = Q.mc_aciertos(c, n=n, metodo=metodo, semilla=63)
        mc[metodo] = {"n": n, "p14": float(s["dist"][14]), "mcse_p14": float(s["mcse"][14]),
                      "p10mas": float(s["dist"][10:].sum()), "media": s["media"], "se_media": s["se_media"]}
        print(f"   MC {metodo:10} n={n:>9,}: P(14)={s['dist'][14]*100:.4f}% ± {s['mcse'][14]*100:.4f}  P(>=10)={s['dist'][10:].sum()*100:.2f}%"
              f"  media {s['media']:.4f} ± {s['se_media']:.4f}")
    is_ = Q.p_todos_is(c, n=200000, semilla=7)
    print(f"   P(14) por muestreo de importancia: {is_[0]*100:.4f}% ± {is_[1]*100:.4f} (simple: {is_[2]*100:.4f}% ± {is_[3]*100:.4f}; exacto {is_[4]*100:.4f}%)")

    # incertidumbre: intervalos por partido, posterior predictiva y conformal
    lo = hi = 1.0
    for i, f in enumerate(filas):
        if len(b[i]) < 3:
            lo *= max(0.01, c[i] - f["ic"])
            hi *= min(0.99, c[i] + f["ic"])
    datos = X.cargar()
    a, rh = posterior_temperatura(datos)
    rng = np.random.default_rng(5)
    pred = np.zeros(15)
    La = np.log(np.array(P))
    for ai in rng.choice(a, 2000, replace=False):
        Pa = Q._softmax(ai * La)
        pred += Q.poisson_binomial(np.array(B.cobertura(b, Pa.tolist())))
    pred /= 2000
    print(f"\n   P(14) con cada partido en el borde de su intervalo: {lo*100:.3f}% a {hi*100:.3f}%")
    print(f"   predictiva integrando la temperatura (R-hat {rh:.3f}): P(14)={pred[14]*100:.3f}%  P(>=10)={pred[10:].sum()*100:.1f}%")
    Pall, yall = X.matriz([x for x in datos if x["final"] is not None], "final")
    conj = {}
    for alfa in (0.10, 0.20, 0.33):
        q = Q.conformal_umbral(Pall, yall, alfa)
        Cj = Q.conformal_conjuntos(np.array(P), q)
        conj[alfa] = ["".join(LET[k] for k in range(3) if row[k]) for row in Cj]
        print(f"   conjuntos conformales al {100*(1-alfa):.0f}% (umbral con {len(yall)} partidos): " + "  ".join(f"{i}:{s}" for i, s in zip(ids, conj[alfa])))

    # dependencia entre partidos: sensibilidad con copula gaussiana
    cop = {}
    for rho in (0.0, 0.05, 0.10, 0.20):
        dd = Q.copula_gauss(c, rho, n=10**6, semilla=11)
        cop[rho] = {"p14": float(dd[14]), "p10mas": float(dd[10:].sum()), "p_menos_de_8": float(dd[:8].sum())}
        print(f"   copula rho={rho:.2f}: P(14)={dd[14]*100:.3f}%  P(>=10)={dd[10:].sum()*100:.1f}%  P(<8)={dd[:8].sum()*100:.1f}%")

    # economia del boleto. El numero esperado de combinaciones con j aciertos es exacto; el premio por
    # quiniela no: Progol es pari-mutuel y el premio baja cuando gana el favorito, que es cuando este
    # boleto acierta. Con 4 concursos esa relacion no se puede estimar, asi que se dan dos escenarios
    # (premio minimo y promedio observados) y ninguno se toma como valor esperado validado.
    hist = premios_historicos()
    p_min = {k: min(v) for k, v in hist.items()}
    p_prom = {k: float(np.mean(v)) for k, v in hist.items()}
    e = Q.combinaciones_esperadas(c, nop)
    print("\n   nivel  combinaciones esperadas  premio observado min / promedio / max   aporte min / promedio")
    for j in (14, 13, 12, 11, 10):
        print(f"   {j:5}  {e[j]:23.4f}  ${p_min[j]:>11,.0f} / ${p_prom[j]:>11,.0f} / ${max(hist[j]):>11,.0f}"
              f"   ${e[j]*p_min[j]:>6,.0f} / ${e[j]*p_prom[j]:>6,.0f}")
    ve_min = Q.valor_esperado_boleto(c, nop, p_min, r["costo"])
    ve_prom = Q.valor_esperado_boleto(c, nop, p_prom, r["costo"])
    chicos = {k: v for k, v in p_min.items() if k <= 12}
    ve_chicos = Q.valor_esperado_boleto(c, nop, chicos, r["costo"])
    pagos = Q.pagos_simulados(c, nop, p_min, n=200000, semilla=13)
    var, cvar = Q.var_cvar(r["costo"] - pagos, 0.95)
    ruina = Q.ruina(pagos, r["costo"], capital=10 * r["costo"], semanas=52, n=20000, semilla=17)
    print(f"   pago esperado: ${ve_chicos['pago_esperado']:,.0f} solo con 10-12 y premio minimo; ${ve_min['pago_esperado']:,.0f} con todo y premio minimo;"
          f" ${ve_prom['pago_esperado']:,.0f} con promedios. Costo ${r['costo']}.")
    print(f"   P(no cobrar nada) {100 - ve_min['p_cobrar']*100:.1f}%. Kelly: 0 por regla (no hay valor esperado validado).")
    print(f"   escenario premio minimo, en papel: VaR 95% ${var:,.0f}, CVaR 95% ${cvar:,.0f}; 52 semanas con ${10*r['costo']:,}:"
          f" P(quedarse sin para el boleto) {ruina[0]*100:.0f}%, caida maxima mediana {ruina[2]*100:.0f}%")
    ve = {"escenario_solo_10_12_min": ve_chicos, "escenario_min": ve_min, "escenario_promedio": ve_prom}
    f_kelly = 0.0
    salida = {"progol": {"recomendado": r}, "revancha": {}, "partidos_rev": [], "partidos": filas, "exacto": d.tolist(), "montecarlo": mc,
              "importancia_p14": list(is_), "sensibilidad_p14": [lo, hi], "predictiva_temperatura": pred.tolist(),
              "conformal": {str(k): v for k, v in conj.items()}, "copula": {str(k): v for k, v in cop.items()},
              "economia": {"premios_historicos": hist, "combinaciones_esperadas": e.tolist(), **ve, "kelly": f_kelly,
                           "nota_kelly": "0 por regla: el valor esperado depende del premio pari-mutuel, que no esta validado", "var95": var, "cvar95": cvar,
                           "ruina_papel": list(ruina)},
              "nota": "final = mercado en todos los partidos: no hubo xG ni Elo en este concurso"}
    json.dump(salida, open("salida_2363.json", "w"), indent=1, ensure_ascii=False, default=X._json)
