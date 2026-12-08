# -*- coding: utf-8 -*-
"""
GeoprocesoRedHidricaDialog
Diálogo del plugin. Carga la interfaz diseñada en Qt Designer
(geoproceso_red_hidrica_dialog_base.ui).

En este plugin no se necesitan disparadores aquí: los valores de la
ventana se leen desde el archivo principal (geoproceso_red_hidrica.py)
cuando el usuario presiona OK.
"""

import os

from qgis.PyQt import uic
from qgis.PyQt import QtWidgets

# This loads your .ui file so that PyQt can populate your plugin with the elements from Qt Designer
FORM_CLASS, _ = uic.loadUiType(os.path.join(
    os.path.dirname(__file__), 'geoproceso_red_hidrica_dialog_base.ui'))


class GeoprocesoRedHidricaDialog(QtWidgets.QDialog, FORM_CLASS):
    def __init__(self, parent=None):
        """Constructor."""
        super(GeoprocesoRedHidricaDialog, self).__init__(parent)
        # Set up the user interface from Designer through FORM_CLASS.
        # After self.setupUi() you can access any designer object by doing
        # self.<objectname>, and you can use autoconnect slots - see
        # http://qt-project.org/doc/qt-4.8/designer-using-a-ui-file.html
        # #widgets-and-dialogs-with-auto-connect
        self.setupUi(self)
