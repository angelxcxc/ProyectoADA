# p05_verificar_formulas.py
# Comprueba con numeros las formulas de T(n) del backtracking:
# nodos del arbol y peor caso |C| * n.

from p01_configuraciones import CATEGORIAS, generar_configuraciones, tamano_C
from p02_simulador import Simulador
from p04_backtracking import backtracking, evaluar_hoja


def main():
    sim = Simulador(CATEGORIAS)
    configs = generar_configuraciones(CATEGORIAS)
    C = tamano_C(CATEGORIAS)
    n = sim.n
    k = [len(opciones) for opciones in CATEGORIAS.values()]    # [3, 4, 3, 2, 2]

    # El piso 0 tiene 1 nodo y en cada piso se multiplica por las opciones de esa categoria.
    nodos_por_piso = [1]
    for ki in k:
        nodos_por_piso.append(nodos_por_piso[-1] * ki)

    N_formula = sum(nodos_por_piso)
    r = backtracking(sim, CATEGORIAS)

    print("--- 1) Nodos del arbol ---")
    print("Nodos por piso (formula):", nodos_por_piso)
    print("Total segun la formula  :", N_formula)
    print("Total medido (programa) :", r["nodos"])
    assert N_formula == r["nodos"]
    print("Cota N < 2|C|           :", N_formula, "<", 2 * C)
    assert N_formula < 2 * C

    # Con mejor_aciertos = -1 la cota nunca es <= -1, asi que la poda no se activa.
    sim.reiniciar_contador()
    for config in configs:
        evaluar_hoja(sim, config, -1)

    print("\n--- 2) Peor caso (sin poda) ---")
    print("Consultas medidas   :", sim.consultas)
    print("Formula |C| * n     :", C * n)
    assert sim.consultas == C * n
    print("\nComprobaciones OK")


if __name__ == "__main__":
    main()
