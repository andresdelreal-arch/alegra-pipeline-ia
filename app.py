import streamlit as st
import os
import urllib.parse
from groq import Groq

# 1. Configuración de la página
st.set_page_config(page_title="Alegra Pipeline AI", page_icon="🚀", layout="wide")

# --- UPGRADE 1: DASHBOARD DE MÉTRICAS ---
st.title("🚀 Alegra: AI Lead Scoring & Outreach")
st.markdown("Herramienta inteligente para reducir la fuga de leads automatizando el primer contacto.")

# KPIs para impresionar al equipo de negocio
kpi1, kpi2, kpi3 = st.columns(3)
kpi1.metric(label="Tasa actual de 'No Responde'", value="24%", delta="- Objetivo: Reducir a 10%", delta_color="inverse")
kpi2.metric(label="SLA de Primer Contacto", value="< 5 Minutos", delta="CRÍTICO", delta_color="off")
kpi3.metric(label="Leads en Riesgo (Mensual)", value="~180", delta="Oportunidad de rescate")
st.divider()

# 2. Conexión segura con Groq
API_KEY = os.environ.get("GROQ_API_KEY")
if not API_KEY:
    st.error("⚠️ Falta configurar la clave GROQ_API_KEY en los Secrets.")
    st.stop()

client = Groq(api_key=API_KEY)

# 3. Interfaz para ingresar datos del Lead
st.subheader("Datos del Nuevo Lead Entrante")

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
        
    submit = st.form_submit_button("Analizar Lead y Generar Estrategia ⚡")

# 4. Lógica de la Inteligencia Artificial
if submit:
    if not lead_name or not empresa:
        st.warning("Por favor, llena el nombre y la empresa para analizar el lead.")
    else:
        with st.spinner("Procesando pipeline y consultando IA..."):
            
            # --- REGLAS DE NEGOCIO ---
            regla_accion = ""
            if tiempo == "Menos de 5 minutos":
                prioridad = "ALTA"
                regla_accion = "REGLA: Lead caliente (< 5 min). PROPONER REUNIÓN INMEDIATA. El mensaje debe invitar a una llamada rápida de 10 min hoy mismo con el ejecutivo para configurar su cuenta de Alegra."
            elif tiempo == "1 a 2 horas":
                prioridad = "MEDIA"
                regla_accion = "REGLA: Lead asíncrono (1-2 horas). ENVIAR DOCUMENTACIÓN. El mensaje debe indicar que le enviaste un correo con recursos técnicos y ofrecer ayuda por WhatsApp."
            else:
                prioridad = "BAJA"
                regla_accion = "REGLA: Lead en enfriamiento (> 24 horas). REACTIVACIÓN. Mensaje corto y no invasivo ofreciendo ayuda por si tuvo algún bloqueo al probar Alegra."
            
            # --- PROMPT MEJORADO ---
            prompt = f"""
            Eres un Top Sales Development Representative (SDR) en Alegra.
            Lead: {lead_name} de la empresa {empresa}.
            Origen: {origen}
            
            {regla_accion}
            
            Devuelve EXACTAMENTE la siguiente estructura, sin texto extra:
            
            ### 🛠️ Estrategia Sugerida
            [Breve justificación comercial de por qué tomar esta acción basada en el origen y tiempo].
            
            ### 💬 Mensaje Generado (Copia y Pega)
            [El mensaje exacto para el cliente. Amigable, profesional, usando emojis moderados].
            """
            
            try:
                completion = client.chat.completions.create(
                    model="llama-3.1-8b-instant",
                    messages=[
                        {"role": "system", "content": "Eres un asistente de ventas estricto que solo responde con la estructura solicitada."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.7,
                )
                
                respuesta = completion.choices[0].message.content
                
                # --- UPGRADE 2 y 3: PRESENTACIÓN DE RESULTADOS ---
                st.success(f"¡Score Calculado! Prioridad: {prioridad}")
                
                # Mostrar respuesta de la IA
                st.markdown(respuesta)
                
                st.divider()
                st.subheader("Acciones Rápidas")
                
                # Crear URL para WhatsApp pre-llenado (Simulado)
                mensaje_wa = f"Hola {lead_name}, soy del equipo de Alegra. Vi que te registraste recientemente..."
                texto_url = urllib.parse.quote(mensaje_wa)
                
                col_btn1, col_btn2 = st.columns(2)
                with col_btn1:
                    st.link_button("📲 Enviar a WhatsApp Web", f"https://wa.me/?text={texto_url}", use_container_width=True)
                with col_btn2:
                    # Acordeón para simular integración técnica
                    with st.expander("⚙️ Ver Payload para integración CRM (JSON)"):
                        st.json({
                            "lead_id": "ALG-90210",
                            "nombre": lead_name,
                            "empresa": empresa,
                            "score_prioridad": prioridad,
                            "tiempo_registro": tiempo,
                            "accion_recomendada": "whatsapp_outreach",
                            "estado_pipeline": "warm_up"
                        })
                
            except Exception as e:
                st.error(f"Error de conexión con la IA: {e}")
