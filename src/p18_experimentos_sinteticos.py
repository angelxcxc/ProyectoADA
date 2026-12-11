# p18_experimentos_sinteticos.py
# Tiempo real contra n con instancias sinteticas (el generador de p02), para observar el
# crecimiento en un rango amplio: n de 100 a 3200. Con las instancias reales (p13) n solo
# llega a 100. Se compara el tiempo medido con c * T(n) igual que en p13.
# Guarda fig7_tiempo_vs_n_sintetico.png en resultados/.

import os

from p01_configuraciones import CATEGORIAS
from p02_simulador import Simulador
from p13_experimentos_datos import experimento, graficar

if __name__ == "__main__":
    carpeta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "resultados")
    os.makedirs(carpeta, exist_ok=True)

    print("=== Crece n (instancias sinteticas), |C| = 144 fijo ===")
    tamanos_n = [100, 200, 400, 800, 1600, 3200]
    resultados = experimento("n", tamanos_n, lambda n: (CATEGORIAS, n),
                             ["Fuerza bruta", "Backtracking", "Successive Halving", "Coordinate Search"],
                             fabrica_sim=Simulador)
    graficar(resultados, tamanos_n, "n (número de instancias sintéticas)",
             "Tiempo real contra n, con |C| = 144 (instancias sintéticas)",
             os.path.join(carpeta, "fig7_tiempo_vs_n_sintetico.png"))

    print("\nListo. Se guardo la grafica: resultados/fig7_tiempo_vs_n_sintetico.png")
