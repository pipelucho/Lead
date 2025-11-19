from datetime import datetime
import logging
from playwright.sync_api import Playwright, sync_playwright
from bots import utils


def get_apollo_data(playwright: Playwright, entity_name: str):
     
    logging.info(f"Init scraping {entity_name}")
    final_data = {
        "portal": entity_name,
        "caught": 0,
        "issues": 0,
        "location_code": 0,
        "exceptions": [],
        "conection_issues": 0,
        "process_data": {},
    }

    url = "https://app.apollo.io/#/people?page=1&qOrganizationKeywordTags[]=equipment%20rental&includedOrganizationKeywordFields[]=tags&includedOrganizationKeywordFields[]=name&sortAscending=false&sortByField=recommendations_score&personLocations[]=United%20States&personTitles[]=manager&personTitles[]=general%20manager&personTitles[]=director&personTitles[]=owner&personTitles[]=president&personTitles[]=ceo&personTitles[]=rental&personTitles[]=rental%20manager&personTitles[]=founder&personTitles[]=it&personSeniorities[]=owner&personSeniorities[]=founder&personSeniorities[]=c_suite&personSeniorities[]=partner&personSeniorities[]=vp&personSeniorities[]=head&personSeniorities[]=director&revenueRange[max]=10000000&contactEmailStatusV2[]=verified"
    browser, page, ip_info = utils.create_browser_context(playwright, url)
    final_data["ip_info"] = ip_info

    if browser is None:
        logging.error("No se pudo establecer una conexión con el navegador.")
        final_data['conection_issues'] += 1
        final_data['exceptions'].append("No se pudo establecer una conexión con el navegador.")
        return final_data
    
    if page is None:
        logging.error("No se pudo establecer una conexión con la url.", url)
        final_data['conection_issues'] += 1
        final_data['exceptions'].append("No se pudo establecer una conexión con la url.")
        browser.close()
        return final_data

    try:
        logging.info("Navegador listo para el scraping.")

        page.wait_for_timeout(2000)
        print("Navigated to terminada", url)
        invitaciones = []
        page.wait_for_selector(".container_contratacion", timeout=60000)

        
          
        for inv in invitaciones:
            row_dict = {}
            row_dict['Link'] = url
            row_dict['Documentos'] = inv['Documentos'] if inv['Documentos'] else None
            row_dict['Estado'] = 'Abierto'
            row_dict['Ubicacion'] = 4025010
            row_dict['Nombre'] = inv['Numero']
            row_dict['Objeto'] = inv['Objeto']
            row_dict['modalidad'] = None
            row_dict['FechaPublicacion'] = None
            row_dict['FechadeCierre'] = None
            row_dict['Valor'] = 0

            final_data['caught'] += 1
            final_data['process_data'][row_dict['Nombre']] = row_dict

        logging.info(f"Scraping finalizado. Se encontraron {final_data['caught']} procesos.")

    except Exception as e:
        final_data['exceptions'].append(e)
        return final_data
    finally:
        if browser is not None:
            browser.close()
    
    final_data['process_data'] = final_data['process_data']
    return final_data

def explore_apollo_data(entity_name):
    """
    Inicia el proceso de scraping para la portal especificada.

    Returns:
        dict: Diccionario con los datos obtenidos del scraping.
    """
    with sync_playwright() as playwright:
        return get_apollo_data(playwright,entity_name)

  