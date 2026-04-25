# Plan de Trabajo: Asistente Virtual para Celsia - Módulo 1

Este documento detalla el plan de acción paso a paso para construir la Base de Conocimiento Semántico y el Sistema Q&A para la empresa **Celsia**, cumpliendo con todos los requisitos de la actividad del Módulo 1.

> [!NOTE]
> Como solicitaste, este plan hace un énfasis especial en el primer paso: aprender y aplicar las mejores prácticas actuales de **Web Scraping** para extraer toda la información posible de Celsia.

## Fase 1: Extracción de Datos (Web Scraping de Celsia) 🕷️

El objetivo de esta fase es capturar el texto relevante del sitio web oficial (https://www.celsia.com/) y otras fuentes.

### 1.1 Herramientas y Mejores Prácticas Modernas
Para un scraping efectivo y robusto hoy en día, combinaremos herramientas según el tipo de contenido:

1.  **Requests + BeautifulSoup4**: Ideal para páginas estáticas (HTML puro, como blogs o artículos rápidos). Es muy rápido pero no ejecuta JavaScript.
2.  **Selenium / Playwright**: Necesarios para páginas dinámicas (donde el contenido carga después mediante JavaScript o requiere interacciones como clics). *Playwright es la herramienta moderna recomendada por excelencia hoy en día, aunque la guía menciona Selenium, ambos cumplen el propósito.*
3.  **Scrapy**: (Opcional pero poderoso) Es un framework completo si queremos descargar todo un sitio web de forma estructurada y asíncrona. Para esta actividad, una combinación de Playwright/Selenium y BeautifulSoup suele ser suficiente y más fácil de controlar.

**Mejores Prácticas que aplicaremos:**
*   **Rotación de User-Agents:** Para evitar que el servidor nos bloquee por identificar que somos un script, enviaremos cabeceras (headers) que simulan navegadores reales (Chrome, Firefox, Safari).
*   **Delays y Rate Limiting (Pausas):** No haremos peticiones masivas en segundos. Añadiremos pausas aleatorias (ej. 1 a 3 segundos) entre peticiones para ser "amigables" con los servidores de Celsia (Politeness).
*   **Manejo de Errores y Reintentos:** Si una página falla (Error 404 o 500), el script no debe romperse; debe registrar el error y continuar.
*   **Extracción Limpia:** Solo queremos el texto útil. Ignoraremos etiquetas `<nav>`, `<footer>`, `<script>`, y `<style>`.

### 1.2 Estrategia para Celsia
1.  **Punto de partida:** `https://www.celsia.com/`
2.  **Mapeo (Crawling):** Primero extraeremos todos los enlaces internos relevantes de las secciones:
    *   Quiénes somos / Nuestra empresa.
    *   Sostenibilidad / Informes.
    *   Hogares / Empresas (Productos y servicios).
    *   Noticias o Sala de prensa.
3.  **Extracción (Scraping):** Iteraremos sobre la lista de enlaces obtenida, entrando a cada página para extraer el título principal, subtítulos y párrafos de texto.

## Fase 2: Preprocesamiento y Segmentación (Chunking) 🧹

Una vez tengamos los textos crudos en archivos (ej. JSON o TXT):
1.  **Limpieza de Texto:** Utilizaremos expresiones regulares y librerías como `lxml` o el propio BeautifulSoup para remover espacios en blanco extra, caracteres especiales irrelevantes y restos de código HTML.
2.  **Segmentación (Chunking):** Los Modelos de Lenguaje (LLMs) tienen un límite de contexto. No podemos pasarles todo el sitio web de Celsia de golpe.
    *   Utilizaremos `RecursiveCharacterTextSplitter` de la librería **LangChain**.
    *   Dividiremos el texto en fragmentos (chunks) de tamaño manejable (ej. 1000 caracteres) manteniendo un "solapamiento" (overlap de 100-200 caracteres) para no cortar ideas por la mitad.

## Fase 3: Construcción del Sistema Q&A y Prompt Engineering 🧠

1.  **Selección de Framework:** Utilizaremos **LangChain**, ya que es el estándar de la industria para orquestar flujos de LLM.
2.  **Prompt de Sistema Robusto:** Diseñaremos un prompt que le dé un rol claro al LLM y evite alucinaciones.
    *   *Ejemplo de estructura:* "Eres un asistente virtual amigable de la empresa Celsia. Tu tarea es responder preguntas de los usuarios basándote ÚNICAMENTE en el siguiente contexto extraído del sitio web oficial. Si la respuesta no está en el contexto, di 'No tengo esa información por el momento'."
3.  **Inyección de Contexto:** Al prompt base se le inyectarán los "chunks" de texto que correspondan a la información de la empresa. *(Nota: En esta primera fase, según las instrucciones, pondremos todo el texto limpio en el prompt si cabe, o haremos una inyección básica).*

## Fase 4: Desarrollo de la Interfaz Web 🖥️

1.  **Streamlit:** Crearemos una interfaz web rápida en Python usando Streamlit.
2.  **Estructura:**
    *   Título y Logo de Celsia.
    *   Input para que el usuario escriba su pregunta.
    *   Botón de enviar y área de despliegue de la respuesta generada por el LLM.

## Fase 5: Pruebas y Documentación 📋

1.  **Batería de Pruebas:** Formularemos 20 preguntas que abarquen: Contacto, Horarios, Historia, Productos (Internet, Energía), Sostenibilidad.
2.  **Informe Final:** Redactaremos el documento final con la estructura solicitada (Descripción, Planteamiento, Preparación de datos, Modelado y Resultados).

---

> [!IMPORTANT]
> ## Preguntas Abiertas (Revisión del Usuario Requerida)
> Para comenzar de inmediato con la programación del scraper de Celsia, necesito que me confirmes un par de detalles:
> 
> 1.  **Elección de LLM:** ¿Prefieres que el código del aplicativo Q&A lo enfoquemos para utilizar **OpenAI (API privada)** o un modelo local Open Source como **Ollama (Llama 3 / Mistral)**?
> 2.  **Herramienta de Scraping:** La actividad menciona *Selenium*. Hoy en día, *Playwright* es más moderno, rápido y estable para lidiar con sitios web modernos. ¿Estás de acuerdo con que usemos **Playwright** (junto con BeautifulSoup) para enseñarte las mejores prácticas actuales, o prefieres ceñirte estrictamente a **Selenium**?
> 3.  **Entorno de trabajo:** Veo que estás en un proyecto de Node.js (`chat-asesores`). Sin embargo, las librerías mencionadas (BeautifulSoup, LangChain, Streamlit) son nativas y más maduras en **Python**. ¿Vamos a crear una carpeta separada para inicializar este proyecto en Python?

Por favor aprueba este plan y responde estas breves preguntas para que procedamos a crear el script de web scraping paso a paso.
