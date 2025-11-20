from datetime import datetime
import json
import logging
from playwright.sync_api import Playwright, sync_playwright
from bots import utils
from config.config import Config
from anticaptchaofficial.turnstileproxyless import *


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

    # URL con filtros que ya armaste
    url = (
        "https://app.apollo.io/#/people?page=1"
        "&qOrganizationKeywordTags[]=equipment%20rental"
        "&includedOrganizationKeywordFields[]=tags"
        "&includedOrganizationKeywordFields[]=name"
        "&sortAscending=false"
        "&sortByField=recommendations_score"
        "&personLocations[]=United%20States"
        "&personTitles[]=manager"
        "&personTitles[]=general%20manager"
        "&personTitles[]=director"
        "&personTitles[]=owner"
        "&personTitles[]=president"
        "&personTitles[]=ceo"
        "&personTitles[]=rental"
        "&personTitles[]=rental%20manager"
        "&personTitles[]=founder"
        "&personTitles[]=it"
        "&personSeniorities[]=owner"
        "&personSeniorities[]=founder"
        "&personSeniorities[]=c_suite"
        "&personSeniorities[]=partner"
        "&personSeniorities[]=vp"
        "&personSeniorities[]=head"
        "&personSeniorities[]=director"
        "&revenueRange[max]=10000000"
        "&contactEmailStatusV2[]=verified"
    )

    browser, page, ip_info = utils.create_browser_context(playwright, url)
    final_data["ip_info"] = ip_info

    if browser is None:
        logging.error("No se pudo establecer una conexión con el navegador.")
        final_data['conection_issues'] += 1
        final_data['exceptions'].append("No se pudo establecer una conexión con el navegador.")
        return final_data

    if page is None:
        logging.error("No se pudo establecer una conexión con la url. %s", url)
        final_data['conection_issues'] += 1
        final_data['exceptions'].append("No se pudo establecer una conexión con la url.")
        browser.close()
        return final_data

    try:
        logging.info("Navegador listo para el scraping.")

        page.wait_for_timeout(10000)
        logging.info("Navegando a login: %s", url)

        # Login: email
        email_input = page.locator('input[placeholder="Work Email"]')
        email_input.fill(Config.APOLLO_EMAIL)
        logging.info(f"Email ingresado: {Config.APOLLO_EMAIL}")

        # Login: password
        password_input = page.locator('input[placeholder="Enter your password"]')
        password_input.fill(Config.APOLLO_PASSWORD)
        logging.info("Password ingresado")
        page.wait_for_timeout(10000)

        # Botón Log In
        login_button = page.locator('button[type="submit"]:has-text("Log In")')
        login_button.click()
        logging.info("Clic en botón Log In")
        page.wait_for_timeout(25000)
        
        # Detectar posible challenge de seguridad
        existe = False
        try:
            sc_elem = page.query_selector('[id*="securityChallenge"]')
            existe = sc_elem is not None and sc_elem.is_visible()
            if existe:
                logging.info("⚠️ Challenge de seguridad detectado")
        except Exception as e:
            logging.info("No se detectó challenge de seguridad")
        
        # Resolver captcha si existe
        if existe:
            website_key = "0x4AAAAAAA2OUu4yFDL9LSeZ"
            solver = turnstileProxyless()
            solver.set_verbose(1)
            solver.set_key(Config.KEY_CAPTCHA)
            solver.set_website_url("https://app.apollo.io/#/login")
            solver.set_website_key(website_key)
            solver.set_action("login")

            token = solver.solve_and_return_solution()
            
            if token != 0:
                logging.info(f"✅ Token de captcha obtenido: {str(token)[:50]}...")
                
                # 🔥 SOLUCIÓN GEMINI: Inyectar token y forzar habilitación del botón
                success = page.evaluate("""(token) => {
                    try {
                        const captchaInput = document.querySelector('[name="cf-turnstile-response"]');
                        if (captchaInput) {
                            console.log('✅ Token inyectado en captchaInput');
                            captchaInput.value = token;
                            
                            // Disparar eventos (input, change) para simular la interacción
                            captchaInput.dispatchEvent(new Event("input", { bubbles: true }));
                            captchaInput.dispatchEvent(new Event("change", { bubbles: true }));
                            
                            // 🔥 PASO CRÍTICO: Forzar la activación del botón de Login
                            const loginButton = document.querySelector('button[type="submit"]');
                            if (loginButton) {
                                // Eliminar cualquier atributo que lo deshabilite
                                loginButton.removeAttribute('disabled');
                                loginButton.removeAttribute('aria-disabled');
                                loginButton.setAttribute('aria-disabled', 'false');
                                
                                // Hacer clic inmediatamente después de habilitar
                                console.log('✅ Botón de login forzado y clicado.');
                                setTimeout(() => {
                                    loginButton.click();
                                }, 500);
                            } else {
                                console.log('⚠️ No se encontró botón de submit');
                            }
                            
                            // Intentar cerrar el modal presionando el botón de dismiss
                            const dismissBtn = document.querySelector('button[aria-label="Dismiss popup"]');
                            if (dismissBtn) {
                                console.log('✅ Botón dismiss encontrado, haciendo clic');
                                setTimeout(() => {
                                    dismissBtn.click();
                                }, 1000);
                            }
                            
                            // Intentar ocultar el modal directamente
                            const modal = document.querySelector('[data-dialog][role="dialog"]');
                            if (modal) {
                                console.log('✅ Modal encontrado, ocultándolo');
                                modal.style.display = 'none';
                            }
                            
                            return true;
                        } else {
                            console.log('❌ NO se encontró captchaInput');
                            return false;
                        }
                    } catch (e) {
                        console.error('❌ Error inyectando token:', e);
                        return false;
                    }
                }""", str(token))
                
                if success:
                    logging.info("✅ Token inyectado y botón de login habilitado")
                else:
                    logging.error("❌ Error al inyectar el token")
                
                # Esperar a que se procese el click y el login
                logging.info("Esperando procesamiento del login...")
                page.wait_for_timeout(15000)
                
                # Esperar a que el modal de captcha desaparezca
                captcha_closed = False
                for i in range(10):  # 10 iteraciones x 3 segundos = 30 segundos
                    try:
                        sc_elem = page.query_selector('[id*="securityChallenge"]')
                        modal = page.query_selector('[data-dialog][role="dialog"]')
                        
                        if (not sc_elem or not sc_elem.is_visible()) and (not modal or not modal.is_visible()):
                            logging.info("✅ Challenge de seguridad superado")
                            captcha_closed = True
                            break
                        
                        logging.info(f"⏳ Esperando que desaparezca el captcha... ({(i+1)*3}s)")
                        page.wait_for_timeout(3000)
                    except:
                        logging.info("✅ Challenge superado (elemento no encontrado)")
                        captcha_closed = True
                        break
                
                if not captcha_closed:
                    logging.warning("⚠️ El captcha no desapareció automáticamente")
                    logging.warning("🖐️ Por favor, resuelve el captcha manualmente en el navegador (tienes 60 segundos)...")
                    page.wait_for_timeout(60000)
                
                # Esperar adicional para que cargue la sesión autenticada
                logging.info("Esperando que cargue la sesión autenticada...")
                page.wait_for_timeout(10000)
            else:
                error_code = solver.error_code if hasattr(solver, 'error_code') else "Unknown"
                logging.error(f"❌ Error resolviendo captcha: {error_code}")
                final_data['exceptions'].append(f"Error captcha: {error_code}")
        else:
            # Si no hay captcha, esperar que termine el login normal
            logging.info("Esperando autenticación...")
            page.wait_for_timeout(10000)

        # Vamos a la página con filtros (esto debería disparar el POST a mixed_people/search)
        logging.info("Redirigiendo a la página con filtros aplicados...")
        
        page.goto(url, timeout=60000)
        logging.info("Página con filtros cargada")
        
        # Esperar que cargue completamente
        page.wait_for_timeout(10000)

        # 🔥 Extraer CSRF token desde las cookies o meta tags
        try:
            # Método 1: Desde cookie X-CSRF-TOKEN
            cookies = page.context.cookies()
            csrf_token = None
            
            for cookie in cookies:
                if cookie.get('name') == 'X-CSRF-TOKEN':
                    csrf_token = cookie.get('value')
                    logging.info(f"✅ CSRF token extraído de cookie: {csrf_token[:30]}...")
                    break
            
            # Método 2: Si no está en cookie, buscar en meta tag
            if not csrf_token:
                csrf_meta = page.query_selector('meta[name="csrf-token"]')
                if csrf_meta:
                    csrf_token = csrf_meta.get_attribute('content')
                    logging.info(f"✅ CSRF token extraído de meta tag: {csrf_token[:30]}...")
            
            if csrf_token:
                session_headers = {
                    "content-type": "application/json",
                    "x-csrf-token": csrf_token,
                    "x-accept-language": "en",
                    "x-referer-host": "app.apollo.io",
                    "x-referer-path": "/people",
                }
                logging.info(f"✅ Headers de sesión configurados con CSRF token")
            else:
                logging.warning("⚠️ No se pudo extraer CSRF token, usando headers mínimos")
                session_headers = {
                    "content-type": "application/json",
                }
        except Exception as e:
            logging.error(f"Error extrayendo CSRF token: {e}")
            session_headers = {
                "content-type": "application/json",
            }

        # Detectar total de registros disponibles
        try:
            total_text_element = page.locator('div.zp_tMpqI').text_content(timeout=15000)
            # Extraer el número después de "of" (ejemplo: "1 - 25 of 2,487" -> 2487)
            if "of" in total_text_element:
                total_str = total_text_element.split("of")[1].strip().replace(",", "")
                total_items = int(total_str)
                logging.info(f"Total de registros disponibles: {total_items}")
            else:
                total_items = 0
                logging.warning("No se pudo detectar el total de registros")
        except Exception as e:
            total_items = 0
            logging.error(f"Error al detectar total de registros: {e}")


        #----------------------------------------------------
        # Ciclo de paginación: obtener todas las páginas de resultados
        #----------------------------------------------------
        total_pages = (total_items // 25) + 1 if total_items > 0 else 1
        logging.info(f"Total de páginas a procesar: {total_pages}")

        # Payload base
        payload = {
            "page": 1,
            "per_page": 25,
            "contact_email_status_v2": ["verified"],
            "person_locations": ["United States"],
            "person_seniorities": ["owner", "founder", "c_suite", "partner", "vp", "head", "director"],
            "person_titles": [
                "manager", "general manager", "director", "owner", "president", "ceo",
                "rental", "rental manager", "founder", "it"
            ],
            "q_organization_keyword_tags": ["equipment rental"],
            "included_organization_keyword_fields": ["tags", "name"],
            "revenue_range": {"max": "10000000"},
            "sort_by_field": "recommendations_score",
            "sort_ascending": False,
            "context": "people-index-page",
            "finder_version": 2,
            "show_suggestions": False,
            "num_fetch_result": 1,
            "display_mode": "explorer_mode",
            "open_factor_names": [],
            "include_account_engagement_stats": False,
            "include_contact_engagement_stats": False,
            "typed_custom_fields": [],
        }

        api_url = "https://app.apollo.io/api/v1/mixed_people/search"

        # Iterar por cada página
        for current_page in range(1, total_pages + 1):
            logging.info(f"Procesando página {current_page} de {total_pages}...")
            
            # Actualizar el número de página
            payload["page"] = current_page

            # 🔥 Petición usando el request context de Playwright (reusa cookies de sesión)
            resp = page.context.request.post(
                api_url,
                data=json.dumps(payload),
                headers=session_headers
            )

            if resp.status != 200:
                logging.error(f"Error en API Apollo (página {current_page}): {resp.status} {resp.text()}")
                final_data["issues"] += 1
                # Continuar con la siguiente página en lugar de retornar
                continue

            # Intentar parsear JSON con manejo de errores
            try:
                response_json = resp.json()
            except Exception as json_error:
                logging.error(f"❌ Error parseando JSON en página {current_page}: {json_error}")
                logging.error(f"Status: {resp.status}")
                logging.error(f"Contenido de respuesta (primeros 500 chars): {resp.text()[:500]}")
                final_data["issues"] += 1
                continue
            
            people = response_json.get("people", [])
            logging.info(f"Página {current_page}: {len(people)} personas encontradas")

            # Procesar cada persona
            for person in people:
                row_dict = {}
                
                # Información básica de la persona
                row_dict["nombre"] = person.get("name")
                row_dict["titulo"] = person.get("title")
                row_dict["linkedin_url"] = person.get("linkedin_url")
                row_dict["pais"] = person.get("country")
                row_dict["ciudad"] = person.get("city")
                row_dict["estado"] = person.get("state")
                
                # Información de la empresa
                # Buscar el nombre de la empresa en employment_history que coincida con organization_id
                empresa_nombre = None
                organization_id = person.get("organization_id")
                employment_history = person.get("employment_history", [])
                
                if organization_id and employment_history:
                    for job in employment_history:
                        if job.get("organization_id") == organization_id:
                            empresa_nombre = job.get("organization_name")
                            break
                
                # Si no se encontró en employment_history, usar organization_name directo
                if not empresa_nombre:
                    empresa_nombre = person.get("organization_name")
                
                row_dict["empresa_nombre"] = empresa_nombre
                row_dict["empresa_id"] = organization_id
                
                # 🔥 PETICIÓN INDIVIDUAL PARA DESBLOQUEAR EMAIL Y TELÉFONO
                person_id = person.get("id")
                primera_peticion_guardada = final_data.get("primera_peticion_prospects_guardada", False)
                
                if person_id:
                    try:
                        logging.info(f"Desbloqueando datos de {row_dict['nombre']} (ID: {person_id})...")
                        
                        # Payload para add_to_my_prospects
                        prospect_payload = {
                            "entity_ids": [person_id],
                            "needs_direct_dial": True,
                            "analytics_context": "Searcher: Individual Add Button",
                            "cta_name": "Access Mobile"
                        }
                        
                        # Petición POST para desbloquear datos
                        prospect_resp = page.context.request.post(
                            "https://app.apollo.io/api/v1/mixed_people/add_to_my_prospects",
                            data=json.dumps(prospect_payload),
                            headers=session_headers
                        )
                        
                        # Guardar la primera respuesta en un archivo txt para análisis
                        if not primera_peticion_guardada and prospect_resp.status == 200:
                            try:
                                import os
                                temp_dir = os.path.join(os.getcwd(), "temp_file")
                                os.makedirs(temp_dir, exist_ok=True)
                                
                                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                                txt_filename = f"apollo_add_to_prospects_{timestamp}.txt"
                                txt_filepath = os.path.join(temp_dir, txt_filename)
                                
                                with open(txt_filepath, 'w', encoding='utf-8') as f:
                                    f.write("=" * 80 + "\n")
                                    f.write("PRIMERA RESPUESTA - add_to_my_prospects\n")
                                    f.write("=" * 80 + "\n\n")
                                    f.write(json.dumps(prospect_resp.json(), indent=2, ensure_ascii=False))
                                
                                logging.info(f"📝 Primera respuesta de add_to_my_prospects guardada en: {txt_filepath}")
                                final_data["primera_peticion_prospects_guardada"] = True
                                primera_peticion_guardada = True
                            except Exception as e:
                                logging.error(f"Error al guardar primera respuesta de add_to_my_prospects: {e}")
                        
                        if prospect_resp.status == 200:
                            res_person = prospect_resp.json()
                            contacts = res_person.get("contacts", [])
                            
                            if contacts and len(contacts) > 0:
                                contact = contacts[0]
                                
                                # Extraer email desde contacts
                                email = contact.get("email")
                                email_status = contact.get("email_status")
                                row_dict["correo"] = email
                                row_dict["email_verificado"] = email_status == "verified"
                                
                                # Extraer teléfono desde contacts phone_numbers
                                phone_numbers = contact.get("phone_numbers", [])
                                if phone_numbers and len(phone_numbers) > 0:
                                    phone_obj = phone_numbers[0]
                                    row_dict["telefono"] = phone_obj.get("sanitized_number") or phone_obj.get("raw_number")
                                else:
                                    row_dict["telefono"] = None
                                
                                logging.info(f"✅ Datos desbloqueados: {email} / {row_dict['telefono']}")
                            else:
                                logging.warning(f"⚠️ No se encontraron contacts en la respuesta de add_to_my_prospects")
                                row_dict["correo"] = None
                                row_dict["email_verificado"] = False
                                row_dict["telefono"] = None
                        else:
                            logging.error(f"❌ Error en add_to_my_prospects: {prospect_resp.status} {prospect_resp.text()}")
                            row_dict["correo"] = None
                            row_dict["email_verificado"] = False
                            row_dict["telefono"] = None
                    
                    except Exception as e:
                        logging.error(f"Error al desbloquear datos de {person_id}: {e}")
                        row_dict["correo"] = None
                        row_dict["email_verificado"] = False
                        row_dict["telefono"] = None
                else:
                    logging.warning(f"⚠️ Person sin ID, no se puede desbloquear")
                    row_dict["correo"] = None
                    row_dict["email_verificado"] = False
                    row_dict["telefono"] = None
                
                # Información adicional útil
                row_dict["seniority"] = person.get("seniority")
                row_dict["departamentos"] = person.get("departments")
                row_dict["subdepartamentos"] = person.get("subdepartments")
                
                # Metadatos de scraping
                row_dict["link_origen"] = api_url
                row_dict["fecha_scraping"] = datetime.now().isoformat()

                final_data["caught"] += 1
                
                # Usar un identificador único para evitar duplicados
                unique_key = f"{row_dict['nombre']}_{row_dict['correo']}_{row_dict['empresa_nombre']}"
                final_data["process_data"][unique_key] = row_dict

            # Pequeña pausa entre páginas para no saturar la API
            if current_page < total_pages:
                logging.info("Esperando 2 segundos antes de la siguiente página...")
                page.wait_for_timeout(2000)

        logging.info(f"Scraping finalizado. Se encontraron {final_data['caught']} leads en total.")

    except Exception as e:
        logging.exception("Error durante el scraping de Apollo")
        final_data["exceptions"].append(str(e))
        return final_data
    finally:
        if browser is not None:
            browser.close()

    return final_data


def explore_apollo_data(entity_name):
    with sync_playwright() as playwright:
        return get_apollo_data(playwright, entity_name)