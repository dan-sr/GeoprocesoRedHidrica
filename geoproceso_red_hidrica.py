# -*- coding: utf-8 -*-
"""
GeoprocesoRedHidrica
UNAH - Facultad de Ciencias Espaciales
CTE 334 - Desarrollo de Aplicaciones SIG
EXAMEN UNIDAD III - Plugin de geoprocesamientos

El plugin solicita dos capas:
  - Capa principal: la capa que se desea recortar (Red Hídrica).
  - Capa de corte: el límite del área administrativa (un departamento).

Funcionalidad (al presionar OK):
  1. Clip de la capa principal con la capa de corte.
  2. Agregar y separar los ríos por tipo de red (campo Codigo):
     1 = Primaria, 2 = Secundaria, 3 = Terciaria.
  3. Buffer de 100 m a la red primaria.
  4. Buffer de 50 m a la red secundaria.
  5. Buffer de 20 m a la red terciaria.
Todas las capas generadas se guardan en memoria ('TEMPORARY_OUTPUT').
"""
import os.path

import processing
from qgis.core import Qgis, QgsProject
from qgis.PyQt.QtCore import QSettings, QTranslator, QCoreApplication
from qgis.PyQt.QtGui import QColor, QIcon
from qgis.PyQt.QtWidgets import QAction

# Initialize Qt resources from file resources.py
from .resources import *  # noqa: F401,F403
# Import the code for the dialog
from .geoproceso_red_hidrica_dialog import GeoprocesoRedHidricaDialog


# Tipos de red: (nombre, valor del campo Codigo, distancia del buffer en metros, color)
TIPOS_RED = [
    ("Primaria",   1, 100, "darkblue"),   # azul oscuro
    ("Secundaria", 2, 50,  "blue"),       # azul
    ("Terciaria",  3, 20,  "darkcyan"),   # cyan oscuro
]
CAMPO_TIPO_RED = "Codigo"


class GeoprocesoRedHidrica:
    """QGIS Plugin Implementation."""

    def __init__(self, iface):
        """Constructor.

        :param iface: An interface instance that will be passed to this class
            which provides the hook by which you can manipulate the QGIS
            application at run time.
        :type iface: QgsInterface
        """
        # Save reference to the QGIS interface
        self.iface = iface
        # initialize plugin directory
        self.plugin_dir = os.path.dirname(__file__)
        # initialize locale
        locale = (QSettings().value('locale/userLocale') or 'en')[0:2]
        locale_path = os.path.join(
            self.plugin_dir,
            'i18n',
            'GeoprocesoRedHidrica_{}.qm'.format(locale))

        if os.path.exists(locale_path):
            self.translator = QTranslator()
            self.translator.load(locale_path)
            QCoreApplication.installTranslator(self.translator)

        # Declare instance attributes
        self.actions = []
        self.menu = self.tr(u'&Geoproceso Red Hídrica')

        # Check if plugin was started the first time in current QGIS session
        # Must be set in initGui() to survive plugin reloads
        self.first_start = None

    # noinspection PyMethodMayBeStatic
    def tr(self, message):
        """Get the translation for a string using Qt translation API."""
        # noinspection PyTypeChecker,PyArgumentList,PyCallByClass
        return QCoreApplication.translate('GeoprocesoRedHidrica', message)

    def add_action(
        self,
        icon_path,
        text,
        callback,
        enabled_flag=True,
        add_to_menu=True,
        add_to_toolbar=True,
        status_tip=None,
        whats_this=None,
        parent=None):
        """Add a toolbar icon to the toolbar."""

        icon = QIcon(icon_path)
        action = QAction(icon, text, parent)
        action.triggered.connect(callback)
        action.setEnabled(enabled_flag)

        if status_tip is not None:
            action.setStatusTip(status_tip)

        if whats_this is not None:
            action.setWhatsThis(whats_this)

        if add_to_toolbar:
            # Adds plugin icon to Plugins toolbar
            self.iface.addToolBarIcon(action)

        if add_to_menu:
            self.iface.addPluginToMenu(
                self.menu,
                action)

        self.actions.append(action)

        return action

    def initGui(self):
        """Create the menu entries and toolbar icons inside the QGIS GUI."""

        icon_path = ':/plugins/geoproceso_red_hidrica/icon.png'
        self.add_action(
            icon_path,
            text=self.tr(u'Geoproceso Red Hídrica'),
            callback=self.run,
            parent=self.iface.mainWindow())

        # will be set False in run()
        self.first_start = True

    def unload(self):
        """Removes the plugin menu item and icon from QGIS GUI."""
        for action in self.actions:
            self.iface.removePluginMenu(
                self.tr(u'&Geoproceso Red Hídrica'),
                action)
            self.iface.removeToolBarIcon(action)

    def run(self):
        """Run method that performs all the real work"""

        # Create the dialog with elements (after translation) and keep reference
        # Only create GUI ONCE in callback, so that it will only load when the plugin is started
        if self.first_start == True:
            self.first_start = False
            self.dlg = GeoprocesoRedHidricaDialog()

        # show the dialog
        self.dlg.show()
        # Run the dialog event loop
        result = self.dlg.exec_()
        # See if OK was pressed
        if result:
            # Rutas de las dos capas seleccionadas en la ventana (QgsFileWidget)
            input_file = self.dlg.inputShape.filePath()
            clip_file = self.dlg.clipShape.filePath()

            # Validar que el usuario seleccionó ambas capas
            if not input_file or not clip_file:
                self.mensaje("Debe seleccionar la capa principal y la capa de corte.",
                             Qgis.Warning)
                return

            try:
                self.procesar(input_file, clip_file)
            except Exception as error:
                self.mensaje("Error en el geoproceso: {}".format(error), Qgis.Critical)

    def mensaje(self, texto, nivel=Qgis.Info):
        """Muestra un mensaje en la barra de mensajes de QGIS."""
        if self.iface:
            self.iface.messageBar().pushMessage("Geoproceso Red Hídrica", texto,
                                                level=nivel, duration=8)
        print(texto)

    def procesar(self, input_file, clip_file):
        """Ejecuta los geoprocesos sobre las capas seleccionadas.

        :param input_file: ruta de la capa principal (Red Hídrica).
        :param clip_file: ruta de la capa de corte (límite del departamento).
        :return: diccionario con las capas generadas.
        """
        proyecto = QgsProject.instance()

        # Nombre del área a partir del nombre del archivo de corte
        # (ej. Francisco_Morazan.shp -> Francisco_Morazan)
        nombre_area = os.path.splitext(os.path.basename(clip_file))[0]

        # ------------------------------------------------------------------
        # 1. Clip de la capa principal con la capa de corte
        # ------------------------------------------------------------------
        rios = processing.run("native:clip", {
            "INPUT": input_file,
            "OVERLAY": clip_file,
            "OUTPUT": "TEMPORARY_OUTPUT"
        })["OUTPUT"]
        rios.setName("Rios_" + nombre_area)
        print("1. Clip:", rios.featureCount(), "ríos dentro de", nombre_area)

        # Validaciones antes de continuar
        if rios.fields().indexOf(CAMPO_TIPO_RED) == -1:
            raise Exception("la capa principal no tiene el campo '{}'".format(CAMPO_TIPO_RED))
        if rios.featureCount() == 0:
            raise Exception("el corte no generó ningún río; revise que las capas se superpongan")
        if rios.crs().isGeographic():
            self.mensaje("La capa está en coordenadas geográficas: las distancias del "
                         "buffer no estarán en metros.", Qgis.Warning)

        capas = {"clip": rios}

        for tipo, codigo, distancia, color in TIPOS_RED:
            # --------------------------------------------------------------
            # 2. Agregar y separar los ríos por tipo de red
            # --------------------------------------------------------------
            red = processing.run("native:extractbyattribute", {
                "INPUT": rios,
                "FIELD": CAMPO_TIPO_RED,
                "OPERATOR": 0,          # 0 = '='
                "VALUE": codigo,
                "OUTPUT": "TEMPORARY_OUTPUT"
            })["OUTPUT"]
            red.setName("Red_{}_{}".format(tipo, nombre_area))
            red.renderer().symbol().setColor(QColor(color))
            proyecto.addMapLayer(red)
            print("2. Red", tipo + ":", red.featureCount(), "ríos")

            # --------------------------------------------------------------
            # 3, 4 y 5. Buffer de 100 m (primaria), 50 m (secundaria)
            #           y 20 m (terciaria)
            # --------------------------------------------------------------
            buffer = processing.run("native:buffer", {
                "INPUT": red,
                "DISTANCE": distancia,
                "SEGMENTS": 5,
                "END_CAP_STYLE": 0,
                "JOIN_STYLE": 0,
                "MITER_LIMIT": 2,
                "DISSOLVE": False,
                "OUTPUT": "TEMPORARY_OUTPUT"
            })["OUTPUT"]
            buffer.setName("Buffer_{}m_{}_{}".format(distancia, tipo, nombre_area))
            relleno = QColor(color)
            relleno.setAlpha(90)
            buffer.renderer().symbol().setColor(relleno)
            proyecto.addMapLayer(buffer)
            print("   Buffer de", distancia, "m a la red", tipo)

            capas[tipo] = red
            capas["Buffer_" + tipo] = buffer

        self.mensaje("Proceso terminado para " + nombre_area + ".", Qgis.Success)
        return capas
