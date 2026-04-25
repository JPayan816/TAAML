import json
import time
from urllib.parse import urljoin, urlparse
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

class CelsiaCrawler:
    def __init__(self, start_url, max_pages=10000):
        self.start_url = start_url
        # Limite de páginas a visitar para que la prueba no sea eterna. 
        # (Puedes subir esto a 500 o 1000 para extraer TODA la web)
        self.max_pages = max_pages 
        self.visited_urls = set()
        self.urls_to_visit = [start_url]
        self.knowledge_base = []
        self.base_domain = urlparse(start_url).netloc
        
    def is_valid_url(self, url):
        """Filtra URLs para asegurar que seguimos dentro del dominio de Celsia y no descargamos archivos basura."""
        parsed = urlparse(url)
        # 1. Debe ser del mismo dominio (celsia.com)
        if self.base_domain not in parsed.netloc:
            return False
            
        # 1.5. Reglas extraídas del robots.txt de Celsia
        if "/wp-admin/" in url or "wp-login.php" in url:
            return False
        if "/es/docs-inversionistas/11-de-mayo/" in url:
            return False
            
        # 2. Ignorar PDFs, imágenes, y archivos que no son texto
        invalid_extensions = ('.pdf', '.jpg', '.jpeg', '.png', '.gif', '.zip', '.doc', '.xlsx', '.mp4')
        if parsed.path.lower().endswith(invalid_extensions):
            return False
        return True

    def clean_text(self, text):
        """Limpia el texto de espacios extras y saltos de línea molestos."""
        if not text:
            return ""
        # Reemplazar múltiples espacios o saltos de línea por un solo espacio
        return " ".join(text.split())

    def crawl(self):
        print(f"Iniciando Crawling desde: {self.start_url} (Límite: {self.max_pages} páginas)")
        
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            )
            page = context.new_page()

            while self.urls_to_visit and len(self.visited_urls) < self.max_pages:
                current_url = self.urls_to_visit.pop(0)
                
                # Evitar bucles
                if current_url in self.visited_urls:
                    continue
                    
                print(f"[{len(self.visited_urls) + 1}/{self.max_pages}] Scrapeando: {current_url}")
                
                try:
                    # Cargar página
                    page.goto(current_url, wait_until="domcontentloaded", timeout=30000)
                    time.sleep(1) # Pequeño delay de cortesía (politeness)
                    
                    html = page.content()
                    soup = BeautifulSoup(html, "lxml")
                    
                    # --- LIMPIEZA ---
                    for unwanted in soup(['script', 'style', 'nav', 'footer', 'noscript', 'header', 'aside']):
                        unwanted.extract()
                    
                    # --- EXTRACCIÓN DE TEXTO ---
                    # Para la base de conocimiento Q&A, lo mejor es extraer el texto en bloques coherentes
                    page_title = soup.find('title').get_text(strip=True) if soup.find('title') else "Sin título"
                    
                    # Extraer párrafos con su texto limpio
                    paragraphs = []
                    for p_tag in soup.find_all('p'):
                        texto = self.clean_text(p_tag.get_text())
                        # Solo guardamos párrafos que tengan sentido (más de 20 caracteres)
                        if len(texto) > 20:
                            paragraphs.append(texto)
                            
                    # Si la página tiene contenido útil, la guardamos
                    if paragraphs:
                        self.knowledge_base.append({
                            "url": current_url,
                            "titulo_pagina": page_title,
                            "contenido": "\n".join(paragraphs)
                        })
                    
                    # --- EXTRACCIÓN DE ENLACES PARA SEGUIR NAVEGANDO ---
                    for a_tag in soup.find_all('a', href=True):
                        href = a_tag['href']
                        
                        # Construir la URL completa si es relativa (ej. "/sobre-nosotros" -> "https://celsia.com/sobre-nosotros")
                        full_url = urljoin(current_url, href)
                        
                        # Limpiar la URL de anclas (#seccion) para no visitar la misma página dos veces
                        full_url = full_url.split('#')[0] 
                        
                        if self.is_valid_url(full_url) and full_url not in self.visited_urls and full_url not in self.urls_to_visit:
                            self.urls_to_visit.append(full_url)
                            
                except Exception as e:
                    print(f"Error en {current_url}: {e}")
                
                finally:
                    # Marcar como visitada incluso si falla para no reintentar infinitamente
                    self.visited_urls.add(current_url)

            # Cerrar navegador al terminar
            browser.close()
            
        # Guardar todo el conocimiento al final
        self.save_data()

    def save_data(self):
        output_file = "base_conocimiento_celsia.json"
        print(f"\nGuardando {len(self.knowledge_base)} páginas de conocimiento en '{output_file}'...")
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(self.knowledge_base, f, ensure_ascii=False, indent=4)
        print("¡Proceso Finalizado con Éxito!")

if __name__ == "__main__":
    # max_pages=10000 asegura que escanee prácticamente todo el sitio.
    # Empezamos desde el mapa del sitio tal como sugeriste, para atrapar todas las rutas clave de inmediato.
    crawler = CelsiaCrawler(start_url="https://www.celsia.com/es/mapa-del-sitio/", max_pages=10000)
    crawler.crawl()
