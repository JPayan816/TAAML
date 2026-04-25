import json
import re
from unidecode import unidecode
from langchain_text_splitters import RecursiveCharacterTextSplitter

def limpiar_texto(texto):
    if not texto:
        return ""
    # Eliminar fragmentos de navegación y avisos comunes
    patrones_basura = [
        r"Mostrando \d+-\d+ de \d+",
        r"Acepto términos y condiciones.*",
        r"Línea de servicio al cliente.*",
        r"Facebook Celsia Energía.*",
        r"Escríbenos al correo:.*",
        r"▶ Escuchar resumen de noticia"
    ]
    for patron in patrones_basura:
        texto = re.sub(patron, "", texto, flags=re.IGNORECASE)
    
    # Limpiar espacios extra y saltos de línea múltiples
    texto = re.sub(r'\n\s*\n', '\n\n', texto)
    return texto.strip()

def categorizar_url(url):
    url = url.lower()
    if "/noticias/" in url:
        return "Noticias y Prensa"
    elif "/blog-celsia/" in url:
        return "Blog y Sostenibilidad"
    elif "regulatoria" in url or "creg" in url:
        return "Información Regulatoria y Tarifas"
    elif "quienes-somos" in url or "cultura" in url:
        return "Institucional y Cultura"
    elif "soluciones" in url or "productos" in url:
        return "Productos y Servicios"
    else:
        return "Información General"

def procesar_conocimiento():
    input_file = "base_conocimiento_celsia.json"
    output_md = "CELSIA_KNOWLEDGE_BASE.md"
    output_chunks = "celsia_chunks_ia.json"
    
    print(f"Leyendo datos de {input_file}...")
    with open(input_file, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    # Deduplicación por URL
    vistos = set()
    datos_unicos = []
    for item in data:
        if item['url'] not in vistos:
            vistos.add(item['url'])
            datos_unicos.append(item)
    
    print(f"Total de páginas únicas encontradas: {len(datos_unicos)}")
    
    # Organizar por categorías
    categorias = {}
    
    # Preparar Chunks para la Fase 3
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1200,
        chunk_overlap=200,
        separators=["\n\n", "\n", ". ", " ", ""]
    )
    all_chunks = []

    print("Procesando y categorizando contenido...")
    for item in datos_unicos:
        cat = categorizar_url(item['url'])
        if cat not in categorias:
            categorias[cat] = []
        
        contenido_limpio = limpiar_texto(item['contenido'])
        if len(contenido_limpio) < 100: # Ignorar páginas casi vacías
            continue
            
        item['contenido'] = contenido_limpio
        categorias[cat].append(item)
        
        # Generar chunks para IA
        chunks = splitter.split_text(contenido_limpio)
        for i, chunk in enumerate(chunks):
            all_chunks.append({
                "chunk_id": f"{item['url']}_{i}",
                "url": item['url'],
                "titulo": item['titulo_pagina'],
                "categoria": cat,
                "contenido": chunk
            })

    # Generar Markdown Enriquecido
    print(f"Generando {output_md}...")
    with open(output_md, "w", encoding="utf-8") as md:
        md.write("# 📗 BASE DE CONOCIMIENTO SEMÁNTICO - CELSIA\n\n")
        md.write("Este documento contiene la información oficial recolectada y procesada de Celsia S.A. E.S.P.\n\n")
        
        # Tabla de Contenidos
        md.write("## 📌 Índice de Contenidos\n")
        for cat in sorted(categorias.keys()):
            md.write(f"* [{cat}](#{cat.lower().replace(' ', '-')})\n")
        md.write("\n---\n\n")
        
        # Secciones
        for cat in sorted(categorias.keys()):
            md.write(f"## {cat}\n\n")
            for item in categorias[cat]:
                titulo = item['titulo_pagina'].replace("|", "").strip()
                md.write(f"### {titulo}\n")
                md.write(f"**🌐 Fuente:** [{item['url']}]({item['url']})\n\n")
                md.write(f"{item['contenido']}\n\n")
                md.write("---\n\n")
                
    # Guardar Chunks para Fase 3
    with open(output_chunks, "w", encoding="utf-8") as f:
        json.dump(all_chunks, f, ensure_ascii=False, indent=4)
        
    print(f"Fase 2 completada con exito.")
    print(f"Archivo Markdown generado: {output_md}")
    print(f"Chunks para IA generados: {len(all_chunks)} fragmentos en {output_chunks}")

if __name__ == "__main__":
    procesar_conocimiento()
