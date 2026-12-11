# p16_presupuesto_datos.py
# Heuristicas ajustadas al presupuesto B, con las instancias reales.
# En lugar de medir cuanto gasta cada algoritmo, se parte de B y se eligen los parametros
# para que nunca se pase:
#   - Successive Halving: el n0 mas grande cuyo costo exacto (costo_formula) cabe en B.
#   - Coordinate Search: 3 pasadas como maximo y n0 = B // (3 * suma de opciones).
#   - Busqueda aleatoria (referencia): B // n configuraciones, cada una con las n instancias.
# Se comparan en 30 mundos y con varios presupuestos.
# Guarda fig6_calidad_vs_presupuesto.png en resultados/.

import os
import random
import statistics

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

from p01_configuraciones import CATEGORIAS, generar_configuraciones, tamano_C
from p06_halving import successive_halving
from p07_verificar_halving import costo_formula
from p08_coordenadas import coordinate_search
from p11_simulador_datos import par_busqueda_validacion, tamano_busqueda
from p13_experimentos_datos import numero_comun

MUNDOS = 30
PASADAS_MAXIMAS = 3
PORCENTAJES = [0.10, 0.20, 0.30, 0.40, 0.50]    # presupuestos como fraccion del peor caso |C| * n


def n0_maximo_halving(C, n, B):
    """El n0 mas grande tal que el costo exacto de Successive Halving cabe en B.
    Devuelve None si ni n0 = 1 cabe."""
    if costo_formula(C, 1, n)[0] > B:
        return None
    n0 = 1
    while n0 < n and costo_formula(C, n0 + 1, n)[0] <= B:
        n0 += 1
    return n0


def n0_coordenadas(categorias, n, B, pasadas=PASADAS_MAXIMAS):
    """El n0 que reparte B entre las pasadas: cada una cuesta n0 * (suma de opciones)."""
    suma_k = sum(len(opciones) for opciones in categorias.values())
    n0 = min(n, B // (pasadas * suma_k))
    return n0 if n0 >= 1 else None


def correr_halving(sim, configs, B, semilla):
    n0 = n0_maximo_halving(len(configs), sim.n, B)
    if n0 is None:
        return None
    return successive_halving(sim, configs, n0)[0]


def correr_coordenadas(sim, configs, B, semilla):
    n0 = n0_coordenadas(CATEGORIAS, sim.n, B)
    if n0 is None:
        return None
    azar = random.Random(semilla)                           # inicio al azar, distinto en cada mundo
    inicio = tuple(azar.randrange(len(o)) for o in CATEGORIAS.values())
    return coordinate_search(sim, CATEGORIAS, inicio, n0=n0, max_pasadas=PASADAS_MAXIMAS)[0]


def correr_aleatoria(sim, configs, B, semilla):
    k = B // sim.n                                          # configuraciones que se alcanzan a probar completas
    if k < 1:
        return None
    azar = random.Random(1000 + semilla)
    mejor, mejor_aciertos = None, -1
    for config in azar.sample(configs, min(k, len(configs))):
        aciertos = sum(sim.consultar(config, i) for i in range(sim.n))
        if aciertos > mejor_aciertos:
            mejor, mejor_aciertos = config, aciertos
    return mejor


METODOS = [
    ("Successive Halving (n0 maximo en B)", correr_halving),
    ("Coordinate Search (3 pasadas en B)",  correr_coordenadas),
    ("Busqueda aleatoria (B // n configs)", correr_aleatoria),
]


def estudiar(porcentaje, configs, C, n):
    """Corre los tres metodos en los 30 mundos con B = porcentaje * C * n.
    Devuelve (B, {nombre: lista de (consultas, precision_b, precision_v, techo) o None si no cabe})."""
    B = int(porcentaje * C * n)
    resultados = {nombre: [] for nombre, _ in METODOS}
    for semilla in range(MUNDOS):
        sim_b, sim_v = par_busqueda_validacion(CATEGORIAS, semilla=semilla)
        techo = max(sim_b.precision_real(c) for c in configs)
        for nombre, correr in METODOS:
            sim_b.reiniciar_contador()
            config = correr(sim_b, configs, B, semilla)
            if config is None:
                resultados[nombre].append(None)
                continue
            assert sim_b.consultas <= B                     # nunca se pasa de B
            resultados[nombre].append((sim_b.consultas, sim_b.precision_real(config),
                                       sim_v.precision_real(config), techo))
    return B, resultados


if __name__ == "__main__":
    carpeta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "resultados")
    os.makedirs(carpeta, exist_ok=True)

    configs = generar_configuraciones(CATEGORIAS)
    C = tamano_C(CATEGORIAS)
    n = tamano_busqueda()

    B, res = estudiar(0.20, configs, C, n)
    print(f"|C| = {C}   n = {n}   peor caso |C|*n = {C * n:,}   B = {B:,} (20 %)   mundos = {MUNDOS}")
    print(f"Parametros elegidos: Halving n0 = {n0_maximo_halving(C, n, B)}"
          f"   |   Coordenadas n0 = {n0_coordenadas(CATEGORIAS, n, B)} (con {PASADAS_MAXIMAS} pasadas)"
          f"   |   Aleatoria prueba {B // n} configuraciones\n")
    print(f"{'metodo':<38} {'consultas':>10} {'<= B':>6} {'optima':>8} {'% del techo':>12} "
          f"{'busqueda':>9} {'validacion':>11}")
    for nombre, _ in METODOS:
        filas = res[nombre]
        print(f"{nombre:<38} {statistics.mean(f[0] for f in filas):>10,.0f} {'SI':>6} "
              f"{sum(1 for f in filas if f[1] == f[3]):>5}/{MUNDOS} "
              f"{statistics.mean(f[1] / f[3] for f in filas):>12.1%} "
              f"{statistics.mean(f[1] for f in filas):>9.1%} {statistics.mean(f[2] for f in filas):>11.1%}")

    print("\n--- Calidad (% del techo) segun el presupuesto ---")
    print(f"{'metodo':<38}" + "".join(f"{f'B={int(p * 100)}%':>10}" for p in PORCENTAJES))
    curvas = {nombre: [] for nombre, _ in METODOS}
    optimas = {nombre: [] for nombre, _ in METODOS}
    for p in PORCENTAJES:
        _, r = estudiar(p, configs, C, n)
        for nombre, _ in METODOS:
            filas = r[nombre]
            if filas[0] is None:
                curvas[nombre].append(None)
                optimas[nombre].append(None)
            else:
                curvas[nombre].append(statistics.mean(f[1] / f[3] for f in filas))
                optimas[nombre].append(sum(1 for f in filas if f[1] == f[3]))
    for nombre, _ in METODOS:
        print(f"{nombre:<38}" + "".join(f"{(format(v, '.1%') if v is not None else 'no cabe'):>10}"
                                        for v in curvas[nombre]))
    print(f"\n--- En cuantos de los {MUNDOS} mundos encuentra la configuracion optima ---")
    print(f"{'metodo':<38}" + "".join(f"{f'B={int(p * 100)}%':>10}" for p in PORCENTAJES))
    for nombre, _ in METODOS:
        print(f"{nombre:<38}" + "".join(f"{(str(v) + '/' + str(MUNDOS) if v is not None else 'no cabe'):>10}"
                                        for v in optimas[nombre]))

    plt.figure(figsize=(8, 5.5))
    for nombre, _ in METODOS:
        xs = [int(p * C * n) for p, v in zip(PORCENTAJES, curvas[nombre]) if v is not None]
        ys = [v * 100 for v in curvas[nombre] if v is not None]
        plt.plot(xs, ys, marker="o", label=nombre)
    plt.gca().xaxis.set_major_formatter(FuncFormatter(numero_comun))
    plt.xlabel("presupuesto B (consultas)")
    plt.ylabel("% del techo logrado en búsqueda (promedio de 30 mundos)")
    plt.title("Calidad contra presupuesto (instancias del repositorio)")
    plt.grid(True, alpha=0.3)
    plt.legend(fontsize=8)
    plt.tight_layout()
    plt.savefig(os.path.join(carpeta, "fig6_calidad_vs_presupuesto.png"), dpi=150)
    plt.close()
    print("\nListo. Se guardo la grafica: resultados/fig6_calidad_vs_presupuesto.png")
