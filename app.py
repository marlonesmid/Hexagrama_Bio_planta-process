import os, locale, json, logging,sys
from multiprocessing import Process, current_process, active_children
from os.path import exists
from datetime import date,datetime
import time

# LOCAL LIB
from lib.Facture import Facture
from lib.Sap import SAP as Sap
from lib.Telegram import Telegram
from lib.Utils import DecimalEncoder, get_encabezado_data, get_lineas_data, get_impuestos, get_totales, get_details, get_tax_items, get_discounts, get_error_message, set_log_status, set_log_error_get, set_log_error_data, set_log_error_send, set_log_error_data_sap

# Configuration APP
import config.config as config

"""
locale.setlocale(locale.LC_TIME, 'Spanish_Colombia')

TODAY = datetime.today().date()
path_app = config.APP_PATH.replace('/', os.sep)
log_date = str(date.today().strftime("%Y-%B")).upper()
path_log = os.path.join(path_app, "log", log_date)

now = time.time()
days = config.APP_DAYS_FOR_REMOVE_LOG or 15

for filename in os.listdir(path_log):
    if os.path.getmtime(os.path.join(path_log, filename)) < now - days * 86400:
        if os.path.isfile(os.path.join(path_log, filename)):
            os.remove(os.path.join(path_log, filename))

file_log_name  = os.path.join(path_log, f"log-{TODAY}.log")

if not os.path.isdir(path_log):
    os.makedirs(path_log)

logging.basicConfig(filename=file_log_name, level=config.APP_LOG_LEVEL, format=f"%(asctime)-15s::%(levelname)s::{config.CLIENTE_DATA['RAZON_SOCIAL']}-APP::%(filename)s::%(funcName)s::%(lineno)d::%(message)s")
"""
class App:

    def factura(self):
        # Instance SAP
        sap = Sap()

        # Telegram
        telegram = Telegram()

        # Getting Factures
        facturas_data = sap.get_facturas()

        logging.info(f"FACTURAS: {str(json.dumps(facturas_data, cls=DecimalEncoder))}")

        # Instance Facture
        api_facture = Facture()

        sap_login = sap.sap_login()
        if sap_login:
            logging.info(f"SAP Login OK")
        else:
            logging.error(f"SAP Login Fail")
            telegram.send_message('SAP Login Fail')
            return

        for factura in facturas_data:
            logging.info(f"PROCESANDO FACTURA: {factura['DocNum']}")
            try:
                # getting data
                fac_encabezados = sap.get_encabezado(factura['DocEntry'])
                fac_lineas = sap.get_lineas(factura['DocEntry'])
                fac_impuestos = sap.get_impuestos(factura['DocEntry'])
                fac_impuestos_total = sap.get_impuestos_total(factura['DocEntry'])
            except Exception as e:
                set_log_error_data_sap(e, 'Factura', factura, telegram)
                continue

            try:
                impuestos_retenciones = get_tax_items(fac_impuestos)
                client = get_encabezado_data(fac_encabezados)
                lines = get_lineas_data(fac_lineas)
                impuestos_retenciones = get_tax_items(fac_impuestos)
                totals = get_totales(impuestos_retenciones, fac_encabezados)
                details = get_details(fac_impuestos_total, fac_encabezados)
                discounts = get_discounts(fac_encabezados)
            except Exception as e:
                set_log_error_data(e, 'Factura', factura, telegram)   
                continue

            if api_facture.autenticate():
                # Getting XML
                try:
                    xml_factura = api_facture.get_xml_fa(client, lines, details, totals, impuestos_retenciones, discounts, factura['DocNum'])
                except Exception as e:
                    set_log_error_get(e, 'Factura', factura, telegram)
                    continue

                # Sending XML
                try:
                    status, responde_envio = api_facture.send_xml(xml_factura)
                    logging.info(f"Facture Responde: {responde_envio}")
                except Exception as e:
                    set_log_error_send(e,  'Factura', factura, telegram)
                    continue

                set_log_status(status, responde_envio, sap, 'FACT','Factura', factura, telegram)
                logging.info(f"FACTURA {factura['DocNum']} PROCESADA.")
        sap.close()

    def nota_credito(self):
        # Instance SAP
        sap = Sap()

        # Telegram
        telegram = Telegram()

        # Getting Factures
        notas_credito_data = sap.get_notas_credito()

        logging.info(f"NOTAS CREDITO: {str(json.dumps(notas_credito_data, cls=DecimalEncoder))}")

        # Instance Facture
        api_facture = Facture()

        sap_login = sap.sap_login()
        if sap_login:
            logging.info(f"SAP Login OK")
        else:
            logging.error(f"SAP Login Fail")
            telegram.send_message('SAP Login Fail')
            return

        for nota_credito in notas_credito_data:
            logging.info(f"PROCESANDO NOTA CREDITO: {nota_credito['DocNum']}")
            try:
                # getting data
                fac_encabezados = sap.get_encabezado(nota_credito['DocEntry'], '14')
                fac_lineas = sap.get_lineas(nota_credito['DocEntry'], '14')
                fac_impuestos = sap.get_impuestos(nota_credito['DocEntry'], '14')
                fac_impuestos_total = sap.get_impuestos_total(nota_credito['DocEntry'], '14')
            except Exception as e:
                set_log_error_data_sap(e, 'Nota Credito', nota_credito, telegram)
                continue

            try:
                impuestos_retenciones = get_tax_items(fac_impuestos)
                client = get_encabezado_data(fac_encabezados)
                lines = get_lineas_data(fac_lineas)
                impuestos_retenciones = get_tax_items(fac_impuestos)
                totals = get_totales(impuestos_retenciones, fac_encabezados)
                details = get_details(fac_impuestos_total, fac_encabezados)
                discounts = get_discounts(fac_encabezados)
            except Exception as e:
                set_log_error_data(e, 'Nota Credito', nota_credito, telegram)   
                continue

            if api_facture.autenticate():
                # Getting XML
                try:
                    xml_nota_credito = api_facture.get_xml_nc(client, lines, details, totals, impuestos_retenciones, discounts, nota_credito['DocNum'])
                except Exception as e:
                    set_log_error_get(e, 'Nota Credito', nota_credito, telegram)
                    continue

                # Sending XML
                try:
                    status, responde_envio = api_facture.send_xml(xml_nota_credito, 'NC-UBL')
                    logging.info(f"Facture Responde: {responde_envio}")
                except Exception as e:
                    set_log_error_send(e,  'Nota Credito', nota_credito, telegram)
                    continue

                set_log_status(status, responde_envio, sap, 'NC','Nota Credito', nota_credito, telegram)
                logging.info(f"NOTA CREDITO {nota_credito['DocNum']} PROCESADA.")
        sap.close()

    def nota_debito(self):
        # Instance SAP
        sap = Sap()

        # Telegram
        telegram = Telegram()

        # Getting Factures
        notas_debito_data = sap.get_notas_debito()

        logging.info("NOTAS DEBITO: " +str(json.dumps(notas_debito_data, cls=DecimalEncoder)))

        # Instance Facture
        api_facture = Facture()

        sap_login = sap.sap_login()
        if sap_login:
            logging.info(f"SAP Login OK")
        else:
            logging.error(f"SAP Login Fail")
            telegram.send_message('SAP Login Fail')
            return

        for nota_debito in notas_debito_data:
            logging.info(f"PROCESANDO NOTA DEBITO: {nota_debito['DocNum']}")
            try:
                # getting data
                fac_encabezados = sap.get_encabezado(nota_debito['DocEntry'], '13_ND')
                fac_lineas = sap.get_lineas(nota_debito['DocEntry'], '13_ND')
                fac_impuestos = sap.get_impuestos(nota_debito['DocEntry'], '13_ND')
                fac_impuestos_total = sap.get_impuestos_total(nota_debito['DocEntry'], '13_ND')
                impuestos_retenciones = get_tax_items(fac_impuestos)
            except Exception as e:
                set_log_error_data_sap(e, 'Nota Debito', nota_debito, telegram)
                continue

            try:
                client = get_encabezado_data(fac_encabezados)
                lines = get_lineas_data(fac_lineas)
                impuestos_retenciones = get_tax_items(fac_impuestos)
                totals = get_totales(impuestos_retenciones, fac_encabezados)
                details = get_details(fac_impuestos_total, fac_encabezados)
                discounts = get_discounts(fac_encabezados)
            except Exception as e:
                set_log_error_data(e, 'Nota Debito',nota_debito, telegram)                
                continue

            if api_facture.autenticate():
                # Getting XML
                try:
                    xml_nota_credito = api_facture.get_xml_nd(client, lines, details, totals, impuestos_retenciones, discounts, nota_debito['DocNum'])
                except Exception as e:
                    set_log_error_get(e, 'Nota Debito', nota_debito, telegram)
                    continue

                # Sending XML
                try:
                    status, responde_envio = api_facture.send_xml(xml_nota_credito, 'ND-UBL')
                    logging.info(f"Facture Responde: {responde_envio}")
                except Exception as e:
                    logging.info(f"Error Facture Sending XML: {e}")
                    set_log_error_send(e,  'Nota Debito', nota_debito, telegram)
                    continue

                set_log_status(status, responde_envio, sap, 'ND','Nota Debito', nota_debito, telegram)
                logging.info(f"NOTA DEBITO {nota_debito['DocNum']} PROCESADA.")
        sap.close()

    def doc_soporte(self):
        # Instance SAP
        sap = Sap()
        # Telegram
        telegram = Telegram()
        # Getting Factures
        doc_soporte_data = sap.get_documentos_soporte()
        logging.info(f"DOCUMENTOS SOPORTE: {str(json.dumps(doc_soporte_data, cls=DecimalEncoder))}")

        # Instance Facture
        api_facture = Facture()

        sap_login = sap.sap_login()
        if sap_login:
            logging.info(f"SAP Login OK")
        else:
            logging.error(f"SAP Login Fail")
            telegram.send_message('SAP Login Fail')
            return

        for doc_soporte in doc_soporte_data:
            logging.info(f"PROCESANDO DOCUMENTO SOPORTE: {doc_soporte['DocNum']}")
            try:
                # getting data
                fac_encabezados = sap.get_doc_encabezado(doc_soporte['DocEntry'])
                fac_lineas = sap.get_doc_lineas(doc_soporte['DocEntry'])
                fac_impuestos = sap.get_doc_impuestos(doc_soporte['DocEntry'])
                fac_impuestos_total = sap.get_doc_impuestos_total(doc_soporte['DocEntry'])
            except Exception as e:
                set_log_error_data_sap(e, 'Documento Soporte', doc_soporte, telegram)
                continue

            try:
                impuestos_retenciones = get_tax_items(fac_impuestos)
                client = get_encabezado_data(fac_encabezados)
                lines = get_lineas_data(fac_lineas)
                impuestos_retenciones = get_tax_items(fac_impuestos)
                totals = get_totales(impuestos_retenciones, fac_encabezados)
                details = get_details(fac_impuestos_total, fac_encabezados)
                discounts = get_discounts(fac_encabezados)
            except Exception as e:               
                logging.error(f"ERROR AL OBTENER XML: {e}")
                set_log_error_data(e, 'Documento Soporte',doc_soporte, telegram)
                continue

            if api_facture.autenticate():
                # Getting XML
                try:
                    xml_doc_soporte = api_facture.get_xml_ds(client, lines, details, totals, impuestos_retenciones, discounts, str(doc_soporte['DocNum']))
                except Exception as e:
                    set_log_error_get(e, 'Documento Soporte', doc_soporte, telegram)
                    continue

                # Sending XML
                try:
                    status, responde_envio = api_facture.send_xml(xml_doc_soporte, 'SOPORTE-ADQUISICION')
                    logging.info(f"Facture Responde: {responde_envio}")
                except Exception as e:
                    set_log_error_send(e, 'Documento Soporte', doc_soporte, telegram)
                    continue

                set_log_status(status, responde_envio, sap, 'DS','Documento Soporte', doc_soporte, telegram)

                logging.info(f"DOCUMENTO SOPORTE {doc_soporte['DocNum']} PROCESADA.")
                print(f"DOCUMENTO SOPORTE {doc_soporte['DocNum']} PROCESADA.")
        sap.close()
    def na_doc_soporte(self):
        # Instance SAP
        sap = Sap()
        # Telegram
        telegram = Telegram()
        # Getting Factures
        nc_doc_soporte_data = sap.get_notas_soportes_adquisicion()
        logging.info(f"NA SOPORTE ADQUISICION: {str(json.dumps(nc_doc_soporte_data, cls=DecimalEncoder))}")

        # Instance Facture
        api_facture = Facture()

        sap_login = sap.sap_login()
        if sap_login:
            logging.info(f"SAP Login OK")
        else:
            logging.error(f"SAP Login Fail")
            telegram.send_message('SAP Login Fail')
            return

        for doc_soporte in nc_doc_soporte_data:
            logging.info(f"PROCESANDO NA SOPORTE ADQUISICION: {doc_soporte['DocNum']}")
            try:
                # getting data
                fac_encabezados = sap.get_doc_encabezado(doc_soporte['DocEntry'],'19')
                fac_lineas = sap.get_doc_lineas(doc_soporte['DocEntry'],'19')
                fac_impuestos = sap.get_doc_impuestos(doc_soporte['DocEntry'],'19')
                fac_impuestos_total = sap.get_doc_impuestos_total(doc_soporte['DocEntry'],'19')
            except Exception as e:
                set_log_error_data_sap(e, 'Na Soporte Adquisición', doc_soporte, telegram)
                continue

            if fac_encabezados[0]['Fecha_DS'] == "":
                menssage_error = {"eventItems": [{ "shortDescription" : "Error Documento Ds o fecha no relacionados"}]}
                set_log_status(True, menssage_error, sap, 'NADS','Na Soporte Adquisición', doc_soporte, telegram)
                continue

            try:
                impuestos_retenciones = get_tax_items(fac_impuestos)
                client = get_encabezado_data(fac_encabezados)
                lines = get_lineas_data(fac_lineas)
                impuestos_retenciones = get_tax_items(fac_impuestos)
                totals = get_totales(impuestos_retenciones, fac_encabezados)
                details = get_details(fac_impuestos_total, fac_encabezados)
                discounts = get_discounts(fac_encabezados)
            except Exception as e:               
                logging.error(f"ERROR AL OBTENER XML: {e}")
                set_log_error_data(e, 'Nc Documento Soporte',doc_soporte, telegram)
                continue

            if api_facture.autenticate():
                # Getting XML
                try:
                    xml_doc_soporte = api_facture.get_xml_nsa(client, lines, details, totals, impuestos_retenciones, discounts, str(doc_soporte['DocNum']))
                except Exception as e:
                    set_log_error_get(e, 'Na Soporte Adquisición', doc_soporte, telegram)
                    continue

                # Sending XML
                try:
                    status, responde_envio = api_facture.send_xml(xml_doc_soporte, 'NA-SOPORTE-ADQUISICION')
                    logging.info(f"Facture Responde: {responde_envio}")
                except Exception as e:
                    set_log_error_send(e, 'Na Soporte Adquisición', doc_soporte, telegram)
                    continue

                set_log_status(status, responde_envio, sap, 'NADS','Na Soporte Adquisición', doc_soporte, telegram)

                logging.info(f"NA SOPORTE ADQUISICION {doc_soporte['DocNum']} PROCESADA.")
                print(f"NA SOPORTE ADQUISICION {doc_soporte['DocNum']} PROCESADA.")
        sap.close()

""" if __name__ == '__main__':
    if not exists('process.pid'):
        app = App()
        process = Process(target=app.na_doc_soporte(), name='TaskFacture')
        process.start()
        process.join()


        print("Inicia Proceso:", process.name)
        print("Proceso PID:", process.pid)

        with open('process.pid', 'w') as file_pip:
            file_pip.write(str(process.pid))

        print("Proceso Finaliza")
        os.remove('process.pid')
"""
