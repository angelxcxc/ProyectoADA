# p02_simulador.py
# Simulador del chatbot (mundo sintetico del proyecto original).
#
# Modelo: existen num_reglas reglas. Cada instancia exige un conjunto de reglas y cada
# opcion de cada categoria cubre un conjunto de reglas. Una configuracion pasa una
# instancia si las reglas que cubren sus opciones incluyen todas las que la instancia
# exige. Cada vez que se prueba una configuracion con una instancia se gasta 1 consulta.

import random

from p01_configuraciones import CATEGORIAS, generar_configuraciones, describir


class Simulador:
    def __init__(self, categorias, n=150, num_reglas=14, semilla=2026):
        self.categorias = categorias
        self.n = n
        self.num_reglas = num_reglas
        self.consultas = 0

        azar = random.Random(semilla)          # misma semilla = mismo mundo
        todas_las_reglas = list(range(num_reglas))

        # cubre[(categoria, opcion)] = reglas que cubre esa opcion
        self.cubre = {}
        for pos_cat, (nombre, opciones) in enumerate(categorias.items()):
            for pos_op in range(len(opciones)):
                cuantas = azar.randint(2, 4)
                self.cubre[(pos_cat, pos_op)] = frozenset(azar.sample(todas_las_reglas, cuantas))

        # exige[i] = reglas que exige la instancia i
        self.exige = []
        for i in range(n):
            cuantas = azar.randint(2, 4)
            self.exige.append(frozenset(azar.sample(todas_las_reglas, cuantas)))

    def reglas_cubiertas(self, config):
        cubiertas = set()
        for pos_cat, pos_op in enumerate(config):
            cubiertas |= self.cubre[(pos_cat, pos_op)]
        return cubiertas

    def consultar(self, config, i):
        """Prueba config con la instancia i: devuelve 1 si pasa y 0 si no. Cuesta 1 consulta."""
        self.consultas += 1
        return 1 if self.exige[i] <= self.reglas_cubiertas(config) else 0

    def precision_real(self, config):
        """Fraccion de las n instancias que pasa la configuracion. No gasta consultas:
        sirve para verificar resultados, los algoritmos no deben usarla para decidir."""
        cubiertas = self.reglas_cubiertas(config)
        pasan = sum(1 for reglas in self.exige if reglas <= cubiertas)
        return pasan / self.n

    def reiniciar_contador(self):
        self.consultas = 0


if __name__ == "__main__":
    sim = Simulador(CATEGORIAS)
    configs = generar_configuraciones(CATEGORIAS)

    print("Instancias (clientes):", sim.n, "| Reglas posibles:", sim.num_reglas)
    print("Reglas que exige la instancia 0       :", sorted(sim.exige[0]))
    print("Reglas que cubre Rol, opcion 0         :", sorted(sim.cubre[(0, 0)]))

    print("\n--- 1) Consultas ---")
    c = configs[0]
    print("Configuracion", c, "cubre las reglas:", sorted(sim.reglas_cubiertas(c)))
    resultados = [sim.consultar(c, i) for i in range(10)]
    print("Resultado con las instancias 0 a 9:", resultados)
    print("Consultas gastadas hasta ahora    :", sim.consultas)

    print("\n--- 2) La verdad, calculada sin gastar consultas ---")
    precisiones = [sim.precision_real(c) for c in configs]
    mejor = max(configs, key=sim.precision_real)
    peor = min(configs, key=sim.precision_real)
    precisiones_ordenadas = sorted(precisiones)
    print(f"Peor configuracion   : {sim.precision_real(peor):.2%}")
    print(f"Mediana              : {precisiones_ordenadas[len(configs) // 2]:.2%}")
    print(f"Mejor configuracion  : {sim.precision_real(mejor):.2%}  <- {mejor}")
    print("   en texto:", describir(mejor, CATEGORIAS))
    print("Consultas gastadas hasta ahora:", sim.consultas, "(no cambio: la verdad es gratis)")
    assert sim.consultas == 10

    print("\n--- 3) Estimar la mejor configuracion con m consultas ---")
    sim.reiniciar_contador()
    for m in (3, 10, 30, 150):
        pasan = sum(sim.consultar(mejor, i) for i in range(m))
        print(f"  m = {m:>3} consultas -> estimacion = {pasan / m:.2%}")
    print(f"  Verdad (150 consultas = todas las instancias) = {sim.precision_real(mejor):.2%}")
    print("Consultas gastadas en este punto:", sim.consultas)

    otro = Simulador(CATEGORIAS)
    distinto = Simulador(CATEGORIAS, semilla=7)
    assert otro.exige == sim.exige
    assert distinto.exige != sim.exige
    print("\nComprobaciones OK (misma semilla = mismo mundo)")
