from datetime import datetime
import logging
from playwright.sync_api import Playwright, sync_playwright
from bots import utils
from config.config import Config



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
        
        # Login: Ingresar email
        email_input = page.locator('input[placeholder="Work Email"]')
        email_input.fill(Config.APOLLO_EMAIL)
        logging.info(f"Email ingresado: {Config.APOLLO_EMAIL}")
        
        # Login: Ingresar password
        password_input = page.locator('input[placeholder="Enter your password"]')
        password_input.fill(Config.APOLLO_PASSWORD)
        logging.info("Password ingresado")
        page.wait_for_timeout(2000)
        
        # Hacer clic en el botón de inicio de sesión (botón de tipo submit)
        login_button = page.locator('button[type="submit"]:has-text("Log In")')
        login_button.click()
        logging.info("Clic en botón Log In")
        page.wait_for_timeout(25000) # Esperar a que cargue la página después del login
        
        # Redirigir a la URL con filtros aplicados
        logging.info("Redirigiendo a la página con filtros aplicados...")
        page.goto(url, timeout=25000)
        logging.info("Página con filtros cargada correctamente")
        page.wait_for_timeout(25000)
        
        leads = []
        page.wait_for_selector(".container_contratacion", timeout=60000)
        """
        el post que trae la info es https://app.apollo.io/api/v1/mixed_people/search
        los parametros de entrada del payload son 
        {page: 1, contact_email_status_v2: ["verified"],…}
cacheKey
: 
1763514439706
contact_email_status_v2
: 
["verified"]
0
: 
"verified"
context
: 
"people-index-page"
display_mode
: 
"explorer_mode"
fields
: 
["id", "name", "contact_job_change_event", "call_opted_out", "first_name", "last_name", "title",…]
0
: 
"id"
1
: 
"name"
2
: 
"contact_job_change_event"
3
: 
"call_opted_out"
4
: 
"first_name"
5
: 
"last_name"
6
: 
"title"
7
: 
"account"
8
: 
"organization_id"
9
: 
"intent_strength"
10
: 
"organization_name"
11
: 
"account.id"
12
: 
"account.organization_id"
13
: 
"account.domain"
14
: 
"account.logo_url"
15
: 
"account.name"
16
: 
"account.facebook_url"
17
: 
"account.linkedin_url"
18
: 
"account.twitter_url"
19
: 
"account.crm_record_url"
20
: 
"account.website_url"
21
: 
"contact_emails"
22
: 
"email"
23
: 
"email_status"
24
: 
"free_domain"
25
: 
"email_needs_tickling"
26
: 
"email_status_unavailable_reason"
27
: 
"email_true_status"
28
: 
"email_domain_catchall"
29
: 
"failed_email_verify_request"
30
: 
"flagged_datum"
31
: 
"phone_numbers"
32
: 
"sanitized_phone"
33
: 
"direct_dial_status"
34
: 
"direct_dial_enrichment_failed_at"
35
: 
"label_ids"
36
: 
"linkedin_url"
37
: 
"emailer_campaign_ids"
38
: 
"twitter_url"
39
: 
"facebook_url"
40
: 
"crm_record_url"
41
: 
"689e4fed56a9b4000d8c35bd"
42
: 
"city"
43
: 
"state"
44
: 
"country"
45
: 
"account.estimated_num_employees"
46
: 
"account.industries"
47
: 
"account.keywords"
finder_version
: 
2
include_account_engagement_stats
: 
false
include_contact_engagement_stats
: 
false
included_organization_keyword_fields
: 
["tags", "name"]
0
: 
"tags"
1
: 
"name"
num_fetch_result
: 
1
open_factor_names
: 
[]
page
: 
1
per_page
: 
25
person_locations
: 
["United States"]
0
: 
"United States"
person_seniorities
: 
["owner", "founder", "c_suite", "partner", "vp", "head", "director"]
0
: 
"owner"
1
: 
"founder"
2
: 
"c_suite"
3
: 
"partner"
4
: 
"vp"
5
: 
"head"
6
: 
"director"
person_titles
: 
["manager", "general manager", "director", "owner", "president", "ceo", "rental", "rental manager",…]
0
: 
"manager"
1
: 
"general manager"
2
: 
"director"
3
: 
"owner"
4
: 
"president"
5
: 
"ceo"
6
: 
"rental"
7
: 
"rental manager"
8
: 
"founder"
9
: 
"it"
q_organization_keyword_tags
: 
["equipment rental"]
0
: 
"equipment rental"
recommendation_config_id
: 
"689e4fed56a9b4000d8c35bd"
revenue_range
: 
{max: "10000000"}
max
: 
"10000000"
search_session_id
: 
"131aae17-fd02-4cea-95b3-77b8f0dfee5c"
show_suggestions
: 
false
sort_ascending
: 
false
sort_by_field
: 
"recommendations_score"
typed_custom_fields
: 
[]
ui_finder_random_seed
: 
"5vhc14v9kqk"



        
        """
         # Hacer petición POST a la API de Apollo para obtener los datos
        api_url = "https://app.apollo.io/api/v1/mixed_people/search"
        
        payload = {
            "page": 1,
            "per_page": 25,
            "contact_email_status_v2": ["verified"],
            "person_locations": ["United States"],
            "person_seniorities": ["owner", "founder", "c_suite", "partner", "vp", "head", "director"],
            "person_titles": ["manager", "general manager", "director", "owner", "president", "ceo", 
                             "rental", "rental manager", "founder", "it"],
            "q_organization_keyword_tags": ["equipment rental"],
            "included_organization_keyword_fields": ["tags", "name"],
            "revenue_range": {"max": "10000000"},
            "sort_by_field": "recommendations_score",
            "sort_ascending": False,
            "context": "people-index-page",
            "finder_version": 2,
            "show_suggestions": False,
            "num_fetch_result": 1
        }
        
        # Realizar la petición POST usando page.evaluate
        response = page.evaluate("""
            async (payload) => {
                const response = await fetch('https://app.apollo.io/api/v1/mixed_people/search', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify(payload)
                });
                return await response.json();
            }
        """, payload)
        
        logging.info(f"Respuesta de API recibida: {len(response.get('people', []))} personas encontradas")
        # leads = 
        logging.info("Extrayendo datos de leads...")
        for lead in leads:
            row_dict = {}
            row_dict['Link'] = url
            row_dict['Documentos'] = lead['Documentos'] if lead['Documentos'] else None
            row_dict['Estado'] = 'Abierto'
            row_dict['Ubicacion'] = 4025010
            row_dict['Nombre'] = lead['Numero']
            row_dict['Objeto'] = lead['Objeto']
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

  