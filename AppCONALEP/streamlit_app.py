import datetime
import random
import altair as alt
import numpy as np
import pandas as pd
import streamlit as st
import os

# --- CONFIGURACIÓN GENERAL ---
st.set_page_config(page_title="Rastreo de Actividades - CONALEP Hidalgo", page_icon="📊")

import streamlit as st

# Ruta del logo
LOGO_FILE = r"C:\Users\JEF_OF\Documents\AppCONALEP\Conalep-logo.png"

# --- Encabezado institucional y moderno ---
col1, col2 = st.columns([1, 5])
with col1:
    st.image(LOGO_FILE, width=100)
with col2:
    st.markdown(
        """
        <div style="display: flex; flex-direction: column; justify-content: center; height: 100%;">
            <h1 style="margin-bottom: -5px;">Sistema de Gestión de Actividades</h1>
            <h3 style="color: #00793A;">Colegio Nacional de Educación Profesional Técnica (CONALEP)</h3>
        </div>
        """,
        unsafe_allow_html=True
    )

st.markdown("---")  # Línea divisoria elegante


st.write("""
Esta aplicación permite registrar, consultar, actualizar y eliminar proyectos de la
**Dirección General del CONALEP Hidalgo**.
""")

# --- ARCHIVO CSV ---
CSV_FILE = r"C:\Users\JEF_OF\Documents\AppCONALEP\proyectos.csv"

# --- CARGAR O CREAR DATAFRAME ---
if "df" not in st.session_state:
    if os.path.exists(CSV_FILE):
        st.session_state.df = pd.read_csv(CSV_FILE)
        st.session_state.df.dropna(how="all", inplace=True)  # 🔹 Elimina filas completamente vacías

    else:
        np.random.seed(42)
        areas = [
            "Planeación y Evaluación",
            "Infraestructura",
            "Recursos Humanos",
            "Informática",
            "Vinculación",
            "Dirección General"
        ]
        data = {
            "ID": [f"PROY-{i}" for i in range(1050, 1000, -1)],
            "Actividad": np.random.choice([
                "Implementación de fibra óptica",
                "Mantenimiento de red en planteles",
                "Actualización de sistemas internos",
                "Revisión de cámaras IP",
                "Capacitación de personal",
                "Auditoría de infraestructura tecnológica",
                "Desarrollo de software educativo"
            ], size=50),
            "Área": np.random.choice(areas, size=50),
            "Responsable": np.random.choice(["Juan Pérez", "Ana López", "Carlos Torres", "María García", "Luis Hernández"], size=50),
            "Estatus": np.random.choice(["Pendiente", "En progreso", "Completado"], size=50),
            "Avance (%)": np.random.randint(0, 100, size=50),
            "Fecha de inicio": [
                datetime.date(2024, 1, 1) + datetime.timedelta(days=random.randint(0, 200))
                for _ in range(50)
            ],
            "Fecha estimada de término": [
                datetime.date(2024, 7, 1) + datetime.timedelta(days=random.randint(0, 90))
                for _ in range(50)
            ],
            "Comentarios": np.random.choice([
                "En espera de aprobación",
                "En ejecución",
                "Completado con éxito",
                "Requiere recursos adicionales",
                "En revisión por la Dirección"
            ], size=50)
        }
        st.session_state.df = pd.DataFrame(data)
        st.session_state.df.to_csv(CSV_FILE, index=False)
        

# --- SECCIÓN: AGREGAR NUEVO PROYECTO ---
st.header("➕ Agregar una nueva actividad o actividad")

with st.form("add_project_form_v3"):
    proyecto = st.text_input("Nombre de la tarea o actividad")
    area = st.selectbox("Área responsable", [
        "Planeación y Evaluación", "Infraestructura", "Recursos Humanos",
        "Informática", "Vinculación", "Dirección General"
    ])
    responsable = st.text_input("Responsable o encargado")
    fecha_inicio = st.date_input("Fecha de inicio", datetime.date.today())
    fecha_fin = st.date_input("Fecha estimada de término", datetime.date.today() + datetime.timedelta(days=30))
    avance = st.slider("Porcentaje de avance", 0, 100, 0)
    comentarios = st.text_area("Comentarios u observaciones")
    submitted = st.form_submit_button("Agregar tarea")

if submitted:
    # Asegurar que el DataFrame existe
    if "df" not in st.session_state:
        st.session_state.df = pd.DataFrame(columns=[
            "ID", "Actividad", "Área", "Responsable", "Estatus", "Avance (%)",
            "Fecha de inicio", "Fecha estimada de término", "Comentarios"
        ])

    # Generar un nuevo ID automáticamente
    if len(st.session_state.df) > 0:
        try:
            last_id = max([
                int(str(i).split("-")[1])
                for i in st.session_state.df["ID"]
                if isinstance(i, str) and i.startswith("PROY-")
            ])
            new_id = f"PROY-{last_id + 1}"
        except Exception:
            new_id = "PROY-1001"
    else:
        new_id = "PROY-1001"

    # Crear el nuevo registro
    df_new = pd.DataFrame([{
        "ID": new_id,
        "Actividad": proyecto,
        "Área": area,
        "Responsable": responsable,
        "Estatus": "Pendiente" if avance < 100 else "Completado",
        "Avance (%)": avance,
        "Fecha de inicio": fecha_inicio,
        "Fecha estimada de término": fecha_fin,
        "Comentarios": comentarios
    }])

    # Agregar al DataFrame en memoria
    st.session_state.df = pd.concat([st.session_state.df, df_new], ignore_index=True)

    # Eliminar duplicados por ID (por seguridad)
    st.session_state.df = st.session_state.df.drop_duplicates(subset=["ID"], keep="last")

    # Guardar en CSV con control de errores
    try:
        st.session_state.df.to_csv(CSV_FILE, index=False)
        st.success(f"✅ Actividad '{proyecto}' agregada exitosamente con ID {new_id}.")
    except PermissionError:
        st.warning("⚠️ No se pudo guardar 'proyectos.csv'. Cierra Excel u otro programa que lo esté usando.")

    # Mostrar la tabla actualizada
    st.dataframe(st.session_state.df, use_container_width=True, hide_index=True)


# --- SECCIÓN: BUSCAR Y EDITAR PROYECTO EXISTENTE ---
st.header("🔍 Buscar y actualizar actividad existente")

busqueda = st.text_input("Buscar por nombre de la actividad o ID")

if busqueda:
    resultados = st.session_state.df[
        st.session_state.df["Actividad"].str.contains(busqueda, case=False, na=False) |
        st.session_state.df["ID"].str.contains(busqueda, case=False, na=False)
    ]

    if resultados.empty:
        st.warning("⚠️ No se encontraron proyectos con ese nombre o ID.")
    else:
        seleccion = st.selectbox("Selecciona un proyecto para editar:", resultados["ID"])

        if seleccion:
            proyecto_editar = st.session_state.df[st.session_state.df["ID"] == seleccion].iloc[0]
            st.subheader(f"✏️ Editar actividad: {proyecto_editar['Actividad']}")

            nuevo_estatus = st.selectbox(
                "Estatus",
                ["Pendiente", "En progreso", "Completado"],
                index=["Pendiente", "En progreso", "Completado"].index(proyecto_editar["Estatus"])
            )
            nuevo_avance = st.slider("Avance (%)", 0, 100, int(proyecto_editar["Avance (%)"]))
            nuevo_comentario = st.text_area("Comentarios", proyecto_editar["Comentarios"])

            if st.button("💾 Guardar cambios"):
                idx = st.session_state.df.index[st.session_state.df["ID"] == seleccion][0]
                st.session_state.df.at[idx, "Estatus"] = nuevo_estatus
                st.session_state.df.at[idx, "Avance (%)"] = nuevo_avance
                st.session_state.df.at[idx, "Comentarios"] = nuevo_comentario
                st.session_state.df.to_csv(CSV_FILE, index=False)
                st.success(f"✅ Actividad '{proyecto_editar['Actividad']}' actualizado correctamente.")

# --- SECCIÓN: ELIMINAR PROYECTOS ---
st.header("🗑️ Eliminar actividades")

opcion_borrar = st.radio("Selecciona una opción:", ["Eliminar actividad específica", "Eliminar todos los completados"])

if opcion_borrar == "Eliminar actividad específica":
    id_borrar = st.text_input("Ingresa el ID o nombre de la actividad a eliminar")
    if st.button("Eliminar actividad"):
        mask = st.session_state.df["ID"].str.contains(id_borrar, case=False, na=False) | \
               st.session_state.df["Actividad"].astype(str).str.contains(str(id_borrar), case=False, na=False)
        if mask.any():
            st.session_state.df = st.session_state.df[~mask]
            st.session_state.df.to_csv(CSV_FILE, index=False)
            st.success("✅ Actividad eliminada correctamente.")
        else:
            st.warning("⚠️ No se encontró ningúna actividad con ese ID o nombre.")

elif opcion_borrar == "Eliminar todos los completados":
    if st.button("Eliminar completados 🧹"):
        completados = len(st.session_state.df[st.session_state.df["Estatus"] == "Completado"])
        st.session_state.df = st.session_state.df[st.session_state.df["Estatus"] != "Completado"]
        st.session_state.df.to_csv(CSV_FILE, index=False)
        st.success(f"🗑️ Se eliminaron {completados} proyectos completados.")

# --- SECCIÓN: TABLA DE PROYECTOS ---
st.header("📋 Actividades registradas")
st.write(f"Total de actividades: **{len(st.session_state.df)}**")
st.dataframe(st.session_state.df, use_container_width=True, hide_index=True)

# --- ESTADÍSTICAS ---
st.header("📈 Estadísticas generales")

col1, col2, col3 = st.columns(3)
total = len(st.session_state.df)
completados = len(st.session_state.df[st.session_state.df["Estatus"] == "Completado"])
en_progreso = len(st.session_state.df[st.session_state.df["Estatus"] == "En progreso"])
if not st.session_state.df.empty and "Avance (%)" in st.session_state.df.columns:
    avance_promedio = int(st.session_state.df["Avance (%)"].fillna(0).mean())
else:
    avance_promedio = 0


col1.metric("Actividades completadas", completados)
col2.metric("En progreso", en_progreso)
col3.metric("Avance promedio (%)", avance_promedio)

# --- GRÁFICAS ---
st.subheader("Distribución de actividades por área")
chart_area = (
    alt.Chart(st.session_state.df)
    .mark_bar()
    .encode(x="Área:N", y="count():Q", color="Estatus:N")
)
st.altair_chart(chart_area, use_container_width=True)

st.subheader("Actvidades por estatus")
chart_status = (
    alt.Chart(st.session_state.df)
    .mark_arc()
    .encode(theta="count():Q", color="Estatus:N")
)
st.altair_chart(chart_status, use_container_width=True)
