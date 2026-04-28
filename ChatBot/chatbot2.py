import streamlit as st
from ollama import chat, ChatResponse
import ollama
from google import genai
from google.genai import types
import os
from dotenv import load_dotenv

# --- CONFIGURACIÓN DE LA PÁGINA ---
st.set_page_config(page_title="Chat con Celcia/Kiwi", page_icon="⚡")
load_dotenv()

# --- ÁREA 1: PANEL LATERAL (Configuraciones) ---
with st.sidebar:
    st.header("⚙️ Configuración del Bot")
    
    # 1. Selector de Proveedor
    proveedor = st.radio("Selecciona el entorno del modelo:", ["Local (Ollama)", "En línea (Gemini)"])
    
    # 2. Lógica condicional según el proveedor
    if proveedor == "Local (Ollama)":
        #modelos_info = Client.list()
        #modelos_disponibles = ["gemma4:latest", "llama3:latest", "mistral:latest"]
        try:
            modelos_info = ollama.list()
            
            # Dependiendo de la versión de la librería ollama, la respuesta puede variar ligeramente
            if hasattr(modelos_info, 'models'):
                modelos_disponibles = [m.model for m in modelos_info.models]
            else:
                modelos_disponibles = [m['name'] for m in modelos_info.get('models', [])]
                
            if not modelos_disponibles:
                modelos_disponibles = ["No se encontraron modelos locales"]
                
        except Exception as e:
            modelos_disponibles = ["Error al conectar con Ollama"]
            st.error("Asegúrate de que la aplicación de Ollama esté abierta y ejecutándose en segundo plano.")
        modelo_seleccionado = st.selectbox("Selecciona el modelo local:", modelos_disponibles)
        api_key = None # No necesitamos API key para entorno local
        
    else: # En línea (Gemini)
        modelos_disponibles = ["gemini-3-flash-preview", "gemini-1.5-flash", "gemini-1.5-pro"]
        modelo_seleccionado = st.selectbox("Selecciona el modelo en línea:", modelos_disponibles)
        # Campo para ingresar la API Key de forma segura
        api_key =os.getenv("GEMINI_API_KEY")
        #st.caption("Obtén tu API Key en [Google AI Studio](https://aistudio.google.com/)")

    st.divider()

    # --- NUEVA SECCIÓN: CARGA DE CONOCIMIENTO (.md) ---
    st.subheader("📚 Conocimiento Base")
    archivo_md = st.file_uploader("Sube el archivo de Celsia (.md)", type=["md"])
    contenido_contexto = ""
    
    if archivo_md:
        contenido_contexto = archivo_md.read().decode("utf-8")
        st.success("Información cargada correctamente.")
    
    # 3. Instrucciones del Sistema
    instrucciones_por_defecto = "Eres un chatbot AI, te llamas Kiwi. Tienes que hablar como si fueras un humano, nunca reveles que eres un chatbot."
    system_prompt = st.text_area("Instrucciones (System Prompt):", value=instrucciones_por_defecto, height=150)

    # Combinamos personalidad + datos del archivo .md
    if contenido_contexto:
        system_prompt = f"{instrucciones_por_defecto}\n\nUsa la siguiente información para responder dudas sobre Celsia:\n{contenido_contexto}"
    else:
        system_prompt = instrucciones_por_defecto

    if st.button("Limpiar historial"):
        st.session_state.messages = []
        st.rerun()
    
# --- ÁREA 2: INTERFAZ PRINCIPAL (Chat) ---
st.title("Chat con Celcia ⚡")

# Inicializar historial de chat en la sesión
if "messages" not in st.session_state:
    st.session_state.messages = []

# Mostrar mensajes de chat del historial al recargar la app
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message['content'])

# Reaccionar a la entrada del usuario
if prompt := st.chat_input("Hola, somos Celcia..."):
    
    # Mostrar mensaje del usuario en la interfaz y agregarlo al historial
    st.chat_message("user").markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    with st.spinner("Generando respuesta..."):
        try:
            if proveedor == "Local (Ollama)":
                # Formato para Ollama
                mensajes_api = [{"role": "system", "content": system_prompt}] + st.session_state.messages
                response: ChatResponse = chat(model=modelo_seleccionado, messages=mensajes_api, stream=False)
                respuesta_texto = response['message']['content']
                
            elif proveedor == "En línea (Gemini)":
                # Validación de API Key
                if not api_key:
                    st.error("⚠️ Por favor, ingresa tu Google API Key en el panel lateral para usar Gemini.")
                    st.stop() # Detiene la ejecución para no lanzar error de API
                
                client = genai.Client(api_key=api_key)
                # 1. Transformar el historial de Streamlit al formato que exige el nuevo SDK
                # Filtramos para que NO incluya el rol "system" en la lista de contenidos
                history_gemini = []
                for m in st.session_state.messages:
                    if m["role"] == "system":
                        continue
                    
                    # El nuevo SDK espera: role y una lista llamada parts
                    role_gemini = "user" if m["role"] == "user" else "model"
                    
                    history_gemini.append(
                        types.Content(
                            role=role_gemini,
                            parts=[types.Part(text=m["content"])]
                        )
                    )

                # 2. Realizar la petición
                # El system_instruction se pasa dentro de GenerateContentConfig
                response = client.models.generate_content(
                    model=modelo_seleccionado,
                    contents=history_gemini,
                    config=types.GenerateContentConfig(
                        system_instruction=system_prompt
                    )
                )

                respuesta_texto = response.text

            # Mostrar la respuesta en la interfaz
            with st.chat_message("assistant"):
                st.markdown(respuesta_texto)
            
            # Agregar la respuesta del asistente al historial de estado
            st.session_state.messages.append({"role": "assistant", "content": respuesta_texto})
            
        except Exception as e:
            st.error(f"Se produjo un error. Detalle: {e}")