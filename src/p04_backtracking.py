# p04_backtracking.py
# Backtracking con poda por cota superior (algoritmo exacto).
#
# El arbol tiene un piso por categoria y las hojas son las |C| configuraciones.
# En cada hoja se consulta instancia por instancia y se abandona la configuracion en
# cuanto es imposible que supere a la mejor encontrada hasta ese momento.

import time

from p01_configuraciones import CATEGORIAS, generar_configuraciones, tamano_C, describir
from p02_simulador import Simulador
from p03_fuerza_bruta import fuerza_bruta


def evaluar_hoja(sim, config, mejor_aciertos):
    """Consulta config instancia por instancia, con poda.
    Despues de cada consulta la cota optimista es aciertos + instancias que faltan;
    si esa cota no supera a mejor_aciertos se deja de consultar.
    Devuelve (aciertos, consultas_usadas); usadas < n significa que se podo."""
    aciertos = 0
    for i in range(sim.n):
        aciertos += sim.consultar(config, i)
        faltan = sim.n - (i + 1)
        if aciertos + faltan <= mejor_aciertos:
            return aciertos, i + 1
    return aciertos, sim.n


def explorar(sim, nivel, prefijo, opciones_por_nivel, estado):
    estado["nodos"] += 1

    if nivel == len(opciones_por_nivel):       # hoja: configuracion completa
        estado["hojas"] += 1
        config = tuple(prefijo)
        aciertos, usadas = evaluar_hoja(sim, config, estado["mejor_aciertos"])
        if usadas < sim.n:
            estado["podadas"] += 1
        if aciertos > estado["mejor_aciertos"]:    # una hoja podada nunca entra aqui
            estado["mejor_aciertos"] = aciertos
            estado["mejor_config"] = config
        return

    for opcion in range(opciones_por_nivel[nivel]):
        prefijo.append(opcion)
        explorar(sim, nivel + 1, prefijo, opciones_por_nivel, estado)
        prefijo.pop()


def backtracking(sim, categorias):
    """Devuelve un diccionario con mejor_config, mejor_aciertos, nodos, hojas y podadas."""
    opciones_por_nivel = [len(opciones) for opciones in categorias.values()]
    estado = {"mejor_config": None, "mejor_aciertos": -1,
              "nodos": 0, "hojas": 0, "podadas": 0}
    explorar(sim, 0, [], opciones_por_nivel, estado)
    return estado


def evaluar_en_orden(sim, lista_de_configs):
    """Evalua las configuraciones en el orden dado, con la misma poda de las hojas."""
    mejor_aciertos = -1
    for config in lista_de_configs:
        aciertos, usadas = evaluar_hoja(sim, config, mejor_aciertos)
        if aciertos > mejor_aciertos:
            mejor_aciertos = aciertos
    return mejor_aciertos


if __name__ == "__main__":
    sim = Simulador(CATEGORIAS)
    configs = generar_configuraciones(CATEGORIAS)
    C = tamano_C(CATEGORIAS)
    n = sim.n

    sim.reiniciar_contador()
    inicio = time.perf_counter()
    r = backtracking(sim, CATEGORIAS)
    segundos = time.perf_counter() - inicio
    consultas_bt = sim.consultas

    print("--- 1) Backtracking con poda ---")
    print("Mejor configuracion:", r["mejor_config"])
    print("   en texto:", describir(r["mejor_config"], CATEGORIAS))
    print(f"Aciertos: {r['mejor_aciertos']} de {n}  ->  precision = {r['mejor_aciertos'] / n:.2%}")
    print("Nodos visitados del arbol:", r["nodos"])
    print("Hojas alcanzadas         :", r["hojas"], "(de", C, ")")
    print("Hojas podadas            :", r["podadas"])
    print("Consultas gastadas       :", consultas_bt)
    print("Peor caso |C| * n        :", C * n)
    print(f"Ahorro frente al peor caso: {1 - consultas_bt / (C * n):.1%}")
    print(f"Tiempo real              : {segundos:.4f} segundos")

    sim.reiniciar_contador()
    mejor_fb, aciertos_fb = fuerza_bruta(sim, configs)
    assert r["mejor_config"] == mejor_fb and r["mejor_aciertos"] == aciertos_fb
    assert r["mejor_config"] == max(configs, key=sim.precision_real)
    print("\n--- 2) Comparacion ---")
    print("Mismo ganador que la fuerza bruta y que la verdad: OK")
    print("Consultas fuerza bruta:", sim.consultas, "| backtracking:", consultas_bt)

    # Para este experimento se ordena con la verdad (precision_real), no es parte del algoritmo.
    orden_mejor = sorted(configs, key=sim.precision_real, reverse=True)
    orden_peor = sorted(configs, key=sim.precision_real)

    sim.reiniciar_contador()
    evaluar_en_orden(sim, orden_mejor)
    consultas_mejor = sim.consultas

    sim.reiniciar_contador()
    evaluar_en_orden(sim, orden_peor)
    consultas_peor = sim.consultas

    print("\n--- 3) Cuanto cambia segun el ORDEN en que se exploran ---")
    print(f"Mejor orden (la mejor primero): {consultas_mejor:>6} consultas")
    print(f"Orden del arbol (el normal)   : {consultas_bt:>6} consultas")
    print(f"Peor orden (la peor primero)  : {consultas_peor:>6} consultas")
    print(f"Peor caso teorico |C| * n     : {C * n:>6} consultas")
