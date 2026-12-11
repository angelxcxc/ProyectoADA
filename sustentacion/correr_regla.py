import sys, os, importlib
RAIZ = "/content/ProyectoADA"; REGLA = int(sys.argv[1])
sys.path.insert(0, RAIZ + "/src")
from p01_configuraciones import describir, generar_configuraciones
from p11_simulador_datos import SimuladorDatos
from p19_variante_temperatura import CATEGORIAS_TEMP
import p17_backtracking_cota
importlib.reload(p17_backtracking_cota)

regla = REGLA
sim = SimuladorDatos(CATEGORIAS_TEMP)
sim.reiniciar_contador()
if regla == 0:
    r = p17_backtracking_cota.backtracking_con_cota(sim, CATEGORIAS_TEMP)
else:
    r = p17_backtracking_cota.backtracking_con_cota(sim, CATEGORIAS_TEMP, regla=regla)

config = r["mejor_config"]
texto = (f"Integrante: Miguel Angel Gomez Lara | Variante 3: Backtracking con temperatura | regla {regla}\n"
         f"Configuracion devuelta : {config}   (el ultimo numero es la temperatura: 0=0.0, 1=0.3, 2=0.7)\n"
         f"En texto               : {describir(config, CATEGORIAS_TEMP)}\n"
         f"Precision sobre las {sim.n} instancias de busqueda: {sim.precision_real(config):.1%}\n"
         f"Consultas gastadas     : {sim.consultas}")
print(texto)
os.makedirs(RAIZ + "/sustentacion", exist_ok=True)
with open(RAIZ + f"/sustentacion/salida_regla{regla}.txt", "w", encoding="utf-8") as f:
    f.write(texto + "\n")
