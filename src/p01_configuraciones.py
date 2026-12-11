# p01_configuraciones.py
# Las categorias del prompt, sus opciones y la generacion de todas las configuraciones.

from itertools import product
from math import prod

# categoria -> lista de opciones (los textos son inventados; lo que importa es cuantas hay)
CATEGORIAS = {
    "Rol":          ["Experto", "Profesor", "Asistente"],
    "Estrategia":   ["Paso a paso", "Con ejemplos", "Resumen primero", "Pros y contras"],
    "Formato":      ["Lista", "Tabla", "Parrafo"],
    "Verificacion": ["Revisar al final", "Sin revision"],
    "Recordatorio": ["Repetir reglas", "Sin recordatorio"],
}


def tamano_C(categorias):
    """|C|: producto del numero de opciones de cada categoria."""
    return prod(len(opciones) for opciones in categorias.values())


def generar_configuraciones(categorias):
    """Lista de todas las configuraciones. Cada una es una tupla con el indice de la
    opcion elegida en cada categoria, por ejemplo (0, 2, 1, 0, 1)."""
    rangos = [range(len(opciones)) for opciones in categorias.values()]
    return list(product(*rangos))


def describir(config, categorias):
    """Pasa una configuracion de indices a texto legible."""
    partes = []
    for (nombre, opciones), indice in zip(categorias.items(), config):
        partes.append(f"{nombre}={opciones[indice]}")
    return ", ".join(partes)


if __name__ == "__main__":
    configs = generar_configuraciones(CATEGORIAS)

    print("Categorias y numero de opciones:")
    for nombre, opciones in CATEGORIAS.items():
        print(f"  {nombre}: {len(opciones)}")

    print("\n|C| calculado multiplicando     =", tamano_C(CATEGORIAS))
    print("|C| contando la lista generada =", len(configs))

    print("\nPrimera configuracion:", configs[0], "->", describir(configs[0], CATEGORIAS))
    print("Ultima configuracion :", configs[-1], "->", describir(configs[-1], CATEGORIAS))

    assert len(configs) == tamano_C(CATEGORIAS)
    assert len(set(configs)) == len(configs)
    print("\nComprobaciones OK")
