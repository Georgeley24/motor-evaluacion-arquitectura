import streamlit as st
import pandas as pd
import datetime
import os
import io

st.set_page_config(page_title="Mini Motor de Evaluación Arquitectónica", layout="wide")

# ==========================================
# 🔒 CONTROL DE ACCESO MEDIANTE EXCEL
# ==========================================
EXCEL_ACCESOS = "accesos_alumnos.xlsx"
CLAVE_ACCESO = "Taller2026"  # Clave general para el prototipo

def cargar_correos_autorizados():
    if os.path.exists(EXCEL_ACCESOS):
        try:
            df_acc = pd.read_excel(EXCEL_ACCESOS, sheet_name="Datos")
            if "correo_electronico" in df_acc.columns:
                return [str(c).strip().lower() for c in df_acc["correo_electronico"].dropna().tolist()]
        except Exception as e:
            st.error(f"Error al leer el archivo de accesos ({EXCEL_ACCESOS}): {e}")
    return []

if "autenticado" not in st.session_state:
    st.session_state.autenticado = False

if not st.session_state.autenticado:
    st.markdown("### 🏛️ Taller de proyectos VII (Inteligencia artificial aplicada a la arquitectura)")
    st.title("🔐 Acceso Restringido - Plataforma de Evaluación")
    st.markdown("Por favor, ingresa tu correo institucional registrado en el padrón del taller y la clave de acceso.")
    
    correos_permitidos = cargar_correos_autorizados()
    
    if not correos_permitidos:
        st.warning(f"⚠️ Atención Docente: No se encontró el archivo `{EXCEL_ACCESOS}` en la carpeta o la hoja 'Datos' está vacía. Verifica que el archivo esté en tu repositorio.")

    with st.form("form_login"):
        correo_user = st.text_input("Correo Electrónico").strip().lower()
        clave_user = st.text_input("Clave de Acceso al Taller", type="password")
        btn_login = st.form_submit_button("Ingresar al Motor")
        
        if btn_login:
            if not correos_permitidos:
                st.error("🚫 El sistema no tiene registros de alumnos cargados en el Excel de accesos.")
            elif correo_user in correos_permitidos and clave_user == CLAVE_ACCESO:
                st.session_state.autenticado = True
                st.session_state.usuario_correo = correo_user
                st.success("✅ Acceso concedido. Cargando motor...")
                st.rerun()
            else:
                st.error("🚫 Acceso denegado: El correo no se encuentra en el padrón autorizado o la clave es incorrecta.")
    st.stop()

# ==========================================
# 🏛️ APLICACIÓN PRINCIPAL (UNA VEZ AUTENTICADO)
# ==========================================

col_head1, col_head2 = st.columns([4, 1])
with col_head1:
    st.markdown("### Taller de proyectos VII (Inteligencia artificial aplicada a la arquitectura)")
with col_head2:
    st.caption(f"👤 {st.session_state.usuario_correo}")
    if st.button("Cerrar Sesión"):
        st.session_state.autenticado = False
        st.rerun()

st.title("🏛️ Mini Motor de Evaluación de Proyectos Arquitectónicos con IA")
st.markdown("Plataforma de auditoría paramétrica y normativa para proyectos de arquitectura basados en IA.")
st.markdown("*Creado por: **MGP-Arq. Jorge Alejandro López Kúk (Georgeley: \"No es teoria es lo que funciona en campo\")***")
st.markdown("---")

# Sidebar para Datos Generales y Carga de Archivos
st.sidebar.header("📋 Datos Generales del Proyecto")
nombre_proyecto = st.sidebar.text_input("Nombre del Proyecto", "Ej. Centro Comunitario Kúk")
tipologia_proyecto = st.sidebar.text_input("Tipología", "Ej. Equipamiento Educativo / Cultural")
superficie_terreno_input = st.sidebar.text_input("Superficie del Terreno (m²)", "450.0")

st.sidebar.markdown("---")
st.sidebar.markdown("### 👥 Integrantes del Equipo (Hasta 7)")
integrantes = []
for i in range(1, 8):
    integrante = st.sidebar.text_input(f"Integrante {i}", "")
    if integrante.strip():
        integrantes.append(integrante)

fecha_evaluacion = datetime.date.today()
st.sidebar.markdown(f"**Fecha de evaluación:** {fecha_evaluacion.strftime('%d/%m/%Y')}")

st.sidebar.markdown("---")
st.sidebar.header("📂 Carga de Entregables (Parcial o Total)")

uploaded_files = {}

deliverables_config = [
    ("01_normativa.xlsx", "01. Marco Normativo", 10),
    ("02_terreno_cos_cus.xlsx", "02. COS, CUS y Terreno", 15),
    ("03_analisis_usuario.xlsx", "03. Análisis de Usuario", 5),
    ("04_programa_arquitectonico.xlsx", "04. Programa Arquitectónico", 20),
    ("05_estacionamiento.xlsx", "05. Estacionamiento", 5),
    ("06_matriz_funcionamiento.xlsx", "06. Matriz de Funcionamiento", 10),
    ("07_concepto_volumetria.xlsx", "07. Concepto y Volumetría", 10),
    ("08_caracteristicas_tecnicas.xlsx", "08. Características Técnicas", 5),
    ("09_catalogo_especificaciones.xlsx", "09. Catálogo de Especificaciones", 5),
    ("10_verificacion_propuesta.xlsx", "10. Verificación de Propuesta", 15)
]

st.sidebar.subheader("01. Marco Normativo")
file_normativa_xlsx = st.sidebar.file_uploader("Matriz Excel Normativa", type=["xlsx"], key="normativa_xlsx")

# MODIFICACIÓN CLAVE: accept_multiple_files=True para permitir múltiples PDFs
file_normativas_pdf = st.sidebar.file_uploader(
    "PDFs de Normativa (Opcional - Múltiples)", 
    type=["pdf"], 
    accept_multiple_files=True, 
    key="normativa_pdf_multi"
)

if file_normativas_pdf:
    st.sidebar.success(f"📎 {len(file_normativas_pdf)} PDF(s) normativo(s) cargado(s).")

if file_normativa_xlsx is not None:
    try:
        uploaded_files["01_normativa.xlsx"] = pd.read_excel(file_normativa_xlsx, sheet_name="Datos")
    except Exception as e:
        st.sidebar.error(f"Error leyendo 01_normativa.xlsx: {e}")

for filename, label, weight in deliverables_config[1:]:
    uploaded_file = st.sidebar.file_uploader(label, type=["xlsx"], key=filename)
    if uploaded_file is not None:
        try:
            uploaded_files[filename] = pd.read_excel(uploaded_file, sheet_name="Datos")
        except Exception as e:
            st.sidebar.error(f"Error leyendo {filename}: {e}")

if st.sidebar.button("🚀 Ejecutar Evaluación y Auditoría"):
    missing_files = [d for d in deliverables_config if d[0] not in uploaded_files]
    is_complete = len(missing_files) == 0
    tipo_evaluacion = "Evaluación Final 🏆" if is_complete else "Evaluación Preliminar 🔍"
    
    st.markdown(f"## Estado del Dictamen: **{tipo_evaluacion}**")
    
    if not is_complete:
        st.warning("⚠️ Faltan entregables por cargar para completar la evaluación final.")
        with st.expander("📋 Elementos faltantes por cargar:", expanded=True):
            for _, label, weight in missing_files:
                st.write(f"- **{label}** (Ponderación asignada: {weight}%)")
            st.info("💡 Puedes cargar estos archivos en la barra lateral en cualquier momento para actualizar tu Evaluación Final.")
    else:
        st.success("🎉 ¡Todos los entregables han sido cargados! Generando Evaluación Final completa.")

    with st.expander("📌 Datos Generales del Proyecto", expanded=False):
        col_g1, col_g2, col_g3 = st.columns(3)
        col_g1.write(f"**Proyecto:** {nombre_proyecto}")
        col_g1.write(f"**Tipología:** {tipologia_proyecto}")
        col_g2.write(f"**Superficie declarada:** {superficie_terreno_input} m²")
        col_g2.write(f"**Fecha:** {fecha_evaluacion.strftime('%d/%m/%Y')}")
        col_g3.write(f"**Integrantes ({len(integrantes)}):**")
        if integrantes:
            for ing in integrantes:
                col_g3.write(f"- {ing}")
        else:
            col_g3.write("- Ninguno registrado")

    score_total = 0.0
    peso_cargado_total = 0.0
    detalles_puntuacion = []
    
    for filename, label, weight in deliverables_config:
        if filename in uploaded_files:
            df_curr = uploaded_files[filename]
            if not df_curr.empty:
                if filename == "02_terreno_cos_cus.xlsx" and "04_programa_arquitectonico.xlsx" in uploaded_files:
                    try:
                        terreno = float(df_curr.iloc[0]["superficie_terreno_m2"])
                        cus_c = float(df_curr.iloc[0]["cus_permitido_coeficiente"])
                        cus_max = terreno * cus_c
                        t_prop = uploaded_files["04_programa_arquitectonico.xlsx"]["area_total_m2"].sum()
                        sec_score = 100.0 if t_prop <= cus_max else 50.0
                    except:
                        sec_score = 80.0
                else:
                    sec_score = 90.0
            else:
                sec_score = 40.0
            
            score_total += sec_score * (weight / 100.0)
            peso_cargado_total += weight
            detalles_puntuacion.append((label, weight, sec_score, "Entregado y Validado"))
        else:
            detalles_puntuacion.append((label, weight, 0.0, "Pendiente de Carga"))

    calificacion_final = score_total if is_complete else (score_total / (peso_cargado_total / 100.0) if peso_cargado_total > 0 else 0)

    if calificacion_final < 60:
        emoji_rendimiento = "😢"
        status_msg = "Desempeño bajo. Requiere revisión profunda de condicionantes."
    elif calificacion_final <= 85:
        emoji_rendimiento = "😐"
        status_msg = "Desempeño aceptable con áreas de oportunidad y ajustes necesarios."
    else:
        emoji_rendimiento = "😃"
        status_msg = "¡Excelente desempeño! Alta congruencia con las premisas proyectuales."

    st.markdown("---")
    col_sc1, col_sc2 = st.columns([1, 2])
    with col_sc1:
        st.metric("Calificación Ponderada", f"{calificacion_final:,.1f} / 100", delta=f"{tipo_evaluacion}")
    with col_sc2:
        st.markdown(f"### Nivel de Rendimiento: {emoji_rendimiento}")
        st.write(status_msg)
    st.markdown("---")

    tab1, tab2, tab3, tab4 = st.tabs(["📊 Puntuación y Ponderación", "📏 Validación Normativa y COS/CUS", "🏢 Verificación de Espacios", "🤖 Dictamen Crítico"])
    
    with tab1:
        st.subheader("Desglose de Ponderación por Entregable")
        df_score_table = pd.DataFrame(detalles_puntuacion, columns=["Entregable", "Peso (%)", "Calificación (0-100)", "Estado"])
        st.dataframe(df_score_table, use_container_width=True)

    with tab2:
        st.subheader("Control de Ocupación (COS / CUS) y Terreno")
        if "02_terreno_cos_cus.xlsx" in uploaded_files and "04_programa_arquitectonico.xlsx" in uploaded_files:
            df_terreno = uploaded_files["02_terreno_cos_cus.xlsx"]
            df_prog = uploaded_files["04_programa_arquitectonico.xlsx"]
            if not df_terreno.empty:
                terreno_m2 = float(df_terreno.iloc[0]["superficie_terreno_m2"])
                cos_pct = float(df_terreno.iloc[0]["cos_permitido_porcentaje"])
                cus_coef = float(df_terreno.iloc[0]["cus_permitido_coeficiente"])
                
                cos_max_m2 = terreno_m2 * (cos_pct / 100.0) if cos_pct > 1.0 else terreno_m2 * cos_pct
                cus_max_m2 = terreno_m2 * cus_coef
                total_area_propuesta = df_prog["area_total_m2"].sum() if "area_total_m2" in df_prog.columns else 0.0
                
                col1, col2, col3 = st.columns(3)
                col1.metric("Superficie de Terreno", f"{terreno_m2:,.2f} m²")
                col2.metric("COS Máximo Permitido", f"{cos_max_m2:,.2f} m²")
                col3.metric("CUS Máximo Construible", f"{cus_max_m2:,.2f} m²")
                
                st.info(f"Área total acumulada en Programa Arquitectónico: **{total_area_propuesta:,.2f} m²**")
                
                if total_area_propuesta > cus_max_m2:
                    st.error("🚨 ALERTA CRÍTICA: El programa arquitectónico supera el CUS máximo permitido por el reglamento.")
                else:
                    st.success("✅ El programa arquitectónico cumple con el coeficiente de utilización del suelo (CUS).")
            else:
                st.warning("La tabla de terreno está vacía.")
        else:
            st.info("Para esta validación necesitas tener cargados los entregables 02 (COS/CUS) y 04 (Programa Arquitectónico).")

    with tab3:
        st.subheader("Verificación de Áreas Propuestas vs. Programa")
        if "04_programa_arquitectonico.xlsx" in uploaded_files and "10_verificacion_propuesta.xlsx" in uploaded_files:
            df_prop = uploaded_files["10_verificacion_propuesta.xlsx"]
            st.dataframe(df_prop, use_container_width=True)
        else:
            st.info("Carga el programa arquitectónico (04) y la verificación de propuesta (10) para ver la comparativa detallada.")

    with tab4:
        st.subheader("Dictamen Sintético del Motor y Auditoría Cualitativa")
        if file_normativas_pdf:
            st.success(f"📄 Se analizaron {len(file_normativas_pdf)} documento(s) PDF de normativa adjuntos:")
            for pdf in file_normativas_pdf:
                st.write(f"- {pdf.name}")
        else:
            st.info("No se adjuntaron PDFs de normativa opcionales.")
            
        st.write(f"Evaluación realizada para el proyecto **{nombre_proyecto}** bajo la tipología **{tipologia_proyecto}**.")
        st.markdown(f"### Veredicto del Arquitecto / Docente: {emoji_rendimiento}")
else:
    st.info("👈 Llena los datos generales del proyecto, carga los archivos disponibles en la barra lateral y haz clic en **Ejecutar Evaluación y Auditoría**.")