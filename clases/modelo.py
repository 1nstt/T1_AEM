import copy

class Avion:
    def __init__(self, id_avion, e, p, l, c_bajo, c_sobre):
        self.id = id_avion
        self.e = e          # Tiempo más temprano (Ek)
        self.p = p          # Tiempo preferente (Pk)
        self.l = l          # Tiempo más tardío (Lk)
        self.c_bajo = c_bajo    # Penalización bajo preferente (Ck)
        self.c_sobre = c_sobre  # Penalización sobre preferente (Ck')
        self.separaciones = []  # Lista de tiempos tau_ij con todos los aviones

    def calcular_f_tk(self, t):
        """Calcula la penalización individual f(Tk) según el modelo LaTeX"""
        if t < self.p:
            return self.c_bajo * (self.p - t)
        elif t > self.p:
            return self.c_sobre * (t - self.p)
        return 0

    def __str__(self):
        return (f"Avión {self.id:2}: [E={self.e:4}, P={self.p:4}, L={self.l:4}] "
                f"Costos: {self.c_bajo:5.2f} / {self.c_sobre:5.2f}")

class ProblemaALP:
    def __init__(self, ruta_archivo):
        self.aviones = []
        self.num_aviones = 0
        self.hidratar(ruta_archivo)

    def hidratar(self, ruta_archivo):
        try:
            with open(ruta_archivo, 'r') as f:
                datos = f.read().split()
                if not datos: return
                
                it = iter(datos)
                self.num_aviones = int(next(it))
                
                for i in range(self.num_aviones):
                    e = int(next(it))
                    p = int(next(it))
                    l = int(next(it))
                    c_bajo = float(next(it))
                    c_sobre = float(next(it))
                    
                    nuevo_avion = Avion(i + 1, e, p, l, c_bajo, c_sobre)
                    for j in range(self.num_aviones):
                        nuevo_avion.separaciones.append(int(next(it)))
                    
                    self.aviones.append(nuevo_avion)
            print(f"--- Archivo '{ruta_archivo}' cargado exitosamente ---\n")
        except Exception as e:
            print(f"Error al leer el archivo: {e}")

    def es_factible(self, avion_k, t_k, aviones_en_pista):
        """Verifica restricciones de separación (tau_ij) en una pista"""
        for avion_i, t_i in aviones_en_pista:
            # i aterrizó antes que k
            if t_i < t_k:
                if t_k < t_i + avion_i.separaciones[avion_k.id - 1]:
                    return False
            # k aterrizará antes que i
            else:
                if t_i < t_k + avion_k.separaciones[avion_i.id - 1]:
                    return False
        return True

    def imprimir_resumen(self):
        for avion in self.aviones:
            print(avion)            