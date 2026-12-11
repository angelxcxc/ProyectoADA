# p11_simulador_datos.py
# Mismo simulador, pero con las instancias reales de datos/datos_visibles.json.
#
# Las reglas son las restricciones reales de esas instancias (50 distintas). Lo que cubre
# cada opcion sigue siendo aleatorio con semilla, como en p02. La clase hereda de
# Simulador: consultar, precision_real y reiniciar_contador no cambian, asi que todos los
# algoritmos funcionan igual con este simulador.
#
# Para usar otro archivo de datos con el mismo formato (lista de objetos con "split" y "ids"),
# se agrega  --datos RUTA  al ejecutar cualquier programa, por ejemplo
#     python src\p13_experimentos_datos.py --datos C:\ruta\mis_datos.json
# (tambien sirve la variable de entorno DATOS_ADA).
# El numero de instancias y de reglas se toma del archivo.

import json
import os
import random
import sys

from p02_simulador import Simulador

def ruta_pedida():
    """Ruta escrita despues de --datos en la linea de comandos, o None si no se uso."""
    if "--datos" not in sys.argv:
        return None
    pos = sys.argv.index("--datos")
    if pos + 1 >= len(sys.argv):
        raise SystemExit("Falta la ruta del archivo despues de --datos")
    return os.path.abspath(sys.argv[pos + 1])


RUTA_DATOS = ruta_pedida() or os.environ.get("DATOS_ADA") or os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "datos", "datos_visibles.json")


def cargar_instancias(ruta=RUTA_DATOS):
    """Devuelve (reglas_distintas, instancias_busqueda, instancias_validacion).
    Cada instancia es la lista de restricciones que exige."""
    try:
        with open(ruta, encoding="utf-8") as archivo:
            datos = json.load(archivo)
        busqueda = [x["ids"] for x in datos if x["split"] == "busqueda"]
        validacion = [x["ids"] for x in datos if x["split"] == "validacion"]
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise SystemExit(f"No se pudo leer el archivo de datos {os.path.abspath(ruta)}: {error!r}\n"
                         'Debe ser una lista JSON de objetos con "split" ("busqueda" o "validacion") '
                         'e "ids" (lista de reglas).')
    if not busqueda or not validacion:
        raise SystemExit(f"El archivo {os.path.abspath(ruta)} necesita instancias de 'busqueda' y de "
                         f"'validacion' (hay {len(busqueda)} y {len(validacion)}).")
    reglas = sorted({r for ids in busqueda + validacion for r in ids})
    return reglas, busqueda, validacion


def tamano_busqueda(ruta=None):
    """Cuantas instancias de busqueda trae el archivo de datos: es el n de los experimentos."""
    return len(cargar_instancias(ruta or RUTA_DATOS)[1])


def tamanos_de_n(n_total):
    """Valores crecientes de n para medir: 10, 20, 40, 70, 100 y el total si es mayor."""
    return [t for t in (10, 20, 40, 70, 100) if t < n_total] + [n_total]


class SimuladorDatos(Simulador):
    """categorias: casillas y opciones; n: cuantas instancias usar (las primeras n del
    split; si no se indica, todas); split: 'busqueda' (100 instancias en el repositorio) o
    'validacion' (87); semilla: mismo numero, mismo mundo."""

    def __init__(self, categorias, n=None, split="busqueda", semilla=2026, ruta=RUTA_DATOS):
        if split not in ("busqueda", "validacion"):
            raise ValueError("split debe ser 'busqueda' o 'validacion'")
        reglas, busqueda, validacion = cargar_instancias(ruta)
        instancias = busqueda if split == "busqueda" else validacion
        if n is None:
            n = len(instancias)
        if not 1 <= n <= len(instancias):
            raise ValueError(f"n debe estar entre 1 y {len(instancias)} (instancias reales de {split})")

        R = len(reglas)
        numero = {nombre: k for k, nombre in enumerate(reglas)}

        self.categorias = categorias
        self.n = n
        self.split = split
        self.reglas = reglas
        self.num_reglas = R
        self.consultas = 0

        # Cada opcion cubre entre 7 y 14 de las 50 reglas, es decir del 14 % al 28 % (la misma
        # proporcion que 2 a 4 de 14 en p02). Con otra cantidad de reglas se mantiene la
        # proporcion. Se sortea antes de leer las instancias, asi el mundo de las opciones es el
        # mismo para busqueda y validacion.
        azar = random.Random(semilla)
        todas = list(range(R))
        minimo = max(1, round(R * 7 / 50))
        maximo = max(minimo, round(R * 14 / 50))
        self.cubre = {}
        for pos_cat, opciones in enumerate(categorias.values()):
            for pos_op in range(len(opciones)):
                cuantas = azar.randint(minimo, maximo)
                self.cubre[(pos_cat, pos_op)] = frozenset(azar.sample(todas, cuantas))

        self.exige = [frozenset(numero[r] for r in instancias[i]) for i in range(n)]


def par_busqueda_validacion(categorias, semilla=2026):
    """Devuelve (sim_busqueda, sim_validacion): el mismo mundo visto con las 100 instancias
    de busqueda (las que el algoritmo consulta) y con las 87 de validacion (que solo sirven
    al final para ver si la configuracion elegida funciona con instancias nuevas)."""
    _, busqueda, validacion = cargar_instancias()
    sim_b = SimuladorDatos(categorias, n=len(busqueda), split="busqueda", semilla=semilla)
    sim_v = SimuladorDatos(categorias, n=len(validacion), split="validacion", semilla=semilla)
    return sim_b, sim_v


if __name__ == "__main__":
    from p01_configuraciones import CATEGORIAS, generar_configuraciones, tamano_C

    reglas, busqueda, validacion = cargar_instancias()
    print("--- 1) Datos del repositorio ---")
    print("Instancias de busqueda   :", len(busqueda))
    print("Instancias de validacion :", len(validacion))
    print("Reglas (restricciones) distintas:", len(reglas))
    print("Reglas por instancia (busqueda): media",
          round(sum(len(x) for x in busqueda) / len(busqueda), 2))
    print("Instancia 0 de busqueda exige:", busqueda[0])

    sim_b, sim_v = par_busqueda_validacion(CATEGORIAS)
    configs = generar_configuraciones(CATEGORIAS)
    print("\n--- 2) El mundo simulado ---")
    print("Configuraciones |C| =", tamano_C(CATEGORIAS))

    precisiones = [sim_b.precision_real(c) for c in configs]
    techo = max(precisiones)
    mejor = configs[precisiones.index(techo)]
    print(f"Precision promedio de las {len(configs)} configuraciones: {sum(precisiones) / len(configs):.1%}")
    print(f"Precision de la peor : {min(precisiones):.1%}")
    print(f"Precision de la mejor (techo): {techo:.1%}   -> config {mejor}")
    print(f"Cuantas configuraciones alcanzan el techo: {precisiones.count(techo)}")
    print(f"Precision de la mejor en VALIDACION: {sim_v.precision_real(mejor):.1%}")

    print("\n--- 3) Consultas ---")
    sim_b.reiniciar_contador()
    c = configs[50]
    resultados = [sim_b.consultar(c, i) for i in range(10)]
    print("Configuracion", c, "con las instancias 0 a 9:", resultados)
    print("Consultas gastadas:", sim_b.consultas)
    assert sim_b.consultas == 10
    print("\nComprobaciones OK")
