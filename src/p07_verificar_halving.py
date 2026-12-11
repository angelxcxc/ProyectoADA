# p07_verificar_halving.py
# Comprueba con numeros la deduccion de T(n) de Successive Halving.
# Tambien ofrece categorias_con y costo_formula, que usan otros programas.

from math import ceil, log2

from p01_configuraciones import generar_configuraciones, tamano_C
from p02_simulador import Simulador
from p06_halving import successive_halving


def categorias_con(opciones):
    """Diccionario de categorias con la cantidad de opciones indicada para cada una."""
    return {f"Cat{j + 1}": [f"op{x + 1}" for x in range(k)] for j, k in enumerate(opciones)}


def costo_formula(C, n0, n):
    """Suma exacta de T(n): en la ronda r hay ceil(C / 2^r) candidatas y cada una usa
    min(n0 * 2^r, n) instancias. Devuelve (costo, numero_de_rondas)."""
    rondas = ceil(log2(C))
    total = 0
    for r in range(rondas):
        candidatas = ceil(C / 2 ** r)
        instancias = min(n0 * 2 ** r, n)
        total += candidatas * instancias
    return total, rondas


if __name__ == "__main__":
    n0 = 2
    print(f"{'|C|':>6} {'rondas':>7} {'medidas':>8} {'suma exacta':>12} {'cota |C|*n0*(R+2)':>18}")
    for opciones in ([3, 4, 3, 2, 2], [2, 2, 2, 2, 2], [4, 4, 4, 2],
                     [5, 4, 3, 2, 2], [3, 3, 3, 3, 3], [4, 4, 4, 4, 4]):
        cats = categorias_con(opciones)
        configs = generar_configuraciones(cats)
        C = tamano_C(cats)
        sim = Simulador(cats)
        sim.reiniciar_contador()
        successive_halving(sim, configs, n0)

        exacta, R = costo_formula(C, n0, sim.n)
        cota = C * n0 * (R + 2)
        print(f"{C:>6} {R:>7} {sim.consultas:>8} {exacta:>12} {cota:>18}")
        assert sim.consultas == exacta
        assert sim.consultas <= cota
    print("\nComprobaciones OK")

    # El caso que pide el enunciado: |C| = 3840 y n0 = 2.
    # Sin tope de n (n >= n0 * 2^(R-1) = 4096) cada ronda usa exactamente n0 * 2^r instancias.
    print("\n--- Caso del enunciado: |C| = 3840, n0 = 2 ---")
    cats = categorias_con([4, 4, 4, 5, 12])
    configs = generar_configuraciones(cats)
    C = tamano_C(cats)
    R = ceil(log2(C))
    print(f"|C| * n0 * log2(|C|)       = {C * n0 * log2(C):,.1f}   (el enunciado da 91,444: su parte entera)")
    print(f"|C| * n0 * ceil(log2(|C|)) = {C * n0 * R:,}   ({R} rondas completas, sin redondear los candidatos)")
    print(f"\n{'n':>6} {'medidas':>9} {'suma exacta':>12}   nota")
    for n, nota in ((100, "n real de las instancias del repositorio"),
                    (150, "n del enunciado: las rondas altas topan en n"),
                    (4096, "sin tope: cada ronda usa n0 * 2^r instancias")):
        sim = Simulador(cats, n=n)
        sim.reiniciar_contador()
        successive_halving(sim, configs, n0)
        exacta, _ = costo_formula(C, n0, n)
        print(f"{n:>6} {sim.consultas:>9,} {exacta:>12,}   {nota}")
        assert sim.consultas == exacta
    print("\nSin tope de n la suma exacta es 93,696 = 92,160 + 3 * 512: en las rondas 9, 10 y 11")
    print("los candidatos 7.5, 3.75 y 1.875 se redondean hacia arriba (8, 4 y 2).")
    print("Comprobaciones OK")
