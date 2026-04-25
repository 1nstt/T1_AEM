import time
import copy
import os
import matplotlib.pyplot as plt
from clases.modelo import ProblemaALP, Avion

def forward_checking_real(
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

    # -------- METRICAS --------
    nodos_explorados = 0
    soluciones_factibles = 0
    factible_true = 0
    factible_false = 0
    podas_forward = 0
    valores_eliminados = 0

    # -------- REGISTROS (IGUAL QUE BT) --------
    tiempos_nodos = []
    nodos_registro = []

    tiempos_costos = []
    costos_registro = []

    tiempos_poda = []
    poda_registro = []

    nodos_por_nivel = [0] * (total_aviones + 1)

    nodos_costos = []
    costos_por_nodos = []

    # -------- DOMINIOS INICIALES --------
    dominios = {}

    for avion in aviones:
        opciones = []
        for p in range(num_pistas):
            for t in range(avion.e, avion.l + 1):
                opciones.append((p, t))
        dominios[avion.id] = opciones

    
    def filtrar_dominios(avion_actual, pista_asignada, tiempo_asignado, dominios_actuales, idx_siguiente):
        nuevos_dominios = copy.deepcopy(dominios_actuales)
        eliminados_esta_llamada = 0

        for i in range(idx_siguiente, total_aviones):
            avion_futuro = aviones[i]
            antes = len(nuevos_dominios[avion_futuro.id])
            
            nuevos = []
            for (p, t) in nuevos_dominios[avion_futuro.id]:

                if p == pista_asignada:
                    if tiempo_asignado < t:
                        if t < tiempo_asignado + avion_actual.separaciones[avion_futuro.id - 1]:
                            continue
                    else:
                        if tiempo_asignado < t + avion_futuro.separaciones[avion_actual.id - 1]:
                            continue

                nuevos.append((p, t))

            nuevos_dominios[avion_futuro.id] = nuevos
            eliminados_esta_llamada += antes - len(nuevos)

            if len(nuevos) == 0:
                return None, eliminados_esta_llamada

        return nuevos_dominios, eliminados_esta_llamada

    # -------- BACKTRACKING + FC --------
    def resolver(idx, dominios_actuales):
        nonlocal nodos_explorados, soluciones_factibles
        nonlocal factible_true, factible_false, podas_forward, valores_eliminados

        nodos_explorados += 1
        nodos_por_nivel[idx] += 1

        tiempo_actual = time.time() - start_time

        # registros
        tiempos_nodos.append(tiempo_actual)
        nodos_registro.append(nodos_explorados)

        total_checks = factible_true + factible_false
        if total_checks > 0:
            tiempos_poda.append(tiempo_actual)
            poda_registro.append(factible_false / total_checks)

        # límite tiempo
        if tiempo_actual > tiempo_limite_seg:
            raise TimeoutError

        # CASO BASE
        if idx == total_aviones:
            soluciones_factibles += 1

            costo_total = sum(
                av.calcular_f_tk(t)
                for pista in pistas
                for av, t in pista
            )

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

        for (p, t) in dominios_actuales[avion_actual.id]:
            
            factible_true += 1

            pistas[p].append((avion_actual, t))

            nuevos_dominios, eliminados = filtrar_dominios(
                avion_actual, p, t, dominios_actuales, idx + 1
            )

            if nuevos_dominios is not None:
                valores_eliminados += eliminados
                resolver(idx + 1, nuevos_dominios)
            else:
                valores_eliminados += eliminados
                podas_forward += 1
                factible_false += 1

            pistas[p].pop()

    print(f"Iniciando Forward Checking REAL (Pistas={num_pistas}, Límite: {tiempo_limite_seg/60} min)...")

    try:
        resolver(0, dominios)
        print("\n--- Exploración finalizada.")
    except TimeoutError:
        print("\nTiempo limite alcanzado")
    except KeyboardInterrupt:
        print("\nInterrupción por usuario.")

    # -------- GUARDAR --------
    ruta_base = f"ejecuciones/forward_checking_real/{nombre_caso}"
    os.makedirs(ruta_base, exist_ok=True)

    # -------- GRAFICOS (IGUALES A BT) --------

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

    # -------- TXT --------
    with open(f"{ruta_base}/metricas.txt", "w") as f:
        f.write("FORWARD CHECKING REAL\n")
        f.write("----------------------------------------\n")

        if mejor_estado["plan"]:
            f.write(f"Mejor Costo: {mejor_estado['costo']}\n")
        else:
            f.write("No se encontró solución\n")

        f.write(f"Nodos explorados: {nodos_explorados}\n")
        f.write(f"Soluciones factibles: {soluciones_factibles}\n")
        f.write(f"es_factible = True: {factible_true}\n")
        f.write(f"es_factible = False: {factible_false}\n")
        f.write(f"Podas FC (dominios vaciados): {podas_forward}\n")
        f.write(f"Valores eliminados por FC: {valores_eliminados}\n")

        if mejor_estado["plan"]:
            f.write("\nPLAN\n")
            f.write("----------------------------------------\n")

            for i, pista in enumerate(mejor_estado["plan"]):
                pista_ordenada = sorted(pista, key=lambda x: x[1])
                f.write(f"Pista {i+1}:\n")

                for avion, tiempo in pista_ordenada:
                    f.write(f"  [T={tiempo}] Avion {avion.id}\n")

                f.write("\n")

    metricas = {
        "nodos_explorados": nodos_explorados,
        "soluciones_factibles": soluciones_factibles,
        "factible_true": factible_true,
        "factible_false": factible_false,
        "podas_forward": podas_forward,
        "valores_eliminados": valores_eliminados
    }

    return mejor_estado, metricas