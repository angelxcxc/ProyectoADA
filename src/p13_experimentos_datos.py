# p13_experimentos_datos.py
# Tiempo real contra el tamano de la entrada, con las instancias reales.
# Se compara el tiempo medido con c * T(n), donde T(n) es la formula deducida en papel.
# Si la formula es correcta, tiempo / T(n) es casi constante.
#   Experimento 1: crece n (10 a 100 instancias en el repositorio), |C| = 144.
#   Experimento 2: crece |C|, con n = todas las instancias de busqueda (100 en el repositorio).
# Guarda fig1_tiempo_vs_n.png y fig2_tiempo_vs_C.png en resultados/.

import gc
import os
import statistics
import time
from math import log

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, LogLocator, NullLocator

from p01_configuraciones import CATEGORIAS, generar_configuraciones, tamano_C
from p03_fuerza_bruta import fuerza_bruta
from p04_backtracking import backtracking
from p06_halving import successive_halving
from p07_verificar_halving import categorias_con, costo_formula
from p08_coordenadas import coordinate_search
from p11_simulador_datos import SimuladorDatos, tamano_busqueda, tamanos_de_n

N0_HALVING = 2             # instancias de la ronda 0 en Successive Halving
N0_COORD = 30              # instancias por evaluacion en Coordinate Search
REPETICIONES = 7           # cada tamano se mide 7 veces y se toma la mejor
OBJETIVO_SEGUNDOS = 0.03   # cada medicion repite el algoritmo hasta sumar unos 30 ms


# Para cada algoritmo: correr_* lo ejecuta y devuelve (consultas, dato extra);
# predecir_* calcula las consultas que da la formula T(n).

def correr_fuerza_bruta(sim, categorias, configs):
    sim.reiniciar_contador()
    fuerza_bruta(sim, configs)
    return sim.consultas, None


def predecir_fuerza_bruta(sim, categorias, C, extra):
    return C * sim.n


def correr_backtracking(sim, categorias, configs):
    sim.reiniciar_contador()
    backtracking(sim, categorias)
    return sim.consultas, None


def predecir_backtracking(sim, categorias, C, extra):
    return C * sim.n                                   # peor caso; la poda lo reduce


def correr_halving(sim, categorias, configs):
    sim.reiniciar_contador()
    successive_halving(sim, configs, N0_HALVING)
    return sim.consultas, None


def predecir_halving(sim, categorias, C, extra):
    return costo_formula(C, N0_HALVING, sim.n)[0]


def correr_coordenadas(sim, categorias, configs):
    sim.reiniciar_contador()
    inicio = tuple(0 for _ in categorias)
    _, pasadas = coordinate_search(sim, categorias, inicio, n0=N0_COORD, max_pasadas=100)
    return sim.consultas, pasadas


def predecir_coordenadas(sim, categorias, C, pasadas):
    suma_k = sum(len(opciones) for opciones in categorias.values())
    return pasadas * min(N0_COORD, sim.n) * suma_k


ALGORITMOS = {
    "Fuerza bruta":       (correr_fuerza_bruta, predecir_fuerza_bruta, "T = |C| * n"),
    "Backtracking":       (correr_backtracking, predecir_backtracking, "peor caso |C| * n"),
    "Successive Halving": (correr_halving, predecir_halving, "suma exacta"),
    "Coordinate Search":  (correr_coordenadas, predecir_coordenadas, "I * n0 * suma k_j"),
}


def medir_en_rondas(correr, mundos, repeticiones=REPETICIONES):
    """Mide todos los tamanos reduciendo el ruido:
       - una corrida de calentamiento por tamano, que no se cuenta y sirve para calcular
         cuantas veces repetir el algoritmo dentro de cada medicion;
       - en cada ronda se mide cada tamano una vez, para repartir las repeticiones en el tiempo;
       - el recolector de basura se apaga mientras se cronometra;
       - cada medicion repite el algoritmo hasta sumar unos 30 ms y divide entre las veces,
         porque con n <= 100 un algoritmo puede tardar menos de un milisegundo.
       Se toma el minimo de cada tamano. Devuelve (mejores_tiempos, resultados)."""
    veces = []
    for categorias, configs, C, sim in mundos:
        inicio = time.perf_counter()
        correr(sim, categorias, configs)
        una_vez = max(time.perf_counter() - inicio, 1e-6)
        veces.append(max(1, int(OBJETIVO_SEGUNDOS / una_vez)))
    mejores = [None] * len(mundos)
    resultados = [None] * len(mundos)
    gc.disable()
    try:
        for ronda in range(repeticiones):
            for k, (categorias, configs, C, sim) in enumerate(mundos):
                inicio = time.perf_counter()
                for _ in range(veces[k]):
                    resultados[k] = correr(sim, categorias, configs)
                tiempo = (time.perf_counter() - inicio) / veces[k]
                if mejores[k] is None or tiempo < mejores[k]:
                    mejores[k] = tiempo
    finally:
        gc.enable()
    return mejores, resultados


def pendiente_loglog(xs, ys):
    """Pendiente de la recta que ajusta log(y) contra log(x) por minimos cuadrados.
    1 = crece linealmente, 0 = no crece, 2 = crece como el cuadrado."""
    lx = [log(x) for x in xs]
    ly = [log(y) for y in ys]
    mx = sum(lx) / len(lx)
    my = sum(ly) / len(ly)
    return sum((a - mx) * (b - my) for a, b in zip(lx, ly)) / sum((a - mx) ** 2 for a in lx)


def constante_ajuste(predichas, tiempos):
    """El c que hace que tiempo ~ c * T(n) se parezca lo mas posible (minimos cuadrados)."""
    return sum(t * T for t, T in zip(tiempos, predichas)) / sum(T * T for T in predichas)


def experimento(etiqueta_x, tamanos, construir, nombres, fabrica_sim=SimuladorDatos):
    """Mide tiempo y consultas de cada algoritmo para cada tamano y los compara con T(n).
    construir(tamano) devuelve (categorias, n); fabrica_sim(categorias, n=n) crea el simulador
    (con instancias reales por defecto). Devuelve {nombre: (tiempos, predichas)}."""
    resultados = {}
    for nombre in nombres:
        correr, predecir, formula = ALGORITMOS[nombre]
        print(f"\n--- {nombre}  ({formula}) ---")
        print(f"{etiqueta_x:>8} {'consultas medidas':>18} {'consultas T(n)':>15} "
              f"{'tiempo (ms)':>12} {'microseg/consulta':>18}")
        mundos = []
        for tamano in tamanos:
            categorias, n = construir(tamano)
            configs = generar_configuraciones(categorias)
            C = tamano_C(categorias)
            sim = fabrica_sim(categorias, n=n)
            mundos.append((categorias, configs, C, sim))

        tiempos, datos = medir_en_rondas(correr, mundos)

        predichas, por_consulta = [], []
        for tamano, (categorias, configs, C, sim), tiempo, (consultas, extra) in zip(
                tamanos, mundos, tiempos, datos):
            predicha = predecir(sim, categorias, C, extra)
            if nombre != "Backtracking":
                assert consultas == predicha
            else:
                assert consultas <= predicha
            predichas.append(predicha)
            por_consulta.append(tiempo / consultas * 1e6)
            print(f"{tamano:>8} {consultas:>18,} {predicha:>15,} "
                  f"{tiempo * 1000:>12.2f} {por_consulta[-1]:>18.3f}")
        p_tiempo = pendiente_loglog(tamanos, tiempos)
        p_teoria = pendiente_loglog(tamanos, predichas)
        variacion = statistics.pstdev(por_consulta) / statistics.mean(por_consulta) * 100
        print(f"Pendiente log-log:  tiempo medido = {p_tiempo:.2f}   |   T(n) predicha = {p_teoria:.2f}")
        print(f"Tiempo por consulta: variacion entre tamanos = {variacion:.1f} %  (menos es mejor)")
        resultados[nombre] = (tiempos, predichas)
    return resultados


def numero_comun(valor, _posicion=None):
    """Escribe el numero de un eje como numero comun (0.5, 20, 1,000, 14,400) y no como 10^k."""
    return f"{valor:,.0f}" if valor >= 1000 else f"{valor:g}"


def ejes_con_enteros(marcas_x=None, con_eje_y=True):
    """Deja los ejes logaritmicos con numeros enteros en vez de potencias de 10.
    En x: una marca en cada tamano medido (o en 1, 2 y 5 de cada potencia si no se dan).
    En y: marcas en 1, 2 y 5 de cada potencia de 10."""
    ejes = plt.gca()
    formato = FuncFormatter(numero_comun)
    if marcas_x is not None:
        ejes.set_xticks(marcas_x)
    else:
        ejes.xaxis.set_major_locator(LogLocator(base=10, subs=(1.0, 2.0, 5.0)))
    ejes.xaxis.set_major_formatter(formato)
    ejes.xaxis.set_minor_locator(NullLocator())
    if con_eje_y:
        ejes.yaxis.set_major_locator(LogLocator(base=10, subs=(1.0, 2.0, 5.0)))
        ejes.yaxis.set_major_formatter(formato)
        ejes.yaxis.set_minor_locator(NullLocator())


def graficar(resultados, tamanos, etiqueta_x, titulo, archivo):
    """Por algoritmo: la curva medida (continua) y su c * T(n) teorica (punteada)."""
    colores = {"Fuerza bruta": "#1f77b4", "Backtracking": "#d62728",
               "Successive Halving": "#2ca02c", "Coordinate Search": "#9467bd"}
    plt.figure(figsize=(8, 5.5))
    for nombre, (tiempos, predichas) in resultados.items():
        c = constante_ajuste(predichas, tiempos)
        teorica = [c * T for T in predichas]
        plt.plot(tamanos, [t * 1000 for t in tiempos], marker="o", color=colores[nombre],
                 label=f"{nombre} (medido)")
        plt.plot(tamanos, [t * 1000 for t in teorica], linestyle="--", color=colores[nombre],
                 label=f"{nombre}: c·T(n)")
    plt.xscale("log")
    plt.yscale("log")
    ejes_con_enteros(tamanos)
    plt.xlabel(etiqueta_x + " (escala logarítmica)")
    plt.ylabel("tiempo real en milisegundos (escala logarítmica)")
    plt.title(titulo)
    plt.grid(True, which="major", alpha=0.3)
    plt.legend(fontsize=8)
    plt.tight_layout()
    plt.savefig(archivo, dpi=150)
    plt.close()


if __name__ == "__main__":
    carpeta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "resultados")
    os.makedirs(carpeta, exist_ok=True)

    N = tamano_busqueda()
    print("=== EXPERIMENTO 1: crece n (instancias reales), |C| = 144 fijo ===")
    tamanos_n = tamanos_de_n(N)
    res1 = experimento("n", tamanos_n, lambda n: (CATEGORIAS, n),
                       ["Fuerza bruta", "Backtracking", "Successive Halving", "Coordinate Search"])
    graficar(res1, tamanos_n, "n (número de instancias reales)",
             "Tiempo real contra n, con |C| = 144 (instancias del repositorio)",
             os.path.join(carpeta, "fig1_tiempo_vs_n.png"))

    print(f"\n\n=== EXPERIMENTO 2: crece |C| (configuraciones), n = {N} fijo ===")
    # Siempre 5 categorias: cada consulta cuesta lo mismo y solo cambia cuantas configuraciones hay.
    opciones_por_C = {
        32:   [2, 2, 2, 2, 2],
        64:   [2, 2, 2, 2, 4],
        144:  [3, 4, 3, 2, 2],
        432:  [3, 4, 3, 3, 4],
        1024: [4, 4, 4, 4, 4],
        3840: [4, 4, 4, 5, 12],
        8192: [8, 8, 8, 4, 4],
    }
    tamanos_C = list(opciones_por_C)
    res2 = experimento("|C|", tamanos_C, lambda C: (categorias_con(opciones_por_C[C]), N),
                       ["Fuerza bruta", "Successive Halving", "Coordinate Search"])
    graficar(res2, tamanos_C, "|C| (número de configuraciones)",
             f"Tiempo real contra |C|, con n = {N} (instancias del repositorio)",
             os.path.join(carpeta, "fig2_tiempo_vs_C.png"))

    print("\nListo. Se guardaron las graficas en la carpeta resultados:")
    print("  resultados/fig1_tiempo_vs_n.png")
    print("  resultados/fig2_tiempo_vs_C.png")
