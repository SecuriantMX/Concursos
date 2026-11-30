"""
Estimacion 1X2 de un partido a partir de sus entradas.

Es la misma cuenta que traen correr_ms822.py y correr_2361.py, puesta en un solo lugar para
los concursos que se armen de aqui en adelante. `cfg` es el modulo del concurso y aporta
PESOS_SELECCION, PESOS_CLUB, GOLES_ELO y MIN_XG.

  mercado  momios de cada casa sin margen (Shin), promediados
  elo      solo selecciones con rating en eloratings.net (+100 al local salvo sede neutral)
  poisson  solo clubes con xG de casa y de visita de la misma competencia y muestra de al
           menos MIN_XG partidos por lado
"""
import modelo as M

RHO = -0.10


def estimar(p, cfg, rho=RHO):
    comp = {"mercado": None, "elo": None, "poisson": None}
    det = {}
    if p.get("momios"):
        comp["mercado"], det["margen"], det["casas"] = M.mercado([m[:3] for m in p["momios"]])
    if p.get("elo"):
        bono = 0 if p.get("neutral") else 100
        comp["elo"], det["we"] = M.elo_1x2(p["elo"][0], p["elo"][1], bono, cfg.GOLES_ELO, rho)
    if p.get("xg"):
        if min(p.get("xg_n", (0, 0))) >= cfg.MIN_XG:
            xl, xal, xv, xav = p["xg"]  # local en casa a favor / en contra, visita fuera a favor / en contra
            lh, la = (xl + xav) / 2, (xv + xal) / 2
            comp["poisson"], det["lambdas"] = M.p1x2(lh, la, rho), [lh, la]
        else:
            det["xg_fuera"] = f"muestra de {min(p.get('xg_n', (0, 0)))} partidos, minimo {cfg.MIN_XG}"
    pesos = cfg.PESOS_SELECCION if p["tipo"] == "seleccion" else cfg.PESOS_CLUB
    activos = {k: v for k, v in comp.items() if v is not None and pesos.get(k, 0) > 0}
    if not activos:
        return dict(p=[1 / 3] * 3, comp=comp, det=det, pesos={}, ic=0.20, conf="nula")
    prob, usados = M.mezclar(activos, pesos)
    vals = list(activos.values())
    disp = max(max(v[i] for v in vals) - min(v[i] for v in vals) for i in range(3)) / 2 if len(vals) > 1 else 0.0
    casas = det.get("casas", 0)
    if casas >= 3:
        conf, piso = "alta", 0.03
    elif casas >= 1:
        conf, piso = "media", 0.05
    else:
        conf, piso = "baja", 0.08
    return dict(p=prob, comp=comp, det=det, pesos=usados, ic=max(piso, disp), conf=conf)
