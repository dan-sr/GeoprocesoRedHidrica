# -*- coding: utf-8 -*-
"""
GeoprocesoRedHidrica
Plugin de QGIS: recorta una red hídrica con un límite administrativo,
la separa por tipo de red y aplica buffers a cada tipo.

This script initializes the plugin, making it known to QGIS.
"""


# noinspection PyPep8Naming
def classFactory(iface):  # pylint: disable=invalid-name
    """Carga la clase GeoprocesoRedHidrica desde el archivo geoproceso_red_hidrica.

    :param iface: Instancia de la interfaz de QGIS (QgisInterface).
    """
    from .geoproceso_red_hidrica import GeoprocesoRedHidrica
    return GeoprocesoRedHidrica(iface)
