from datetime import datetime
import pathlib
from unittest import result
from hdbcli import dbapi
import config.config as config
import os
import sys
import requests
import json
import urllib3  # pip install urllib3
import logging
sys.path.append(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))


class SAP():
    connection = None
    retry = 5
    sap_cookies = None
    headers = {'Conten-Type': 'application/json'}

    def __init__(self):
        self.connect()

    def exec_query(self, query):
        if (self.connection.isconnected()):
            cursor = self.connection.cursor()
            cursor.execute(query)
            columns = cursor.description
            result = [{columns[index][0]:column for index, column in enumerate(
                value)} for value in cursor.fetchall()]
            cursor.close()
            return result
        else:
            self.connect()
            self.exec_query(query)
    # DB SAP

    def get_facturas(self):
        query = f"SELECT * FROM \"{config.SAP_DB_NAME}\".\"VW_TAN_FactPendientes\";"
        result = self.exec_query(query)
        return result

    def get_notas_credito(self):
        query = f"SELECT * FROM \"{config.SAP_DB_NAME}\".\"VW_TAN_NCPendientes\";"
        result = self.exec_query(query)
        return result

    def get_notas_debito(self):
        query = f"SELECT * FROM \"{config.SAP_DB_NAME}\".\"VW_TAN_NDPendientes\";"
        result = self.exec_query(query)
        return result

    def get_documentos_soporte(self):
        query = f"SELECT * FROM \"{config.SAP_DB_NAME}\".\"VW_TAN_DocSopPendientes\";"
        result = self.exec_query(query)
        return result
    
    def get_notas_soportes_adquisicion(self):
        query = f"SELECT * FROM \"{config.SAP_DB_NAME}\".\"VW_TAN_NCDocSopPendientes\";"
        result = self.exec_query(query)
        return result


    def get_encabezado(self, DocEntry, type='13'):
        query = f"call \"{config.SAP_DB_NAME}\".\"TAN_ExtractXML\"({int(DocEntry)},'{type}','Encabezado');"
        result = self.exec_query(query)
        return result

    def get_lineas(self, DocEntry, type='13'):
        query = f"call \"{config.SAP_DB_NAME}\".\"TAN_ExtractXML\"({int(DocEntry)},'{type}','Lineas');"
        result = self.exec_query(query)
        return result

    def get_impuestos(self, DocEntry, type='13'):
        query = f"call \"{config.SAP_DB_NAME}\".\"TAN_ExtractXML\"({int(DocEntry)},'{type}','Impuestos');"
        result = self.exec_query(query)
        return result

    def get_impuestos_total(self, DocEntry, type='13'):
        query = f"call \"{config.SAP_DB_NAME}\".\"TAN_ExtractXML\"({int(DocEntry)},'{type}','ImpuestosTotales');"
        result = self.exec_query(query)
        return result

    def get_doc_encabezado(self, DocEntry, type_doc=18):
        query = f"call \"{config.SAP_DB_NAME}\".\"TAN_ExtractDocSopXML\"({int(DocEntry)},{type_doc},'Encabezado');"
        result = self.exec_query(query)
        return result

    def get_doc_lineas(self, DocEntry, type_doc=18):
        query = f"call \"{config.SAP_DB_NAME}\".\"TAN_ExtractDocSopXML\"({int(DocEntry)},{type_doc},'Lineas');"
        result = self.exec_query(query)
        return result

    def get_doc_impuestos(self, DocEntry, type_doc=18):
        query = f"call \"{config.SAP_DB_NAME}\".\"TAN_ExtractDocSopXML\"({int(DocEntry)},{type_doc},'Impuestos');"
        result = self.exec_query(query)
        return result

    def get_doc_impuestos_total(self, DocEntry, type_doc=18):
        query = f"call \"{config.SAP_DB_NAME}\".\"TAN_ExtractDocSopXML\"({int(DocEntry)},{type_doc},'ImpuestosTotales');"
        result = self.exec_query(query)
        return result

    def get_factura(self, DocEntry):
        query = f"SELECT * FROM \"{config.SAP_DB_NAME}\".\"@BO_FACTURAS\" WHERE \"DocEntry\" = \"{DocEntry}\""
        result = self.exec_query(query)
        return result

    def connect(self):
        try:
            self.connection = dbapi.connect(
                address=config.SAP_DB_SERVER,
                port=config.SAP_DB_PORT,
                user=config.SAP_DB_USER,
                password=config.SAP_DB_PASS
            )
        except Exception as e:
            logging.error(str(e))

    def set_estado_doc(self, docentry, data, type_doc='FACT'):
        if self.sap_cookies is not None:
            response_json = {}

            if data['status'] == 200:
                json_response = {
                    "U_BO_CRWS": str(data['status']),
                    "U_BO_MRWS": str(data['message']),
                    "U_BO_CUFE": str(data['uuid'])
                }
            elif data['status'] == 400:
                json_response = {
                    "U_BO_CRWS": str(data['status']),
                    "U_BO_MRWS": str(data['message'])
                }

            request_sap_doc = ""
            if type_doc.upper() == "FACT":
                request_sap_doc = config.URL_Invoice.replace(
                    '@id@', str(docentry))

            if type_doc.upper() == "NC":
                request_sap_doc = config.URL_CreditNotes.replace(
                    '@id@', str(docentry))
            
            if type_doc.upper() == "ND":
                request_sap_doc = config.URL_DebitNotes.replace(
                    '@id@', str(docentry))

            if type_doc.upper() == "DS":
                request_sap_doc = config.URL_DocSoporte.replace('@id@', str(docentry))

            if type_doc.upper() == "NADS":
                request_sap_doc = config.URL_NaDocSoporte.replace('@id@', str(docentry))
                

            response = requests.patch(
                config.URL_SL+request_sap_doc,
                verify=False,
                headers=self.headers,
                cookies=self.sap_cookies,
                json=json_response
            )

            if response.ok:
                if response.status_code == 204:
                    logging.info('Actualizado correctamente')
                    return True
                else:
                    response_json = json.loads(response.text)
                    logging.error(response_json)
                    return False

            return False

    def sap_login(self):
        args = {
            'CompanyDB': config.SAP_DB_NAME,
            'UserName': config.SAP_APP_USER,
            'Password': config.SAP_APP_PASS
        }

        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

        response = requests.post(
            config.URL_SL + 'Login', json=args, verify=False, headers=self.headers)

        if not response.ok:
            return False

        self.sap_cookies = response.cookies
        return True

    def get_status_log(self,  type='13', DocEntry = 0, message = ''):
        message = message.replace('\'', '')
        message = message.replace('"', '')
        message = message.replace('\\', '')
        message = message.replace('/', '')

        query = f"call \"{config.SAP_DB_NAME}\".\"TAN_ValidaError\"('{type}','{int(DocEntry)}','{message}');"
        result = self.exec_query(query)
        try:
            respuesta = True if result[0]['RESULTADO'] == 'Si' else False
            return respuesta
        except Exception as e:
            logging.error(f"ERROR AL OBTENER STATUS: {e}")
            return False

    def set_log_telegram(self, docentry):
        query = f"INSERT INTO \"{config.SAP_DB_NAME}\".\"BO_LOG_TELEGRAM\" (\"ERROR\", \"FECHA\") VALUES ('{str(docentry)}', current_date);"
        result = self.exec_query(query)
        return result

    def get_log_telegram(self, docentry):
        query = f"SELECT * FROM \"{config.SAP_DB_NAME}\".\"BO_LOG_TELEGRAM\" WHERE ERROR = '{str(docentry)}';"
        result = self.exec_query(query)
        return result

    def close(self):
        logging.info("Cerrando DB")
        self.connection.close()


