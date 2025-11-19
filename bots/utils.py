import logging

from config.config import Config
from playwright.sync_api import Playwright, Error as PlaywrightError



def create_browser_context(playwright: Playwright, url, proxy_select = 'INTERNACIONAL'):
    """
    Crea y retorna un navegador y una página en Playwright con proxy autenticado.
    """
    ProxyRequerido = Config.PROXY_REQUERIDO
    try:
        # Lanzar el navegador sin configurar el proxy en el launch
        browser_path = Config.BROWSER_PATH

        launch_args = {
            "headless": Config.BROWSER_HEADLESS,
            "args": ['--disable-blink-features=AutomationControlled']
        }
        if proxy_select == "COLOMBIA":
            launch_args["args"].append("--lang=es-CO")

        if browser_path:
            launch_args["executable_path"] = browser_path

        browser = playwright.chromium.launch(**launch_args)
        logging.info("Navegador lanzado sin configuración de proxy en el launch.")

        if ProxyRequerido:
            proxy = Config.PROXYS
        
            if proxy[proxy_select]:
                if proxy_select == "COLOMBIA":
                    context = browser.new_context(
                        viewport={"width": 1920, "height": 1080},
                        user_agent=("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                                    "Chrome/85.0.4183.83 Safari/537.36"),
                        proxy=proxy[proxy_select],
                        locale="es-CO",
                        extra_http_headers={"Accept-Language": "es-CO,es;q=0.9,en;q=0.5"},
                    )
                else:
                    context = browser.new_context(
                        viewport={'width': 1920, 'height': 1080},
                        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/85.0.4183.83 Safari/537.36',
                        proxy=proxy[proxy_select]
                    )
                logging.info("✅ Contexto de Playwright creado exitosamente con proxy.")
            else:
                logging.info("❌ No existe el proxy seleccionado")
        else:
            logging.info("Proxy no requerido.")
            launch_args.pop("proxy", None)
            context = browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/85.0.4183.83 Safari/537.36'
            )
            logging.info("⚠️ Contexto de Playwright creado exitosamente sin proxy")

        # Tiempo de espera por defecto más amplio (30 segundos)
        context.set_default_timeout(30000)

        page = context.new_page()
        page.evaluate("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            });
        """)

        # Obtener IP del proxy
        ip_info = None
        
        try:
            ip_info = page.evaluate(
                """async () => {
                    const response = await fetch('https://ipinfo.io/json');
                    const data = await response.json();
                    return data;
                }"""
            )
            logging.info(f"🌍 IP utilizada: {ip_info}")
        except Exception as e:
            logging.error(f"❌ Error al obtener la IP del proxy: {e}")

        logging.info("Navegador listo para el scraping.")
        page.wait_for_timeout(2000)

        try:
            page.goto(url, timeout=90000)
        except Exception as e:
            logging.error(f"❌ Error al cargar la página: {e}")
            return browser, None, ip_info

        return browser, page, ip_info

    except Exception as e:
        logging.error(f"❌ Error al crear el contexto del navegador: {e}")
        return None, None, None
