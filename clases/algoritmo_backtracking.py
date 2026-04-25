import time
import copy
import os
import matplotlib.pyplot as plt
from clases.modelo import ProblemaALP, Avion

def backtracking_cronologico(
    problema: ProblemaALP,
    tiempo_limite_seg=1200,
    nombre_caso="caso",
    num_pistas=3
):
    pistas = [[] for _ in range(num_pistas)]
    mejor_estado = {"costo": float('inf'), "plan": None}
    aviones = sorted(problema.aviones, key=lambda x: x.p)
    total_aviones = len(aviones)
    
    start_time = time.time()
    
    # CONTADORES
    nodos_explorados = 0
    soluciones_factibles = 0
    factible_true = 0
    factible_false = 0

    # REGISTROS
    tiempos_nodos = []
    nodos_registro = []

    tiempos_costos = []
    costos_registro = []

    tiempos_poda = []
    poda_registro = []

    nodos_por_nivel = [0] * (total_aviones + 1)

    nodos_costos = []
    costos_por_nodos = []

    def resolver(idx):
        nonlocal nodos_explorados, soluciones_factibles
        nonlocal factible_true, factible_false

        nodos_explorados += 1
        nodos_por_nivel[idx] += 1

        tiempo_actual = time.time() - start_time

        tiempos_nodos.append(tiempo_actual)
        nodos_registro.append(nodos_explorados)

        total_checks = factible_true + factible_false
        if total_checks > 0:
            tiempos_poda.append(tiempo_actual)
            poda_registro.append(factible_false / total_checks)

        if tiempo_actual > tiempo_limite_seg:
            raise TimeoutError

        # CASO BASE
        if idx == total_aviones:
            soluciones_factibles += 1

            costo_total = 0
            for pista in pistas:
                for av, t in pista:
                    costo_total += av.calcular_f_tk(t)
            
            if costo_total < mejor_estado["costo"]:
                mejor_estado["costo"] = costo_total
                mejor_estado["plan"] = copy.deepcopy(pistas)

                tiempos_costos.append(tiempo_actual)
                costos_registro.append(costo_total)

                nodos_costos.append(nodos_explorados)
                costos_por_nodos.append(costo_total)

                print(f"    Mejora hallada! Costo: {costo_total} (T={int(tiempo_actual)}s)")
            return

        avion_actual = aviones[idx]

        for p in range(num_pistas):
            for t in range(avion_actual.e, avion_actual.l + 1):
                
                if problema.es_factible(avion_actual, t, pistas[p]):
                    factible_true += 1

                    pistas[p].append((avion_actual, t))
                    resolver(idx + 1)
                    pistas[p].pop()
                else:
                    factible_false += 1

    print(f"Iniciando Backtracking (Pistas={num_pistas}, Límite: {tiempo_limite_seg/60} min)...")
    
    try:
        resolver(0)
        print("\n--- El algoritmo terminó de explorar todo el espacio de búsqueda.")
    except TimeoutError:
        print("\nTiempo limite alcanzado")
    except KeyboardInterrupt:
        print("\nInterrupción por usuario.")
    
    ruta_base = f"ejecuciones/backtracking/{nombre_caso}"
    os.makedirs(ruta_base, exist_ok=True)

    # GRAFICOS
    plt.figure()
    plt.plot(tiempos_nodos, nodos_registro)
    plt.savefig(f"{ruta_base}/nodos_vs_tiempo.png")
    plt.close()

    if tiempos_costos:
        plt.figure()
        plt.plot(tiempos_costos, costos_registro)
        plt.savefig(f"{ruta_base}/costo_vs_tiempo.png")
        plt.close()

    if tiempos_poda:
        plt.figure()
        plt.plot(tiempos_poda, poda_registro)
        plt.savefig(f"{ruta_base}/poda_vs_tiempo.png")
        plt.close()

    plt.figure()
    plt.bar(range(len(nodos_por_nivel)), nodos_por_nivel)
    plt.savefig(f"{ruta_base}/nodos_por_nivel.png")
    plt.close()

    if nodos_costos:
        plt.figure()
        plt.plot(nodos_costos, costos_por_nodos)
        plt.savefig(f"{ruta_base}/costo_vs_nodos.png")
        plt.close()

    # TXT
    with open(f"{ruta_base}/metricas.txt", "w") as f:
        f.write("BACKTRACKING\n")
        f.write("----------------------------------------\n")
        f.write(f"Mejor Costo: {mejor_estado['costo']}\n\n")

        if mejor_estado["plan"]:
            for i, pista in enumerate(mejor_estado["plan"]):
                pista.sort(key=lambda x: x[1])
                f.write(f"Pista {i+1}:\n")
                for avion, tiempo in pista:
                    f.write(f"  [T={tiempo}] Avion {avion.id}\n")

        f.write("\nMETRICAS\n")
        f.write(f"Nodos explorados: {nodos_explorados}\n")
        f.write(f"Soluciones factibles: {soluciones_factibles}\n")
        f.write(f"es_factible = True: {factible_true}\n")
        f.write(f"es_factible = False: {factible_false}\n")

    metricas = {
        "nodos_explorados": nodos_explorados,
        "soluciones_factibles": soluciones_factibles,
        "factible_true": factible_true,
        "factible_false": factible_false
    }

    return mejor_estado, metricas