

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


notas_credito = sap.get_notas_credito()
print(notas_credito)

for nota_credito in notas_credito:
    if nota_credito['DocEntry'] == 988:
        

        print(f"PROCESANDO NOTA CREDITO: {nota_credito['DocEntry']}")
        fac_encabezados = sap.get_encabezado(nota_credito['DocEntry'], '14')
        fac_lineas = sap.get_lineas(nota_credito['DocEntry'], '14')
        fac_impuestos = sap.get_impuestos(nota_credito['DocEntry'], '14')
        fac_impuestos_total = sap.get_impuestos_total(
            nota_credito['DocEntry'], '14')

        print("Encabezado")
        print(json.dumps(fac_encabezados, cls=DecimalEncoder, indent=4))
        # print("Lineas")
        # print(json.dumps(fac_lineas, cls=DecimalEncoder, indent=4))
        # print("Impuestos")
        # print(json.dumps(fac_impuestos, cls=DecimalEncoder, indent=4))
        # print("Impuestos Total")
        # print(json.dumps(fac_impuestos_total, cls=DecimalEncoder, indent=4))

        print("XML_DATA")
        client = get_encabezado_data(fac_encabezados)

        lines = get_lineas_data(fac_lineas)
        issuer = get_impuestos(fac_impuestos)
        impuestos_retenciones = get_tax_items(fac_impuestos)
        totals = get_totales(impuestos_retenciones, fac_encabezados)
        details = get_details(fac_impuestos_total, fac_encabezados)
        discounts = get_discounts(fac_encabezados)

        # print(json.dumps(client, indent=4))
        # print(json.dumps(lines, indent=4))
        # print(json.dumps(issuer, indent=4))
        # print(json.dumps(impuestos_retenciones, indent=4))
        # print(json.dumps(totals, indent=4))
        # print(json.dumps(details, indent=4))
        # print(json.dumps(discounts, indent=4))
        # print(json.dumps(totals, indent=4))

        xml_factura = api_facture.get_xml_nc(
            client,
            lines,
            details,
            totals,
            impuestos_retenciones,
            discounts,
            nota_credito['DocEntry']
        )

        print(f"notas_credito {nota_credito['DocEntry']} PROCESADA.")


sap.close()
