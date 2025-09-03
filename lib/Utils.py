from decimal import *
import json
import datetime
from numbertoletters import number_to_letters
import re
import logging


def get_encabezado_data(data):
    mails = []

    today = datetime.datetime.today().strftime('%Y-%m-%d')

    for i in range(5):
        key = f"correoEntrega{str(i+1)}"
        if data[0][key] != None:
            mails.append(data[0][key])

    def parse_date(date_str, input_format, output_format='%Y-%m-%d'):
        if date_str:
            try:
                return datetime.datetime.strptime(date_str, input_format).strftime(output_format)
            except ValueError:
                pass
        return None

    fecha_emision_fa = data[0].get('FechaEmisionFA')
    if fecha_emision_fa:
        fecha_emision_fa = parse_date(fecha_emision_fa, '%Y-%m-%d')
    else:
        fecha_emision_fa = ''

    return {
        "Numero": str(data[0]['consecutivoDocumento']).replace("-", ""),
        "Prefijo": str(data[0]['Prefijo']),
        "FechaEmision": datetime.datetime.strptime(str(data[0]['fechaEmision']), "%d/%m/%Y").strftime('%Y-%m-%d'),
        "Vencimiento":  datetime.datetime.strptime(str(data[0]['fechaDeVencimiento']), "%d/%m/%Y").strftime('%Y-%m-%d'),
        "FechaEmisionFA": fecha_emision_fa,
        "FacturaAsociada": str(data[0].get('No_FV', '')).replace("-", ""),
        "CodigoNota": str(data[0].get('codigoEstatusDocumento', '')),
        "DescripcionNota": str(data[0].get('DescripcionTipoNota', '')),
        "HoraEmision": "00:00:00",
        "Observaciones": str(data[0]['Comentarios']).replace("◘", "").replace("☻", ""),
        "TipoFactura": str(data[0]['numeroDeReferencia']),
        "FormaDePago": str(data[0]['FormaPago']),
        "MedioPago": str(data[0]['medioPago']),
        "Moneda" :  str(data[0]['Moneda']) if data[0]['Moneda'] is not None else 'COP',
        "TipoOperacion": str(data[0]['tipoOperacion']),
        "OrdenCompra": "",
        "TipoPersona": str(data[0]['tipoPersona']) if data[0]['tipoPersona'] is not None else '',
        "TipoRegimen": str(data[0]['regimen']) or "No aplica",
        "TipoIdentificacion": str(data[0]['tipoIdentificacion']) if data[0]['tipoIdentificacion'] is not None else '',
        "NumeroIdentificacion": str(data[0]['numeroIdentificacion']) if data[0]['numeroIdentificacion'] is not None else '',
        "DV": str(data[0]['numeroIdentificacionDV']) if data[0]['numeroIdentificacionDV'] is not None else '',
        "RazonSocial": str(data[0]['nombreRegistroRUT']) if data[0]['nombreRegistroRUT'] is not None else '',
        "NombreComercial": str(data[0]['nombreRazonSocial']) if data[0]['nombreRazonSocial'] is not None else '',
        "NumeroMatriculaMercantil": "",
        "Direccion": {
            "CodigoPais": str(data[0]['pais']) if data[0]['pais'] is not None else '',
            "NombrePais": "COLOMBIA",
            "IdiomaPais": str(data[0]['lenguaje']) if data[0]['lenguaje'] is not None else '',
            "CodigoMunicipio": str(data[0]['municipio']) if data[0]['municipio'] is not None else '',
            "NombreCiudad": str(data[0]['ciudad']) if data[0]['ciudad'] is not None else '',
            "CodigoPostal": str(data[0]['zonaPostal']) if data[0]['zonaPostal'] is not None else '',
            "NombreDepartamento": str(data[0]['departamento']) if data[0]['departamento'] is not None else '',
            "CodigoDepartamento": str(data[0]['codigoDepartamento']) if data[0]['codigoDepartamento'] is not None else '',
            "Direccion": str(data[0]['direccion']) if data[0]['direccion'] is not None else ''
        },
        "CodigoObligacion": str(data[0]['obligaciones']),
        "DireccionFiscal": {
            "CodigoPais": str(data[0]['pais']) if data[0]['pais'] is not None else '',
            "NombrePais": "COLOMBIA",
            "IdiomaPais": str(data[0]['lenguaje']) if data[0]['lenguaje'] is not None else '',
            "CodigoMunicipio": str(data[0]['municipio']) if data[0]['municipio'] is not None else '',
            "NombreCiudad": str(data[0]['ciudad']) if data[0]['ciudad'] is not None else '',
            "CodigoPostal": str(data[0]['zonaPostal']) if data[0]['zonaPostal'] is not None else '',
            "NombreDepartamento": str(data[0]['departamento']) if data[0]['departamento'] is not None else '',
            "CodigoDepartamento": str(data[0]['codigoDepartamento']) if data[0]['codigoDepartamento'] is not None else '',
            "Direccion": str(data[0]['direccion']) if data[0]['direccion'] is not None else ''
        },
        "Mails": mails,
        "No_FV": str(data[0]['No_FV']) if 'No_FV' in data[0] else 0,
        "CUFE_FV": str(data[0]['CUFE_FV']) if 'CUFE_FV' in data[0] else 0,
        "CodigoFormaGeneracionTransmision": str(data[0]['CodigoFormaGeneracionTransmision']) if 'CodigoFormaGeneracionTransmision' in data[0] else 0,
        "DescripcionFormaGeneracionTransmision": str(data[0]['DescripcionFormaGeneracionTransmision']) if 'DescripcionFormaGeneracionTransmision' in data[0] else 0,
        "No_DS": str(data[0]['No_DS']) if 'No_DS' in data[0] else 0,
        "CUFE_DS": str(data[0]['CUFE_DS']) if 'CUFE_DS' in data[0] else 0,
        "Fecha_DS": datetime.datetime.strptime(str(data[0]['Fecha_DS']), "%d/%m/%Y").strftime('%Y-%m-%d') if 'Fecha_DS' in data[0] else 0,
        "condicion_pago": str(data[0]['condicion_pago']) if 'condicion_pago' in data[0] else 0,
        "MotivoNota": str(data[0]['MotivoNota']) if 'MotivoNota' in data[0] else 0,
        "MotivoNotaDesc": get_motivo_venta(str(data[0]['MotivoNota'])) if 'MotivoNota' in data[0] else 0,
        "FormaGeneraTransmi": str(data[0]['FormaGeneraTransmi']) if 'FormaGeneraTransmi' in data[0] else 0,
        "FormaGeneraTransmiDesc": get_froma_genera_transmi(str(data[0]['FormaGeneraTransmi'])) if 'FormaGeneraTransmi' in data[0] else 0

    }


def get_lineas_data(lineas):
    result = []
    for linea in lineas:
        tmp = {
            "Detalle": {
                "Codigo": str(linea['codigoProducto'])  if str(linea['codigoProducto']) != "None" else "",
                "estandarCodigo": str(linea['estandarCodigo'])  if str(linea['estandarCodigo']) != "None" else "",
                "Posicion": str(linea['secuencia']),
                "Cantidad": str(linea['cantidadUnidades']) if str(linea['cantidadUnidades']) != "0.00" else "1.00",
                "PrecioUnitario": format_number(linea['precioVentaUnitario']),
                "SubTotalLinea": format_number(linea['precioTotalSinImpuestos']),
                "ValorTotalItem": format_number(linea['precioTotal']),
                "UnidadMedida": str(linea['unidadMedida']),
                "Descripcion": str(linea['descripcion'])
            },
            "Impuesto": {
                "Valor": format_number(linea['valorTOTALImp']),
                "Tipo": str(linea['codigoTOTALImp']),
                "Nombre": "IVA",
                "Redondeo": "0"
            },
            "Subtotal": {
                "ValorBase":  format_number(linea['baseImponibleTOTALImp']),
                "Porcentaje":  str(linea['porcentajeTOTALImp']),
                "Valor":   format_number(str(linea['valorTOTALImp']))
            },
            "campoAdicional": [
                {
                    "Nombre": "PrecioUnitarioLinea1",
                    "Valor": format_number(linea['precioVentaUnitario'])
                },
                {
                    "Nombre": "ITLinea1",
                    "Valor":  linea['secuencia']
                }
            ]

        }
        result.append(tmp)
    return result


def get_totales(impuestos, client):
    totals = {
        "Bruto":   format_number(client[0]['Bruto'] or 0),
        "BaseImponible":  format_number(float(client[0]['totalBaseImponible'] or '0')),
        "BrutoMasImpuestos":  format_number(float(client[0]['totalBrutoConImpuesto'])),
        "Impuestos": format_number(impuestos['total']),
        "Descuentos": format_number(client[0]['Desc_monto']),
        "Retenciones": format_number(float(float(client[0]['ReteIVA']) + float(client[0]['ReteFuente']) + float(client[0]['ReteICA']))),
        "Cargos": "0.00",
        "General":  format_number(float(client[0]['totalMonto'])),
        "Anticipo": "0.00",
        "Redondeo": format_number(client[0]['RedondeoAplicado']),
        "TotalReteIva": format_number(client[0]['ReteIVA']),
        "TotalReteFuente": format_number(client[0]['ReteFuente']),
        "TotalReteIca": format_number(client[0]['ReteICA'])
    }
    return totals


def get_impuestos(impuesto):
    if len(impuesto) == 0:
        return []
    issuer = {
        "Impuesto": {
            "Valor": format_number(impuesto[0]['valorTOTALImp']),
            "Tipo": "01",
            "Nombre": "IVA",
            "Redondeo": "0",
            "Subtotal": {
                "ValorBase": format_number(impuesto[0]['baseImponibleTOTALImp']),
                "Porcentaje": impuesto[0]['porcentajeTOTALImp'],
                "Valor": format_number(impuesto[0]['valorTOTALImp']),
            }
        },
        "Retencion": {
            "Valor": "0.00",
            "Tipo": "05",
            "Nombre": "ReteIVA",
            "Redondeo": "0",
            "Subtotal": {
                "ValorBase": format_number(impuesto[0]['valorTOTALImp']),
                "Porcentaje": "0.00",
                "Valor": "0.00",
            }
        }
    }
    return issuer


def get_details(impuesto, detalles):

    total = float(detalles[0]['totalMonto'])
    if float(total).is_integer():
        concat = " PESO COLOMBIANO"
    else:
        concat = " CENTAVOS PESO COLOMBIANO"

    details = [
        {
            "nombre": "SubTotal",
            "valor": format_number(detalles[0]['Bruto'] or 0)
        },
        {
            "nombre": "Total",
            "valor": format_number(detalles[0]['totalMonto'])
        },
        {
            "nombre": "NetoAPagar",
            "valor": format_number(detalles[0]['totalMonto'])
        },
        {
            "nombre": "ValorTotalDocumento",
            "valor": format_number(total)
        },
        {
            "nombre": "ValorLetras",
            "valor": str(number_to_letters(float(format_number(total)))).upper() + concat
        },
        {
            "nombre": "Condiciones",
            "valor": detalles[0]['condicion_pago']
        },
        {
            "nombre": "vendedor",
            "valor": detalles[0]['vendedor']
        },
        {
            "nombre": "PuntoVenta",
            "valor": detalles[0]['punto_venta']
        }
    ]
    return details


def format_number(valor):
    return str("{0:.2f}".format(float(valor)))


def get_tax_items(issuer):
    impuestos_full = {}
    retenciones = []
    total = 0

    for item in issuer:
        if item['codigoTOTALImp'] in {'01'}:
            item['DescCodigoTOTALImp'] = get_type_issuer(
                item['codigoTOTALImp'])
            total = total + float(item['valorTOTALImp'])

            if item['valorTOTALImp'] != '0.00':
                if item['codigoTOTALImp'] not in impuestos_full:
                    impuestos_full[item['codigoTOTALImp']] = [
                        {'data': [], 'DescCodigoTOTALImp': item['DescCodigoTOTALImp'], 'codigoTOTALImp':item['codigoTOTALImp'], 'total': float(0)}]

                impuestos_full[item['codigoTOTALImp']][0]['total'] = float(impuestos_full[item['codigoTOTALImp']][0]['total']) + float(item['valorTOTALImp'])
                impuestos_full[item['codigoTOTALImp']][0]['data'].append(item)
        else:
            item['DescCodigoTOTALImp'] = get_type_issuer(
                item['codigoTOTALImp'])
            retenciones.append(item)

    return {'Impuestos': impuestos_full, 'Retenciones': retenciones, 'total': total}


def get_error_message(message):
    try:
        x = re.findall("Rechazo: (.*)", message, flags=re.DOTALL)
        if len(x) == 0:
            return str(message[:253])
        else:
            return str(x[0][:253])
    except Exception as e:
        return 'Error'


def get_type_issuer(type):
    types = {
        "01": "IVA",
        "02": "IC",
        "03": "ICA",
        "04": "INC",
        "05": "ReteIVA",
        "06": "ReteRenta",
        "07": "ReteICA",
        "08": "IC",
        "20": "FtoHorticultura",
        "21": "Timbre",
        "22": "INC",
        "23": "INCarbono",
        "24": "INCombustibles",
        "25": "Sobretasa",
        "26": "Sordicom",
        "30": "IC Datos",
        "ZZ*": "Nombre de la figura tributaria**"
    }
    if type in types:
        return types[type]
    else:
        return ''


def get_discounts(client):
    if client[0]["Desc_monto"] != "0.00":
        return [{
            "ID": "1",
            "Indicador": "false",
            "CodigoDescuento": client[0]["Desc_Codigo"],
            "Justificacion": client[0]["Desc_descripcion"],
            "Porcentaje": format_number(client[0]["Desc_porcentaje"]),
            "Valor": format_number(client[0]["Desc_monto"]),
            "ValorBase": format_number(client[0]["Desc_montoBase"])
        }]

    return []


def set_log_error_data_sap(error, type_desc, data_doc, telegram):
    logging.error(f"ERROR AL OBTENER DATA SAP: {error}")
    message = f"""
    --------------------\n
    {type_desc}: {data_doc['DocNum']} \n
    Error al obtener datos de SAP \n
    Error: {error} \n
    --------------------"""
    telegram.send_message(message)
    telegram.send_message(f"ERROR AL OBTENER DATA SAP PARA XML: {error}")

def set_log_error_data(error, type_desc, data_doc, telegram):
    message = f"""
    --------------------\n         
    {type_desc}: {data_doc['DocNum']} \n
    Error al proccesar datos para XML \n
    Error: {error} \n
    --------------------"""
    telegram.send_message(message)
    telegram.send_message(f"ERROR AL PROCESAR DATA PARA XML: {error}")

def set_log_error_get(error, type_desc, data_doc, telegram):
    logging.error(f"ERROR AL OBTENER XML DESDE CLASE: {error}")
    message = f"""
    --------------------\n"
    {type_desc}: {data_doc['DocNum']} \n
    Error al obtener el XML \n
    Error: {error} \n
    --------------------"""
    telegram.send_message(message)
    telegram.send_message(f"ERROR AL OBTENER XML: {error}")


def set_log_error_send(error, type_desc, data_doc, telegram):
    logging.error(f"ERROR AL ENVIAR XML: {error}")
    message = f"""
    --------------------\n
    {type_desc}: {data_doc['DocNum']} \n
    'Error al enviar el XML \n
     Error: {error} \n"
    --------------------"""
    telegram.send_message(message)

def get_type(type):
    types = {
        "FACT": "13",
        "NC": "14",
        "ND": "13_ND",
        "DS": "18",
        "NADS": "19"
    }
    if type in types:
        return types[type]
    else:
        return ''


def get_motivo_venta(type):
    types = {
        "1": "Devolución parcial de los bienes y/o no aceptación parcial del servicio",
        "2": "Anulación del documento soporte en adquisiciones efectuadas a sujetos no obligados a expedir factura de venta o documento equivalente",
        "3": "Rebaja o descuento parcial o total",
        "4": "Ajuste de precio",
        "5": "Otros"
    }
    if type in types:
        return types[type]
    else:
        return ''

def get_froma_genera_transmi(type):
    types = {
        "1": "Devolución parcial de los bienes y/o no aceptación parcial del servicio",
        "2": "Acumulado Semanal"
    }
    if type in types:
        return types[type]
    else:
        return ''

def set_log_status(status, responde_envio, sap, type, type_desc, data_doc, telegram):
    try:
        if status:
            if 'isSuccess' in responde_envio:
                if sap.get_status_log(get_type(type), data_doc['DocEntry'], str(responde_envio['UUID'])):
                    sap.set_estado_doc(
                        data_doc['DocEntry'], {
                            'status': (200),
                            'message': 'OK',
                            'uuid': str(responde_envio['UUID'])
                        },
                        type
                    )
            else:
                if sap.get_status_log(get_type(type), data_doc['DocEntry'], get_error_message(responde_envio['eventItems'][0]['shortDescription'])):
                    sap.set_estado_doc(
                        data_doc['DocEntry'], {
                            'status': (400),
                            'message': get_error_message(responde_envio['eventItems'][0]['shortDescription'])
                        },
                        type
                    )
                check_log = sap.get_log_telegram(data_doc['DocEntry'])
                if not check_log:
                    message = f"""
                    --------------------\n
                    {type_desc}: {data_doc['DocNum']} \n
                    {responde_envio['eventItems'][0]['shortDescription']} \n
                    --------------------\n
                    """
                    telegram.send_message(message)
                    sap.set_log_telegram(data_doc['DocEntry'])
        else:
            check_log = sap.get_log_telegram(data_doc['DocEntry'])
            if not check_log:
                sap.set_log_telegram(data_doc['DocEntry'])
                message = f"""
                    --------------------\n
                    {type_desc}: {data_doc['DocNum']} \n
                    Error al contactar el api de Facture
                    {responde_envio['error']} \n
                    --------------------\n
                    """
                telegram.send_message(message)
    except Exception as e:
        logging.error(f"ERROR AL ENVIAR XML: {e}")


class DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        # 👇️ if passed in object is instance of Decimal
        # convert it to a string
        if isinstance(obj, Decimal):
            return str(obj)
        # 👇️ otherwise use the default behavior
        return json.JSONEncoder.default(self, obj)
