# p14_poda_datos.py
# Cuanto ahorra la poda del backtracking frente a su peor caso |C| * n, con las
# instancias reales. Se miden el mejor caso, el peor caso y el caso tipico (muchos mundos
# al azar) al crecer n y al crecer |C|.
# Guarda fig3_poda_vs_n.png y fig4_poda_vs_C.png en resultados/.

import os
import statistics

import matplotlib.pyplot as plt

from p01_configuraciones import CATEGORIAS, generar_configuraciones, tamano_C
from p04_backtracking import backtracking
from p07_verificar_halving import categorias_con
from p11_simulador_datos import SimuladorDatos, tamano_busqueda, tamanos_de_n
from p13_experimentos_datos import ejes_con_enteros


def mundo_mejor_caso(categorias, n):
    """Cada opcion cubre todas las reglas, asi que toda configuracion pasa todas las instancias."""
    sim = SimuladorDatos(categorias, n=n)
    todas = frozenset(range(sim.num_reglas))
    sim.cubre = {clave: todas for clave in sim.cubre}
    return sim


def mundo_peor_caso(categorias, n):
    """Todas las opciones de una categoria cubren lo mismo: todas las configuraciones
    tienen la misma precision y la poda nunca encuentra una peor que la mejor."""
    sim = SimuladorDatos(categorias, n=n)
    for (cat, op) in list(sim.cubre):
        sim.cubre[(cat, op)] = sim.cubre[(cat, 0)]
    return sim


def consultas_backtracking(sim, categorias):
    """Corre backtracking y devuelve (consultas gastadas, resultado)."""
    sim.reiniciar_contador()
    resultado = backtracking(sim, categorias)
    return sim.consultas, resultado


def estudio(categorias, n, semillas):
    """Corre backtracking en un mundo por semilla y devuelve la lista de consultas.
    Con las semillas menores que 5 comprueba que el ganador es el verdadero."""
    resultados = []
    configs = generar_configuraciones(categorias) if len(semillas) else []
    for semilla in semillas:
        sim = SimuladorDatos(categorias, n=n, semilla=semilla)
        consultas, r = consultas_backtracking(sim, categorias)
        if semilla < 5:
            assert r["mejor_config"] == max(configs, key=sim.precision_real)
        resultados.append(consultas)
    return resultados


def graficar(tamanos, etiqueta_x, peor, mejor, medias, minimos, maximos, titulo, archivo):
    plt.figure(figsize=(8, 5.5))
    plt.plot(tamanos, peor, linestyle="--", color="#d62728", marker="s", label="peor caso (|C|·n)")
    plt.plot(tamanos, medias, color="#1f77b4", marker="o", label="backtracking: media en muchos mundos")
    plt.fill_between(tamanos, minimos, maximos, color="#1f77b4", alpha=0.2, label="rango (mínimo a máximo)")
    plt.plot(tamanos, mejor, linestyle=":", color="#2ca02c", marker="^", label="mejor caso (n + |C| − 1)")
    plt.xscale("log")
    plt.yscale("log")
    ejes_con_enteros(tamanos)
    plt.xlabel(etiqueta_x + " (escala logarítmica)")
    plt.ylabel("consultas gastadas (escala logarítmica)")
    plt.title(titulo)
    plt.grid(True, which="major", alpha=0.3)
    plt.legend(fontsize=8)
    plt.tight_layout()
    plt.savefig(archivo, dpi=150)
    plt.close()


if __name__ == "__main__":
    carpeta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "resultados")
    os.makedirs(carpeta, exist_ok=True)
    C = tamano_C(CATEGORIAS)
    n = tamano_busqueda()

    print(f"=== 1) Tres mundos con |C| = {C} y n = {n} ===")
    print(f"Peor caso teorico |C| * n = {C * n:,} consultas")
    print(f"{'mundo':<28} {'consultas':>10} {'% del peor caso':>16} {'precision de todas':>20}")

    sim = mundo_mejor_caso(CATEGORIAS, n)
    q_mejor, r = consultas_backtracking(sim, CATEGORIAS)
    print(f"{'mejor caso (todas pasan)':<28} {q_mejor:>10,} {q_mejor / (C * n):>16.1%} "
          f"{sim.precision_real(r['mejor_config']):>20.1%}")
    assert q_mejor == n + C - 1          # la primera configuracion gasta n y las demas 1 cada una

    sim = SimuladorDatos(CATEGORIAS, n=n)
    q_tipico, r = consultas_backtracking(sim, CATEGORIAS)
    print(f"{'mundo tipico (semilla 2026)':<28} {q_tipico:>10,} {q_tipico / (C * n):>16.1%} "
          f"{'(la mejor: ' + format(sim.precision_real(r['mejor_config']), '.1%') + ')':>20}")

    sim = mundo_peor_caso(CATEGORIAS, n)
    q_peor, r = consultas_backtracking(sim, CATEGORIAS)
    print(f"{'peor caso (todas iguales)':<28} {q_peor:>10,} {q_peor / (C * n):>16.1%} "
          f"{sim.precision_real(r['mejor_config']):>20.1%}")
    assert q_mejor < q_tipico < q_peor <= C * n

    print("\n=== 2) 60 mundos al azar por tamano: crece n, |C| = 144 fijo ===")
    print(f"{'n':>6} {'peor caso':>10} {'mejor caso':>11} {'media':>9} {'minimo':>9} {'maximo':>9} "
          f"{'media / peor caso':>18}")
    tamanos_n = tamanos_de_n(n)
    peor_n, mejor_n, med_n, min_n, max_n = [], [], [], [], []
    for n_ in tamanos_n:
        qs = estudio(CATEGORIAS, n_, range(60))
        media = statistics.mean(qs)
        peor_n.append(C * n_)
        mejor_n.append(n_ + C - 1)
        med_n.append(media)
        min_n.append(min(qs))
        max_n.append(max(qs))
        assert max(qs) <= C * n_
        print(f"{n_:>6} {C * n_:>10,} {n_ + C - 1:>11,} {media:>9,.0f} {min(qs):>9,} {max(qs):>9,} "
              f"{media / (C * n_):>18.1%}")
    graficar(tamanos_n, "n (número de instancias)", peor_n, mejor_n, med_n, min_n, max_n,
             "Poda del backtracking contra n, con |C| = 144 (instancias del repositorio)",
             os.path.join(carpeta, "fig3_poda_vs_n.png"))

    print(f"\n=== 3) 30 mundos al azar por tamano: crece |C|, n = {n} fijo ===")
    print(f"{'|C|':>6} {'peor caso':>10} {'mejor caso':>11} {'media':>9} {'minimo':>9} {'maximo':>9} "
          f"{'media / peor caso':>18}")
    opciones_por_C = {
        32:   [2, 2, 2, 2, 2],
        144:  [3, 4, 3, 2, 2],
        432:  [3, 4, 3, 3, 4],
        1024: [4, 4, 4, 4, 4],
        3840: [4, 4, 4, 5, 12],
    }
    tamanos_C = list(opciones_por_C)
    peor_C, mejor_C, med_C, min_C, max_C = [], [], [], [], []
    for C_ in tamanos_C:
        cats = categorias_con(opciones_por_C[C_])
        qs = estudio(cats, n, range(30))
        media = statistics.mean(qs)
        peor_C.append(C_ * n)
        mejor_C.append(n + C_ - 1)
        med_C.append(media)
        min_C.append(min(qs))
        max_C.append(max(qs))
        assert max(qs) <= C_ * n
        print(f"{C_:>6} {C_ * n:>10,} {n + C_ - 1:>11,} {media:>9,.0f} {min(qs):>9,} {max(qs):>9,} "
              f"{media / (C_ * n):>18.1%}")
    graficar(tamanos_C, "|C| (número de configuraciones)", peor_C, mejor_C, med_C, min_C, max_C,
             f"Poda del backtracking contra |C|, con n = {n} (instancias del repositorio)",
             os.path.join(carpeta, "fig4_poda_vs_C.png"))

    print("\nListo. Se guardaron las graficas en la carpeta resultados:")
    print("  resultados/fig3_poda_vs_n.png")
    print("  resultados/fig4_poda_vs_C.png")
