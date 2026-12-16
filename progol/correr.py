"""
Corre el modelo y arma el boleto de un Progol. Uso: python3 correr.py 2364
Lee concurso_<n>.py (entradas con fuente) y escribe salida_<n>.json.

Es el corredor único de aquí en adelante: junta lo que hacían correr_2362.py (modo completo: una fila
por casa, xG, público) y correr_2363.py (motor cuantitativo de cuant.py). Los corredores viejos se
quedan como registro de lo que se corrió en su momento.

Nada de aquí compra boletos ni mueve dinero: el boleto es una sugerencia.
"""
import glob
import importlib
import json
import re
import sys

import numpy as np

import boletos as B
import cuant as Q
import estimacion as E
import experimentos as X

LET = "LEV"


def pct(v):
    return "       -        " if v is None else f"{v[0]*100:5.1f}{v[1]*100:5.1f}{v[2]*100:5.1f} "


def posterior_temperatura(datos, n=4000, quemar=1000):
    """Posterior de la temperatura a en softmax(a ln p), con los concursos ya cerrados."""
    P, y = X.matriz([d for d in datos if d["final"] is not None], "final")
    L = Q._lp(P)

    def lp(t):
        return float(-Q.logloss(Q._softmax(np.exp(t) * L), y).sum() - 0.5 * (t / 0.5) ** 2)

    cad, _ = Q.metropolis(lp, [-0.8, -0.3, 0.3, 0.8], n=n, paso=0.35, semilla=21)
    return np.exp(cad[:, quemar:].ravel()), Q.rhat(cad[:, quemar:])


def premios_historicos(antes_de):
    """Premios por quiniela de los Progol cerrados antes de este concurso, por nivel de aciertos.
    Sirve solo para escenarios: Progol es pari-mutuel y el premio depende de la venta y de cuántos aciertan."""
    acum = {}
    for f in sorted(glob.glob("resultados_*.json")):
        m = re.fullmatch(r"resultados_(\d+)\.json", f)
        if not m or int(m.group(1)) >= antes_de:
            continue
        tabla = json.load(open(f)).get("oficial", {}).get("premios_progol") or []
        for nivel, _, premio in tabla:
            if premio:
                acum.setdefault(nivel, []).append(premio)
    return acum


def correr(n, escribir=True):
    C = importlib.import_module(f"concurso_{n}")
    filas = []
    print(f"{'':4}{'partido':27}{'casas':>5} {'mercado':>15}{'poisson':>16}{'FINAL L/E/V':>17}   ±  conf   margen  estado")
    for p in C.PARTIDOS:
        e = E.estimar(p, C)
        f = np.asarray(e["p"], float)
        estado = Q.estado_partido(e)
        mg = e["det"].get("margen")
        justo = Q.momio_justo(f)
        pub = p.get("publico")
        hay_pub = bool(pub) and sum(pub) > 0  # porcentajes oficiales de venta; ausentes o en ceros no son dato
        print(f"{p['id']:4}{(p['local'] + ' - ' + p['visita'])[:26]:27}{e['det'].get('casas', 0):5} "
              f"{pct(e['comp']['mercado'])}{pct(e['comp']['poisson'])}{f[0]*100:5.1f}{f[1]*100:5.1f}{f[2]*100:5.1f}"
              f"  {e['ic']*100:3.0f}  {e['conf']:5} {'' if mg is None else f'{mg*100:5.1f}%'}  {estado}")
        fila = dict(id=p["id"], local=p["local"], visita=p["visita"], p=f.tolist(), ic=e["ic"], conf=e["conf"],
                    comp=e["comp"], pesos=e["pesos"], det=e["det"], estado=estado,
                    publico=pub if hay_pub else [100 / 3] * 3, publico_real=hay_pub,
                    margen=mg, momio_justo=justo.tolist(), entropia=float(Q.entropia(f)))
        for k in ("fuente", "casas"):
            if k in p:
                fila["casas_promedio" if k == "casas" else k] = p[k]
        filas.append(fila)
    P = [f["p"] for f in filas]
    ids = [f["id"][1:] for f in filas]

    if all(f["publico_real"] for f in filas):
        print("\nProbabilidad propia entre porcentaje de venta (mayor que 1 = poco jugado por el público):")
        for f in filas:
            r = [f["p"][i] / max(f["publico"][i] / 100, 1e-9) for i in range(3)]
            print(f"  {f['id']:4}{f['local'][:14]:15} L {r[0]:4.2f}  E {r[1]:4.2f}  V {r[2]:4.2f}"
                  f"   público {f['publico'][0]:.0f}/{f['publico'][1]:.0f}/{f['publico'][2]:.0f}")

    # boleto: el de mayor P(14) dentro del tope (exhaustivo sobre las tablas oficiales de múltiples)
    b = B.mejor_por_probabilidad(P, B.PROGOL, C.TOPE)
    assert B.valido(b, B.PROGOL, C.TOPE)
    assert all(len(b[i]) == 3 for i, f in enumerate(filas) if f["conf"] == "nula"), "partido sin estimación sin triple"
    r = B.resumen(b, P, B.PROGOL)
    c = np.array(B.cobertura(b, P))
    nop = [len(x) for x in b]
    d = Q.poisson_binomial(c)
    r["p_10_o_mas"] = float(d[10:].sum())
    r["esperados"] = float(c.sum())
    print(f"\nBoleto (tope ${C.TOPE}): {r['dobles']} dobles, {r['triples']} triples, {r['combinaciones']} combinaciones, ${r['costo']}")
    print("   " + "  ".join(f"{i}:{x}" for i, x in zip(ids, r["picks"])))
    print(f"   exacto: P(14)={d[14]*100:.3f}%  P(13)={d[13]*100:.2f}%  P(12)={d[12]*100:.2f}%  P(>=10)={d[10:].sum()*100:.1f}%"
          f"  aciertos esperados {c.sum():.2f}  intervalo 90% {Q.intervalo_prediccion(d)}")
    print("   cobertura por partido: " + "  ".join(f"{i}:{x*100:.0f}%" for i, x in zip(ids, c)))

    # el mismo armado usando solo el mercado, para ver cuánto mueve el Poisson
    solo = None
    if any(f["comp"]["poisson"] is not None for f in filas):
        Pm = [f["comp"]["mercado"] or f["p"] for f in filas]
        bm = B.mejor_por_probabilidad(Pm, B.PROGOL, C.TOPE)
        solo = B.resumen(bm, Pm, B.PROGOL)
        solo["p14_con_final"] = float(B.prod(B.cobertura(bm, P)))
        print(f"   solo mercado: {'  '.join(f'{i}:{x}' for i, x in zip(ids, solo['picks']))}")
        print(f"   evaluado con las probabilidades finales: P(14)={solo['p14_con_final']*100:.3f}% (el boleto final da {d[14]*100:.3f}%)")

    # Monte Carlo: verificación del exacto con dos métodos de reducción de varianza
    mc = {}
    for metodo, m in (("simple", 10**7), ("antitetico", 10**7), ("sobol", 2**20)):
        s = Q.mc_aciertos(c, n=m, metodo=metodo, semilla=63)
        mc[metodo] = {"n": m, "p14": float(s["dist"][14]), "mcse_p14": float(s["mcse"][14]),
                      "p10mas": float(s["dist"][10:].sum()), "media": s["media"], "se_media": s["se_media"]}
        print(f"   MC {metodo:10} n={m:>9,}: P(14)={s['dist'][14]*100:.4f}% ± {s['mcse'][14]*100:.4f}  P(>=10)={s['dist'][10:].sum()*100:.2f}%"
              f"  media {s['media']:.4f} ± {s['se_media']:.4f}")
    is_ = Q.p_todos_is(c, n=200000, semilla=7)
    print(f"   P(14) por muestreo de importancia: {is_[0]*100:.4f}% ± {is_[1]*100:.4f} (simple: {is_[2]*100:.4f}% ± {is_[3]*100:.4f}; exacto {is_[4]*100:.4f}%)")

    # incertidumbre: intervalos por partido, posterior predictiva y conformal
    lo = hi = 1.0
    for i, f in enumerate(filas):
        if len(b[i]) < 3:
            lo *= max(0.01, c[i] - f["ic"])
            hi *= min(0.99, c[i] + f["ic"])
    # para calibrar solo cuentan los concursos jugados antes de este (importa al volver a correr uno viejo)
    datos = [x for x in X.cargar() if n not in X.ORDEN or x["orden"] < X.ORDEN.index(n)]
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

    # dependencia entre partidos: sensibilidad con cópula gaussiana
    cop = {}
    for rho in (0.0, 0.05, 0.10, 0.20):
        dd = Q.copula_gauss(c, rho, n=10**6, semilla=11)
        cop[rho] = {"p14": float(dd[14]), "p10mas": float(dd[10:].sum()), "p_menos_de_8": float(dd[:8].sum())}
        print(f"   cópula rho={rho:.2f}: P(14)={dd[14]*100:.3f}%  P(>=10)={dd[10:].sum()*100:.1f}%  P(<8)={dd[:8].sum()*100:.1f}%")

    # economía del boleto. El número esperado de combinaciones con j aciertos es exacto; el premio por
    # quiniela no: Progol es pari-mutuel y el premio baja cuando gana el favorito, que es cuando este
    # boleto acierta. Se dan dos escenarios (premio mínimo y promedio observados) y ninguno se toma como
    # valor esperado validado.
    hist = premios_historicos(int(n))
    p_min = {k: min(v) for k, v in hist.items()}
    p_prom = {k: float(np.mean(v)) for k, v in hist.items()}
    e = Q.combinaciones_esperadas(c, nop)
    print(f"\n   premios observados en {max(len(v) for v in hist.values())} Progol cerrados (un nivel sin ganador en un concurso no aporta dato)")
    print("   nivel  combinaciones esperadas  premio observado min / promedio / max   aporte min / promedio")
    for j in (14, 13, 12, 11, 10):
        print(f"   {j:5}  {e[j]:23.4f}  ${p_min[j]:>11,.0f} / ${p_prom[j]:>11,.0f} / ${max(hist[j]):>11,.0f}"
              f"   ${e[j]*p_min[j]:>6,.0f} / ${e[j]*p_prom[j]:>6,.0f}")
    ve_min = Q.valor_esperado_boleto(c, nop, p_min, r["costo"])
    ve_prom = Q.valor_esperado_boleto(c, nop, p_prom, r["costo"])
    chicos = {k: v for k, v in p_min.items() if k <= 12}
    ve_chicos = Q.valor_esperado_boleto(c, nop, chicos, r["costo"])
    pagos = Q.pagos_simulados(c, nop, p_min, n=200000, semilla=13)
    var, cvar = Q.var_cvar(r["costo"] - pagos, 0.95)
    pagos_prom = Q.pagos_simulados(c, nop, p_prom, n=200000, semilla=13)
    recupera = {"premio_minimo": float((pagos >= r["costo"]).mean()), "premio_promedio": float((pagos_prom >= r["costo"]).mean())}
    ruina = Q.ruina(pagos, r["costo"], capital=10 * r["costo"], semanas=52, n=20000, semilla=17)
    print(f"   pago esperado: ${ve_chicos['pago_esperado']:,.0f} solo con 10-12 y premio mínimo; ${ve_min['pago_esperado']:,.0f} con todo y premio mínimo;"
          f" ${ve_prom['pago_esperado']:,.0f} con promedios. Costo ${r['costo']}.")
    print(f"   P(no cobrar nada) {100 - ve_min['p_cobrar']*100:.1f}%. P(cobrar al menos el costo): {recupera['premio_minimo']*100:.1f}% con premios mínimos,"
          f" {recupera['premio_promedio']*100:.1f}% con premios promedio. Kelly: 0 por regla (no hay valor esperado validado).")
    print(f"   escenario premio mínimo, en papel: VaR 95% ${var:,.0f}, CVaR 95% ${cvar:,.0f}; 52 semanas con ${10*r['costo']:,}:"
          f" P(quedarse sin para el boleto) {ruina[0]*100:.0f}%, caída máxima mediana {ruina[2]*100:.0f}%")

    con_poisson = [f["id"] for f in filas if f["comp"]["poisson"] is not None]
    salida = {"progol": {"recomendado": r}, "revancha": {}, "partidos_rev": [], "partidos": filas, "solo_mercado": solo,
              "exacto": d.tolist(), "montecarlo": mc, "importancia_p14": list(is_), "sensibilidad_p14": [lo, hi],
              "predictiva_temperatura": pred.tolist(), "conformal": {str(k): v for k, v in conj.items()},
              "copula": {str(k): v for k, v in cop.items()},
              "economia": {"premios_historicos": hist, "combinaciones_esperadas": e.tolist(),
                           "escenario_solo_10_12_min": ve_chicos, "escenario_min": ve_min, "escenario_promedio": ve_prom,
                           "kelly": 0.0, "nota_kelly": "0 por regla: el valor esperado depende del premio pari-mutuel, que no está validado",
                           "p_recupera_costo": recupera, "var95": var, "cvar95": cvar, "ruina_papel": list(ruina)},
              "nota": ("final = mercado en todos los partidos: no hubo xG con muestra suficiente" if not con_poisson
                       else "el Poisson entra en " + ", ".join(con_poisson) + "; en el resto final = mercado")}
    if escribir:
        json.dump(salida, open(f"salida_{n}.json", "w"), indent=1, ensure_ascii=False, default=X._json)
    return salida


if __name__ == "__main__":
    if len(sys.argv) != 2 or not sys.argv[1].isdigit():
        sys.exit("uso: python3 correr.py <número de Progol>, por ejemplo 2364")
    correr(sys.argv[1])
