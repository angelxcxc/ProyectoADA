# p19_variante_temperatura.py
# Variante del enunciado: espacio extendido con la temperatura de generacion.
# Se agrega una sexta categoria con 3 niveles (0.0, 0.3 y 0.7, los de la lista TEMPERATURAS
# del repositorio del proyecto Oraculo), con lo que |C| pasa de 144 a 432. Se recalculan
# las formulas de T(|C|) y se comprueba que los algoritmos las cumplen. Como en las otras
# categorias, lo que cubre cada nivel de temperatura es simulado.

from p01_configuraciones import CATEGORIAS, generar_configuraciones, tamano_C, describir
from p03_fuerza_bruta import fuerza_bruta
from p04_backtracking import backtracking
from p06_halving import successive_halving
from p07_verificar_halving import costo_formula
from p08_coordenadas import coordinate_search
from p11_simulador_datos import par_busqueda_validacion, tamano_busqueda
from p17_backtracking_cota import backtracking_con_cota

CATEGORIAS_TEMP = dict(CATEGORIAS, Temperatura=["0.0", "0.3", "0.7"])


def nodos_del_arbol(categorias):
    """Nodos del arbol de backtracking: 1 en el piso 0 y en cada piso se multiplica
    por las opciones de la categoria siguiente."""
    nodos = [1]
    for opciones in categorias.values():
        nodos.append(nodos[-1] * len(opciones))
    return sum(nodos)


def fila_formulas(nombre, categorias, n, n0_halving, n0_coord):
    C = tamano_C(categorias)
    suma_k = sum(len(o) for o in categorias.values())
    exacta, rondas = costo_formula(C, n0_halving, n)
    print(f"{nombre:<14} {C:>5} {suma_k:>8} {nodos_del_arbol(categorias):>7} {C * n:>13,} "
          f"{rondas:>7} {exacta:>9,} {suma_k * n0_coord:>13}")


if __name__ == "__main__":
    n = tamano_busqueda()
    n0_halving, n0_coord = 2, 30
    C0, C1 = tamano_C(CATEGORIAS), tamano_C(CATEGORIAS_TEMP)
    assert C1 == 3 * C0 == 432

    print(f"--- 1) Las formulas de T(|C|) con y sin temperatura (n = {n}) ---")
    print(f"{'espacio':<14} {'|C|':>5} {'suma k':>8} {'nodos':>7} {'FB y peor BT':>13} "
          f"{'rondas':>7} {'Halving':>9} {'CS por pasada':>13}")
    fila_formulas("sin temp.", CATEGORIAS, n, n0_halving, n0_coord)
    fila_formulas("con temp.", CATEGORIAS_TEMP, n, n0_halving, n0_coord)
    print("FB = fuerza bruta, BT = backtracking, CS = Coordinate Search (n0 = 30).")
    h0, h1 = (costo_formula(tamano_C(c), n0_halving, n)[0] for c in (CATEGORIAS, CATEGORIAS_TEMP))
    k0, k1 = (sum(len(o) for o in c.values()) for c in (CATEGORIAS, CATEGORIAS_TEMP))
    print(f"Halving usa n0 = {n0_halving}. |C| crece {C1 // C0} veces: fuerza bruta y el peor caso del backtracking tambien.")
    print(f"Halving crece {h1 / h0:.2f} veces: sin tope de n seria mas de {C1 // C0} veces (suma por rondas), pero con n = {n}")
    print("las rondas altas ya no pueden usar mas instancias, porque cada ronda usa min(n0 * 2^r, n).")
    print(f"Coordinate Search por pasada crece {k1 * n0_coord / (k0 * n0_coord):.2f} veces: solo suma {k1 - k0} opciones (suma k_j: {k0} a {k1}).")

    sim_b, sim_v = par_busqueda_validacion(CATEGORIAS_TEMP)
    configs = generar_configuraciones(CATEGORIAS_TEMP)
    C = tamano_C(CATEGORIAS_TEMP)
    techo = max(sim_b.precision_real(c) for c in configs)
    sim0, _ = par_busqueda_validacion(CATEGORIAS)
    techo0 = max(sim0.precision_real(c) for c in generar_configuraciones(CATEGORIAS))
    B = int(0.20 * C * n)

    print(f"\n--- 2) Los algoritmos con temperatura: |C| = {C}, n = {n}, B = {B:,} (20 %) ---")
    print(f"Techo sin temperatura: {techo0:.1%}   |   con temperatura: {techo:.1%}")
    print(f"{'algoritmo':<26} {'consultas':>10} {'<=B':>4} {'busqueda':>9} {'validacion':>11}  resultado")

    def mostrar(nombre, config, consultas, extra=""):
        busqueda = sim_b.precision_real(config)
        print(f"{nombre:<26} {consultas:>10,} {'SI' if consultas <= B else 'NO':>4} {busqueda:>9.1%} "
              f"{sim_v.precision_real(config):>11.1%}  {'OPTIMA' if busqueda == techo else 'no optima'} {extra}")

    sim_b.reiniciar_contador()
    config_fb, aciertos_fb = fuerza_bruta(sim_b, configs)
    mostrar("Fuerza bruta", config_fb, sim_b.consultas)
    assert sim_b.consultas == C * n
    print(f"    la mejor es {describir(config_fb, CATEGORIAS_TEMP)}")

    sim_b.reiniciar_contador()
    r = backtracking(sim_b, CATEGORIAS_TEMP)
    mostrar("Backtracking con poda", r["mejor_config"], sim_b.consultas)
    assert r["mejor_config"] == config_fb and r["nodos"] == nodos_del_arbol(CATEGORIAS_TEMP)

    sim_b.reiniciar_contador()
    r = backtracking_con_cota(sim_b, CATEGORIAS_TEMP)
    mostrar("Backtracking con cota", r["mejor_config"], sim_b.consultas)
    assert r["mejor_config"] == config_fb

    for n0 in (2, 10):
        sim_b.reiniciar_contador()
        ganador, _ = successive_halving(sim_b, configs, n0)
        mostrar(f"Successive Halving n0={n0}", ganador, sim_b.consultas)
        assert sim_b.consultas == costo_formula(C, n0, n)[0]

    inicio = tuple(0 for _ in CATEGORIAS_TEMP)
    suma_k = sum(len(o) for o in CATEGORIAS_TEMP.values())
    for n0 in (30, 100):
        sim_b.reiniciar_contador()
        final, pasadas = coordinate_search(sim_b, CATEGORIAS_TEMP, inicio, n0=n0, max_pasadas=100)
        mostrar(f"Coordinate Search n0={n0}", final, sim_b.consultas, f"({pasadas} pasadas)")
        assert sim_b.consultas == pasadas * min(n0, n) * suma_k

    assert techo >= techo0              # la temperatura solo agrega cobertura: el techo no baja
    print("\nComprobaciones OK")
