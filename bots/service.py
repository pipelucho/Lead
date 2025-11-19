import logging
from time import time

from bots.apollo_bot import explore_apollo_data


def ejecutar_bot_apollo():
    start_time = time()
    logging.info("empieza ejecucion")
    resultado = explore_apollo_data("Apollo")
    logging.info(f"resultado: {resultado}")
    logging.info("finaliza ejecucion")
    end_time = time()
    elapsed_time = end_time - start_time
    logging.info(f"Tiempo de ejecución: {elapsed_time} segundos")