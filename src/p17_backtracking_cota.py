# p17_backtracking_cota.py
# Backtracking con cota optimista en los nodos internos (algoritmo exacto, "caja blanca").
#
# p04 solo poda dentro de las hojas. Aqui ademas se descartan ramas completas antes de
# consultar nada: en un nodo interno se calcula cuantas instancias podria satisfacer, como
# maximo, cualquier configuracion que empiece con las opciones ya elegidas:
#   potencial = reglas que cubren las opciones elegidas
#               + reglas que cubre cualquier opcion de las categorias que faltan
#   cota      = instancias cuyas reglas estan todas dentro de potencial
# Si la cota no supera a la mejor configuracion conocida, se descarta la rama sin gastar
# consultas.
#
# Para calcular la cota hay que conocer sim.cubre y sim.exige, algo que un oraculo real
# (que solo responde 1 o 0 por consulta) no permite. Por eso este algoritmo es de caja
# blanca; p04, que solo usa consultas, es el exacto de caja negra.

from p01_configuraciones import CATEGORIAS, generar_configuraciones, tamano_C, describir
from p04_backtracking import backtracking, evaluar_hoja
from p07_verificar_halving import categorias_con
from p11_simulador_datos import SimuladorDatos


def reglas_de_las_casillas_restantes(sim, nivel, opciones_por_nivel):
    """Union de las reglas que cubre cualquier opcion de las categorias nivel, nivel+1, ..."""
    union = set()
    for cat in range(nivel, len(opciones_por_nivel)):
        for op in range(opciones_por_nivel[cat]):
            union |= sim.cubre[(cat, op)]
    return union


def cota_nodo(sim, nivel, prefijo, restantes):
    """Cota superior de las instancias que puede satisfacer una configuracion que empiece
    con prefijo. No gasta consultas."""
    potencial = set(restantes[nivel])
    for cat, op in enumerate(prefijo):
        potencial |= sim.cubre[(cat, op)]
    return sum(1 for reglas in sim.exige if reglas <= potencial)


def aciertos_en_todas(sim, config):
    """Cuantas de las n instancias pasa la config. Gasta n consultas."""
    return sum(sim.consultar(config, i) for i in range(sim.n))


def explorar_con_cota(sim, nivel, prefijo, opciones_por_nivel, restantes, estado, regla=0):
    estado["nodos"] += 1

    if nivel == len(opciones_por_nivel):                   # hoja
        estado["hojas"] += 1
        config = tuple(prefijo)
        aciertos, usadas = evaluar_hoja(sim, config, estado["mejor_aciertos"])
        if usadas < sim.n:
            estado["podadas"] += 1
        if aciertos > estado["mejor_aciertos"]:
            estado["mejor_aciertos"] = aciertos
            estado["mejor_config"] = config
        return

    # Que opciones de esta categoria se van a probar
    opciones = list(range(opciones_por_nivel[nivel]))
    if nivel == 0 and estado["grupo"] is not None:         # regla 3: solo los indices de este grupo
        opciones = estado["grupo"]
    if regla == 2:                                         # regla 2: solo las dos de mejor cota
        con_cota = [(cota_nodo(sim, nivel + 1, prefijo + [op], restantes), op) for op in opciones]
        con_cota.sort(key=lambda par: (-par[0], par[1]))   # mayor cota primero; empate: indice menor
        opciones = [op for cota, op in con_cota[:2]]

    for opcion in opciones:
        prefijo.append(opcion)
        if cota_nodo(sim, nivel + 1, prefijo, restantes) <= estado["mejor_aciertos"]:
            estado["ramas_podadas"] += 1
        else:
            explorar_con_cota(sim, nivel + 1, prefijo, opciones_por_nivel, restantes, estado, regla)
        prefijo.pop()


def backtracking_con_cota(sim, categorias, regla=0):
    """Devuelve un diccionario con mejor_config, mejor_aciertos, nodos, hojas, podadas
    (hojas podadas por instancia) y ramas_podadas (ramas descartadas por la cota).
    regla = 0: el algoritmo original (exacto).
    regla = 1: sobre la mejor configuracion, se prueba cambiar una ranura mientras suba la precision.
    regla = 2: en cada categoria se siguen solo las dos opciones de mejor cota.
    regla = 3: los indices de la primera categoria se parten en dos grupos y se corre en cada uno."""
    opciones_por_nivel = [len(opciones) for opciones in categorias.values()]
    restantes = [reglas_de_las_casillas_restantes(sim, nivel, opciones_por_nivel)
                 for nivel in range(len(opciones_por_nivel) + 1)]

    def estado_nuevo(grupo=None):
        return {"mejor_config": None, "mejor_aciertos": -1, "nodos": 0, "hojas": 0,
                "podadas": 0, "ramas_podadas": 0, "grupo": grupo}

    if regla == 3:
        k = opciones_por_nivel[0]
        grupos = [list(range(k // 2)), list(range(k // 2, k))]       # por ejemplo [0] y [1, 2]
        estado = None
        for grupo in grupos:
            parcial = estado_nuevo(grupo)
            explorar_con_cota(sim, 0, [], opciones_por_nivel, restantes, parcial, regla)
            if estado is None or parcial["mejor_aciertos"] > estado["mejor_aciertos"]:
                estado = parcial
    else:
        estado = estado_nuevo()
        explorar_con_cota(sim, 0, [], opciones_por_nivel, restantes, estado, regla)

    # Regla 1: se prueba cambiar el indice de UNA ranura (la temperatura es una ranura mas).
    if regla == 1:
        ganador = estado["mejor_config"]
        mejores = aciertos_en_todas(sim, ganador)
        hubo_mejora = True
        while hubo_mejora:
            hubo_mejora = False
            for pos, k in enumerate(opciones_por_nivel):
                for op in range(k):
                    if op == ganador[pos]:
                        continue
                    vecino = ganador[:pos] + (op,) + ganador[pos + 1:]
                    aciertos_vecino = aciertos_en_todas(sim, vecino)
                    if aciertos_vecino > mejores:
                        ganador, mejores = vecino, aciertos_vecino
                        hubo_mejora = True
                        break
                if hubo_mejora:
                    break
        estado["mejor_config"], estado["mejor_aciertos"] = ganador, mejores
    return estado


if __name__ == "__main__":
    C = tamano_C(CATEGORIAS)
    configs = generar_configuraciones(CATEGORIAS)

    sim = SimuladorDatos(CATEGORIAS)
    n = sim.n
    sim.reiniciar_contador()
    r4 = backtracking(sim, CATEGORIAS)
    q4 = sim.consultas
    sim.reiniciar_contador()
    r17 = backtracking_con_cota(sim, CATEGORIAS)
    q17 = sim.consultas

    print(f"=== 1) Un mundo (semilla 2026): |C| = {C}, n = {n}, peor caso |C|*n = {C * n:,} ===")
    print(f"{'algoritmo':<34} {'consultas':>10} {'hojas vistas':>13} {'ramas podadas':>14}")
    print(f"{'p04 (solo poda en hojas)':<34} {q4:>10,} {r4['hojas']:>13} {'-':>14}")
    print(f"{'p17 (cota en nodos)':<34} {q17:>10,} {r17['hojas']:>13} {r17['ramas_podadas']:>14}")
    print(f"Mejor configuracion: {describir(r17['mejor_config'], CATEGORIAS)}  ({r17['mejor_aciertos']} de {n})")
    assert r17["mejor_config"] == r4["mejor_config"] and r17["mejor_aciertos"] == r4["mejor_aciertos"]
    assert q17 <= q4
    print("Mismo ganador que p04: OK (sigue siendo exacto)")

    print(f"\n=== 2) 60 mundos al azar (|C| = 144, n = {n}): exactitud y ahorro ===")
    consultas4, consultas17 = [], []
    for semilla in range(60):
        sim = SimuladorDatos(CATEGORIAS, semilla=semilla)
        sim.reiniciar_contador()
        a = backtracking(sim, CATEGORIAS)
        consultas4.append(sim.consultas)
        sim.reiniciar_contador()
        b = backtracking_con_cota(sim, CATEGORIAS)
        consultas17.append(sim.consultas)
        assert a["mejor_config"] == b["mejor_config"] and a["mejor_aciertos"] == b["mejor_aciertos"]
        if semilla < 5:
            assert b["mejor_config"] == max(configs, key=sim.precision_real)
    media4 = sum(consultas4) / 60
    media17 = sum(consultas17) / 60
    print(f"Consultas, media de 60 mundos:  p04 = {media4:,.0f}   p17 = {media17:,.0f}")
    print(f"Ahorro de p17 frente a p04: {1 - media17 / media4:.1%}   "
          f"(frente al peor caso {C * n:,}: {1 - media17 / (C * n):.1%})")
    print("En los 60 mundos el ganador fue identico al de p04: OK")

    cats = categorias_con([4, 4, 4, 5, 12])
    C2 = tamano_C(cats)
    print(f"\n=== 3) 10 mundos al azar con |C| = {C2:,} (n = {n}) ===")
    q4s, q17s = [], []
    for semilla in range(10):
        sim = SimuladorDatos(cats, semilla=semilla)
        sim.reiniciar_contador()
        a = backtracking(sim, cats)
        q4s.append(sim.consultas)
        sim.reiniciar_contador()
        b = backtracking_con_cota(sim, cats)
        q17s.append(sim.consultas)
        assert a["mejor_config"] == b["mejor_config"] and a["mejor_aciertos"] == b["mejor_aciertos"]
    print(f"Consultas, media de 10 mundos:  p04 = {sum(q4s) / 10:,.0f}   p17 = {sum(q17s) / 10:,.0f}")
    print(f"Ahorro de p17 frente a p04: {1 - sum(q17s) / sum(q4s):.1%}")
    print("\nComprobaciones OK")
