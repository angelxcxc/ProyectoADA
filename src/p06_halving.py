# p06_halving.py
# Successive Halving (heuristica).
# Ronda 0: todas las configuraciones se prueban con n0 instancias. En cada ronda se
# descarta la mitad peor y se duplican las instancias. Termina cuando queda una.
# Es barato pero no exacto: con pocas instancias puede descartar una buena.

from math import log2, ceil

from p01_configuraciones import CATEGORIAS, generar_configuraciones, tamano_C, describir
from p02_simulador import Simulador


def successive_halving(sim, configs, n0=2):
    """Devuelve (ganador, historial). El historial tiene una fila por ronda."""
    candidatos = list(configs)
    n_r = n0
    ronda = 0
    historial = []

    while len(candidatos) > 1:
        usadas = min(n_r, sim.n)               # nunca mas de n instancias
        consultas_antes = sim.consultas

        puntajes = []
        for config in candidatos:
            aciertos = 0
            for i in range(usadas):
                aciertos += sim.consultar(config, i)
            puntajes.append((aciertos, config))

        # sort es estable: en empate queda primero la que iba primero
        puntajes.sort(key=lambda par: par[0], reverse=True)

        historial.append({
            "ronda": ronda,
            "candidatos": len(candidatos),
            "n_r": usadas,
            "consultas": sim.consultas - consultas_antes,
        })

        mitad = (len(candidatos) + 1) // 2     # si es impar, se redondea hacia arriba
        candidatos = [config for aciertos, config in puntajes[:mitad]]

        n_r = n_r * 2
        ronda += 1

    return candidatos[0], historial


if __name__ == "__main__":
    configs = generar_configuraciones(CATEGORIAS)
    C = tamano_C(CATEGORIAS)

    sim = Simulador(CATEGORIAS)
    sim.reiniciar_contador()
    ganador, historial = successive_halving(sim, configs, n0=2)

    print("--- 1) Successive Halving (n0 = 2) ---")
    print(f"{'ronda':>5} {'candidatos':>11} {'n_r':>5} {'consultas':>10}")
    for fila in historial:
        print(f"{fila['ronda']:>5} {fila['candidatos']:>11} {fila['n_r']:>5} {fila['consultas']:>10}")
    print("Total de consultas:", sim.consultas)
    print("Ganador:", ganador)
    print("   en texto:", describir(ganador, CATEGORIAS))

    ranking = sorted(configs, key=sim.precision_real, reverse=True)   # solo para comparar
    print(f"Precision REAL del ganador   : {sim.precision_real(ganador):.2%}")
    print(f"Precision REAL de la mejor   : {sim.precision_real(ranking[0]):.2%}")
    print("Puesto real del ganador      :", ranking.index(ganador) + 1, "de", C)
    B = 4320
    print(f"Cabe en el presupuesto B = {B}? ", "SI" if sim.consultas <= B else "NO")

    # Con |C| potencia de 2 la formula |C| * n0 * log2(|C|) sale exacta.
    cats128 = {
        "A": ["a1", "a2", "a3", "a4"],
        "B": ["b1", "b2", "b3", "b4"],
        "C": ["c1", "c2", "c3", "c4"],
        "D": ["d1", "d2"],
    }
    sim128 = Simulador(cats128)
    configs128 = generar_configuraciones(cats128)
    sim128.reiniciar_contador()
    successive_halving(sim128, configs128, n0=2)
    C128 = tamano_C(cats128)
    formula = C128 * 2 * int(log2(C128))
    print("\n--- 2) Con |C| = 128 (potencia de 2) ---")
    print("Consultas medidas              :", sim128.consultas)
    print("Formula |C| * n0 * log2(|C|)   :", formula)
    assert sim128.consultas == formula

    print("\nSi |C| = 144 (no es potencia de 2) y hay tope n_r <= n:")
    print("   |C| * n0 * log2(|C|)          =", round(C * 2 * log2(C), 1))
    print("   |C| * n0 * techo(log2(|C|))   =", C * 2 * ceil(log2(C)))
    print("   consultas realmente medidas   =", sim.consultas)

    print("\n--- 3) Calidad en 50 mundos distintos (semillas 0 a 49) ---")
    print(f"{'n0':>4} {'consultas':>10} {'acierta la mejor':>17} {'precision hallada':>18} {'precision mejor':>16}")
    for n0 in (2, 4, 8):
        aciertos_exactos = 0
        suma_hallada = 0.0
        suma_mejor = 0.0
        suma_consultas = 0
        for semilla in range(50):
            s = Simulador(CATEGORIAS, semilla=semilla)
            g, _ = successive_halving(s, configs, n0)
            mejor_real = max(configs, key=s.precision_real)
            suma_consultas += s.consultas
            suma_hallada += s.precision_real(g)
            suma_mejor += s.precision_real(mejor_real)
            if s.precision_real(g) == s.precision_real(mejor_real):
                aciertos_exactos += 1
        print(f"{n0:>4} {suma_consultas / 50:>10.0f} {aciertos_exactos / 50:>16.0%} "
              f"{suma_hallada / 50:>18.2%} {suma_mejor / 50:>16.2%}")
