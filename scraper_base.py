import json
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import time

def scrape_celsia_home():
    url = "https://www.celsia.com/"
    print(f"Iniciando scraping de: {url}")
    
    # Iniciar Playwright
    with sync_playwright() as p:
        # Lanzar el navegador (headless=True significa que no verás la ventana emergente, es más rápido)
        browser = p.chromium.launch(headless=True)
        
        # Crear un contexto con un User-Agent de un navegador real para evitar bloqueos
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        
        # Abrir una nueva pestaña
        page = context.new_page()
        
        try:
            # Navegar a la página y esperar a que cargue (networkidle asegura que termine de cargar JS y peticiones)
            print("Navegando y esperando a que cargue el contenido dinámico...")
            page.goto(url, wait_until="networkidle", timeout=30000)
            
            # Una buena práctica: hacer un pequeño scroll para forzar carga de imágenes/elementos "lazy"
            page.evaluate("window.scrollBy(0, document.body.scrollHeight)")
            time.sleep(2) # Pausa técnica (Politeness)
            
            # Extraer el HTML final renderizado
            html_content = page.content()
            print("HTML extraído con éxito. Parseando con BeautifulSoup...")
            
            # Pasar el HTML a BeautifulSoup
            soup = BeautifulSoup(html_content, "lxml")
            
            # --- LIMPIEZA DE DATOS ---
            # Eliminar etiquetas que no contienen texto útil para nuestro Q&A
            for unwanted in soup(['script', 'style', 'nav', 'footer', 'noscript', 'header']):
                unwanted.extract()
                
            # Extraer Títulos (h1, h2, h3)
            titulos = [h.get_text(strip=True) for h in soup.find_all(['h1', 'h2', 'h3']) if h.get_text(strip=True)]
            
            # Extraer Párrafos (p)
            parrafos = [p.get_text(strip=True) for p in soup.find_all('p') if p.get_text(strip=True)]
            
            # Extraer Enlaces (a) - Para usarlos en el siguiente paso (crawling)
            enlaces_raw = soup.find_all('a', href=True)
            enlaces_internos = set()
            for a in enlaces_raw:
                href = a['href']
                if "celsia.com" in href or href.startswith("/"):
                    enlaces_internos.add(href)
                    
            # Consolidar información en un diccionario
            datos = {
                "url": url,
                "titulos": titulos,
                "parrafos": parrafos[:10], # Mostraremos solo los primeros 10 en consola por ahora
                "total_enlaces_internos_encontrados": len(enlaces_internos),
                "algunos_enlaces": list(enlaces_internos)[:5]
            }
            
            # Guardar en un archivo JSON para poder revisarlo
            with open("conocimiento_celsia_home.json", "w", encoding="utf-8") as f:
                json.dump(datos, f, ensure_ascii=False, indent=4)
                
            print("\n¡Scraping exitoso! Datos guardados en 'conocimiento_celsia_home.json'")
            print(f"Se encontraron {len(titulos)} títulos y {len(soup.find_all('p'))} párrafos de texto.")
            
        except Exception as e:
            print(f"Error durante el scraping: {e}")
            
        finally:
            # Siempre cerrar el navegador
            browser.close()

if __name__ == "__main__":
    scrape_celsia_home()
