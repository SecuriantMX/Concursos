"""
Corre el modelo y arma el boleto de Media Semana 824 (modo completo).
Uso: python3 correr_ms824.py

Lee concurso_ms824.py (entradas con fuente) y escribe salida_ms824.json.
La estimacion por partido vive en estimacion.py.
"""
import json

import modelo as M
import boletos as B
import estimacion as E
import concurso_ms824 as C


def pct(v):
    return "       -        " if v is None else f"{v[0]*100:5.1f}{v[1]*100:5.1f}{v[2]*100:5.1f} "


def describir(b, P, ids, nombre):
    r = B.resumen(b, P, C.MEDIA_SEMANA)
    c = B.cobertura(b, P)
    r["esperados"] = sum(c)
    print(f"\n{nombre} (tope ${C.TOPE}): {r['dobles']} dobles, {r['triples']} triples, {r['combinaciones']} combinaciones, ${r['costo']}")
    print("   " + "  ".join(f"{i}:{x}" for i, x in zip(ids, r["picks"])))
    print(f"   P(9)={r['p_todos']*100:.2f}%  P(8)={r['p_n_menos_1']*100:.2f}%  P(7)={r['p_n_menos_2']*100:.2f}%"
          f"  aciertos esperados {r['esperados']:.2f}")
    print("   cobertura por partido: " + "  ".join(f"{i}:{x*100:.0f}%" for i, x in zip(ids, c)))
    return r


if __name__ == "__main__":
    filas = []
    print(f"{'':4}{'partido':27}{'casas':>5} {'mercado':>15}{'elo':>16}{'poisson':>16}{'FINAL L/E/V':>17}   ±  conf")
    for p in C.PARTIDOS:
        e = E.estimar(p, C)
        f = e["p"]
        print(f"{p['id']:4}{(p['local'] + ' - ' + p['visita'])[:26]:27}{e['det'].get('casas', 0):5} "
              f"{pct(e['comp']['mercado'])}{pct(e['comp']['elo'])}{pct(e['comp']['poisson'])}"
              f"{f[0]*100:5.1f}{f[1]*100:5.1f}{f[2]*100:5.1f}  {e['ic']*100:3.0f}  {e['conf']}")
        pub = p.get("publico")
        hay_pub = bool(pub) and sum(pub) > 0  # porcentajes oficiales de venta; en ceros o ausentes no son dato
        filas.append(dict(id=p["id"], local=p["local"], visita=p["visita"], p=f, ic=e["ic"], conf=e["conf"],
                          comp=e["comp"], pesos=e["pesos"], det=e["det"],
                          publico=pub if hay_pub else [100 / 3] * 3, publico_real=hay_pub,
                          entropia=M.entropia(f)))

    P = [f["p"] for f in filas]
    ids = [f["id"][1:] for f in filas]

    if all(f["publico_real"] for f in filas):
        print("\nProbabilidad propia entre porcentaje de venta (mayor que 1 = poco jugado por el publico):")
        for f in filas:
            r = [f["p"][i] / max(f["publico"][i] / 100, 1e-9) for i in range(3)]
            print(f"  {f['id']:4}{f['local'][:14]:15} L {r[0]:4.2f}  E {r[1]:4.2f}  V {r[2]:4.2f}"
                  f"   publico {f['publico'][0]:.0f}/{f['publico'][1]:.0f}/{f['publico'][2]:.0f}")

    # un solo boleto: el de mayor probabilidad de 9 aciertos que cabe en el tope
    b = B.mejor_por_probabilidad(P, C.MEDIA_SEMANA, C.TOPE)
    assert B.valido(b, C.MEDIA_SEMANA, C.TOPE)
    assert all(len(b[i]) == 3 for i, f in enumerate(filas) if f["conf"] == "nula"), "partido sin estimacion sin triple"
    r = describir(b, P, ids, "Boleto")

    # el mismo armado usando solo el mercado, para ver cuanto mueve el Poisson
    Pm = [f["comp"]["mercado"] or f["p"] for f in filas]
    bm = B.mejor_por_probabilidad(Pm, C.MEDIA_SEMANA, C.TOPE)
    rm = describir(bm, Pm, ids, "Boleto solo mercado")
    print(f"   evaluado con las probabilidades finales: P(9)={B.prod(B.cobertura(bm, P))*100:.2f}%"
          f"  (el boleto final da {B.prod(B.cobertura(b, P))*100:.2f}%)")

    # cuanto cambia P(9) si cada partido cae en el borde malo o bueno de su intervalo
    lo = hi = 1.0
    for i, f in enumerate(filas):
        if len(b[i]) == 3:
            continue
        c = sum(f["p"][o] for o in b[i])
        lo *= max(0.01, c - f["ic"])
        hi *= min(0.99, c + f["ic"])
    print(f"   P(9) con todos los partidos en el borde de su intervalo: {lo*100:.2f}% a {hi*100:.2f}%")

    salida = {"progol": {"recomendado": r}, "revancha": {}, "partidos": filas, "partidos_rev": [],
              "solo_mercado": rm, "sensibilidad_p9": [lo, hi]}
    json.dump(salida, open("salida_ms824.json", "w"), indent=1, ensure_ascii=False)
