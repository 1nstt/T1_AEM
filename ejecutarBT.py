import time
import os
from clases.modelo import ProblemaALP
from clases.algoritmo_backtracking import backtracking_cronologico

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
        print(f"Ejecutando Backtracking: {archivo}")
        print("========================================")

        prob = ProblemaALP(ruta)

        start_time = time.time()

        resultado, metricas = backtracking_cronologico(
            prob,
            tiempo_limite_seg=120,
            nombre_caso=nombre_caso,
            num_pistas=num_pistas
        )

        end_time = time.time()

        if resultado["plan"]:
            duracion = end_time - start_time

            print("\n----------------------------------------")
            print("RESUMEN FINAL (Best-so-far)")
            print(f"Mejor Costo: {resultado['costo']}")
            print(f"Tiempo total activo: {duracion:.2f} segundos")
            print("----------------------------------------")

            print("\nMETRICAS DE BUSQUEDA")
            print("----------------------------------------")
            print(f"Nodos explorados: {metricas['nodos_explorados']}")
            print(f"Soluciones factibles: {metricas['soluciones_factibles']}")
            print(f"es_factible = True: {metricas['factible_true']}")
            print(f"es_factible = False: {metricas['factible_false']}")
            print("----------------------------------------")

            for i, pista in enumerate(resultado["plan"]):
                pista.sort(key=lambda x: x[1])
                print(f"\nPista {i+1}:")
                for avion, tiempo in pista:
                    print(f"  [T={tiempo:4}] Avion {avion.id} (Pref={avion.p})")
        else:
            print("\nNo se encontró solución factible.")

if __name__ == "__main__":
    run()