import streamlit as st
import os
from groq import Groq

# 1. Configuración de la página
st.set_page_config(page_title="Alegra Pipeline AI", page_icon="🚀", layout="wide")
st.title("🚀 Alegra: AI Lead Scoring & Outreach")
st.markdown("Herramienta inteligente para reducir el **24% de leads sin respuesta** mediante priorización y contacto en los primeros **5 minutos**.")
st.divider()

# 2. Conexión segura con Groq
API_KEY = os.environ.get("GROQ_API_KEY")

if not API_KEY:
    st.error("⚠️ Falta configurar la clave GROQ_API_KEY en los Secrets de Streamlit.")
    st.stop()

client = Groq(api_key=API_KEY)

# 3. Interfaz para ingresar datos del Lead
st.subheader("Datos del Nuevo Lead")

with st.form("lead_form"):
    col1, col2 = st.columns(2)
    
    with col1:
        lead_name = st.text_input("Nombre del Lead", placeholder="Ej: María Gómez")
        empresa = st.text_input("Nombre del Negocio/Empresa", placeholder="Ej: Tienda La Bendición")
        
    with col2:
        tiempo = st.selectbox("Tiempo desde el registro", [
            "Menos de 5 minutos", 
            "1 a 2 horas", 
            "Más de 24 horas"
        ])
        origen = st.selectbox("Origen del Lead", [
            "Búsqueda Orgánica (Google)", 
            "Anuncio de Facebook/Instagram", 
            "Recomendación"
        ])
        
    submit = st.form_submit_button("Analizar Lead y Generar Warm-up ⚡")

# 4. Lógica de la Inteligencia Artificial
if submit:
    if not lead_name or not empresa:
        st.warning("Por favor, llena el nombre y la empresa para analizar el lead.")
    else:
        with st.spinner("Analizando comportamiento y generando mensaje..."):
            
            # Instrucción del sistema (Prompt Engineering enfocado en Alegra)
            prompt = f"""
            Eres un experto en ventas y análisis de pipeline trabajando para Alegra (un sistema de contabilidad y facturación para pymes).
            Tu objetivo es ayudar al equipo comercial a evitar que los leads se enfríen (actualmente hay un 24% de tasa de no respuesta).
            
            Evalúa el siguiente lead entrante:
            - Nombre: {lead_name}
            - Negocio: {empresa}
            - Tiempo desde el registro: {tiempo}
            - Origen: {origen}
            
            Tu respuesta debe tener EXACTAMENTE este formato:
            
            ### 🎯 Score de Prioridad: [Alta / Media / Baja]
            (Si el tiempo es "Menos de 5 minutos", la prioridad DEBE ser Alta).
            
            ### 📊 Análisis de Comportamiento
            Redacta un párrafo corto (máximo 3 líneas) explicando por qué este lead es importante y cómo el origen del lead afecta la estrategia.
            
            ### 💬 Mensaje de Outreach Sugerido (WhatsApp/Email)
            Redacta un mensaje rompehielos (warm-up) muy amigable, natural y corto. El objetivo NO es vender de inmediato, sino ofrecer ayuda con su primeros pasos en Alegra para generar confianza y lograr que respondan. Usa un tono cercano.
            """
            
            try:
                # Llamada a Llama 3 a través de Groq
                completion = client.chat.completions.create(
                    model="llama-3.1-8b-instant",
                    messages=[
                        {"role": "system", "content": "Eres un asistente estricto con el formato solicitado."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.7,
                )
                
                respuesta = completion.choices[0].message.content
                
                # Mostrar el resultado en una caja destacada
                st.success("¡Análisis completado!")
                st.markdown(respuesta)
                
            except Exception as e:
                st.error(f"Error de conexión con la IA: {e}")
