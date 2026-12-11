# p10_reduccion.py
# Reduccion desde Cobertura Maxima (el problema es NP-dificil).
#
# Una instancia de Cobertura Maxima (N elementos, m subconjuntos, escoger k) se convierte
# en un mundo de prompts: cada elemento es una instancia que exige una sola regla, hay k
# categorias y en cada una la opcion j cubre exactamente las reglas del subconjunto j.
# Asi, instancias que pasa la configuracion = elementos cubiertos por la union.

import itertools
import random

from p01_configuraciones import tamano_C, generar_configuraciones
from p02_simulador import Simulador
from p03_fuerza_bruta import fuerza_bruta
from p08_coordenadas import coordinate_search


def cobertura_a_prompts(N, subconjuntos, k):
    """La reduccion. Recibe N elementos (0..N-1), una lista de m subconjuntos y k, y
    devuelve (categorias, mundo) con el mundo de prompts equivalente."""
    m = len(subconjuntos)
    categorias = {f"Casilla{c + 1}": [f"S{j + 1}" for j in range(m)] for c in range(k)}
    mundo = Simulador(categorias, n=N)
    mundo.num_reglas = N
    mundo.cubre = {(c, j): frozenset(subconjuntos[j]) for c in range(k) for j in range(m)}
    mundo.exige = [frozenset({e}) for e in range(N)]
    return categorias, mundo


def cobertura_maxima_clasica(subconjuntos, k):
    """Respuesta clasica: prueba todas las formas de escoger k subconjuntos distintos
    y devuelve cuantos elementos cubre la mejor."""
    mejor = 0
    for eleccion in itertools.combinations(range(len(subconjuntos)), k):
        union = set()
        for j in eleccion:
            union |= subconjuntos[j]
        mejor = max(mejor, len(union))
    return mejor


def aciertos_de(mundo, config):
    """Instancias que pasa la configuracion (con la verdad, sin gastar consultas)."""
    return round(mundo.precision_real(config) * mundo.n)


def instancia_al_azar(azar, N, m, k):
    """m subconjuntos no vacios al azar de los N elementos."""
    subs = []
    for _ in range(m):
        s = {e for e in range(N) if azar.random() < 0.4}
        if not s:
            s = {azar.randrange(N)}
        subs.append(s)
    return subs


if __name__ == "__main__":
    print("--- 1) Ejemplo: 6 elementos, 4 subconjuntos, k = 2 ---")
    N = 6
    subs = [{0, 1, 2}, {2, 3}, {3, 4, 5}, {0, 3}]
    k = 2
    categorias, mundo = cobertura_a_prompts(N, subs, k)
    for j, s in enumerate(subs):
        print(f"  S{j + 1} = {sorted(s)}")
    print(f"  Casillas: {list(categorias)}  (cada una con {len(subs)} opciones)")
    print(f"  Instancias: {N}  (la instancia e exige solo la regla e)")
    print(f"  |C| = {tamano_C(categorias)} configuraciones")
    print(f"{'config':>8} {'subconjuntos':>14} {'instancias que pasa':>20} {'elementos cubiertos':>20}")
    for config in generar_configuraciones(categorias):
        union = set()
        for j in config:
            union |= subs[j]
        pasa = aciertos_de(mundo, config)
        nombres = "+".join(f"S{j + 1}" for j in config)
        print(f"{str(config):>8} {nombres:>14} {pasa:>20} {len(union):>20}")
        assert pasa == len(union)
    clasico = cobertura_maxima_clasica(subs, k)
    mejor_config, mejor_aciertos = fuerza_bruta(mundo, generar_configuraciones(categorias))
    print(f"Optimo de Cobertura Maxima (clasico)   : {clasico} elementos")
    print(f"Optimo de prompts (fuerza bruta)       : {mejor_aciertos} instancias, config {mejor_config}")
    assert clasico == mejor_aciertos

    print("\n--- 2) 300 instancias al azar ---")
    azar = random.Random(8)
    for prueba in range(300):
        N = azar.randint(4, 9)
        m = azar.randint(3, 6)
        k = azar.randint(1, min(3, m))
        subs = instancia_al_azar(azar, N, m, k)
        categorias, mundo = cobertura_a_prompts(N, subs, k)
        configs = generar_configuraciones(categorias)
        for config in configs:
            union = set()
            for j in config:
                union |= subs[j]
            assert aciertos_de(mundo, config) == len(union)
        _, mejor = fuerza_bruta(mundo, configs)
        assert mejor == cobertura_maxima_clasica(subs, k)
    print("En las 300 instancias, el optimo de Cobertura Maxima y el de prompts coincidieron.")

    print("\n--- 3) La construccion es polinomial; |C| es exponencial ---")
    N, m = 50, 10
    subs = instancia_al_azar(random.Random(3), N, m, 1)
    print(f"{'k':>3} {'opciones a escribir (k*m)':>26} {'instancias a escribir':>22} {'|C| = m^k':>16}")
    for k in (1, 2, 3, 5, 8, 10):
        categorias, _ = cobertura_a_prompts(N, subs, k)
        opciones = sum(len(o) for o in categorias.values())
        print(f"{k:>3} {opciones:>26} {N:>22} {tamano_C(categorias):>16,}")

    print("\n--- 4) Coordinate Search sobre las instancias de la reduccion ---")
    azar = random.Random(4)
    peor = 1.0
    for prueba in range(200):
        N = azar.randint(8, 10)
        m = azar.randint(4, 6)
        k = azar.randint(2, 3)
        subs = instancia_al_azar(azar, N, m, k)
        categorias, mundo = cobertura_a_prompts(N, subs, k)
        optimo = cobertura_maxima_clasica(subs, k)
        for _ in range(5):                                  # 5 puntos de partida al azar
            ini = tuple(azar.randrange(m) for _ in range(k))
            fin, _ = coordinate_search(mundo, categorias, ini, n0=N, max_pasadas=100)
            peor = min(peor, aciertos_de(mundo, fin) / optimo)
    print(f"En 1000 corridas, la peor razon local/optimo fue {peor:.3f}")
    print("Los valores son identicos en los dos problemas, asi que la razon local/optimo es la misma.")
    print("La teoria (Fisher, Nemhauser y Wolsey 1978) garantiza que nunca baja de 0.500")
    assert peor >= 0.5
