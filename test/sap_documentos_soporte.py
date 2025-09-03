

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


notas_debito = sap.get_documentos_soporte()
print(notas_debito)
# exit()

for doc_soporte in notas_debito:
    if doc_soporte['DocEntry'] == 11364:
       
        print(f"PROCESANDO DOCUMENTO SOPORTE: {doc_soporte['DocNum']}")
        fac_encabezados = sap.get_doc_encabezado(doc_soporte['DocEntry'],'18')
        fac_lineas = sap.get_doc_lineas(doc_soporte['DocEntry'],'18')
        fac_impuestos = sap.get_doc_impuestos(doc_soporte['DocEntry'],'18')
        fac_impuestos_total = sap.get_doc_impuestos_total(doc_soporte['DocEntry'],'18')
        print(fac_encabezados)
        print(fac_lineas)
        print(fac_impuestos)
        print(fac_impuestos_total)

        """ print("Encabezado")
        print(json.dumps(fac_encabezados, cls=DecimalEncoder, indent=4))
        print("Lineas")
        print(json.dumps(fac_lineas, cls=DecimalEncoder, indent=4))
        print("Impuestos")
        print(json.dumps(fac_impuestos, cls=DecimalEncoder, indent=4))
        print("Impuestos Total")
        print(json.dumps(fac_impuestos_total, cls=DecimalEncoder, indent=4))

        print("XML_DATA")
        """
        client = get_encabezado_data(fac_encabezados)
        lines = get_lineas_data(fac_lineas)
        issuer = get_impuestos(fac_impuestos)
        impuestos_retenciones = get_tax_items(fac_impuestos)
        totals = get_totales(impuestos_retenciones, fac_encabezados)
        details = get_details(fac_impuestos_total, fac_encabezados)
        discounts = get_discounts(fac_encabezados)

        print(json.dumps(client, indent=4))
        print(json.dumps(lines, indent=4))
        print(json.dumps(issuer, indent=4))
        print(json.dumps(impuestos_retenciones, indent=4))
        print(json.dumps(totals, indent=4))
        print(json.dumps(details, indent=4))
        print(json.dumps(discounts, indent=4))
        print(json.dumps(totals, indent=4)) 

        # xml_doc_soporte = api_facture.get_xml_ds(
        #     client,
        #     lines,
        #     details,
        #     totals,
        #     impuestos_retenciones,
        #     discounts,
        #     doc_soporte['DocNum']
        # )

        # if api_facture.autenticate():
        #     status, responde_envio = api_facture.send_xml(xml_doc_soporte, 'SOPORTE-ADQUISICION')
        #     print(status)
        #     print(responde_envio)
        # print(f"Documento Soporte: {doc_soporte['DocNum']} PROCESADA.")


sap.close()
