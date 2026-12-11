# p09_cotas.py
# Comprueba con numeros las cotas de aproximacion de las heuristicas.
#   1) Garantia de Successive Halving (Karnin, Koren y Somekh, ICML 2013).
#   2) La precision "todo o nada" no es submodular.
#   3) Coordinate Search no tiene garantia constante en este modelo.
#   4) Caso de cobertura pura (1 regla por instancia): garantia de 1/2.

import random
from math import ceil, exp, log, log2

from p01_configuraciones import CATEGORIAS, generar_configuraciones, tamano_C
from p02_simulador import Simulador
from p08_coordenadas import coordinate_search


def acc_de_opciones(sim, opciones):
    """Precision de un conjunto de pares (categoria, opcion), aunque no sea una
    configuracion completa. Solo se usa para el analisis."""
    cubiertas = set()
    for par in opciones:
        cubiertas |= sim.cubre[par]
    return sum(1 for reglas in sim.exige if reglas <= cubiertas) / sim.n


if __name__ == "__main__":
    configs = generar_configuraciones(CATEGORIAS)
    C = tamano_C(CATEGORIAS)
    sim = Simulador(CATEGORIAS)

    p = sorted((sim.precision_real(c) for c in configs), reverse=True)   # p[0] = mejor
    brechas = [(i + 1, p[0] - p[i]) for i in range(1, C)]                # (posicion i, Delta_i)
    H2, i_max = max((i / d ** 2, i) for i, d in brechas)                 # H2 = max i / Delta_i^2
    R = ceil(log2(C))
    print("--- 1) Successive Halving: teorema de Karnin, Koren y Somekh (2013) ---")
    print("Las 5 mejores precisiones reales:", [round(x, 4) for x in p[:5]])
    print(f"Brecha Delta_2 = p1 - p2 = {p[0] - p[1]:.4f}")
    print(f"H2 = max_(i>=2) i / Delta_i^2 = {H2:,.0f}   (se alcanza en i = {i_max})")
    print(f"{'n0':>4} {'T = |C|*n0*techo(log2|C|)':>27} {'cota del error':>16}")
    for n0 in (2, 4, 8, 150):
        T = C * n0 * R
        cota = 3 * log2(C) * exp(-T / (8 * H2 * log2(C)))
        print(f"{n0:>4} {T:>27,} {min(cota, 1.0):>16.4f}" + ("   (>= 1: no dice nada)" if cota >= 1 else ""))
    delta_err = 0.05
    # n0 que se obtiene al despejar 3*log2|C| * exp(-T / (8*H2*log2|C|)) <= delta con T = |C|*n0*R
    n0_necesario = 8 * H2 * log2(C) * log(3 * log2(C) / delta_err) / (C * R)
    print(f"Para que la cota de error sea <= {delta_err:.0%} haria falta n0 >= {n0_necesario:,.0f}"
          f"  (pero solo hay n = {sim.n} instancias)")

    print("\n--- 2) Submodularidad (ejemplo de 2 categorias) ---")
    mini = {"A": ["A1", "A2"], "B": ["B1", "B2"]}
    t = Simulador(mini, n=10)
    t.cubre = {(0, 0): frozenset({"c"}), (0, 1): frozenset({"a"}),
               (1, 0): frozenset({"d"}), (1, 1): frozenset({"b"})}
    t.exige = [frozenset({"c", "d"})] * 4 + [frozenset({"a", "b"})] * 6
    A2, B2 = (0, 1), (1, 1)
    ganancia_sola = acc_de_opciones(t, [B2]) - acc_de_opciones(t, [])
    ganancia_con_A2 = acc_de_opciones(t, [A2, B2]) - acc_de_opciones(t, [A2])
    print(f"Ganancia de agregar B2 a {{}}   : {ganancia_sola:.0%}")
    print(f"Ganancia de agregar B2 a {{A2}} : {ganancia_con_A2:.0%}")
    print("Si fuera submodular, la ganancia NUNCA crece al tener mas opciones. Aqui crece.")
    assert ganancia_con_A2 > ganancia_sola

    print("\n--- 3) Coordinate Search: familia de trampas (1 instancia pide {c,d}; M piden {a,b}) ---")
    print(f"{'M':>5} {'local':>8} {'optimo':>8} {'razon local/optimo':>20}")
    for M in (1, 2, 6, 10, 100):
        tt = Simulador(mini, n=M + 1)
        tt.cubre = t.cubre
        tt.exige = [frozenset({"c", "d"})] + [frozenset({"a", "b"})] * M
        fin, _ = coordinate_search(tt, mini, (0, 0), n0=M + 1)
        local, optimo = tt.precision_real(fin), tt.precision_real((1, 1))
        print(f"{M:>5} {local:>8.1%} {optimo:>8.1%} {local / optimo:>20.3f}")

    print("\n--- 4) Cobertura pura: cada instancia exige UNA sola regla ---")
    peor_razon = 1.0
    corridas = 0
    for semilla in range(20):
        s = Simulador(CATEGORIAS, semilla=semilla)
        azar = random.Random(500 + semilla)
        s.exige = [frozenset({azar.randrange(s.num_reglas)}) for _ in range(s.n)]
        optimo = max(s.precision_real(c) for c in configs)
        for _ in range(30):                                   # 30 puntos de partida al azar
            ini = tuple(azar.randrange(len(o)) for o in CATEGORIAS.values())
            fin, _ = coordinate_search(s, CATEGORIAS, ini, n0=s.n)
            peor_razon = min(peor_razon, s.precision_real(fin) / optimo)
            corridas += 1
    print(f"En {corridas} corridas, la peor razon local/optimo fue {peor_razon:.3f}")
    print("La teoria (Fisher, Nemhauser y Wolsey 1978) garantiza que nunca baja de 0.500")
    assert peor_razon >= 0.5
