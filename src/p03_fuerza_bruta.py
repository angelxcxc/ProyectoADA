# p03_fuerza_bruta.py
# Fuerza bruta: prueba todas las configuraciones con todas las instancias.
# Es la referencia exacta: costo |C| * n consultas.

import time

from p01_configuraciones import CATEGORIAS, generar_configuraciones, tamano_C, describir
from p02_simulador import Simulador


def fuerza_bruta(sim, configs, n_usadas=None):
    """Prueba cada configuracion con las primeras n_usadas instancias (todas por defecto).
    Devuelve (mejor_config, aciertos). En empate se queda con la primera."""
    if n_usadas is None:
        n_usadas = sim.n

    mejor_config = None
    mejor_aciertos = -1
    for config in configs:
        aciertos = 0
        for i in range(n_usadas):
            aciertos += sim.consultar(config, i)
        if aciertos > mejor_aciertos:
            mejor_aciertos = aciertos
            mejor_config = config
    return mejor_config, mejor_aciertos


if __name__ == "__main__":
    sim = Simulador(CATEGORIAS)
    configs = generar_configuraciones(CATEGORIAS)
    C = tamano_C(CATEGORIAS)

    sim.reiniciar_contador()
    inicio = time.perf_counter()
    mejor, aciertos = fuerza_bruta(sim, configs)
    segundos = time.perf_counter() - inicio

    print("--- 1) Fuerza bruta con las 150 instancias ---")
    print("Mejor configuracion encontrada:", mejor)
    print("   en texto:", describir(mejor, CATEGORIAS))
    print(f"Aciertos: {aciertos} de {sim.n}  ->  precision = {aciertos / sim.n:.2%}")
    print("Consultas gastadas  :", sim.consultas)
    print("Formula |C| * n      :", C * sim.n)
    print(f"Tiempo real         : {segundos:.4f} segundos")
    assert sim.consultas == C * sim.n

    mejor_real = max(configs, key=sim.precision_real)
    assert mejor == mejor_real
    print("Comprobado: es la mejor configuracion REAL.")

    B = 4320                                   # presupuesto del enunciado para n = 150
    print("\n--- 2) Presupuesto ---")
    print(f"B = {B} consultas. La fuerza bruta necesita {sim.consultas}.")
    print(f"Necesita {sim.consultas / B:.1f} veces el presupuesto  ->  NO cabe.")

    print("\n--- 3) Fuerza bruta con n instancias crecientes ---")
    print(f"{'n':>5} {'consultas':>10} {'|C|*n':>8} {'segundos':>10}  {'mejor encontrada':<18} {'es la real?'}")
    for n_usadas in (25, 50, 100, 150):
        sim.reiniciar_contador()
        inicio = time.perf_counter()
        m, a = fuerza_bruta(sim, configs, n_usadas)
        seg = time.perf_counter() - inicio
        assert sim.consultas == C * n_usadas
        es_real = "SI" if m == mejor_real else "NO"
        print(f"{n_usadas:>5} {sim.consultas:>10} {C * n_usadas:>8} {seg:>10.4f}  {str(m):<18} {es_real}")
