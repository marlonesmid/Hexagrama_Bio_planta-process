import win32serviceutil
import win32service
import win32event
import servicemanager

import socket
import logging

import time
import os
import sys
import locale
from datetime import datetime,date


from multiprocessing import Process, current_process, active_children
from os.path import exists

from app import App
import config.config as config

sys.path.append(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))

locale.setlocale(locale.LC_TIME, 'Spanish_Colombia')

TODAY = datetime.today().date()
path_app = config.APP_PATH.replace('/', os.sep)
log_date = str(date.today().strftime("%Y-%B")).upper()
path_log = os.path.join(path_app, "log", log_date)

file_log_name = os.path.join(path_log, f"log-{TODAY}.log")
logging.basicConfig(filename=file_log_name, level=config.APP_LOG_LEVEL, format=f"%(asctime)-15s::%(levelname)s::{config.CLIENTE_DATA['RAZON_SOCIAL']}-APP::%(filename)s::%(funcName)s::%(lineno)d::%(message)s")

class BioPlantaApp:
    def stop(self):
        self.running = False
        logging.info("PROCESO INACTIVO: " + str(datetime.now()))

    def run(self):
        self.running = True
        logging.info("INICIA: " + str(datetime.now()))
        while self.running:
            servicemanager.LogInfoMsg("Service running...")
            try:
                try:
                    
                    TODAY = datetime.today().date()                
                    log_date = str(date.today().strftime("%Y-%B")).upper()
                    path_log = os.path.join(path_app, "log", log_date)

                    file_log_name = os.path.join(path_log, f"log-{TODAY}.log")
                    logging.info("LOG DAY: " + str(file_log_name))
                    if not os.path.isdir(path_log):
                        os.makedirs(path_log)
                        
                    if not os.path.isfile(file_log_name):
                        filehandler = logging.FileHandler(file_log_name, 'a')
                        formatter = logging.Formatter(f"%(asctime)-15s::%(levelname)s::{config.CLIENTE_DATA['RAZON_SOCIAL']}-APP::%(filename)s::%(funcName)s::%(lineno)d::%(message)s")
                        filehandler.setFormatter(formatter)
                        log = logging.getLogger() 
                        for hdlr in log.handlers[:]: 
                            if isinstance(hdlr,logging.FileHandler): 
                                log.removeHandler(hdlr)
                        log.addHandler(filehandler) 


                    if not exists(path_app + '\process.pid'):
                        with open(path_app + '\process.pid', 'w') as file_pip:
                            file_pip.write(str(os.getpid()))
                        app = App()
                        app.factura()
                        app.nota_credito()
                        app.nota_debito()
                        app.doc_soporte()
                        app.na_doc_soporte()

                        os.remove(path_app + '\process.pid')
                except Exception as e:
                    logging.error(f"ERROR EN PROCESO: {str(datetime.now())}:{str(e)}")
                    os.remove(path_app + '\process.pid')

                if exists(path_app + '\process.pid'):
                    os.remove(path_app + '\process.pid')

                time_sleep_min = (int(config.APP_SLEEP) / 60)
                logging.info("ENTRA EN PAUSA: " + str(datetime.now()))
                logging.info(f"DURMIENDO POR {time_sleep_min} MIN")
                servicemanager.LogInfoMsg(f"Sleep for {time_sleep_min} min")
                
                time.sleep(config.APP_SLEEP)
            except KeyboardInterrupt:
                logging.error("KeyboardInterrupt")
                os.remove(path_app + '\process.pid')
                break


class BioPlantaService(win32serviceutil.ServiceFramework):
    _svc_name_ = config.APP_SERVICE_ID
    _svc_display_name_ = config.APP_SERVICE_NAME
    _svc_description_ = config.APP_SERIVCE_DESCRIPTION

    def __init__(self, args):
        win32serviceutil.ServiceFramework.__init__(self, args)
        self.hWaitStop = win32event.CreateEvent(None, 0, 0, None)
        socket.setdefaulttimeout(60)

    def SvcDoRun(self):
        servicemanager.LogMsg(
            servicemanager.EVENTLOG_INFORMATION_TYPE,
            servicemanager.PYS_SERVICE_STARTED,
            (self._svc_name_, '')
        )

        try:
            self.service_impl = BioPlantaApp()
            self.service_impl.run()
        except Exception as e:
            if exists(path_app + '\process.pid'):
                    os.remove(path_app + '\process.pid')
            logging.error(f"ERROR EN PROCESO: {str(datetime.now())}:{str(e)}")
            time.sleep(60) # esperar un minuto antes de reiniciar el servicio

    def SvcStop(self):
        self.ReportServiceStatus(win32service.SERVICE_STOP_PENDING)
        win32event.SetEvent(self.hWaitStop)
        self.service_impl.stop()


if __name__ == '__main__':
    if len(sys.argv) == 1:
        servicemanager.Initialize()
        servicemanager.PrepareToHostSingle(BioPlantaService)
        servicemanager.StartServiceCtrlDispatcher()
    else:
        win32serviceutil.HandleCommandLine(BioPlantaService)
