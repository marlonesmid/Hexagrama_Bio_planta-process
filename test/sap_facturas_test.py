import json
import datetime
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))

from lib.Sap import SAP as Sap
from lib.Utils import DecimalEncoder, get_lineas_data, get_impuestos, get_totales,get_details,get_tax_items

sap = Sap()

facturas_data = sap.get_facturas()
print(facturas_data)

for factura in facturas_data:
    if factura['DocEntry'] == 3994:
        print(f"PROCESANDO FACTURA: {factura['DocEntry']}")
        fac_encabezados = sap.get_encabezado(factura['DocEntry'])
        fac_lineas = sap.get_lineas(factura['DocEntry'])
        fac_impuestos = sap.get_impuestos(factura['DocEntry'])
        fac_impuestos_total = sap.get_impuestos_total(factura['DocEntry'])

        print("Encabezado")
        print(json.dumps(fac_encabezados, cls=DecimalEncoder, indent=4))
        print("Lineas")
        print(json.dumps(fac_lineas, cls=DecimalEncoder, indent=4))
        print("Impuestos")
        print(json.dumps(fac_impuestos, cls=DecimalEncoder, indent=4))
        print("Impuestos Total")
        print(json.dumps(fac_impuestos_total, cls=DecimalEncoder, indent=4))

        print("get_issuer_items")
        print(get_tax_items(fac_impuestos))

        print("XML_DATA")
        # client = get_encabezado_data(fac_encabezados)
        # print(json.dumps(client, indent=4))
        # items = get_lineas_data(fac_lineas)
        # print(json.dumps(items, indent=4))
        # impuestos = get_impuestos(fac_impuestos_total)
        # print(json.dumps(impuestos, indent=4))
        # impuestos = get_totales(fac_impuestos_total)
        # print(json.dumps(impuestos, indent=4))

        # impuestos = get_details(fac_impuestos_total)
        # print(json.dumps(impuestos, indent=4))

        print(f"FACTURA {factura['DocEntry']} PROCESADA.")
    

sap.close()
