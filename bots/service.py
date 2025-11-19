import logging
from time import time
import json
import os
from datetime import datetime

from bots.apollo_bot import explore_apollo_data


def ejecutar_bot_apollo():
    start_time = time()
    logging.info("empieza ejecucion")
    resultado = explore_apollo_data("Apollo")
    logging.info(f"resultado: {resultado}")
    
    # Guardar resultado en JSON
    try:
        # Crear carpeta temp_file si no existe
        temp_dir = os.path.join(os.getcwd(), "temp_file")
        os.makedirs(temp_dir, exist_ok=True)
        
        # Nombre de archivo con timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"apollo_data_{timestamp}.json"
        filepath = os.path.join(temp_dir, filename)
        
        # Guardar JSON
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(resultado, f, ensure_ascii=False, indent=2)
        
        logging.info(f"✅ Datos guardados en: {filepath}")
        logging.info(f"Total de leads capturados: {resultado.get('caught', 0)}")
    except Exception as e:
        logging.error(f"❌ Error al guardar JSON: {e}")
    
    logging.info("finaliza ejecucion")
    end_time = time()
    elapsed_time = end_time - start_time
    logging.info(f"Tiempo de ejecución: {elapsed_time} segundos")