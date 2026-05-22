import asyncio
import re
import requests
import logging
from playwright.async_api import async_playwright

logger = logging.getLogger(__name__)

# ==========================================
# 1. SCRAPERS BASADOS EN API (RÁPIDOS)
# ==========================================

def scrape_exito(query: str, max_pages=1):
    resultados = []
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Accept": "application/json"
    }
    for page in range(max_pages):
        try:
            url = f"https://www.exito.com/api/catalog_system/pub/products/search/?ft={query}&_from={page * 50}&_to={(page * 50) + 49}"
            response = requests.get(url, headers=headers, timeout=15)
            if response.status_code not in [200, 206]: continue
            data = response.json()
            for item in data:
                try:
                    name = item.get("productName", "Sin nombre")
                    link = "https://www.exito.com/" + item.get("linkText", "") + "/p"
                    image = ""
                    items = item.get("items", [])
                    if items and items[0].get("images"):
                        image = items[0]["images"][0].get("imageUrl", "")
                    price = 0
                    if items and items[0].get("sellers"):
                        price = items[0]["sellers"][0].get("commertialOffer", {}).get("Price", 0)
                    
                    if price > 0:
                        resultados.append({"store": "Exito", "product": name, "price": float(price), "image": image, "url": link})
                except Exception: pass
        except Exception as e:
            logger.error(f"Error Éxito: {e}")
    return resultados

def scrape_olimpica(query: str):
    resultados = []
    url = f"https://www.olimpica.com/api/catalog_system/pub/products/search/?ft={query}"
    try:
        response = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
        if response.status_code not in [200, 206]: return []
        data = response.json()
        for item in data:
            try:
                name = item.get("productName", "Sin nombre")
                link = item.get("link", "")
                items = item.get("items", [])
                if not items: continue
                price = items[0].get("sellers", [{}])[0].get("commertialOffer", {}).get("Price", 0)
                if price <= 0: continue
                image = items[0]["images"][0].get("imageUrl", "") if items[0].get("images") else ""
                product_url = link if "olimpica.com" in link else f"https://www.olimpica.com{link}"
                
                resultados.append({"store": "Olimpica", "product": name, "price": float(price), "image": image, "url": product_url})
            except Exception: pass
    except Exception as e:
        logger.error(f"Error Olímpica: {e}")
    return resultados

# ==========================================
# 2. SCRAPERS ASÍNCRONOS CON PLAYWRIGHT
# ==========================================

async def scrape_alkosto_async(query: str):
    resultados = []
    url = f"https://www.alkosto.com/search?text={query}"
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.route("**/*", lambda route: route.abort() if route.request.resource_type in ["image", "font", "media"] else route.continue_())
        try:
            await page.goto(url, wait_until="domcontentloaded", timeout=30000)
            await page.wait_for_timeout(2000)
            selectors = [".js-product-item", ".product-item", ".ais-Hits-item"]
            productos = None
            for s in selectors:
                try:
                    await page.wait_for_selector(s, timeout=3000)
                    locator = page.locator(s)
                    if await locator.count() > 0:
                        productos = locator
                        break
                except: pass
            if productos:
                total = await productos.count()
                for i in range(min(total, 15)):
                    try:
                        html = await productos.nth(i).inner_html()
                        name = ""
                        for pattern in [r'title="([^"]+)"', r'alt="([^"]+)"', r'productName":"([^"]+)"']:
                            m = re.search(pattern, html)
                            if m: name = m.group(1); break
                        if not name: continue
                        precios = re.findall(r'\$[\d\.\,]+', html)
                        if not precios: continue
                        price = re.sub(r"[^\d]", "", precios[0])
                        url_m = re.search(r'<a[^>]+href="([^"]+)"', html)
                        p_url = url_m.group(1) if url_m else ""
                        if p_url and not p_url.startswith("http"):
                            p_url = f"https://www.alkosto.com{p_url}"
                        resultados.append({"store": "Alkosto", "product": name.strip(), "price": float(price), "image": "", "url": p_url})
                    except: pass
        except Exception as e: logger.error(f"Error Alkosto: {e}")
        finally: await browser.close()
    return resultados

async def scrape_mercadolibre_async(query: str):
    resultados = []
    url = f"https://www.mercadolibre.com.co/jm/search?as_word={query}"
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True, args=["--no-sandbox"])
        context = await browser.new_context(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
        page = await context.new_page()
        try:
            await page.goto(url, timeout=30000)
            await page.wait_for_selector(".ui-search-layout__item", timeout=10000)
            cards = await page.query_selector_all(".ui-search-layout__item")
            for card in cards[:15]:
                try:
                    titulo_el = await card.query_selector(".poly-component__title") or await card.query_selector(".ui-search-item__title")
                    if not titulo_el: continue
                    nombre = await titulo_el.inner_text()
                    promo_el = await card.query_selector(".poly-price__current .andes-money-amount__fraction")
                    if promo_el: price = re.sub(r"[^\d]", "", await promo_el.inner_text())
                    else: continue
                    link_el = await card.query_selector("a")
                    link = await link_el.get_attribute("href") if link_el else ""
                    resultados.append({"store": "Mercado Libre", "product": nombre.strip(), "price": float(price), "image": "", "url": link})
                except: pass
        except Exception as e: logger.error(f"Error MercadoLibre: {e}")
        finally: await browser.close()
    return resultados

async def scrape_falabella_async(query: str):
    resultados = []
    url = f"https://www.falabella.com.co/falabella-co/search?Ntt={query}"
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True, args=["--no-sandbox"])
        context = await browser.new_context(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
        
        # Bloquear pesados para optimizar velocidad de respuesta
        await context.route("**/*", lambda route: route.abort() if route.request.resource_type in ["font", "media", "websocket"] else route.continue_())
        page = await context.new_page()
        try:
            await page.goto(url, wait_until="domcontentloaded", timeout=30000)
            await page.wait_for_selector(".testHoverClass", timeout=10000)
            cards = await page.query_selector_all(".testHoverClass")
            
            for card in cards[:15]:
                try:
                    title_el = await card.query_selector("b[class*='title'], div[class*='pod-title'], .pod-title")
                    if not title_el: continue
                    nombre = await title_el.inner_text()
                    
                    price_el = await card.query_selector(".copy10") or await card.query_selector("span[class*='price']")
                    if not price_el: continue
                    precio = re.sub(r"[^\d]", "", await price_el.inner_text())
                    
                    link_el = await card.query_selector("a")
                    link = url
                    if link_el:
                        href = await link_el.get_attribute("href") or ""
                        link = href if href.startswith("http") else f"https://www.falabella.com.co{href}"
                        
                    resultados.append({"store": "Falabella", "product": nombre.strip(), "price": float(precio), "image": "", "url": link})
                except: pass
        except Exception as e: logger.error(f"Error Falabella: {e}")
        finally: await browser.close()
    return resultados

# ==========================================
# ORQUESTADOR CENTRAL ASÍNCRONO
# ==========================================
async def scrape_all_stores(query: str):
    logger.info(f"Mega-scraping concurrente activo para: {query}")
    loop = asyncio.get_event_loop()
    
    # Lanzar APIs tradicionales en hilos y Playwright nativo de forma asíncrona
    task_exito = loop.run_in_executor(None, scrape_exito, query)
    task_olimpica = loop.run_in_executor(None, scrape_olimpica, query)
    task_alkosto = scrape_alkosto_async(query)
    task_mercadolibre = scrape_mercadolibre_async(query)
    task_falabella = scrape_falabella_async(query)
    
    resultados = await asyncio.gather(
        task_exito,
        task_olimpica,
        task_alkosto,
        task_mercadolibre,
        task_falabella,
        return_exceptions=True
    )
    
    lista_final = []
    for res in resultados:
        if isinstance(res, list):
            lista_final.extend(res)
            
    # Eliminar duplicados exactos (mismo nombre y mismo precio)
    vistos = set()
    unicos = []
    for item in lista_final:
        key = (item["product"].lower().strip(), item["price"])
        if key not in vistos:
            vistos.add(key)
            unicos.append(item)
            
    return unicos