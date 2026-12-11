# p08_coordenadas.py
# Coordinate Search (heuristica de busqueda local).
# Se parte de una configuracion y se va cambiando una categoria a la vez: se prueban todas
# sus opciones y se deja la mejor. Termina cuando una pasada completa no cambia nada.
# Es muy barato pero puede quedar atrapado en un optimo local.

import random

from p01_configuraciones import CATEGORIAS, generar_configuraciones, tamano_C, describir
from p02_simulador import Simulador


def coordinate_search(sim, categorias, inicio, n0=30, max_pasadas=10, verbose=False):
    """Devuelve (configuracion_final, pasadas_realizadas). Cada evaluacion usa n0 instancias."""
    nombres = list(categorias.keys())
    tamanos = [len(opciones) for opciones in categorias.values()]
    actual = list(inicio)
    usadas = min(n0, sim.n)
    pasadas = 0

    while pasadas < max_pasadas:
        pasadas += 1
        hubo_cambio = False

        for cat in range(len(tamanos)):
            # se prueban todas las opciones de esta categoria con las demas fijas
            puntajes = []
            for opcion in range(tamanos[cat]):
                candidata = actual.copy()
                candidata[cat] = opcion
                aciertos = 0
                for i in range(usadas):
                    aciertos += sim.consultar(tuple(candidata), i)
                puntajes.append(aciertos)

            # en empate se queda la opcion que ya estaba
            mejor_opcion = actual[cat]
            for opcion in range(tamanos[cat]):
                if puntajes[opcion] > puntajes[mejor_opcion]:
                    mejor_opcion = opcion

            if verbose:
                print(f"  Pasada {pasadas} | {nombres[cat]:<12} puntajes {puntajes} -> opcion {mejor_opcion}")

            if mejor_opcion != actual[cat]:
                actual[cat] = mejor_opcion
                hubo_cambio = True

        if not hubo_cambio:
            break

    return tuple(actual), pasadas


if __name__ == "__main__":
    configs = generar_configuraciones(CATEGORIAS)
    C = tamano_C(CATEGORIAS)
    tamanos = [len(o) for o in CATEGORIAS.values()]
    suma_k = sum(tamanos)                                   

    sim = Simulador(CATEGORIAS)
    sim.reiniciar_contador()
    inicio = (0, 0, 0, 0, 0)
    n0 = 30
    print(f"--- 1) Coordinate Search (n0 = {n0}) desde {inicio} ---")
    final, pasadas = coordinate_search(sim, CATEGORIAS, inicio, n0, verbose=True)
    ranking = sorted(configs, key=sim.precision_real, reverse=True)
    print("Configuracion final:", final, "->", describir(final, CATEGORIAS))
    print("Pasadas:", pasadas, "| Consultas gastadas:", sim.consultas)
    assert sim.consultas == pasadas * suma_k * n0
    print(f"Consultas = pasadas * (suma de k_i) * n0 = {pasadas} * {suma_k} * {n0}")
    print(f"Precision REAL de la final : {sim.precision_real(final):.2%}")
    print(f"Precision REAL de la mejor : {sim.precision_real(ranking[0]):.2%}")
    print("Puesto real de la final    :", ranking.index(final) + 1, "de", C)

    print("\n--- 2) Desde cada una de las 144 configuraciones iniciales (n0 = 150) ---")
    llegadas = {}
    for ini in configs:
        sim.reiniciar_contador()
        fin, _ = coordinate_search(sim, CATEGORIAS, ini, n0=150)
        llegadas[fin] = llegadas.get(fin, 0) + 1
    print(f"Configuraciones DISTINTAS en las que termina: {len(llegadas)}")
    print(f"{'termina en':<18} {'desde cuantas':>13} {'precision real':>15}")
    for fin, veces in sorted(llegadas.items(), key=lambda par: -par[1]):
        print(f"{str(fin):<18} {veces:>13} {sim.precision_real(fin):>15.2%}")
    print("Mejor real:", ranking[0], f"{sim.precision_real(ranking[0]):.2%}")

    print("\n--- 3) Calidad en 50 mundos distintos (inicio al azar) ---")
    print(f"{'n0':>4} {'consultas':>10} {'pasadas':>8} {'acierta la mejor':>17} "
          f"{'precision hallada':>18} {'precision mejor':>16}")
    for n0 in (10, 30, 75, 150):
        exactos = 0
        s_hallada = s_mejor = 0.0
        s_consultas = s_pasadas = 0
        for semilla in range(50):
            s = Simulador(CATEGORIAS, semilla=semilla)
            azar = random.Random(1000 + semilla)
            ini = tuple(azar.randrange(k) for k in tamanos)
            s.reiniciar_contador()
            fin, p = coordinate_search(s, CATEGORIAS, ini, n0)
            mejor_real = max(configs, key=s.precision_real)
            s_consultas += s.consultas
            s_pasadas += p
            s_hallada += s.precision_real(fin)
            s_mejor += s.precision_real(mejor_real)
            if s.precision_real(fin) == s.precision_real(mejor_real):
                exactos += 1
        print(f"{n0:>4} {s_consultas / 50:>10.0f} {s_pasadas / 50:>8.1f} {exactos / 50:>16.0%} "
              f"{s_hallada / 50:>18.2%} {s_mejor / 50:>16.2%}")

    # Ejemplo minimo donde queda atrapado: 4 instancias piden {c, d} y 6 piden {a, b}.
    print("\n--- 4) Ejemplo de trampa (2 categorias, 10 instancias) ---")
    mini = {"A": ["A1", "A2"], "B": ["B1", "B2"]}
    t = Simulador(mini, n=10)
    t.cubre = {(0, 0): frozenset({"c"}), (0, 1): frozenset({"a"}),
               (1, 0): frozenset({"d"}), (1, 1): frozenset({"b"})}
    t.exige = [frozenset({"c", "d"})] * 4 + [frozenset({"a", "b"})] * 6
    for cfg in [(0, 0), (1, 0), (0, 1), (1, 1)]:
        print(f"  Config {cfg}: precision real = {t.precision_real(cfg):.0%}")
    fin, _ = coordinate_search(t, mini, (0, 0), n0=10)
    print("  Desde (0, 0) termina en:", fin, f"con {t.precision_real(fin):.0%}")
    print(f"  Pero la mejor es (1, 1) con {t.precision_real((1, 1)):.0%}: quedo ATRAPADO.")
    assert fin == (0, 0)
