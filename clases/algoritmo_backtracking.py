import time
import copy
import os
import matplotlib.pyplot as plt
from clases.modelo import ProblemaALP, Avion

def backtracking_cronologico(problema: ProblemaALP, tiempo_limite_seg=1200, nombre_caso="caso"):
    pistas = [[] for _ in range(3)]
    mejor_estado = {"costo": float('inf'), "plan": None}
    aviones = sorted(problema.aviones, key=lambda x: x.p)
    total_aviones = len(aviones)
    
    start_time = time.time()
    
    # CONTADORES
    nodos_explorados = 0
    soluciones_factibles = 0
    factible_true = 0
    factible_false = 0

    # REGISTROS PARA GRAFICOS
    tiempos_nodos = []
    nodos_registro = []

    tiempos_costos = []
    costos_registro = []

    tiempos_poda = []
    poda_registro = []

    # nodos por nivel
    nodos_por_nivel = [0] * (total_aviones + 1)

    # costo vs nodos
    nodos_costos = []
    costos_por_nodos = []

    def resolver(idx):
        nonlocal nodos_explorados, soluciones_factibles
        nonlocal factible_true, factible_false

        nodos_explorados += 1

        # nodos por nivel
        nodos_por_nivel[idx] += 1

        # -------- REGISTROS --------
        tiempo_actual = time.time() - start_time

        tiempos_nodos.append(tiempo_actual)
        nodos_registro.append(nodos_explorados)

        total_checks = factible_true + factible_false
        if total_checks > 0:
            tiempos_poda.append(tiempo_actual)
            poda_registro.append(factible_false / total_checks)
        # --------------------------

        # límite de tiempo
        if tiempo_actual > tiempo_limite_seg:
            raise TimeoutError

        # CASO BASE
        if idx == total_aviones:
            soluciones_factibles += 1

            costo_total = 0
            for p_idx in range(3):
                for av, t in pistas[p_idx]:
                    costo_total += av.calcular_f_tk(t)
            
            if costo_total < mejor_estado["costo"]:
                mejor_estado["costo"] = costo_total
                mejor_estado["plan"] = copy.deepcopy(pistas)

                # costo vs tiempo
                tiempos_costos.append(time.time() - start_time)
                costos_registro.append(costo_total)

                # costo vs nodos
                nodos_costos.append(nodos_explorados)
                costos_por_nodos.append(costo_total)

                print(f"    Mejora hallada! Costo: {costo_total} (T={int(time.time()-start_time)}s)")
            return

        avion_actual = aviones[idx]

        for p in range(3):
            for t in range(avion_actual.e, avion_actual.l + 1):
                
                if problema.es_factible(avion_actual, t, pistas[p]):
                    factible_true += 1

                    pistas[p].append((avion_actual, t))
                    resolver(idx + 1)
                    pistas[p].pop()
                else:
                    factible_false += 1

    print(f"Iniciando Backtracking (Límite: {tiempo_limite_seg/60} min)...")
    
    try:
        resolver(0)
        print("\n--- El algoritmo terminó de explorar todo el espacio de búsqueda.")
    except TimeoutError:
        print("\nTiempo limite alcanzado")
    except KeyboardInterrupt:
        print("\nInterrupción por usuario.")
    
    # -------- GRAFICOS --------
    ruta_base = f"ejecuciones/backtracking/{nombre_caso}"
    os.makedirs(ruta_base, exist_ok=True)

    # 1. Nodos vs tiempo
    plt.figure()
    plt.plot(tiempos_nodos, nodos_registro)
    plt.xlabel("Tiempo (s)")
    plt.ylabel("Nodos explorados")
    plt.title("Nodos vs Tiempo")
    plt.savefig(f"{ruta_base}/nodos_vs_tiempo.png")
    plt.close()

    # 2. Costo vs tiempo
    if tiempos_costos:
        plt.figure()
        plt.plot(tiempos_costos, costos_registro)
        plt.xlabel("Tiempo (s)")
        plt.ylabel("Mejor costo")
        plt.title("Costo vs Tiempo")
        plt.savefig(f"{ruta_base}/costo_vs_tiempo.png")
        plt.close()

    # 3. Poda vs tiempo
    if tiempos_poda:
        plt.figure()
        plt.plot(tiempos_poda, poda_registro)
        plt.xlabel("Tiempo (s)")
        plt.ylabel("Tasa de poda")
        plt.title("Poda vs Tiempo")
        plt.savefig(f"{ruta_base}/poda_vs_tiempo.png")
        plt.close()

    # 4. Nodos por nivel
    plt.figure()
    plt.bar(range(len(nodos_por_nivel)), nodos_por_nivel)
    plt.xlabel("Profundidad (idx)")
    plt.ylabel("Cantidad de nodos")
    plt.title("Nodos por nivel del árbol")
    plt.savefig(f"{ruta_base}/nodos_por_nivel.png")
    plt.close()

    # 5. Costo vs nodos
    if nodos_costos:
        plt.figure()
        plt.plot(nodos_costos, costos_por_nodos)
        plt.xlabel("Nodos explorados")
        plt.ylabel("Mejor costo")
        plt.title("Costo vs Nodos")
        plt.savefig(f"{ruta_base}/costo_vs_nodos.png")
        plt.close()

    # -------- GUARDAR METRICAS --------
    tiempo_total = time.time() - start_time
    ruta_txt = f"{ruta_base}/metricas.txt"

    with open(ruta_txt, "w") as f:
        f.write("RESUMEN FINAL\n")
        f.write("----------------------------------------\n")
        
        if mejor_estado["plan"]:
            f.write(f"Mejor Costo: {mejor_estado['costo']}\n")
        else:
            f.write("No se encontró solución factible\n")
        
        f.write(f"Tiempo total (s): {tiempo_total:.2f}\n")

        f.write("\nMETRICAS DE BUSQUEDA\n")
        f.write("----------------------------------------\n")
        f.write(f"Nodos explorados: {nodos_explorados}\n")
        f.write(f"Soluciones factibles: {soluciones_factibles}\n")
        f.write(f"es_factible = True: {factible_true}\n")
        f.write(f"es_factible = False: {factible_false}\n")
        f.write("----------------------------------------\n")

    # --------------------------

    metricas = {
        "nodos_explorados": nodos_explorados,
        "soluciones_factibles": soluciones_factibles,
        "factible_true": factible_true,
        "factible_false": factible_false
    }

    return mejor_estado, metricas