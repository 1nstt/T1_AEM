# Ejecución del Proyecto

El proyecto funciona de la siguiente manera:

Permite ejecutar dos enfoques para la resolución de los casos:
- Backtracking cronológico
- Forward Checking

---

## 📁 Estructura general

Los casos de prueba deben ubicarse en el directorio:

```
casos/
```

Los resultados de las ejecuciones se guardarán automáticamente en:

```
ejecuciones/
```

---

## ▶️ Backtracking cronológico

Para ejecutar este método, utiliza el siguiente script:

```
python ejecutarBT.py
```

- Ejecuta todos los casos presentes en el directorio `casos/`
- Guarda los resultados en:

```
ejecuciones/backtracking/
```

---

## ▶️ Forward Checking

Para ejecutar este método, utiliza el siguiente script:

```
python ejecutarFC.py
```

- Ejecuta todos los casos presentes en el directorio `casos/`
- Guarda los resultados en:

```
ejecuciones/forward_checking/
```

---

## ⚙️ Configuración

### Cantidad de pistas
Puedes modificar la cantidad de pistas directamente en los scripts de ejecución (`ejecutarBT.py` y `ejecutarFC.py`), ajustando la variable correspondiente.

### Tiempo de ejecución
El tiempo máximo de ejecución se controla mediante el parámetro `tiempo` en la función que se invoca dentro de los scripts.

---

## 📝 Notas

- Asegúrate de que el directorio `casos/` contenga archivos válidos antes de ejecutar.
- Los resultados se sobrescribirán si ejecutas nuevamente los scripts.