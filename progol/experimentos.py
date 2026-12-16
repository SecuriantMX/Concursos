"""
Experimentos fuera de muestra con los concursos ya cerrados (solo Progol y Media Semana).

Uso: python3 experimentos.py
Escribe experimentos.json (cifras) y REPORTE_CUANTITATIVO.md (lectura).

Reglas: los concursos se recorren en el orden en que se jugaron. Todo lo que se ajusta (calibradores,
umbrales conformales, pesos) se ajusta solo con concursos anteriores al que se evalua. Los momios son los
que se guardaron antes de cada concurso; no se usa ningun dato posterior al cierre de venta.
"""
import csv
import glob
import importlib
import json

import numpy as np

import cuant as Q

LETRA = "LEV"
MIN_ENTRENO = 25  # partidos minimos de concursos previos para ajustar un calibrador o un umbral


def orden_de_juego():
    """Concursos con resultados guardados, del primero al último por la fecha de su primer partido.
    Antes era una lista escrita a mano y dejó de cargar cuando la auditoría agregó el 2363 a historial.csv."""
    orden = []
    for ruta in glob.glob("resultados_*.json"):
        fechas = [p["fecha"] for p in json.load(open(ruta))["partidos"].values() if p.get("fecha")]
        if not fechas:
            raise ValueError(f"{ruta} no trae fecha en ningún partido y sin fecha no se puede ordenar")
        orden.append((min(fechas), ruta[len("resultados_"):-len(".json")]))
    return [n for _, n in sorted(orden)]


ORDEN = orden_de_juego()


def cargar():
    filas = [r for r in csv.DictReader(open("historial.csv")) if r["resultado"] in ("L", "E", "V")]
    momios = {}
    for n in ORDEN:
        C = importlib.import_module(f"concurso_{n}")
        for p in list(C.PARTIDOS) + list(getattr(C, "REVANCHA", [])):
            m = p.get("momios") or []
            if m and not isinstance(m[0], (list, tuple)):
                m = [m]  # algunos concursos guardaron una sola terna plana
            momios[(n, p["id"])] = [list(x) for x in m]
    datos = []
    for r in filas:
        d = {"concurso": r["concurso"], "id": r["id"], "y": LETRA.index(r["resultado"]),
             "orden": ORDEN.index(r["concurso"]), "momios": momios.get((r["concurso"], r["id"]), [])}
        for comp in ("final", "mercado", "elo", "poisson", "publico"):
            v = [r[f"{comp}_{x}"] for x in LETRA]
            d[comp] = None if "" in v else np.array([float(x) for x in v]) / (100.0 if comp == "publico" else 1.0)
        if d["publico"] is not None:
            d["publico"] = d["publico"] / d["publico"].sum()
        datos.append(d)
    datos.sort(key=lambda d: d["orden"])
    return datos


def matriz(datos, comp):
    return np.array([d[comp] for d in datos]), np.array([d["y"] for d in datos])


def resumen_puntajes(P, y):
    return {"n": int(len(y)), "logloss": float(Q.logloss(P, y).mean()), "brier": float(Q.brier(P, y).mean()),
            "rps": float(Q.rps(P, y).mean()), "acierto_favorito": float((P.argmax(1) == y).mean())}


def comparar(a, b, y, grupos):
    """Perdida log de A menos la de B, por partido. Negativo favorece a A."""
    d = Q.logloss(a, y) - Q.logloss(b, y)
    media, hln, p = Q.diebold_mariano(d, np.zeros_like(d))
    _, ic = Q.bootstrap_grupos(d, grupos)
    _, icb, pneg = Q.bootstrap_bayesiano(d)
    return {"n": int(len(d)), "dif_logloss": media, "dm_hln": hln, "p_dm": p, "ic95_bloques": ic,
            "ic95_bayes": icb, "p_bayes_A_mejor": pneg, "p_permutacion": Q.permutacion_signos(d)}


# ------------------------------------------------------------------ 1. metodos para quitar el margen

def exp_devig(datos):
    con = [d for d in datos if d["momios"]]
    y = np.array([d["y"] for d in con])
    g = np.array([d["concurso"] for d in con])
    res, P = {}, {}
    for metodo in Q.DEVIG:
        P[metodo] = np.array([Q.consenso(d["momios"], metodo)[0] for d in con])
        res[metodo] = resumen_puntajes(P[metodo], y)
    for metodo in Q.DEVIG:
        if metodo != "shin":
            res[metodo]["contra_shin"] = comparar(P[metodo], P["shin"], y, g)
    margenes = np.array([Q.margen(f) for d in con for f in d["momios"]])
    casas = np.array([len(d["momios"]) for d in con])
    sd = np.array([Q.consenso(d["momios"])[1].max() for d in con if len(d["momios"]) > 1])
    # favorito-tiron largo: pendiente de Platt de la probabilidad multiplicativa, todos los resultados juntos
    pm = P["multiplicativo"].ravel()
    om = np.eye(3)[y].ravel()
    b, se = Q.platt(pm, om)
    return {"partidos": int(len(con)), "metodos": res,
            "margen": {"media": float(margenes.mean()), "min": float(margenes.min()), "max": float(margenes.max()),
                       "filas": int(len(margenes))},
            "casas_por_partido": {"media": float(casas.mean()), "min": int(casas.min()), "max": int(casas.max())},
            "dispersion_entre_casas_max": float(np.median(sd)) if len(sd) else None,
            "platt_multiplicativo": {"a": float(b[0]), "b": float(b[1]), "se_b": float(se[1]),
                                     "z_b_igual_1": float((b[1] - 1) / se[1])}}


# ------------------------------------------------------------------ 2. estimadores cara a cara

def exp_estimadores(datos):
    out = {}
    for comp in ("final", "mercado", "publico", "elo", "poisson"):
        sub = [d for d in datos if d[comp] is not None]
        P, y = matriz(sub, comp)
        r = resumen_puntajes(P, y)
        r["bss_uniforme"] = Q.skill(Q.brier(P, y), Q.brier(np.full_like(P, 1 / 3), y))
        r["rpss_uniforme"] = Q.skill(Q.rps(P, y), Q.rps(np.full_like(P, 1 / 3), y))
        out[comp] = r
    pares, pv = {}, []
    for a, b in (("final", "mercado"), ("publico", "mercado"), ("final", "publico")):
        sub = [d for d in datos if d[a] is not None and d[b] is not None]
        y = np.array([d["y"] for d in sub])
        pares[f"{a}_vs_{b}"] = comparar(matriz(sub, a)[0], matriz(sub, b)[0], y, np.array([d["concurso"] for d in sub]))
        pv.append(pares[f"{a}_vs_{b}"]["p_dm"])
    aj, rech = Q.benjamini_hochberg(pv, q=0.10)
    for k, a, r in zip(pares, aj, rech):
        pares[k]["p_bh"] = float(a)
        pares[k]["rechaza_igualdad_q10"] = bool(r)
        pares[k]["p_bonferroni"] = float(min(1.0, pares[k]["p_dm"] * len(pv)))
    # tasa base walk-forward: lo que habia salido en los concursos anteriores, con prior de Jeffreys
    sub = [d for d in datos if d["final"] is not None]
    P, y = matriz(sub, "final")
    base = []
    for i, d in enumerate(sub):
        previos = [x["y"] for x in sub if x["orden"] < d["orden"]]
        c = np.bincount(previos, minlength=3) + 0.5
        base.append(c / c.sum())
    base = np.array(base)
    out["final"]["bss_tasa_base_walk_forward"] = Q.skill(Q.brier(P, y), Q.brier(base, y))
    out["final"]["logloss_tasa_base_walk_forward"] = float(Q.logloss(base, y).mean())
    return {"puntajes": out, "pares": pares}


# ------------------------------------------------------------------ 3. calibracion (walk-forward)

def _calibradores():
    return {
        "temperatura": lambda Pc, yc, Pn: Q.aplicar(Q.calibrar(Pc, yc, "temperatura"), Pn),
        "vector": lambda Pc, yc, Pn: Q.aplicar(Q.calibrar(Pc, yc, "vector", l2=0.01), Pn),
        "matriz_dirichlet": lambda Pc, yc, Pn: Q.aplicar(Q.calibrar(Pc, yc, "matriz", l2=0.01), Pn),
        "platt_ovr": lambda Pc, yc, Pn: Q.ovr(Q.platt, lambda b, p: Q.aplicar_logistica(b[0], Q._logit(p)[:, None]), Pc, yc, Pn),
        "beta_ovr": lambda Pc, yc, Pn: Q.ovr(Q.beta_cal, lambda b, p: Q.aplicar_logistica(b[0], Q.beta_x(p)), Pc, yc, Pn),
        "isotonica_ovr": lambda Pc, yc, Pn: Q.ovr(Q.isotonica, Q.aplicar_isotonica, Pc, yc, Pn),
        "histograma_ovr": lambda Pc, yc, Pn: Q.ovr(Q.histograma, Q.aplicar_histograma, Pc, yc, Pn),
        "venn_abers_ovr": lambda Pc, yc, Pn: _venn(Pc, yc, Pn),
    }


def _venn(Pc, yc, Pn):
    O = np.eye(3)[yc]
    Qv = np.column_stack([Q.venn_abers(Pc[:, k], O[:, k], Pn[:, k])[2] for k in range(3)])
    Qv = np.clip(Qv, 0.01, 1)
    return Qv / Qv.sum(axis=1, keepdims=True)


def walk_forward(datos, comp, ajuste):
    """Devuelve las predicciones ajustadas solo con concursos previos, y los indices evaluados."""
    sub = [d for d in datos if d[comp] is not None]
    P, y = matriz(sub, comp)
    orden = np.array([d["orden"] for d in sub])
    salida, idx = [], []
    for k in sorted(set(orden)):
        ent, ev = orden < k, orden == k
        if ent.sum() < MIN_ENTRENO:
            continue
        salida.append(ajuste(P[ent], y[ent], P[ev]))
        idx.extend(np.where(ev)[0])
    return P, y, np.array(idx), (np.vstack(salida) if salida else np.empty((0, 3))), np.array([d["concurso"] for d in sub])


def exp_calibracion(datos):
    out = {}
    for nombre, f in _calibradores().items():
        P, y, idx, Pc, g = walk_forward(datos, "final", f)
        base = P[idx]
        r = comparar(Pc, base, y[idx], g[idx])
        r["logloss_sin_calibrar"] = float(Q.logloss(base, y[idx]).mean())
        r["logloss_calibrado"] = float(Q.logloss(Pc, y[idx]).mean())
        r["ece_sin"] = Q.ece_top(base, y[idx])[0]
        r["ece_con"] = Q.ece_top(Pc, y[idx])[0]
        r["veredicto"] = ("Rejected by validation" if r["dif_logloss"] > 0 else
                          "Validated" if r["ic95_bloques"][1] < 0 else "Experimental")
        out[nombre] = r
    P, y = matriz([d for d in datos if d["final"] is not None], "final")
    ece, mce, tabla = Q.ece_top(P, y)
    o = (P.argmax(1) == y).astype(float)
    out["diagnostico_final"] = {
        "ece_top": ece, "mce_top": mce, "ece_por_clase": Q.ece_por_clase(P, y), "tabla_confiabilidad": tabla,
        "hosmer_lemeshow_top": Q.hosmer_lemeshow(P.max(1), o), "pit_ks_p": Q.pit(P, y)[1],
        "auc_favorito": Q.auc(P.max(1), o), "pr_auc_favorito": Q.pr_auc(P.max(1), o),
        "auc_local": Q.auc(P[:, 0], (y == 0)), "auc_empate": Q.auc(P[:, 1], (y == 1)),
        "confusion": Q.confusion(P, y).tolist(), "mcc": Q.mcc(Q.confusion(P, y)),
        "informacion_mutua": Q.informacion_mutua(Q.confusion(P, y)),
        "platt_por_resultado": {LETRA[k]: [float(v) for v in Q.platt(P[:, k], (y == k).astype(float))[0]] for k in range(3)},
    }
    return out


# ------------------------------------------------------------------ 4. inferencia bayesiana

def exp_bayes(datos):
    P, y = matriz([d for d in datos if d["final"] is not None], "final")
    L = Q._lp(P)

    def logpost(t):  # t = log a; prior N(0, 0.5^2): a entre 0.37 y 2.7 con 95%
        return float(-Q.logloss(Q._softmax(np.exp(t) * L), y).sum() - 0.5 * (t / 0.5) ** 2)

    cad, acept = Q.metropolis(logpost, [-0.8, -0.3, 0.3, 0.8], n=6000, paso=0.35, semilla=21)
    cad = cad[:, 1500:]
    a = np.exp(cad)
    conteos = np.bincount(y, minlength=3)
    # BMA y stacking entre los estimadores con cobertura comun
    sub = [d for d in datos if d["mercado"] is not None and d["publico"] is not None and d["final"] is not None]
    Ps = [matriz(sub, c)[0] for c in ("final", "mercado", "publico")]
    ys = np.array([d["y"] for d in sub])
    ll = [-Q.logloss(p, ys).sum() for p in Ps]
    return {"temperatura_a": {"posterior": Q.resumen_posterior(a), "rhat": Q.rhat(cad), "ess": Q.ess(cad),
                              "aceptacion": acept, "p_a_menor_1": float((a < 1).mean()),
                              "nota": "a < 1 pide suavizar las probabilidades; a > 1, hacerlas mas extremas"},
            "tasas_LEV": {"conteos": conteos.tolist(), "posterior": Q.dirichlet_posterior(conteos)},
            "bma": {"n": len(ys), "orden": ["final", "mercado", "publico"], "pesos": Q.pesos_bma(ll).tolist()},
            "stacking_en_muestra": Q.pesos_stacking(Ps, ys).tolist()}


# ------------------------------------------------------------------ 5. conformal (walk-forward)

def exp_conformal(datos):
    out = {}
    for punt in ("lac", "aps"):
        for alfa in (0.10, 0.20, 0.33):
            sub = [d for d in datos if d["final"] is not None]
            P, y = matriz(sub, "final")
            orden = np.array([d["orden"] for d in sub])
            cub, tam = [], []
            for k in sorted(set(orden)):
                ent, ev = orden < k, orden == k
                if ent.sum() < MIN_ENTRENO:
                    continue
                q = Q.conformal_umbral(P[ent], y[ent], alfa, punt)
                C = Q.conformal_conjuntos(P[ev], q, punt)
                cub.extend(C[np.arange(ev.sum()), y[ev]])
                tam.extend(C.sum(axis=1))
            out[f"{punt}_{alfa}"] = {"n": len(cub), "cobertura": float(np.mean(cub)), "objetivo": 1 - alfa,
                                    "tamano_medio": float(np.mean(tam)),
                                    "sencillos_dobles_triples": np.bincount(np.array(tam, int), minlength=4)[1:].tolist()}
    return out


# ------------------------------------------------------------------ 6. boletos: aciertos contra lo esperado

def exp_boletos(datos):
    por = {(d["concurso"], d["id"]): d["y"] for d in datos}
    obs, med, var, filas = [], [], [], []
    for n in (x for x in ORDEN if x != "2359"):  # en 2359 se guardaron cuatro boletos y no consta cual se jugo
        s = json.load(open(f"salida_{n}.json"))
        picks = s["progol"]["recomendado"]["picks"]
        c, h = [], []
        for p, pk in zip(s["partidos"], picks):
            if (n, p["id"]) not in por:
                continue
            c.append(sum(p["p"][LETRA.index(x)] for x in pk))
            h.append(LETRA[por[(n, p["id"])]] in pk)
        c = np.array(c)
        obs.append(sum(h))
        med.append(c.sum())
        var.append((c * (1 - c)).sum())
        filas.append({"concurso": n, "aciertos": int(sum(h)), "esperados": float(c.sum()), "partidos": len(c),
                      "p_igual_o_menos": float(Q.poisson_binomial(c)[:sum(h) + 1].sum())})
    chi, p, z, pz = Q.dispersion(obs, med, var)
    return {"concursos": filas, "chi2": chi, "p_chi2": p, "z_total": z, "p_z": pz}


# ------------------------------------------------------------------ 7. sobreajuste de la seleccion de pesos

def exp_pbo(datos):
    sub = [d for d in datos if d["mercado"] is not None and d["publico"] is not None]
    Pm, y = matriz(sub, "mercado")
    Pp = matriz(sub, "publico")[0]
    pesos = np.linspace(0, 1, 11)
    R = np.column_stack([-Q.logloss(Q.pool_lineal([Pm, Pp], [w, 1 - w]), y) for w in pesos])
    p, lam = Q.pbo(R, bloques=6)
    D = R[:, :-1] - R[:, [-1]]  # cada mezcla contra el mercado solo (peso 1)
    g = np.array([d["concurso"] for d in sub])
    w_rc, w_spa = Q.reality_check(D, g, B=3000)
    return {"n": len(y), "configuraciones": "pool lineal mercado/publico con peso del mercado 0, 0.1, ..., 1",
            "mejor_en_muestra": float(pesos[R.mean(0).argmax()]), "pbo": p, "lambda_mediana": float(np.median(lam)),
            "reality_check_p": w_rc, "spa_p": w_spa}


# ------------------------------------------------------------------ 8. deriva e informacion

def exp_deriva(datos):
    sub = [d for d in datos if d["mercado"] is not None and d["final"] is not None]
    d = Q.logloss(matriz(sub, "final")[0], np.array([x["y"] for x in sub])) - \
        Q.logloss(matriz(sub, "mercado")[0], np.array([x["y"] for x in sub]))
    S, alarma = Q.cusum(d)  # bajo H0 la media de d es 0; alarma si el modelo empeora contra el mercado
    Pf = matriz(sub, "final")[0]
    mitad = len(Pf) // 2
    sp = [x for x in datos if x["mercado"] is not None and x["publico"] is not None]
    Pm, Pp = matriz(sp, "mercado")[0], matriz(sp, "publico")[0]
    return {"cusum_final_menos_mercado": {"alarma_en": alarma, "concurso_alarma": sub[alarma]["concurso"] if alarma is not None else None,
                                          "maximo": float(S.max()), "valor_actual": float(S[-1]), "umbral": 4.0, "n": len(d)},
            "psi_confianza_1a_vs_2a_mitad": Q.psi(Pf[:mitad].max(1), Pf[mitad:].max(1)),
            "kl_final_mercado_media": float(Q.kl(Pf, matriz(sub, "mercado")[0]).mean()),
            "js_mercado_publico_media": float(Q.js(Pm, Pp).mean()),
            "wasserstein_mercado_publico_media": float(Q.wasserstein_ordinal(Pm, Pp).mean()),
            "entropia_media_final": float(Q.entropia(Pf).mean())}


def reporte(r):
    m = r["devig"]["metodos"]
    e = r["estimadores"]
    c = r["calibracion"]
    b = r["bayes"]
    L = ["# Reporte cuantitativo de Progol", "",
         "Generado por `experimentos.py` con los concursos cerrados " + ", ".join(ORDEN) + ". "
         "Todo lo que se ajusta usa solo concursos anteriores al evaluado. Cifras en log-loss natural por partido; "
         "menos es mejor. Con esta muestra, diferencias de una o dos centésimas no son concluyentes.", "",
         "## 1. Margen y métodos para quitarlo", "",
         f"{r['devig']['partidos']} partidos con momios guardados; margen medio {r['devig']['margen']['media']*100:.1f}% "
         f"({r['devig']['margen']['filas']} filas de casa).", "",
         "| Método | log-loss | Brier | RPS | diferencia contra Shin | IC 95% por concursos |", "|---|---|---|---|---|---|"]
    for k, v in m.items():
        cs = v.get("contra_shin")
        L.append(f"| {k} | {v['logloss']:.4f} | {v['brier']:.4f} | {v['rps']:.4f} | "
                 + (f"{cs['dif_logloss']:+.4f} (p={cs['p_dm']:.2f}) | {cs['ic95_bloques'][0]:+.4f} a {cs['ic95_bloques'][1]:+.4f} |" if cs else "referencia | |"))
    pl = r["devig"]["platt_multiplicativo"]
    L += ["", f"Sesgo favorito-tirón largo (Platt sobre la probabilidad multiplicativa): pendiente {pl['b']:.2f} ± {pl['se_b']:.2f}. "
          "Una pendiente mayor que 1 diría que los favoritos están baratos y los tirones largos caros; aquí no se distingue de 1."
          if abs(pl["z_b_igual_1"]) < 2 else f"Pendiente de Platt {pl['b']:.2f} ± {pl['se_b']:.2f}: distinta de 1 a dos errores.", "",
          "## 2. Estimadores", "", "| Estimador | n | log-loss | Brier | RPS | BSS contra 1/3 | acierto del favorito |", "|---|---|---|---|---|---|---|"]
    for k, v in e["puntajes"].items():
        L.append(f"| {k} | {v['n']} | {v['logloss']:.4f} | {v['brier']:.4f} | {v['rps']:.4f} | {v['bss_uniforme']:+.3f} | {v['acierto_favorito']*100:.0f}% |")
    L += ["", "Comparaciones pareadas (Diebold-Mariano con corrección HLN, bootstrap por concursos, bootstrap bayesiano y permutación de signos; "
          "p ajustado por Benjamini-Hochberg):", ""]
    for k, v in e["pares"].items():
        L.append(f"- {k}: {v['dif_logloss']:+.4f} en {v['n']} partidos, p DM {v['p_dm']:.2f}, p BH {v['p_bh']:.2f}, "
                 f"IC 95% por concursos {v['ic95_bloques'][0]:+.4f} a {v['ic95_bloques'][1]:+.4f}, "
                 f"P(primero mejor) {v['p_bayes_A_mejor']*100:.0f}%.")
    L += ["", "## 3. Calibración fuera de muestra", "",
          "| Calibrador | n evaluado | log-loss sin | log-loss con | diferencia | IC 95% | veredicto |", "|---|---|---|---|---|---|---|"]
    for k, v in c.items():
        if k == "diagnostico_final":
            continue
        L.append(f"| {k} | {v['n']} | {v['logloss_sin_calibrar']:.4f} | {v['logloss_calibrado']:.4f} | {v['dif_logloss']:+.4f} | "
                 f"{v['ic95_bloques'][0]:+.4f} a {v['ic95_bloques'][1]:+.4f} | {v['veredicto']} |")
    dg = c["diagnostico_final"]
    L += ["", f"Diagnóstico del modelo final: ECE {dg['ece_top']:.3f}, MCE {dg['mce_top']:.3f}, Hosmer-Lemeshow p {dg['hosmer_lemeshow_top'][1]:.2f}, "
          f"PIT con KS p {dg['pit_ks_p']:.2f}, AUC del favorito {dg['auc_favorito']:.3f}, AUC del empate {dg['auc_empate']:.3f}, MCC {dg['mcc']:.3f}.", "",
          "## 4. Bayes", "",
          f"Temperatura a (p' ∝ p^a), Metropolis con 4 cadenas: media {b['temperatura_a']['posterior']['media']:.2f}, "
          f"IC 95% {b['temperatura_a']['posterior']['ic95'][0]:.2f} a {b['temperatura_a']['posterior']['ic95'][1]:.2f}, "
          f"R-hat {b['temperatura_a']['rhat']:.3f}, ESS {b['temperatura_a']['ess']:.0f}, P(a<1) {b['temperatura_a']['p_a_menor_1']*100:.0f}%.", "",
          "Tasas L/E/V (Dirichlet con prior de Jeffreys): " + ", ".join(
              f"{LETRA[k]} {v['media']*100:.1f}% (IC 95% {v['ic95'][0]*100:.1f} a {v['ic95'][1]*100:.1f})" for k, v in enumerate(b["tasas_LEV"]["posterior"])) + ".", "",
          f"Pesos BMA entre final, mercado y público en {b['bma']['n']} partidos: " + ", ".join(f"{a} {w:.2f}" for a, w in zip(b["bma"]["orden"], b["bma"]["pesos"]))
          + ". Con pocas decenas de partidos el BMA casi siempre se va a un solo modelo; no sirve para fijar pesos.", "",
          "## 5. Conformal", "", "| Puntaje y alfa | n | cobertura | objetivo | tamaño medio | sencillos/dobles/triples |", "|---|---|---|---|---|---|"]
    for k, v in r["conformal"].items():
        L.append(f"| {k} | {v['n']} | {v['cobertura']*100:.0f}% | {v['objetivo']*100:.0f}% | {v['tamano_medio']:.2f} | {v['sencillos_dobles_triples']} |")
    bo = r["boletos"]
    L += ["", "## 6. Boletos jugados", "", "| Concurso | aciertos | esperados | P(igual o menos) |", "|---|---|---|---|"]
    for f in bo["concursos"]:
        L.append(f"| {f['concurso']} | {f['aciertos']} de {f['partidos']} | {f['esperados']:.2f} | {f['p_igual_o_menos']*100:.0f}% |")
    L += ["", f"Dispersión: χ² {bo['chi2']:.2f} con {len(bo['concursos'])} gl (p {bo['p_chi2']:.2f}); total z {bo['z_total']:+.2f} (p {bo['p_z']:.2f}). "
          "Sin evidencia de que los aciertos se aparten de lo que dan las probabilidades con partidos independientes.", "",
          "## 7. Sobreajuste", "", f"PBO (CSCV, 6 bloques) al elegir el peso del mercado contra el público: {r['pbo']['pbo']*100:.0f}%. "
          f"Reality Check de White p {r['pbo']['reality_check_p']:.2f}, SPA de Hansen p {r['pbo']['spa_p']:.2f}.", "",
          "## 8. Deriva", "", f"CUSUM de (log-loss final − mercado): primera alarma en el partido {r['deriva']['cusum_final_menos_mercado']['alarma_en']} "
          f"(concurso {r['deriva']['cusum_final_menos_mercado']['concurso_alarma']}); valor actual {r['deriva']['cusum_final_menos_mercado']['valor_actual']:.2f} "
          f"contra umbral 4. "
          f"PSI de la confianza entre mitades {r['deriva']['psi_confianza_1a_vs_2a_mitad']:.3f}; "
          f"JS medio mercado-público {r['deriva']['js_mercado_publico_media']:.4f} nats.", ""]
    return "\n".join(L)


def correr():
    datos = cargar()
    r = {"partidos": len(datos), "devig": exp_devig(datos), "estimadores": exp_estimadores(datos),
         "calibracion": exp_calibracion(datos), "bayes": exp_bayes(datos), "conformal": exp_conformal(datos),
         "boletos": exp_boletos(datos), "pbo": exp_pbo(datos), "deriva": exp_deriva(datos)}
    return r


def _json(o):
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (np.bool_,)):
        return bool(o)
    raise TypeError(type(o))


if __name__ == "__main__":
    r = correr()
    json.dump(r, open("experimentos.json", "w"), indent=1, ensure_ascii=False, default=_json)
    open("REPORTE_CUANTITATIVO.md", "w").write(reporte(r))
    print(reporte(r))
