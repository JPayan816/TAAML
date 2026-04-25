import json
from googlesearch import search
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import time

def buscar_noticias_celsia(query="Celsia Colombia", max_results=5):
    """Busca noticias o artículos en la web sobre Celsia usando Playwright en Google."""
    print(f"Buscando artículos sobre: '{query}'...")
    links = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        try:
            # Ir a Google
            search_url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
            page.goto(search_url)
            # Esperar a que carguen los resultados
            page.wait_for_selector('div.g')
            # Extraer links de los títulos
            # Google usa etiquetas 'a' dentro de 'h3' para los títulos principales
            anchors = page.query_selector_all('div.g a')
            for a in anchors:
                href = a.get_attribute('href')
                if href and href.startswith('http') and 'google' not in href:
                    links.append(href)
                    if len(links) >= max_results:
                        break
        except Exception as e:
            print(f"Error buscando en Google: {e}")
        finally:
            browser.close()
    return links

def extraer_texto_noticia(url, context):
    """Extrae el texto de un enlace de noticia usando Playwright."""
    try:
        page = context.new_page()
        # Navegar con un timeout más corto para no quedarnos pegados en webs de noticias pesadas
        page.goto(url, wait_until="domcontentloaded", timeout=20000)
        time.sleep(1) # Politeness
        
        soup = BeautifulSoup(page.content(), "lxml")
        
        # Limpieza estándar
        for unwanted in soup(['script', 'style', 'nav', 'footer', 'aside', 'header']):
            unwanted.extract()
            
        # En las noticias, el contenido principal suele estar en etiquetas <p> o <article>
        parrafos = [p.get_text(strip=True) for p in soup.find_all('p') if len(p.get_text(strip=True)) > 30]
        texto = " ".join(parrafos)
        
        page.close()
        
        if texto:
            return texto
        return None
        
    except Exception as e:
        print(f"No se pudo extraer {url}: {e}")
        return None

def recolectar_noticias():
    urls_noticias = buscar_noticias_celsia("Celsia Colombia sostenibilidad proyectos", max_results=5)
    conocimiento_externo = []
    
    print(f"Se encontraron {len(urls_noticias)} artículos externos. Iniciando extracción...")
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0 Safari/537.36"
        )
        
        for url in urls_noticias:
            print(f"Extrayendo noticia: {url}")
            texto = extraer_texto_noticia(url, context)
            if texto:
                conocimiento_externo.append({
                    "fuente": "Externa/Noticias",
                    "url": url,
                    "contenido": texto
                })
                
        browser.close()
        
    # Guardar los datos
    output_file = "base_conocimiento_noticias.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(conocimiento_externo, f, ensure_ascii=False, indent=4)
        
    print(f"\n{len(conocimiento_externo)} noticias guardadas en '{output_file}'")

if __name__ == "__main__":
    recolectar_noticias()
