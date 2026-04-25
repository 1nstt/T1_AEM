import time
import os
from clases.modelo import ProblemaALP
from clases.algoritmo_forwardchecking import forward_checking_real

def run():
    carpeta = "casos"
    num_pistas = 1   

    archivos = sorted([
        f for f in os.listdir(carpeta)
        if f.endswith(".txt")
    ])

    for archivo in archivos:
        ruta = os.path.join(carpeta, archivo)
        nombre_caso = archivo.replace(".txt", "")

        print("\n========================================")
        print(f"Ejecutando Forward Checking REAL: {archivo}")
        print("========================================")

        problema = ProblemaALP(ruta)

        start = time.time()

        resultado, metricas = forward_checking_real(
            problema,
            tiempo_limite_seg=120,
            nombre_caso=nombre_caso,
            num_pistas=num_pistas
        )

        end = time.time()

        print("----------------------------------------")
        print(f"Tiempo total: {end - start:.2f} segundos")

        if resultado["plan"]:
            print(f"Mejor costo: {resultado['costo']}")
            print(f"Nodos explorados: {metricas['nodos_explorados']}")
            print(f"Soluciones factibles: {metricas['soluciones_factibles']}")
            print(f"Podas FC: {metricas['podas_forward']}")
        else:
            print("No se encontró solución")

if __name__ == "__main__":
    run()