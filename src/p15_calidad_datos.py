# p15_calidad_datos.py
# Que tan buenas son las heuristicas (no solo cuanto cuestan), con las instancias reales.
# Se repite el experimento en 30 mundos (30 semillas) y para cada algoritmo se anota:
# consultas, si encontro la mejor configuracion y la precision en busqueda y en validacion.
# Guarda fig5_costo_vs_calidad.png en resultados/.

import os
import random
import statistics

import matplotlib.pyplot as plt

from p01_configuraciones import CATEGORIAS, generar_configuraciones, tamano_C
from p04_backtracking import backtracking
from p06_halving import successive_halving
from p08_coordenadas import coordinate_search
from p11_simulador_datos import par_busqueda_validacion
from p13_experimentos_datos import ejes_con_enteros

MUNDOS = 30
PRESUPUESTO_PORCENTAJE = 0.20      # B = 20 % del peor caso |C| * n


def correr_backtracking(sim_b, configs, semilla):
    return backtracking(sim_b, CATEGORIAS)["mejor_config"]


def hacer_halving(n0):
    def correr(sim_b, configs, semilla):
        return successive_halving(sim_b, configs, n0)[0]
    return correr


def hacer_coordenadas(n0):
    def correr(sim_b, configs, semilla):
        azar = random.Random(semilla)                       # inicio al azar, distinto en cada mundo
        inicio = tuple(azar.randrange(len(o)) for o in CATEGORIAS.values())
        return coordinate_search(sim_b, CATEGORIAS, inicio, n0=n0, max_pasadas=100)[0]
    return correr


ALGORITMOS = [
    ("Backtracking (exacto)",     correr_backtracking),
    ("Halving n0=2",              hacer_halving(2)),
    ("Halving n0=5",              hacer_halving(5)),
    ("Halving n0=10",             hacer_halving(10)),
    ("Halving n0=20",             hacer_halving(20)),
    ("Coordenadas n0=30",         hacer_coordenadas(30)),
    ("Coordenadas n0=100",        hacer_coordenadas(100)),
]


if __name__ == "__main__":
    carpeta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "resultados")
    os.makedirs(carpeta, exist_ok=True)

    configs = generar_configuraciones(CATEGORIAS)
    C = tamano_C(CATEGORIAS)

    # datos[nombre] = una fila por mundo: (consultas, precision_busqueda, precision_validacion, techo)
    datos = {nombre: [] for nombre, _ in ALGORITMOS}
    n = None
    for semilla in range(MUNDOS):
        sim_b, sim_v = par_busqueda_validacion(CATEGORIAS, semilla=semilla)
        n = sim_b.n
        techo = max(sim_b.precision_real(c) for c in configs)
        for nombre, correr in ALGORITMOS:
            sim_b.reiniciar_contador()
            config = correr(sim_b, configs, semilla)
            datos[nombre].append((sim_b.consultas, sim_b.precision_real(config),
                                  sim_v.precision_real(config), techo))
            if nombre.startswith("Backtracking"):
                assert sim_b.precision_real(config) == techo

    B = int(PRESUPUESTO_PORCENTAJE * C * n)
    print(f"|C| = {C}   n = {n}   peor caso |C|*n = {C * n:,}   presupuesto B = {B:,}   mundos = {MUNDOS}\n")
    print(f"{'algoritmo':<24} {'consultas':>10} {'cabe en B':>10} {'optima':>8} "
          f"{'% del techo':>12} {'busqueda':>9} {'validacion':>11}")
    puntos = []
    for nombre, _ in ALGORITMOS:
        filas = datos[nombre]
        consultas = statistics.mean(f[0] for f in filas)
        caben = sum(1 for f in filas if f[0] <= B)
        optimas = sum(1 for f in filas if f[1] == f[3])
        pct_techo = statistics.mean(f[1] / f[3] for f in filas)
        prec_b = statistics.mean(f[1] for f in filas)
        prec_v = statistics.mean(f[2] for f in filas)
        puntos.append((nombre, consultas, pct_techo))
        print(f"{nombre:<24} {consultas:>10,.0f} {caben:>7}/{MUNDOS} {optimas:>5}/{MUNDOS} "
              f"{pct_techo:>12.1%} {prec_b:>9.1%} {prec_v:>11.1%}")

    plt.figure(figsize=(8, 5.5))
    # desplazamientos (en puntos) para que no se encimen las etiquetas de arriba a la derecha
    desplazamiento = {"Backtracking (exacto)": (-50, 12), "Halving n0=20": (-22, -18),
                      "Halving n0=10": (-82, -4)}
    for nombre, consultas, pct in puntos:
        plt.scatter(consultas, pct * 100, s=60)
        plt.annotate(nombre, (consultas, pct * 100), textcoords="offset points",
                     xytext=desplazamiento.get(nombre, (6, 4)), fontsize=8)
    plt.ylim(top=101.5)
    plt.axvline(B, linestyle="--", color="#d62728", label=f"presupuesto B = {B:,}")
    plt.xscale("log")
    ejes_con_enteros(con_eje_y=False)
    plt.xlabel("consultas gastadas, promedio de 30 mundos (escala logarítmica)")
    plt.ylabel("% del techo logrado en búsqueda (promedio)")
    plt.title("Costo contra calidad de cada algoritmo (instancias del repositorio)")
    plt.grid(True, which="major", alpha=0.3)
    plt.legend(fontsize=8)
    plt.tight_layout()
    plt.savefig(os.path.join(carpeta, "fig5_costo_vs_calidad.png"), dpi=150)
    plt.close()

    print("\nListo. Se guardo la grafica: resultados/fig5_costo_vs_calidad.png")
