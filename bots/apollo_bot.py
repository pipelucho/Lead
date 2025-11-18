"""
Bot para scraping de Apollo.io usando Playwright.
Extrae información de personas con los filtros aplicados.
"""
from typing import List, Dict, Any, Optional
import asyncio
import time
from playwright.async_api import async_playwright, Page, Browser, TimeoutError as PlaywrightTimeoutError

from bots.base_bot import BaseBot
from config import config


class ApolloBot(BaseBot):
    """Bot para extraer información de personas desde Apollo.io."""
    
    # URL de Apollo con filtros preconfigurados
    APOLLO_URL = (
        "https://app.apollo.io/#/people?"
        "sortAscending=false&sortByField=recommendations_score"
        "&personLocations[]=United%20States"
        "&page=1"
        "&personSeniorities[]=owner"
        "&personSeniorities[]=founder"
        "&personSeniorities[]=c_suite"
        "&personSeniorities[]=partner"
        "&personSeniorities[]=vp"
        "&personSeniorities[]=head"
        "&personSeniorities[]=director"
        "&contactEmailStatusV2[]=verified"
        "&organizationIndustryTagIds[]=5567cd4773696439dd350000"
    )
    
    LOGIN_URL = "https://app.apollo.io/#/login"
    
    def __init__(self, max_pages: int = 1, headless: bool = False):
        """
        Inicializa el bot de Apollo.
        
        Args:
            max_pages: Número máximo de páginas a scrapear
            headless: Si True, ejecuta el navegador sin interfaz gráfica
        """
        super().__init__("ApolloBot")
        self.max_pages = max_pages
        self.headless = headless
        self.email = config.APOLLO_EMAIL
        self.password = config.APOLLO_PASSWORD
        
        if not self.email or not self.password:
            raise ValueError("Credenciales de Apollo.io no configuradas en .env")
    
    def scrape(self) -> List[Dict[str, Any]]:
        """
        Realiza el scraping de Apollo.io.
        
        Returns:
            Lista de diccionarios con datos de personas
        """
        # Ejecutar el scraping asíncrono
        return asyncio.run(self._scrape_async())
    
    async def _scrape_async(self) -> List[Dict[str, Any]]:
        """Método asíncrono para realizar el scraping con Playwright."""
        all_personas = []
        
        async with async_playwright() as p:
            # Iniciar navegador
            self.logger.info("Iniciando navegador...")
            browser = await p.chromium.launch(headless=self.headless)
            
            # Crear contexto con user agent
            context = await browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            )
            
            page = await context.new_page()
            
            try:
                # Realizar login
                if not await self._login(page):
                    self.logger.error("Error en el login, abortando scraping")
                    return all_personas
                
                # Navegar a la URL con filtros
                self.logger.info("Navegando a la página de personas con filtros aplicados...")
                await page.goto(self.APOLLO_URL, wait_until="networkidle", timeout=60000)
                await asyncio.sleep(3)
                
                # Scrapear páginas
                for page_num in range(1, self.max_pages + 1):
                    self.logger.info(f"Scrapeando página {page_num}/{self.max_pages}")
                    
                    personas = await self._scrape_page(page)
                    all_personas.extend(personas)
                    
                    self.logger.info(f"Extraídas {len(personas)} personas de la página {page_num}")
                    
                    # Si hay más páginas, navegar a la siguiente
                    if page_num < self.max_pages:
                        if not await self._next_page(page):
                            self.logger.info("No hay más páginas disponibles")
                            break
                    
                    await asyncio.sleep(self.delay)
                
            except Exception as e:
                self.logger.error(f"Error durante el scraping: {e}")
            
            finally:
                await browser.close()
        
        self.logger.info(f"Total de personas extraídas: {len(all_personas)}")
        return all_personas
    
    async def _login(self, page: Page) -> bool:
        """
        Realiza el login en Apollo.io.
        
        Args:
            page: Página de Playwright
        
        Returns:
            True si el login fue exitoso, False en caso contrario
        """
        try:
            self.logger.info("Accediendo a la página de login...")
            await page.goto(self.LOGIN_URL, wait_until="networkidle", timeout=60000)
            await asyncio.sleep(2)
            
            # Llenar formulario de login
            self.logger.info("Ingresando credenciales...")
            
            # Buscar el campo de email
            email_input = await page.wait_for_selector('input[type="email"]', timeout=10000)
            await email_input.fill(self.email)
            await asyncio.sleep(0.5)
            
            # Buscar el campo de password
            password_input = await page.wait_for_selector('input[type="password"]', timeout=10000)
            await password_input.fill(self.password)
            await asyncio.sleep(0.5)
            
            # Click en el botón de login
            self.logger.info("Haciendo clic en el botón de login...")
            login_button = await page.wait_for_selector('button[type="submit"]', timeout=10000)
            await login_button.click()
            
            # Esperar a que cargue la página después del login
            self.logger.info("Esperando confirmación de login...")
            await asyncio.sleep(5)
            
            # Verificar si el login fue exitoso
            # Apollo puede redirigir a diferentes páginas después del login
            current_url = page.url
            
            if "login" not in current_url.lower():
                self.logger.info("Login exitoso!")
                return True
            else:
                self.logger.error("Login fallido - aún en página de login")
                return False
            
        except PlaywrightTimeoutError as e:
            self.logger.error(f"Timeout durante el login: {e}")
            return False
        except Exception as e:
            self.logger.error(f"Error durante el login: {e}")
            return False
    
    async def _scrape_page(self, page: Page) -> List[Dict[str, Any]]:
        """
        Scrapea una página de resultados de Apollo.
        
        Args:
            page: Página de Playwright
        
        Returns:
            Lista de diccionarios con datos de personas
        """
        personas = []
        
        try:
            # Esperar a que cargue la tabla de resultados
            await asyncio.sleep(3)
            
            # Apollo.io usa una estructura dinámica, necesitamos inspeccionar los selectores correctos
            # Intentar encontrar las filas de personas
            
            # Selector común para las filas de personas en Apollo
            # Nota: Estos selectores pueden cambiar, ajustar según la estructura actual
            person_rows = await page.query_selector_all('[data-cy="people-row"], .zp_xVJ20, table tbody tr')
            
            if not person_rows:
                self.logger.warning("No se encontraron filas de personas en la página")
                return personas
            
            self.logger.info(f"Encontradas {len(person_rows)} filas de personas")
            
            for idx, row in enumerate(person_rows):
                try:
                    persona = await self._extract_person_data(row, page, idx)
                    if persona:
                        personas.append(persona)
                except Exception as e:
                    self.logger.error(f"Error extrayendo persona en fila {idx}: {e}")
            
        except Exception as e:
            self.logger.error(f"Error scrapeando la página: {e}")
        
        return personas
    
    async def _extract_person_data(self, row, page: Page, idx: int) -> Optional[Dict[str, Any]]:
        """
        Extrae los datos de una persona de una fila.
        
        Args:
            row: Elemento de la fila
            page: Página de Playwright
            idx: Índice de la fila
        
        Returns:
            Diccionario con los datos de la persona o None
        """
        try:
            persona = {}
            
            # Extraer nombre
            # Intentar diferentes selectores para el nombre
            name_selectors = [
                '[data-cy="person-name"]',
                '.zp_Y6y8d',
                'a[href*="/people/"]',
                '.person-name'
            ]
            
            name = None
            for selector in name_selectors:
                name_element = await row.query_selector(selector)
                if name_element:
                    name = await name_element.inner_text()
                    name = name.strip()
                    if name:
                        break
            
            if not name:
                self.logger.warning(f"No se pudo extraer el nombre en fila {idx}")
                return None
            
            persona['nombre'] = name
            
            # Extraer email
            email_selectors = [
                '[data-cy="person-email"]',
                'a[href^="mailto:"]',
                '.zp_xVJ20 a[href^="mailto:"]'
            ]
            
            email = None
            for selector in email_selectors:
                email_element = await row.query_selector(selector)
                if email_element:
                    email_text = await email_element.inner_text()
                    if email_text:
                        email = email_text.strip()
                        break
                    # Si no hay texto, intentar obtener del href
                    href = await email_element.get_attribute('href')
                    if href and href.startswith('mailto:'):
                        email = href.replace('mailto:', '').strip()
                        break
            
            persona['correo'] = email if email else None
            
            # Extraer teléfono (si está disponible)
            phone_selectors = [
                '[data-cy="person-phone"]',
                'a[href^="tel:"]',
                '.phone-number'
            ]
            
            phone = None
            for selector in phone_selectors:
                phone_element = await row.query_selector(selector)
                if phone_element:
                    phone_text = await phone_element.inner_text()
                    if phone_text:
                        phone = phone_text.strip()
                        break
            
            persona['telefono'] = phone if phone else None
            
            # Usar el email como identificación única (Apollo no proporciona identificación nacional)
            persona['identificacion'] = email if email else f"apollo_{int(time.time())}_{idx}"
            
            # Log de la persona extraída
            self.logger.debug(f"Persona extraída: {persona['nombre']} - {persona['correo']}")
            
            return persona
            
        except Exception as e:
            self.logger.error(f"Error extrayendo datos de la fila {idx}: {e}")
            return None
    
    async def _next_page(self, page: Page) -> bool:
        """
        Navega a la siguiente página de resultados.
        
        Args:
            page: Página de Playwright
        
        Returns:
            True si se pudo navegar a la siguiente página, False en caso contrario
        """
        try:
            # Buscar botón de siguiente página
            next_button_selectors = [
                'button[aria-label="Next page"]',
                'button[data-cy="next-page"]',
                '.pagination button:last-child',
                'button:has-text("Next")'
            ]
            
            for selector in next_button_selectors:
                next_button = await page.query_selector(selector)
                if next_button:
                    # Verificar si el botón está deshabilitado
                    is_disabled = await next_button.get_attribute('disabled')
                    if is_disabled:
                        return False
                    
                    await next_button.click()
                    await asyncio.sleep(3)
                    return True
            
            self.logger.warning("No se encontró el botón de siguiente página")
            return False
            
        except Exception as e:
            self.logger.error(f"Error navegando a la siguiente página: {e}")
            return False


# Ejemplo de uso
if __name__ == "__main__":
    # Crear bot (headless=False para ver el navegador durante el desarrollo)
    bot = ApolloBot(max_pages=2, headless=False)
    
    # Ejecutar bot
    stats = bot.run()
    
    print("\n" + "="*50)
    print("RESULTADOS DEL SCRAPING")
    print("="*50)
    print(f"Registros extraídos: {stats['records_scraped']}")
    print(f"Registros guardados: {stats['records_saved']}")
    print(f"Duración: {stats['duration']:.2f} segundos")
    print(f"Éxito: {'Sí' if stats['success'] else 'No'}")
    if stats['errors']:
        print(f"Errores: {stats['errors']}")
