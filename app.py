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
            
            # --- NUEVA LÓGICA DE NEGOCIO (REGLAS ESTRICTAS) ---
            regla_accion = ""
            if tiempo == "Menos de 5 minutos":
                regla_accion = """
                REGLA DE NEGOCIO: Como el lead tiene menos de 5 minutos, tu objetivo principal es PROCURAR UNA REUNIÓN INMEDIATA. 
                El mensaje debe proponer agendar una llamada rápida de 10 min hoy mismo junto al ejecutivo de cuenta para revisar la oportunidad y configurar su cuenta de Alegra.
                """
            elif tiempo == "1 a 2 horas":
                regla_accion = """
                REGLA DE NEGOCIO: Como el lead se registró hace 1 a 2 horas, la acción es ASÍNCRONA.
                El mensaje debe ser para WhatsApp, indicando que le acabas de enviar un correo detallado con documentación técnica y que estás atento por si tiene dudas.
                """
            else:
                regla_accion = """
                REGLA DE NEGOCIO: Como el lead tiene más de 24 horas (posiblemente frío), la acción es de REACTIVACIÓN.
                Redacta un mensaje muy corto y no invasivo ofreciendo ayuda para resolver cualquier bloqueo que haya tenido al probar la plataforma.
                """
            
            # --- PROMPT ACTUALIZADO ---
            prompt = f"""
            Eres un experto en ventas y análisis de pipeline trabajando para Alegra.
            Tu objetivo es ayudar al equipo comercial a evitar que los leads se enfríen.
            
            Evalúa el siguiente lead entrante:
            - Nombre: {lead_name}
            - Negocio: {empresa}
            - Tiempo desde el registro: {tiempo}
            - Origen: {origen}
            
            {regla_accion}
            
            Tu respuesta debe tener EXACTAMENTE este formato:
            
            ### 🎯 Score de Prioridad: [Alta / Media / Baja]
            
            ### 🛠️ Decisión del Agente
            Indica claramente la acción que decidiste tomar (Ej: "Proponer agenda inmediata" o "Enviar WhatsApp + Correo con documentación") y por qué.
            
            ### 💬 Mensaje Generado Listo para Enviar
            Redacta el mensaje exacto a enviar al cliente, aplicando estrictamente la REGLA DE NEGOCIO. Usa un tono amigable, profesional y cercano.
            """
            
            try:
                completion = client.chat.completions.create(
                    model="llama-3.1-8b-instant",
                    messages=[
                        {"role": "system", "content": "Eres un asistente de ventas estricto que sigue las reglas de negocio al pie de la letra."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.7,
                )
                
                respuesta = completion.choices[0].message.content
                
                st.success("¡Análisis completado!")
                st.markdown(respuesta)
                
            except Exception as e:
                st.error(f"Error de conexión con la IA: {e}")
