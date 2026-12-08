# Geoproceso Red Hídrica

Plugin de QGIS desarrollado para el **Examen de la Unidad III** de
**CTE 334 – Desarrollo de Aplicaciones SIG** (UNAH, Facultad de Ciencias Espaciales).

## ¿Qué hace?
El plugin solicita dos capas:

| Entrada | Descripción |
|---|---|
| **Capa principal** | La capa que se desea recortar (Red Hídrica). |
| **Capa de corte** | El límite del área administrativa a usar (un departamento). |

Al presionar **OK** ejecuta:

1. Corte (clip) de la capa principal con la capa de corte.
2. Separación de los ríos por tipo de red según el campo `Codigo`:
   - `1` → Red primaria (azul oscuro)
   - `2` → Red secundaria (azul)
   - `3` → Red terciaria (cyan oscuro)
3. Buffer de **100 m** a la red primaria.
4. Buffer de **50 m** a la red secundaria.
5. Buffer de **20 m** a la red terciaria.

Todas las capas generadas se guardan en memoria (`TEMPORARY_OUTPUT`) y se agregan al proyecto.

> Las capas deben estar en un sistema de coordenadas proyectado en metros
> (por ejemplo WGS 84 / UTM zona 16N) para que las distancias del buffer sean en metros.

## Instalación
1. Descargar el repositorio (**Code → Download ZIP**) y descomprimirlo.
2. Copiar la carpeta `GeoprocesoRedHidrica` en el directorio de plugins de QGIS:
   `%APPDATA%\QGIS\QGIS3\profiles\default\python\plugins`
   (el nombre de la carpeta debe quedar `GeoprocesoRedHidrica`, sin el sufijo `-main`).
3. Abrir QGIS y activar el plugin en **Complementos → Administrar e instalar complementos → Instalados**.
4. Ejecutarlo desde **Complementos → Geoproceso Red Hídrica** o con su icono en la barra de herramientas.

## Archivos
| Archivo | Función |
|---|---|
| `__init__.py` | Constructor del plugin (`classFactory`). |
| `geoproceso_red_hidrica.py` | Archivo principal: lee las capas de la ventana y ejecuta los geoprocesos. |
| `geoproceso_red_hidrica_dialog.py` | Carga la interfaz gráfica. |
| `geoproceso_red_hidrica_dialog_base.ui` | Interfaz diseñada en Qt Designer (dos `QgsFileWidget`). |
| `resources.qrc` / `resources.py` | Recursos del plugin (icono). |
| `icon.png` | Icono del plugin. |
| `metadata.txt` | Información del plugin. |
