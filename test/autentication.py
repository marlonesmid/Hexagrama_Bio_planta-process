

import json
import datetime
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))

from lib.Utils import DecimalEncoder, get_lineas_data, get_impuestos, get_totales, get_details, get_tax_items, get_encabezado_data, get_discounts
from lib.Facture import Facture
from lib.Sap import SAP as Sap

sap = Sap()
api_facture = Facture()

print(api_facture.autenticate())
print(api_facture.getToken())