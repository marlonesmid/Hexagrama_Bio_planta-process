
import sys
import os
import requests
import json
import locale
import time
from datetime import datetime, date
from lxml import etree
from lxml.builder import ElementMaker
from datetime import datetime
import config.config as config
import logging
import uuid
import http.client
import ssl

sys.path.append(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
locale.setlocale(locale.LC_TIME, 'Spanish_Colombia')


try:
    ssl._create_unverified_context
except AttributeError:
    pass
else:
    ssl._create_default_https_context = ssl._create_unverified_context


class Facture():
    # Request headers

    __accessToken = None

    def __init__(self):
        self.facture = None

    def getToken(self):
        return self.__accessToken

    def autenticate(self):
        logging.info("Autenticating...")

        payload = json.dumps({
            "u": config.API_USERNAME,
            "p": config.API_PASSWORD,
            "t": config.API_TENANT_ID
        })

        headers = {
            'Content-Type': 'application/json',
            'X-Who': config.API_SUBSCRIPTION_KEY,
        }

        logging.info("URL: "+ config.API_BASE_URL)
        logging.info("API_USERNAME: "+ config.API_USERNAME)
        logging.info("API_PASSWORD: "+ config.API_PASSWORD)
        logging.info("API_TENANT_ID: "+ config.API_TENANT_ID)
        logging.info("API_SUBSCRIPTION_KEY: "+ config.API_SUBSCRIPTION_KEY)

        # try:
            
        #     try:
        #         ssl._create_unverified_context
        #     except AttributeError:
        #         pass
        #     else:
        #         ssl._create_default_https_context = ssl._create_unverified_context

        #     conn = http.client.HTTPSConnection(config.API_BASE_URL.replace('https://',''), port=443)

        #     conn.request("POST", "/auth/login", payload, headers)
        #     res = conn.getresponse()
        #     data = res.read()

        #     decoded_data = data.decode("utf-8") 
        #     dict_data = json.loads(decoded_data)

        #     if (dict_data['accessToken'] != ''):
        #         self.__accessToken = dict_data['accessToken']
        #         logging.info("Autenticated")
        #         return True

        # except Exception as e:
        #     logging.error("[Error {0}] {1}".format(e.errno, e.strerror))
        #     return False
        try:
            api_reponse = requests.post(
                config.API_BASE_URL + '/auth/login',
                headers=headers,
                data=payload,
                verify=False
            )
            api_response_data = api_reponse.json()

            if (api_response_data['accessToken'] != ''):
                self.__accessToken = api_response_data['accessToken']
                logging.info("Autenticated")
                return True
        except Exception as e:
            logging.error("[Error {0}] {1}".format(e.errno, e.strerror))
            return False

    def get_xml_fa(self, client,  lines, details, totals, issuer, discounts, DocNum):
        factura = ElementMaker()
        elemento = ElementMaker()

        if config.APP_PRODUCTION is False:
            client['Mails'] = config.APP_MAIL_TEST
            client['Numero'] = str(client['Numero']).replace(
                '-', '').replace('FE', config.CLIENTE_DATA['PREFIJO_FAC'])

        root = None
        root = factura.Factura(
            factura.Cabecera({
                # OBLIGATORIO
                "Numero": str(client['Numero']).replace("-", ""),
                "FechaEmision": client['FechaEmision'],  # OBLIGATORIO
                "Vencimiento": client['Vencimiento'],
                "HoraEmision": client['HoraEmision'],  # OBLIGATORIO
                "Observaciones": client['Observaciones'],
                # OBLIGATORIO - 2.3 - Factura electrónica de Venta
                "TipoFactura": client['TipoFactura'],
                # OBLIGATORIO - 4.4.1. - Crédito
                "FormaDePago": client['FormaDePago'],
                "TipoOperacion": "10",  # OBLIGATORIO -  2.5.1. - Estándar
                "OrdenCompra": "",  # Orden de compra relacionada al documento
            }),
            factura.NumeracionDIAN({
                # OBLIGATORIO
                "NumeroResolucion": config.CLIENTE_DATA['NUMERO_RESOLUCION'],
                "FechaInicio": config.CLIENTE_DATA['FECHAINICIO'],
                "FechaFin": config.CLIENTE_DATA['FECHAFIN'],  # OBLIGATORIO
                # OBLIGATORIO
                "PrefijoNumeracion": config.CLIENTE_DATA['PREFIJO_FAC'],
                # OBLIGATORIO
                "ConsecutivoInicial": config.CLIENTE_DATA['CONSECUTIVOINICIAL'],
                "ConsecutivoFinal": config.CLIENTE_DATA['CONSECUTIVOFINAL'],
            }),
            factura.Notificacion({
                "Tipo": "Mail",  # No es Obligatorio por la DIAN es mas por ejemplo
                "De": ""
            },
                *[
                    elemento.Para(item)
                    for item in client['Mails']
            ],
            ),
            factura.Emisor({
                # OBLIGATORIO -  3.3 - Persona Jurídica y asimiladas
                "TipoPersona": config.CLIENTE_DATA['TIPO_PERSONA'],
                "RazonSocial": config.CLIENTE_DATA['RAZON_SOCIAL'],
                "TipoRegimen": config.CLIENTE_DATA['TIPO_REGIMEN'],
                # OBLIGATORIO - 3.1. - NIT
                "TipoIdentificacion": config.CLIENTE_DATA['TIPO_DOCUMENTO'],
                "Numero": config.CLIENTE_DATA['NIT'],
                "DV": config.CLIENTE_DATA['DV']
            },
                elemento.NombresComerciales(
                    elemento.NombreComercial(
                        config.CLIENTE_DATA['RAZON_SOCIAL'],)
            ),
                factura.ObligacionesEmisor({
                    "CodigoObligacion": "O-15",
                }),
                factura.ObligacionesEmisor({
                    "CodigoObligacion": "0-23",
                }),
                factura.TributoEmisor({
                    "CodigoTributo": "01",
                    "NombreTributo": "IVA",
                }),
                factura.Direccion({
                    "CodigoPais": config.CLIENTE_DATA['PAIS'],
                    "NombrePais": config.CLIENTE_DATA['NOMBRE_PAIS'],
                    "IdiomaPais": client['Direccion']['IdiomaPais'] or '',
                    "CodigoMunicipio": config.CLIENTE_DATA['CODIO_MUNICIPIO'],
                    "NombreCiudad": config.CLIENTE_DATA['CIUDAD'],
                    "CodigoPostal": config.CLIENTE_DATA['CODIGO_POSTAL'],
                    "NombreDepartamento": config.CLIENTE_DATA['DEPARTAMENTO'],
                    "CodigoDepartamento": config.CLIENTE_DATA['CODIO_DEPARTAMENTO'],
                    "Direccion": config.CLIENTE_DATA['DIRECCION']
                })
            ),
            factura.Cliente({
                "TipoPersona": client['TipoPersona'],
                "TipoRegimen": client['TipoRegimen'],
                "TipoIdentificacion": client['TipoIdentificacion'],
                "NumeroIdentificacion": client['NumeroIdentificacion'],
                "DV": client['DV'],
                "RazonSocial": client['RazonSocial'],
                "NombreComercial": client['NombreComercial'],
                "NumeroMatriculaMercantil": client['NumeroMatriculaMercantil'],
            },
                elemento.Direccion({
                    "CodigoPais": client['Direccion']['CodigoPais'],
                    "NombrePais": client['Direccion']['NombrePais'],
                    "IdiomaPais": client['Direccion']['IdiomaPais'],
                    "CodigoMunicipio": client['Direccion']['CodigoMunicipio'],
                    "NombreCiudad": client['Direccion']['NombreCiudad'],
                    "CodigoPostal": client['Direccion']['CodigoPostal'],
                    "NombreDepartamento": client['Direccion']['NombreDepartamento'],
                    "CodigoDepartamento": client['Direccion']['CodigoDepartamento'],
                    "Direccion": client['Direccion']['Direccion'],
                }),
                elemento.ObligacionesCliente(
                elemento.CodigoObligacion(client['CodigoObligacion'])
            ),
                elemento.DireccionFiscal({
                    "CodigoPais": client['DireccionFiscal']['CodigoPais'],
                    "NombrePais": client['DireccionFiscal']['NombrePais'],
                    "IdiomaPais": client['DireccionFiscal']['IdiomaPais'],
                    "CodigoMunicipio": client['DireccionFiscal']['CodigoMunicipio'],
                    "NombreCiudad": client['DireccionFiscal']['NombreCiudad'],
                    "CodigoPostal": client['DireccionFiscal']['CodigoPostal'],
                    "NombreDepartamento": client['DireccionFiscal']['NombreDepartamento'],
                    "CodigoDepartamento": client['DireccionFiscal']['CodigoDepartamento'],
                    "Direccion": client['DireccionFiscal']['Direccion'],
                }),
            ),
            *[
                factura.Linea(
                    elemento.Detalle({
                        "Codigo": item['Detalle']['Codigo'],
                        "Posicion": item['Detalle']['Posicion'],
                        "Cantidad": item['Detalle']['Cantidad'],
                        "PrecioUnitario": item['Detalle']['PrecioUnitario'],
                        "SubTotalLinea": item['Detalle']['SubTotalLinea'],
                        "ValorTotalItem": item['Detalle']['ValorTotalItem'],
                        "UnidadMedida": item['Detalle']['UnidadMedida'],
                        "Descripcion": item['Detalle']['Descripcion']
                    }),
                    elemento.Impuestos(
                        elemento.Impuesto({
                            "Valor": item['Impuesto']['Valor'],
                            "Tipo": item['Impuesto']['Tipo'],
                            "Nombre": item['Impuesto']['Nombre'],
                            "Redondeo": item['Impuesto']['Redondeo'],
                        },
                            elemento.Subtotal({
                                "ValorBase": '0.00' if item['Subtotal']['Valor'] == '0.00' else item['Subtotal']['ValorBase'],
                                "Porcentaje": format_number(item['Subtotal']['Porcentaje']),
                                "Valor": item['Subtotal']['Valor'],
                            })
                        )

                    ),
                    elemento.Descuento(),
                    elemento.Cargo(),
                    elemento.ItemsAdicionales(),
                    elemento.DatosAdicionales(
                        *[
                            elemento.campoAdicional({
                                "Nombre": str(campo['Nombre']),
                                "Valor": str(campo['Valor']),
                            })
                            for campo in item['campoAdicional']
                        ]
                    )
                )
                for item in lines
            ],
            factura.TasaDeCambioAlterna({
                "MonedaOrigen": "",
                "MonedaDestino": "",
                "ValorTasaDeCambio": "",
                "FechaTasaCambioAlterna": "",
            }),
            factura.Impuestos(
                *[
                    elemento.Impuesto({
                        "Valor":  format_number(issuer['Impuestos'][issuer_item][0]['total']),
                        "Tipo": issuer['Impuestos'][issuer_item][0]['codigoTOTALImp'],
                        "Nombre": issuer['Impuestos'][issuer_item][0]['DescCodigoTOTALImp'],
                        "Redondeo": format_number(0),
                    },
                        *[elemento.Subtotal({
                            "ValorBase":  format_number(item['baseImponibleTOTALImp']),
                            "Porcentaje": format_number(item['porcentajeTOTALImp']),
                            "Valor":  format_number(item['valorTOTALImp']),
                        })
                        for item in issuer['Impuestos'][issuer_item][0]['data']
                    ]
                    )
                    for issuer_item in issuer['Impuestos']]
            ),
            factura.Retenciones(
                *[
                    elemento.Retencion({
                        "Valor": issuer_item['valorTOTALImp'],
                        "Tipo": issuer_item['codigoTOTALImp'],
                        "Nombre":  issuer_item['DescCodigoTOTALImp'],
                        "Redondeo":  format_number(0),
                    },
                        elemento.Subtotal({
                            "ValorBase":  issuer_item['baseImponibleTOTALImp'],
                            "Porcentaje": format_number(issuer_item['porcentajeTOTALImp']),
                            "Valor": issuer_item['valorTOTALImp'],
                        })
                    )
                    for issuer_item in issuer['Retenciones']]

            ),
            factura.DescuentosOCargos(
                *[
                    elemento.DescuentoOCargo({
                        "Indicador": "false",
                        "CodigoDescuento": item["CodigoDescuento"],
                        "Justificacion": item["Justificacion"],
                        "Porcentaje":  format_number(item["Porcentaje"]),
                        "Valor": item["Valor"],
                        "ValorBase": item["ValorBase"]
                    })
                    for item in discounts
                ]
            ),
            factura.Generales(),
            factura.Totales({
                "Bruto": totals['Bruto'],
                "BaseImponible": totals['BaseImponible'],
                "BrutoMasImpuestos": totals['BrutoMasImpuestos'],
                "Impuestos": totals['Impuestos'],
                "Descuentos": totals['Descuentos'],
                "Retenciones": totals['Retenciones'],
                "Cargos": totals['Cargos'],
                "General": totals['General'],
                "Anticipo": totals['Anticipo'],
                "Redondeo": format_number(0),
                "TotalReteIva": totals['TotalReteIva'],
                "TotalReteFuente": totals['TotalReteFuente'],
                "TotalReteIca": totals['TotalReteIca']
            }),
            factura.Extensiones(
                elemento.DatosAdicionales(
                    *[
                        elemento.campoAdicional({
                            "nombre": item['nombre'], "valor": item['valor'] or ''
                        })
                        for item in details
                    ],
                )
            )

        )

        if config.APP_SAVE_XML:
            TODAY = str(datetime.today().date())
            path_app = config.APP_PATH.replace('/', os.sep)
            xml_date = str(date.today().strftime("%Y-%B")).upper()
            file_name = os.path.join(path_app, "files", xml_date)
            doc_path = os.path.join(file_name, "invoices", str(TODAY))

            if not os.path.isdir(file_name):
                os.makedirs(file_name)
                os.makedirs(os.path.join(file_name, "invoices"))

            if not os.path.isdir(doc_path):
                os.makedirs(doc_path, exist_ok=True)

            remove_files_interval(os.path.join(file_name, "invoices"))

            xml_name = f"{str(config.CLIENTE_DATA['RAZON_SOCIAL'])}-{str(DocNum)}.xml"

            etree.ElementTree(root).write(
                f"{doc_path}/{xml_name}",
                xml_declaration=True,
                encoding='UTF-8',
                standalone=False,
                pretty_print=True
            )

        return etree.tostring(
            root,
            xml_declaration=True,
            pretty_print=True,
            encoding='UTF-8'
        ).decode()

    def get_xml_nc(self, client,  lines, details, totals, issuer, discounts, DocNum):
        NotaCredito = ElementMaker()
        elemento = ElementMaker()

        facturas_relacionadas = {}
        # Verificación del tipo de operación y creación del elemento FacturaRelacionada
        if int(client['TipoOperacion']) == 20:
            facturas_relacionadas = elemento.FacturaRelacionada(
                Numero=client['No_FV'],
                CUFE=client['CUFE_FV'],
                FechaEmisionFA=client['FechaEmisionFA']
            )             

        if config.APP_PRODUCTION is False:
            client['Mails'] = config.APP_MAIL_TEST

        root = None
        root = NotaCredito.NotaCredito(
            NotaCredito.Cabecera({
                # OBLIGATORIO
                "Numero": str(client['Numero']).replace("-", ""),
                "FechaEmision": client['FechaEmision'],  # OBLIGATORIO
                "Vencimiento": client['Vencimiento'],
                "HoraEmision": client['HoraEmision'],  # OBLIGATORIO
                # OBLIGATORIO - 2.3 - Factura electrónica de Venta
                "Observaciones": client['Observaciones'],
                # OBLIGATORIO - 4.4.1. - Crédito
                "MonedaNota": client['Moneda'],
                "Prefijo": client['Prefijo'],
                "TipoNota": str(91),
                "FormaDePago": client['FormaDePago'],
                # OBLIGATORIO -  2.5.2 // Cambiar
                "TipoOperacion": client['TipoOperacion'],
                "OrdenCompra": "",  # Orden de compra relacionada al documento
                "LineasDeNota": ""
            }),            
            NotaCredito.FacturasRelacionadas(facturas_relacionadas) if facturas_relacionadas is not None else {},
            NotaCredito.ReferenciasNotas(
                elemento.ReferenciaNota({
                    "FacturaAsociada": client['FacturaAsociada'],
                    "CodigoNota": client['CodigoNota'],
                    "DescripcionNota": client['DescripcionNota']
                })
            ),
            NotaCredito.Notificacion({
                "Tipo": "Mail",  # No es Obligatorio por la DIAN es mas por ejemplo
                "De": ""
            },
                *[
                    elemento.Para(item)
                    for item in client['Mails']
            ],
            ),
            NotaCredito.Emisor({
                # OBLIGATORIO -  3.3 - Persona Jurídica y asimiladas
                "TipoPersona": config.CLIENTE_DATA['TIPO_PERSONA'],
                "RazonSocial": config.CLIENTE_DATA['RAZON_SOCIAL'],
                "TipoRegimen": config.CLIENTE_DATA['TIPO_REGIMEN'],
                # OBLIGATORIO - 3.1. - NIT
                "TipoIdentificacion": config.CLIENTE_DATA['TIPO_DOCUMENTO'],
                "Numero": config.CLIENTE_DATA['NIT'],
                "DV": config.CLIENTE_DATA['DV']
            },
                elemento.Nombre(
                    elemento.NombreComercial(
                        config.CLIENTE_DATA['RAZON_SOCIAL'],)
            ),
                NotaCredito.TributoEmisor({
                    "CodigoTributo": "01",
                    "NombreTributo": "IVA",
                }),
                NotaCredito.Direccion({
                    "CodigoPais": config.CLIENTE_DATA['PAIS'],
                    "NombrePais": config.CLIENTE_DATA['NOMBRE_PAIS'],
                    "IdiomaPais": client['Direccion']['IdiomaPais'] or '',
                    "CodigoMunicipio": config.CLIENTE_DATA['CODIO_MUNICIPIO'],
                    "NombreCiudad": config.CLIENTE_DATA['CIUDAD'],
                    "CodigoPostal": config.CLIENTE_DATA['CODIGO_POSTAL'],
                    "NombreDepartamento": config.CLIENTE_DATA['DEPARTAMENTO'],
                    "CodigoDepartamento": config.CLIENTE_DATA['CODIO_DEPARTAMENTO'],
                    "Direccion": config.CLIENTE_DATA['DIRECCION']
                })
            ),
            NotaCredito.Cliente({
                "TipoPersona": client['TipoPersona'],
                "TipoRegimen": client['TipoRegimen'],
                "TipoIdentificacion": client['TipoIdentificacion'],
                "NumeroIdentificacion": client['NumeroIdentificacion'],
                "DV": client['DV'],
                "RazonSocial": client['RazonSocial'],
                "NombreComercial": client['NombreComercial'],
                "NumeroMatriculaMercantil": client['NumeroMatriculaMercantil'],
            },
                elemento.Direccion({
                    "CodigoPais": client['Direccion']['CodigoPais'],
                    "NombrePais": client['Direccion']['NombrePais'],
                    "IdiomaPais": client['Direccion']['IdiomaPais'],
                    "CodigoMunicipio": client['Direccion']['CodigoMunicipio'],
                    "NombreCiudad": client['Direccion']['NombreCiudad'],
                    "CodigoPostal": client['Direccion']['CodigoPostal'],
                    "NombreDepartamento": client['Direccion']['NombreDepartamento'],
                    "CodigoDepartamento": client['Direccion']['CodigoDepartamento'],
                    "Direccion": client['Direccion']['Direccion'],
                }),
                elemento.ObligacionesCliente(
                elemento.CodigoObligacion(client['CodigoObligacion']))
            ),
            *[
                NotaCredito.Linea(
                    elemento.Detalle({
                        "Codigo": item['Detalle']['Codigo'],
                        "Posicion": item['Detalle']['Posicion'],
                        "Cantidad": item['Detalle']['Cantidad'],
                        "PrecioUnitario": item['Detalle']['PrecioUnitario'],
                        "SubTotalLinea": item['Detalle']['SubTotalLinea'],
                        "ValorTotalItem": item['Detalle']['ValorTotalItem'],
                        "UnidadMedida": item['Detalle']['UnidadMedida'],
                        "Descripcion": item['Detalle']['Descripcion']
                    }),
                    elemento.Impuestos(
                        elemento.Impuesto({
                            "Valor": item['Impuesto']['Valor'],
                            "Tipo": item['Impuesto']['Tipo'],
                            "Nombre": item['Impuesto']['Nombre'],
                            "Redondeo": item['Impuesto']['Redondeo'],
                        },
                            elemento.Subtotal({
                                "ValorBase": '0.00' if item['Subtotal']['Valor'] == '0.00' else item['Subtotal']['ValorBase'],
                                "Porcentaje": format_number(item['Subtotal']['Porcentaje']),
                                "Valor": item['Subtotal']['Valor'],
                            })
                        )

                    ),
                    elemento.Descuento(),
                    elemento.Cargo(),
                    elemento.ItemsAdicionales(),
                    elemento.DatosAdicionales(
                        *[
                            elemento.campoAdicional({
                                "Nombre": str(campo['Nombre']),
                                "Valor": str(campo['Valor']),
                            })
                            for campo in item['campoAdicional']
                        ]
                    )
                )
                for item in lines
            ],
            NotaCredito.TasaDeCambioAlterna({
                "MonedaOrigen": "",
                "MonedaDestino": "",
                "ValorTasaDeCambio": "",
                "FechaTasaCambioAlterna": "",
            }),
            NotaCredito.Impuestos(
                *[
                    elemento.Impuesto({
                        "Valor":  format_number(issuer['Impuestos'][issuer_item][0]['total']),
                        "Tipo": issuer['Impuestos'][issuer_item][0]['codigoTOTALImp'],
                        "Nombre": issuer['Impuestos'][issuer_item][0]['DescCodigoTOTALImp'],
                        "Redondeo": format_number(0),
                    },
                        *[elemento.Subtotal({
                            "ValorBase":  format_number(item['baseImponibleTOTALImp']),
                            "Porcentaje": format_number(item['porcentajeTOTALImp']),
                            "Valor":  format_number(item['valorTOTALImp']),
                        })
                        for item in issuer['Impuestos'][issuer_item][0]['data']
                    ]
                    )
                    for issuer_item in issuer['Impuestos']]
            ),
            NotaCredito.Retenciones(
                *[
                    elemento.Retencion({
                        "Valor": issuer_item['valorTOTALImp'],
                        "Tipo": issuer_item['codigoTOTALImp'],
                        "Nombre":  issuer_item['DescCodigoTOTALImp'],
                        "Redondeo":  format_number(0),
                    },
                        elemento.Subtotal({
                            "ValorBase":  issuer_item['baseImponibleTOTALImp'],
                            "Porcentaje": format_number(issuer_item['porcentajeTOTALImp']),
                            "Valor": issuer_item['valorTOTALImp'],
                        })
                    )
                    for issuer_item in issuer['Retenciones']]

            ),
            NotaCredito.DescuentosOCargos(
                *[
                    elemento.DescuentoOCargo({
                        "Indicador": "false",
                        "CodigoDescuento": item["CodigoDescuento"],
                        "Justificacion": item["Justificacion"],
                        "Porcentaje":  format_number(item["Porcentaje"]),
                        "Valor": item["Valor"],
                        "ValorBase": item["ValorBase"]
                    })
                    for item in discounts
                ]
            ),
            NotaCredito.Generales(),
            NotaCredito.Totales({
                "Bruto": totals['Bruto'],
                "BaseImponible": totals['BaseImponible'],
                "BrutoMasImpuestos": totals['BrutoMasImpuestos'],
                "Impuestos": totals['Impuestos'],
                "Descuentos": totals['Descuentos'],
                "Retenciones": totals['Retenciones'],
                "Cargos": totals['Cargos'],
                "General": totals['General'],
                "Anticipo": totals['Anticipo'],
                "Redondeo": format_number(0),
                "TotalReteIva": totals['TotalReteIva'],
                "TotalReteFuente": totals['TotalReteFuente'],
                "TotalReteIca": totals['TotalReteIca']
            }),
            NotaCredito.Extensiones(
                elemento.DatosAdicionales(
                    *[
                        elemento.campoAdicional({
                            "nombre": item['nombre'], "valor": item['valor'] or ''
                        })
                        for item in details
                    ],
                )
            )

        )

        if config.APP_SAVE_XML:
            TODAY = str(datetime.today().date())
            path_app = config.APP_PATH.replace('/', os.sep)
            xml_date = str(date.today().strftime("%Y-%B")).upper()
            file_name = os.path.join(path_app, "files", xml_date)
            doc_path = os.path.join(file_name, "credit_notes", str(TODAY))

            if not os.path.isdir(file_name):
                os.makedirs(file_name)
                os.makedirs(os.path.join(file_name, "credit_notes"))

            if not os.path.isdir(doc_path):
                os.makedirs(doc_path, exist_ok=True)
            remove_files_interval(os.path.join(file_name, "credit_notes"))

            xml_name = f"{str(config.CLIENTE_DATA['RAZON_SOCIAL'])}-{str(DocNum)}.xml"

            etree.ElementTree(root).write(
                f"{doc_path}/{xml_name}",
                xml_declaration=True,
                encoding='UTF-8',
                standalone=False,
                pretty_print=True
            )

        return etree.tostring(
            root,
            xml_declaration=True,
            pretty_print=True,
            encoding='UTF-8'
        ).decode()

    def get_xml_nd(self, client,  lines, details, totals, issuer, discounts, DocNum):
        NotaDebito = ElementMaker()
        elemento = ElementMaker()

        facturas_relacionadas = {}
        if int(client['TipoOperacion']) == 30:
            facturas_relacionadas = {
                'Numero': client['No_FV'],
                'CUFE':  client['CUFE_FV']
            }

        if config.APP_PRODUCTION is False:
            client['Mails'] = config.APP_MAIL_TEST

        root = None
        root = NotaDebito.NotaDebito(
            NotaDebito.Cabecera({
                # OBLIGATORIO
                "Numero": str(client['Numero']).replace("-", ""),
                "FechaEmision": client['FechaEmision'],  # OBLIGATORIO
                "Vencimiento": client['Vencimiento'],
                "HoraEmision": client['HoraEmision'],  # OBLIGATORIO
                # OBLIGATORIO - 2.3 - Factura electrónica de Venta
                "Observaciones": client['Observaciones'],
                # OBLIGATORIO - 4.4.1. - Crédito
                "MonedaNota": client['Moneda'],
                "Prefijo": client['Prefijo'],
                "TipoNota": str(92),
                "FormaDePago": client['FormaDePago'],
                # OBLIGATORIO -  2.5.2 // Cambiar
                "TipoOperacion": client['TipoOperacion'],
                "OrdenCompra": "",  # Orden de compra relacionada al documento
                "LineasDeNota": ""
            }),
            NotaDebito.FacturasRelacionadas(facturas_relacionadas) if len(
                facturas_relacionadas) > 0 else {},
            NotaDebito.Notificacion({
                "Tipo": "Mail",  # No es Obligatorio por la DIAN es mas por ejemplo
                "De": ""
            },
                *[
                    elemento.Para(item)
                    for item in client['Mails']
            ],
            ),
            NotaDebito.Emisor({
                # OBLIGATORIO -  3.3 - Persona Jurídica y asimiladas
                "TipoPersona": config.CLIENTE_DATA['TIPO_PERSONA'],
                "RazonSocial": config.CLIENTE_DATA['RAZON_SOCIAL'],
                "TipoRegimen": config.CLIENTE_DATA['TIPO_REGIMEN'],
                # OBLIGATORIO - 3.1. - NIT
                "TipoIdentificacion": config.CLIENTE_DATA['TIPO_DOCUMENTO'],
                "Numero": config.CLIENTE_DATA['NIT'],
                "DV": config.CLIENTE_DATA['DV']
            },
                elemento.Nombre(
                    elemento.NombreComercial(
                        config.CLIENTE_DATA['RAZON_SOCIAL'],)
            ),
                NotaDebito.TributoEmisor({
                    "CodigoTributo": "01",
                    "NombreTributo": "IVA",
                }),
                NotaDebito.Direccion({
                    "CodigoPais": config.CLIENTE_DATA['PAIS'],
                    "NombrePais": config.CLIENTE_DATA['NOMBRE_PAIS'],
                    "IdiomaPais": client['Direccion']['IdiomaPais'] or '',
                    "CodigoMunicipio": config.CLIENTE_DATA['CODIO_MUNICIPIO'],
                    "NombreCiudad": config.CLIENTE_DATA['CIUDAD'],
                    "CodigoPostal": config.CLIENTE_DATA['CODIGO_POSTAL'],
                    "NombreDepartamento": config.CLIENTE_DATA['DEPARTAMENTO'],
                    "CodigoDepartamento": config.CLIENTE_DATA['CODIO_DEPARTAMENTO'],
                    "Direccion": config.CLIENTE_DATA['DIRECCION']
                })
            ),
            NotaDebito.Cliente({
                "TipoPersona": client['TipoPersona'] or '',
                "TipoRegimen": client['TipoRegimen'] or '',
                "TipoIdentificacion": client['TipoIdentificacion'] or '',
                "NumeroIdentificacion": client['NumeroIdentificacion'] or '',
                "DV": client['DV'] or '',
                "RazonSocial": client['RazonSocial'] or '',
                "NombreComercial": client['NombreComercial'] or '',
                "NumeroMatriculaMercantil": client['NumeroMatriculaMercantil'] or '',
            },
                elemento.Direccion({
                    "CodigoPais": client['Direccion']['CodigoPais'],
                    "NombrePais": client['Direccion']['NombrePais'],
                    "IdiomaPais": client['Direccion']['IdiomaPais'],
                    "CodigoMunicipio": client['Direccion']['CodigoMunicipio'],
                    "NombreCiudad": client['Direccion']['NombreCiudad'],
                    "CodigoPostal": client['Direccion']['CodigoPostal'],
                    "NombreDepartamento": client['Direccion']['NombreDepartamento'],
                    "CodigoDepartamento": client['Direccion']['CodigoDepartamento'],
                    "Direccion": client['Direccion']['Direccion'],
                }),
                elemento.ObligacionesCliente(
                elemento.CodigoObligacion(client['CodigoObligacion']))
            ),
            *[
                NotaDebito.Linea(
                    elemento.Detalle({
                        "Codigo": item['Detalle']['Codigo'],
                        "Posicion": item['Detalle']['Posicion'],
                        "Cantidad": item['Detalle']['Cantidad'],
                        "PrecioUnitario": item['Detalle']['PrecioUnitario'],
                        "SubTotalLinea": item['Detalle']['SubTotalLinea'],
                        "ValorTotalItem": item['Detalle']['ValorTotalItem'],
                        "UnidadMedida": item['Detalle']['UnidadMedida'],
                        "Descripcion": item['Detalle']['Descripcion']
                    }),
                    elemento.Impuestos(
                        elemento.Impuesto({
                            "Valor": item['Impuesto']['Valor'],
                            "Tipo": item['Impuesto']['Tipo'],
                            "Nombre": item['Impuesto']['Nombre'],
                            "Redondeo": item['Impuesto']['Redondeo'],
                        },
                            elemento.Subtotal({
                                "ValorBase": '0.00' if item['Subtotal']['Valor'] == '0.00' else item['Subtotal']['ValorBase'],
                                "Porcentaje": format_number(item['Subtotal']['Porcentaje']),
                                "Valor": item['Subtotal']['Valor'],
                            })
                        )

                    ),
                    elemento.Descuento(),
                    elemento.Cargo(),
                    elemento.ItemsAdicionales(),
                    elemento.DatosAdicionales(
                        *[
                            elemento.campoAdicional({
                                "Nombre": str(campo['Nombre']),
                                "Valor": str(campo['Valor']),
                            })
                            for campo in item['campoAdicional']
                        ]
                    )
                )
                for item in lines
            ],
            NotaDebito.TasaDeCambioAlterna({
                "MonedaOrigen": "",
                "MonedaDestino": "",
                "ValorTasaDeCambio": "",
                "FechaTasaCambioAlterna": "",
            }),
            NotaDebito.Impuestos(
                *[
                    elemento.Impuesto({
                        "Valor":  format_number(issuer['Impuestos'][issuer_item][0]['total']),
                        "Tipo": issuer['Impuestos'][issuer_item][0]['codigoTOTALImp'],
                        "Nombre": issuer['Impuestos'][issuer_item][0]['DescCodigoTOTALImp'],
                        "Redondeo": format_number(0),
                    },
                        *[elemento.Subtotal({
                            "ValorBase":  format_number(item['baseImponibleTOTALImp']),
                            "Porcentaje": format_number(item['porcentajeTOTALImp']),
                            "Valor":  format_number(item['valorTOTALImp']),
                        })
                        for item in issuer['Impuestos'][issuer_item][0]['data']
                    ]
                    )
                    for issuer_item in issuer['Impuestos']]
            ),
            NotaDebito.Retenciones(
                *[
                    elemento.Retencion({
                        "Valor": issuer_item['valorTOTALImp'],
                        "Tipo": issuer_item['codigoTOTALImp'],
                        "Nombre":  issuer_item['DescCodigoTOTALImp'],
                        "Redondeo":  format_number(0),
                    },
                        elemento.Subtotal({
                            "ValorBase":  issuer_item['baseImponibleTOTALImp'],
                            "Porcentaje": format_number(issuer_item['porcentajeTOTALImp']),
                            "Valor": issuer_item['valorTOTALImp'],
                        })
                    )
                    for issuer_item in issuer['Retenciones']]

            ),
            NotaDebito.DescuentosOCargos(
                *[
                    elemento.DescuentoOCargo({
                        "Indicador": "false",
                        "CodigoDescuento": item["CodigoDescuento"],
                        "Justificacion": item["Justificacion"],
                        "Porcentaje":  format_number(item["Porcentaje"]),
                        "Valor": item["Valor"],
                        "ValorBase": item["ValorBase"]
                    })
                    for item in discounts
                ]
            ),
            NotaDebito.Generales(),
            NotaDebito.Totales({
                "Bruto": totals['Bruto'],
                "BaseImponible": totals['BaseImponible'],
                "BrutoMasImpuestos": totals['BrutoMasImpuestos'],
                "Impuestos": totals['Impuestos'],
                "Descuentos": totals['Descuentos'],
                "Retenciones": totals['Retenciones'],
                "Cargos": totals['Cargos'],
                "General": totals['General'],
                "Anticipo": totals['Anticipo'],
                "Redondeo": format_number(0),
                "TotalReteIva": totals['TotalReteIva'],
                "TotalReteFuente": totals['TotalReteFuente'],
                "TotalReteIca": totals['TotalReteIca']
            }),
            NotaDebito.Extensiones(
                elemento.DatosAdicionales(
                    *[
                        elemento.campoAdicional({
                            "nombre": item['nombre'], "valor": item['valor'] or ''
                        })
                        for item in details
                    ],
                )
            )

        )

        if config.APP_SAVE_XML:
            TODAY = str(datetime.today().date())
            path_app = config.APP_PATH.replace('/', os.sep)
            xml_date = str(date.today().strftime("%Y-%B")).upper()
            file_name = os.path.join(path_app, "files", xml_date)
            doc_path = os.path.join(file_name, "debit_notes", str(TODAY))

            if not os.path.isdir(file_name):
                os.makedirs(file_name)
                os.makedirs(os.path.join(file_name, "debit_notes"))

            if not os.path.isdir(doc_path):
                os.makedirs(doc_path, exist_ok=True)
            remove_files_interval(os.path.join(file_name, "debit_notes"))

            xml_name = f"{str(config.CLIENTE_DATA['RAZON_SOCIAL'])}-{str(DocNum)}.xml"

            etree.ElementTree(root).write(
                f"{doc_path}/{xml_name}",
                xml_declaration=True,
                encoding='UTF-8',
                standalone=False,
                pretty_print=True
            )

        return etree.tostring(
            root,
            xml_declaration=True,
            pretty_print=True,
            encoding='UTF-8'
        ).decode()

    def get_xml_ds(self, client,  lines, details, totals, issuer, discounts, DocNum):
        doc_soporte = ElementMaker()
        elemento = ElementMaker()

        if config.APP_PRODUCTION is False:
            client['Mails'] = config.APP_MAIL_TEST
            client['Numero'] = str(client['Numero']).replace(
                '-', '').replace('DS', str(config.CLIENTE_DATA['DS_PREFIJO']) + "98400")
            
        root = None
        root = doc_soporte.SoporteAdquisiciones(
            doc_soporte.Cabecera({
                # OBLIGATORIO
                "Numero": str(client['Numero']).replace("-", ""),
                "FechaEmision": client['FechaEmision'],  # OBLIGATORIO
                "Vencimiento": client['Vencimiento'],
                "HoraEmision": client['HoraEmision'],  # OBLIGATORIO
                "Observaciones": client['Observaciones'],
                # OBLIGATORIO - 2.3 - Factura electrónica de Venta
                "TipoDocumentoSoporte": "05",
                "TipoOperacion": "10",  # OBLIGATORIO -  2.5.1. - Estándar
                "MonedaDocumentoSoporte": "COP"
            }),
            doc_soporte.NumeracionDIAN({
                # OBLIGATORIO
                "NumeroResolucion": config.CLIENTE_DATA['DS_NUMERO_RESOLUCION'],
                # OBLIGATORIO
                "FechaInicio": config.CLIENTE_DATA['DS_FECHAINICIO'],
                "FechaFin": config.CLIENTE_DATA['DS_FECHAFIN'],  # OBLIGATORIO
                # OBLIGATORIO
                "PrefijoNumeracion": config.CLIENTE_DATA['DS_PREFIJO'],
                # OBLIGATORIO
                "ConsecutivoInicial": config.CLIENTE_DATA['DS_CONSECUTIVOINICIAL'],
                "ConsecutivoFinal": config.CLIENTE_DATA['DS_CONSECUTIVOFINAL'],
            }),
            doc_soporte.Notificacion({
                "Tipo": "Mail",  # No es Obligatorio por la DIAN es mas por ejemplo
                "De": ""
            },
                *[
                    elemento.Para(item)
                    for item in client['Mails']
            ],
            ),
            doc_soporte.Emisor({
                # OBLIGATORIO -  3.3 - Persona Jurídica y asimiladas
                "TipoPersona": client['TipoPersona'] or '',
                "RazonSocial": client['RazonSocial'] or '',
                "TipoIdentificacion": client['TipoIdentificacion'] or '',
                "NumeroIdentificacion": client['NumeroIdentificacion'] or '',
                "DV": client['DV'] or '',
            },
                elemento.NombresComerciales(
                    elemento.NombreComercial(client['RazonSocial'] or '')
            ),
                doc_soporte.ObligacionesEmisor(client['CodigoObligacion']),
                doc_soporte.TributoEmisor({
                    "CodigoTributo": "01",
                    "NombreTributo": "IVA",
                }),
                doc_soporte.Direccion({
                    "CodigoPais": client['Direccion']['CodigoPais'] or '',
                    "NombrePais": client['Direccion']['NombrePais'] or '',
                    "IdiomaPais": client['Direccion']['IdiomaPais'] or '',
                    "CodigoMunicipio": client['Direccion']['CodigoMunicipio'] or '',
                    "NombreCiudad": client['Direccion']['NombreCiudad'] or '',
                    "CodigoPostal": client['Direccion']['CodigoPostal'] or '',
                    "NombreDepartamento": client['Direccion']['NombreDepartamento'] or '',
                    "CodigoDepartamento": client['Direccion']['CodigoDepartamento'] or '',
                    "Direccion": client['Direccion']['Direccion'] or '',
                })
            ),
            doc_soporte.Cliente({
                "TipoPersona": config.CLIENTE_DATA['TIPO_PERSONA'],
                "TipoRegimen": config.CLIENTE_DATA['TIPO_REGIMEN'],
                "TipoIdentificacion": config.CLIENTE_DATA['TIPO_DOCUMENTO'],
                "NumeroIdentificacion":  config.CLIENTE_DATA['NIT'],
                "DV":  config.CLIENTE_DATA['DV'],
                "RazonSocial":  config.CLIENTE_DATA['RAZON_SOCIAL'],
            },
                elemento.Direccion({
                    "CodigoPais": config.CLIENTE_DATA['PAIS'],
                    "NombrePais": config.CLIENTE_DATA['NOMBRE_PAIS'],
                    "IdiomaPais": client['Direccion']['IdiomaPais'] or '',
                    "CodigoMunicipio": config.CLIENTE_DATA['CODIO_MUNICIPIO'],
                    "NombreCiudad": config.CLIENTE_DATA['CIUDAD'],
                    "CodigoPostal": config.CLIENTE_DATA['CODIGO_POSTAL'],
                    "NombreDepartamento": config.CLIENTE_DATA['DEPARTAMENTO'],
                    "CodigoDepartamento": config.CLIENTE_DATA['CODIO_DEPARTAMENTO'],
                    "Direccion": config.CLIENTE_DATA['DIRECCION'],
                }),
                elemento.ObligacionesCliente(
                elemento.CodigoObligacion(client['CodigoObligacion'])
            ),
            ),
            *[
                doc_soporte.Linea(
                    elemento.Detalle({
                        "Codigo": item['Detalle']['Codigo'],
                        "Posicion": item['Detalle']['Posicion'],
                        "Cantidad": item['Detalle']['Cantidad'],
                        "PrecioUnitario": item['Detalle']['PrecioUnitario'],
                        "SubTotalLinea": item['Detalle']['SubTotalLinea'],
                        "ValorTotalItem": item['Detalle']['ValorTotalItem'],
                        "UnidadMedida": item['Detalle']['UnidadMedida'],
                        "Descripcion": item['Detalle']['Descripcion'],
                        "FechaCompra": client['FechaEmision'],
                        "CodigoFormaGeneracionTransmision": client['CodigoFormaGeneracionTransmision'],
                        "DescripcionFormaGeneracionTransmision": client['DescripcionFormaGeneracionTransmision']
                    }),
                    elemento.Impuestos(
                        elemento.Impuesto({
                            "Valor": item['Impuesto']['Valor'],
                            "Tipo": item['Impuesto']['Tipo'],
                            "Nombre": item['Impuesto']['Nombre'],
                            "Redondeo": item['Impuesto']['Redondeo'],
                        },
                            elemento.Subtotal({
                                "ValorBase": '0.00' if item['Subtotal']['Valor'] == '0.00' else item['Subtotal']['ValorBase'],
                                "Porcentaje": format_number(item['Subtotal']['Porcentaje']),
                                "Valor": item['Subtotal']['Valor'],
                            })
                        )

                    ),
                    elemento.Descuento(),
                    elemento.Cargo(),                    
                    elemento.CodificacionesEstandar(
                        elemento.CodificacionEstandar({
                            "CodigoArticulo": item['Detalle']['Codigo'],
                            "CodigoEstandar": item['Detalle']['estandarCodigo']
                        })
                    ),
                    elemento.ItemsAdicionales(),
                    elemento.DatosAdicionales(
                        *[
                            elemento.campoAdicional({
                                "Nombre": str(campo['Nombre']),
                                "Valor": str(campo['Valor']),
                            })
                            for campo in item['campoAdicional']
                        ]
                    )
                )
                for item in lines
            ],
            doc_soporte.TasaDeCambioAlterna({
                "MonedaOrigen": "",
                "MonedaDestino": "",
                "ValorTasaDeCambio": "",
                "FechaTasaCambioAlterna": "",
            }),
            doc_soporte.Impuestos(
                *[
                    elemento.Impuesto({
                        "Valor":  format_number(issuer['Impuestos'][issuer_item][0]['total']),
                        "Tipo": issuer['Impuestos'][issuer_item][0]['codigoTOTALImp'],
                        "Nombre": issuer['Impuestos'][issuer_item][0]['DescCodigoTOTALImp'],
                        "Redondeo": format_number(0),
                    },
                        *[elemento.Subtotal({
                            "ValorBase":  format_number(item['baseImponibleTOTALImp']),
                            "Porcentaje": format_number(item['porcentajeTOTALImp']),
                            "Valor":  format_number(item['valorTOTALImp']),
                        })
                        for item in issuer['Impuestos'][issuer_item][0]['data']
                    ]
                    )
                    for issuer_item in issuer['Impuestos']]
            ),
            doc_soporte.Retenciones(
                *[
                    elemento.Retencion({
                        "Valor": issuer_item['valorTOTALImp'],
                        "Tipo": issuer_item['codigoTOTALImp'],
                        "Nombre":  issuer_item['DescCodigoTOTALImp'],
                        "Redondeo":  format_number(0),
                    },
                        elemento.Subtotal({
                            "ValorBase":  issuer_item['baseImponibleTOTALImp'],
                            "Porcentaje": format_number(issuer_item['porcentajeTOTALImp']),
                            "Valor": issuer_item['valorTOTALImp'],
                        })
                    )
                    for issuer_item in issuer['Retenciones']]

            ),
            doc_soporte.DescuentosOCargos(
                *[
                    elemento.DescuentoOCargo({
                        "Indicador": "false",
                        "CodigoDescuento": item["CodigoDescuento"],
                        "Justificacion": item["Justificacion"],
                        "Porcentaje":  format_number(item["Porcentaje"]),
                        "Valor": item["Valor"],
                        "ValorBase": item["ValorBase"]
                    })
                    for item in discounts
                ]
            ),
            doc_soporte.MediosDePago({
                "CodigoMedioPago": client['MedioPago'],
                "FormaDePago": client['FormaDePago'],
                "Vencimiento": client['Vencimiento']
            }),
            doc_soporte.Totales({
                "Bruto": totals['Bruto'],
                "BaseImponible": totals['BaseImponible'],
                "BrutoMasImpuestos": totals['BrutoMasImpuestos'],
                "Impuestos": totals['Impuestos'],
                "Descuentos": totals['Descuentos'],
                "Retenciones": totals['Retenciones'],
                "Cargos": totals['Cargos'],
                "General": totals['General'],
                "Anticipo": totals['Anticipo'],
                "Redondeo": totals['Redondeo'],
                "TotalReteIva": totals['TotalReteIva'],
                "TotalReteFuente": totals['TotalReteFuente'],
                "TotalReteIca": totals['TotalReteIca']}),
            doc_soporte.Extensiones(
                elemento.DatosAdicionales(
                    *[
                        elemento.campoAdicional({
                            "nombre": item['nombre'], "valor": item['valor'] or ''
                        })
                        for item in details
                    ],
                )
            )

        )

        if config.APP_SAVE_XML:
            TODAY = str(datetime.today().date())
            path_app = config.APP_PATH.replace('/', os.sep)
            xml_date = str(date.today().strftime("%Y-%B")).upper()
            file_name = os.path.join(path_app, "files", xml_date)
            doc_path = os.path.join(file_name, "doc_support", str(TODAY))

            if not os.path.isdir(file_name):
                os.makedirs(file_name)
                os.makedirs(os.path.join(file_name, "doc_support"))

            if not os.path.isdir(doc_path):
                os.makedirs(doc_path, exist_ok=True)
            remove_files_interval(os.path.join(file_name, "doc_support"))

            xml_name = f"{str(config.CLIENTE_DATA['RAZON_SOCIAL'])}-{str(DocNum)}.xml"

            etree.ElementTree(root).write(
                f"{doc_path}/{xml_name}",
                pretty_print=True
            )

        return etree.tostring(
            root,
            pretty_print=True
        ).decode()

    def get_xml_nsa(self, client,  lines, details, totals, issuer, discounts, DocNum):
        nota_soporte_adquisicion = ElementMaker()
        elemento = ElementMaker()

        if config.APP_PRODUCTION is False:
            client['Mails'] = config.APP_MAIL_TEST
            client['Numero'] = str(client['Numero']).replace( '-', '').replace('NCDS', 'SENCDS')
            client['No_DS'] = str(client['No_DS']).replace('-', '').replace('DS', str(config.CLIENTE_DATA['DS_PREFIJO']) + "98400")


        root = None
        root = nota_soporte_adquisicion.NotaSoporteAdquisiciones(
            nota_soporte_adquisicion.Cabecera({
                "FechadenCompra": client['FechaEmision'], 
                "Numero": str(client['Numero']).replace("-", ""),
                "FechaEmision": client['FechaEmision'],
                "Vencimiento": client['Vencimiento'],
                "HoraEmision": client['HoraEmision'],
                "Observaciones": client['Observaciones'],
                "TipoNota": "11",  # FALTA
                "TipoOperacion": "11",  # FALTA
                "MonedaNota": client['Moneda'],
            }),
            nota_soporte_adquisicion.MotivosNota(
                elemento.MotivoNota({
                    "DescripcionConcepto": client['MotivoNotaDesc'], 
                    "ConceptoCorreccion": client['MotivoNota'] 
                })
            ),
            nota_soporte_adquisicion.SoporteAdquisicionesRelacionados(
                elemento.SoporteAdquisicionesRelacionado({
                    "FechaEmision": client['Fecha_DS'],
                    "CUDS": client['CUFE_DS'],
                    "Numero": client['No_DS'] 
                })
            ),
            nota_soporte_adquisicion.Emisor({
                "TipoPersona": client['TipoPersona'] or '',
                "RazonSocial": client['RazonSocial'] or '',
                "TipoIdentificacion": client['TipoIdentificacion'] or '',
                "NumeroIdentificacion": client['NumeroIdentificacion'] or '',
                "DV": client['DV'] or '',
            },
                nota_soporte_adquisicion.ObligacionesEmisor(
                client['CodigoObligacion']),
                nota_soporte_adquisicion.TributoEmisor({
                    "CodigoTributo": "01",  # FALTA
                    "NombreTributo": "IVA",  # FALTA
                }),
                nota_soporte_adquisicion.Direccion({
                    "CodigoPais": client['Direccion']['CodigoPais'] or '',
                    "IdiomaPais": client['Direccion']['IdiomaPais'] or '',
                    "CodigoMunicipio": client['Direccion']['CodigoMunicipio'] or '',
                    "NombreCiudad": client['Direccion']['NombreCiudad'] or '',
                    "CodigoPostal": client['Direccion']['CodigoPostal'] or '',
                    "NombreDepartamento": client['Direccion']['NombreDepartamento'] or '',
                    "CodigoDepartamento": client['Direccion']['CodigoDepartamento'] or '',
                    "Direccion": client['Direccion']['Direccion'] or '',
                })
            ),
            nota_soporte_adquisicion.Cliente({
                "TipoPersona": config.CLIENTE_DATA['TIPO_PERSONA'],
                "TipoRegimen": config.CLIENTE_DATA['TIPO_REGIMEN'],
                "TipoIdentificacion": config.CLIENTE_DATA['TIPO_DOCUMENTO'],
                "NumeroIdentificacion":  config.CLIENTE_DATA['NIT'],
                "DV":  config.CLIENTE_DATA['DV'],
                "RazonSocial":  config.CLIENTE_DATA['RAZON_SOCIAL'],
            },
                elemento.Direccion({
                    "CodigoPais": config.CLIENTE_DATA['PAIS'],
                    "NombrePais": config.CLIENTE_DATA['NOMBRE_PAIS'],
                    "IdiomaPais": client['Direccion']['IdiomaPais'] or '',
                    "CodigoMunicipio": config.CLIENTE_DATA['CODIO_MUNICIPIO'],
                    "NombreCiudad": config.CLIENTE_DATA['CIUDAD'],
                    "CodigoPostal": config.CLIENTE_DATA['CODIGO_POSTAL'],
                    "NombreDepartamento": config.CLIENTE_DATA['DEPARTAMENTO'],
                    "CodigoDepartamento": config.CLIENTE_DATA['CODIO_DEPARTAMENTO'],
                    "Direccion": config.CLIENTE_DATA['DIRECCION'],
                }),
                elemento.ObligacionesCliente(
                elemento.CodigoObligacion(client['CodigoObligacion'])
            ),
            ),
            *[
                nota_soporte_adquisicion.Linea(
                    elemento.Detalle({
                        "NumeroLinea": item['Detalle']['Posicion'],
                        "Cantidad": item['Detalle']['Cantidad'],
                        "CantidadBase": item['Detalle']['Cantidad'],
                        "PrecioUnitario": item['Detalle']['PrecioUnitario'],
                        "SubTotalLinea": item['Detalle']['SubTotalLinea'],
                        "ValorTotalItem": item['Detalle']['ValorTotalItem'],
                        "UnidadMedida": item['Detalle']['UnidadMedida'],
                        "UnidadCantidadBase": item['Detalle']['UnidadMedida'],
                        "Descripcion": item['Detalle']['Descripcion'],
                        "FechaCompra": client['FechaEmision'],
                        "CodigoFormaGeneracionTransmision": str(client['FormaGeneraTransmi']),
                        "DescripcionFormaGeneracionTransmision": str(client['FormaGeneraTransmiDesc'])
                    }),
                    elemento.CodificacionesEstandar(
                        elemento.CodificacionEstandar({
                            "CodigoArticulo": item['Detalle']['Codigo'],
                            "CodigoEstandar": item['Detalle']['estandarCodigo']
                        })
                    ),
                    elemento.Impuestos(
                        elemento.Impuesto({
                            "Valor": item['Impuesto']['Valor'],
                            "Tipo": item['Impuesto']['Tipo'],
                            "Nombre": item['Impuesto']['Nombre'],
                            "Redondeo": item['Impuesto']['Redondeo'],
                        },
                            elemento.Subtotal({
                                "ValorBase": '0.00' if item['Subtotal']['Valor'] == '0.00' else item['Subtotal']['ValorBase'],
                                "Porcentaje": format_number(item['Subtotal']['Porcentaje']),
                                "Valor": item['Subtotal']['Valor'],
                            })
                        )

                    ),
                    elemento.ItemsAdicionales(),
                    elemento.DatosAdicionales(
                        *[
                            elemento.campoAdicional({
                                "Nombre": str(campo['Nombre']),
                                "Valor": str(campo['Valor']),
                            })
                            for campo in item['campoAdicional']
                        ]
                    )
                )
                for item in lines
            ],
            nota_soporte_adquisicion.Impuestos(
                *[
                    elemento.Impuesto({
                        "Valor":  format_number(issuer['Impuestos'][issuer_item][0]['total']),
                        "Tipo": issuer['Impuestos'][issuer_item][0]['codigoTOTALImp'],
                        "Nombre": issuer['Impuestos'][issuer_item][0]['DescCodigoTOTALImp'],
                        "Redondeo": format_number(0),
                    },
                        *[elemento.Subtotal({
                            "ValorBase":  format_number(item['baseImponibleTOTALImp']),
                            "Porcentaje": format_number(item['porcentajeTOTALImp']),
                            "Valor":  format_number(item['valorTOTALImp']),
                        })
                        for item in issuer['Impuestos'][issuer_item][0]['data']
                    ]
                    )
                    for issuer_item in issuer['Impuestos']]
            ),
            nota_soporte_adquisicion.Retenciones(
                *[
                    elemento.Retencion({
                        "Valor": issuer_item['valorTOTALImp'],
                        "Tipo": issuer_item['codigoTOTALImp'],
                        "Nombre":  issuer_item['DescCodigoTOTALImp'],
                        "Redondeo":  format_number(0),
                    },
                        elemento.Subtotal({
                            "ValorBase":  issuer_item['baseImponibleTOTALImp'],
                            "Porcentaje": format_number(issuer_item['porcentajeTOTALImp']),
                            "Valor": issuer_item['valorTOTALImp'],
                        })
                    )
                    for issuer_item in issuer['Retenciones']]

            ),
            nota_soporte_adquisicion.DescuentosOCargos(
                *[
                    elemento.DescuentoOCargo({
                        "Indicador": "false",
                        "CodigoDescuento": item["CodigoDescuento"],
                        "Justificacion": item["Justificacion"],
                        "Porcentaje":  format_number(item["Porcentaje"]),
                        "Valor": item["Valor"],
                        "ValorBase": item["ValorBase"]
                    })
                    for item in discounts
                ]
            ),
            nota_soporte_adquisicion.MediosDePago({
                "CodigoMedioPago": client['MedioPago'],
                "FormaDePago": client['FormaDePago'],
                "Vencimiento": client['Vencimiento']
            }),
            nota_soporte_adquisicion.Totales({
                "Bruto": totals['Bruto'],
                "BaseImponible": totals['BaseImponible'],
                "BrutoMasImpuestos": totals['BrutoMasImpuestos'],
                "Impuestos": totals['Impuestos'],
                "Descuentos": totals['Descuentos'],
                "Retenciones": totals['Retenciones'],
                "Cargos": totals['Cargos'],
                "General": totals['General'],
                "Anticipo": totals['Anticipo'],
                "Redondeo": format_number(0),
                "TotalReteIva": totals['TotalReteIva'],
                "TotalReteFuente": totals['TotalReteFuente'],
                "TotalReteIca": totals['TotalReteIca']}),

        )

        if config.APP_SAVE_XML:
            TODAY = str(datetime.today().date())
            path_app = config.APP_PATH.replace('/', os.sep)
            xml_date = str(date.today().strftime("%Y-%B")).upper()
            file_name = os.path.join(path_app, "files", xml_date)
            doc_path = os.path.join(
                file_name, "note_support_acquisitions", str(TODAY))

            if not os.path.isdir(file_name):
                os.makedirs(file_name)
                os.makedirs(os.path.join(
                    file_name, "note_support_acquisitions"))

            if not os.path.isdir(doc_path):
                os.makedirs(doc_path, exist_ok=True)
            remove_files_interval(os.path.join(
                file_name, "note_support_acquisitions"))

            xml_name = f"{str(config.CLIENTE_DATA['RAZON_SOCIAL'])}-{str(DocNum)}.xml"

            etree.ElementTree(root).write(
                f"{doc_path}/{xml_name}",
                pretty_print=True
            )

        return etree.tostring(
            root,
            pretty_print=True
        ).decode()

    def send_xml(self, xml, type_doc='FACTURA-UBL'):
        logging.info("Sending XML...")

        headers = {
            'Accept': 'application/xml',
            'Content-Type': 'application/xml',
            'Authorization': 'Bearer ' + self.__accessToken,
            'REQUEST-ID': str(uuid.uuid4()),
            'X-REF-DOCUMENTTYPE': type_doc,
            'X-KEYCONTROL': config.API_X_KEYCONTROL,
            'X-Who': config.API_SUBSCRIPTION_KEY,
            'X-TRACE': 'True',
            'X-ASYNC': 'false'
        }



        # except Exception as e:
        #     logging.error("[Error {0}] {1}".format(e.errno, e.strerror))
        #     return False

        # try:
        api_reponse = requests.post(
            config.API_BASE_URL + '/Issue/XML3',
            headers=headers,
            data=xml,
            timeout=30,
            verify=False
        )

        return True, api_reponse.json()

        # except Exception as e:
        #     error = "[Error {0}] {1}".format(e.errno, e.strerror)
        #     return False, {error: error}


def format_number(valor):
    if valor == "0.00":
        return "0.00"
    return str("{0:.2f}".format(float(valor)))


def remove_files_interval(path):
    now = time.time()
    days = config.APP_DAYS_FOR_REMOVE_XML or 7

    for filename in os.listdir(path):
        if os.path.getmtime(os.path.join(path, filename)) < now - days * 86400:
            if os.path.isfile(os.path.join(path, filename)):
                os.remove(os.path.join(path, filename))

    return True