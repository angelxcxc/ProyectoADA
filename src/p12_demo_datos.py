# p12_demo_datos.py
# Los algoritmos corriendo con las instancias reales: 100 de busqueda (con ellas el
# algoritmo consulta y decide) y 87 de validacion (que nunca consulta). Para cada uno se
# muestra el costo, si cabe en el presupuesto B y la precision en busqueda y validacion.

import time

from p01_configuraciones import CATEGORIAS, generar_configuraciones, tamano_C, describir
from p03_fuerza_bruta import fuerza_bruta
from p04_backtracking import backtracking
from p06_halving import successive_halving
from p07_verificar_halving import costo_formula
from p08_coordenadas import coordinate_search
from p11_simulador_datos import par_busqueda_validacion


def informar(nombre, config, consultas, segundos, sim_b, sim_v, techo, B, extra=""):
    print(f"{nombre:<26} {consultas:>7,} {'SI' if consultas <= B else 'NO':>4} {segundos:>6.2f}s  "
          f"busqueda {sim_b.precision_real(config):>6.1%}  "
          f"validacion {sim_v.precision_real(config):>6.1%}  "
          f"{'OPTIMA' if sim_b.precision_real(config) == techo else 'no optima'} {extra}")


if __name__ == "__main__":
    sim_b, sim_v = par_busqueda_validacion(CATEGORIAS)
    configs = generar_configuraciones(CATEGORIAS)
    C = tamano_C(CATEGORIAS)
    n = sim_b.n
    B = int(0.20 * C * n)                                       # 20 % del peor caso
    techo = max(sim_b.precision_real(c) for c in configs)

    print(f"|C| = {C}   n = {n}   peor caso |C|*n = {C * n:,}   presupuesto B = {B:,}   "
          f"techo = {techo:.1%}\n")
    print(f"{'Algoritmo':<26} {'consultas':>7} {'<=B':>4} {'tiempo':>7}  resultado")

    sim_b.reiniciar_contador()
    t = time.perf_counter()
    config, aciertos = fuerza_bruta(sim_b, configs)
    informar("Fuerza bruta", config, sim_b.consultas, time.perf_counter() - t, sim_b, sim_v, techo, B)
    assert sim_b.consultas == C * n
    print(f"    la mejor es {describir(config, CATEGORIAS)}")

    sim_b.reiniciar_contador()
    t = time.perf_counter()
    r = backtracking(sim_b, CATEGORIAS)
    informar("Backtracking con poda", r["mejor_config"], sim_b.consultas, time.perf_counter() - t,
             sim_b, sim_v, techo, B, f"(ahorro {1 - sim_b.consultas / (C * n):.1%})")
    assert r["mejor_config"] == config and r["mejor_aciertos"] == aciertos

    for n0 in (2, 10, 30):
        sim_b.reiniciar_contador()
        t = time.perf_counter()
        ganador, historial = successive_halving(sim_b, configs, n0)
        formula = costo_formula(C, n0, n)[0]
        informar(f"Successive Halving n0={n0}", ganador, sim_b.consultas, time.perf_counter() - t,
                 sim_b, sim_v, techo, B)
        assert sim_b.consultas == formula

    inicio = (0, 0, 0, 0, 0)
    suma_k = sum(len(o) for o in CATEGORIAS.values())
    print(f"\nCoordinate Search parte de {inicio} (precision de partida en busqueda: "
          f"{sim_b.precision_real(inicio):.1%})")
    for n0 in (30, 100):
        sim_b.reiniciar_contador()
        t = time.perf_counter()
        final, pasadas = coordinate_search(sim_b, CATEGORIAS, inicio, n0=n0, max_pasadas=100)
        informar(f"Coordinate Search n0={n0}", final, sim_b.consultas, time.perf_counter() - t,
                 sim_b, sim_v, techo, B, f"({pasadas} pasadas)")
        assert sim_b.consultas == pasadas * min(n0, n) * suma_k

    print("\nComprobaciones OK")
