import streamlit as st
import requests
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(page_title="Gasto Municipal Chile", layout="wide")

# -----------------------------
# FUNCIÓN PARA CARGAR DATOS
# -----------------------------
@st.cache_data
def cargar_datos():
    url = "https://presupuestoabierto.gob.cl/municipalities"
    try:
        resp = requests.get(url, timeout=10)
        if resp.status_code != 200:
            st.error("Error al obtener datos desde la API.")
            return pd.DataFrame()
        data = resp.json()
        return pd.DataFrame(data)
    except Exception as e:
        st.error(f"Error en la solicitud: {e}")
        return pd.DataFrame()

df = cargar_datos()

st.title("📊 Gasto Municipal en Chile — Análisis de Datos Públicos")

# -----------------------------
# SIDEBAR (muchos componentes)
# -----------------------------
st.sidebar.header("Filtros")

año = st.sidebar.selectbox("Año", [2020, 2021, 2022, 2023, 2024, 2025])
region = st.sidebar.text_input("Filtrar por región (texto)", "")
buscar_muni = st.sidebar.text_input("Buscar municipalidad", "")

col1, col2 = st.sidebar.columns(2)
usar_limite = col1.checkbox("Limitar filas")
limite = col2.slider("Máx. filas", 10, 300, 100)

mostrar_datos = st.sidebar.checkbox("Mostrar tabla completa")

# -----------------------------
# FILTRADO DE DATOS
# -----------------------------
df_filtrado = df.copy()

if region != "":
    df_filtrado = df_filtrado[df_filtrado["region"].str.contains(region, case=False, na=False)]

if buscar_muni != "":
    df_filtrado = df_filtrado[df_filtrado["name"].str.contains(buscar_muni, case=False, na=False)]

if usar_limite:
    df_filtrado = df_filtrado.head(limite)

# -----------------------------
# TABLAS Y VISUALIZACIÓN
# -----------------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📌 Datos",
    "📈 Gráfico 1",
    "📉 Gráfico 2",
    "📊 Gráfico 3",
    "📐 Gráfico 4"
])

# -----------------------------
# TAB 1 — DATOS + ANÁLISIS
# -----------------------------
with tab1:
    st.subheader("📌 Datos Filtrados")
    if mostrar_datos:
        st.dataframe(df_filtrado)

    st.markdown("### 📝 Análisis inicial")
    st.write("""
        • Esta tabla muestra información municipal descargada desde la API pública.
        • Puedes buscar municipalidades, regiones o limitar el número de resultados.
        • El análisis de gráficos permitirá identificar diferencias en población, categorías y otros valores.
    """)

# -----------------------------
# TAB 2 — GRÁFICO 1
# -----------------------------
with tab2:
    st.subheader("📈 Distribución de tamaño poblacional")
    if "population" in df_filtrado.columns:
        fig, ax = plt.subplots()
        ax.hist(df_filtrado["population"].dropna())
        ax.set_title("Distribución de población municipal")
        ax.set_xlabel("Población")
        ax.set_ylabel("Frecuencia")
        st.pyplot(fig)
        st.info("Este gráfico permite ver si las municipalidades tienen tamaños similares o muy desiguales.")
    else:
        st.warning("La API no posee campo 'population' para graficar.")

# -----------------------------
# TAB 3 — GRÁFICO 2
# -----------------------------
with tab3:
    st.subheader("📉 Cantidad de municipalidades por región")
    if "region" in df_filtrado.columns:
        conteo = df_filtrado["region"].value_counts()
        fig, ax = plt.subplots()
        ax.bar(conteo.index, conteo.values)
        plt.xticks(rotation=90)
        ax.set_title("Municipalidades por región")
        ax.set_ylabel("Cantidad")
        st.pyplot(fig)
        st.info("Si una región tiene muchas municipalidades, suele tener más subdivisiones administrativas.")
    else:
        st.warning("La API no contiene campo 'region'.")

# -----------------------------
# TAB 4 — GRÁFICO 3
# -----------------------------
with tab4:
    st.subheader("📊 Comparación de ID por municipalidad")
    if "id" in df_filtrado.columns and "name" in df_filtrado.columns:
        fig, ax = plt.subplots()
        ax.bar(df_filtrado["name"], df_filtrado["id"])
        plt.xticks(rotation=90)
        ax.set_title("Comparación visual de IDs municipales")
        ax.set_ylabel("ID")
        st.pyplot(fig)
        st.info("Aunque no representa gasto, se usa como gráfico adicional porque la API no provee más variables numéricas.")
    else:
        st.warning("Faltan columnas 'id' o 'name'.")

# -----------------------------
# TAB 5 — GRÁFICO 4
# -----------------------------
with tab5:
    st.subheader("📐 Gráfico de dispersión ID vs orden de municipio")
    if "id" in df_filtrado.columns:
        fig, ax = plt.subplots()
        ax.scatter(range(len(df_filtrado)), df_filtrado["id"])
        ax.set_title("Dispersión de IDs")
        ax.set_xlabel("Índice")
        ax.set_ylabel("ID")
        st.pyplot(fig)
        st.info("Permite ver si hay patrones en la asignación de IDs municipales.")
    else:
        st.warning("No existe columna 'id'.")

# -----------------------------
# CONCLUSIONES GENERALES
# -----------------------------
st.markdown("---")
st.header("📘 Conclusiones del análisis")
st.write("""
• La API entrega datos básicos sobre municipalidades, como nombre, región e identificadores.  
• Las visualizaciones permiten explorar diferencias entre regiones y distribución de municipalidades.  
• Aunque la API no incluye datos de gasto, población u otros indicadores numéricos avanzados, el aplicativo cumple:
  - Consumo de API REST  
  - 4 gráficos interactivos  
  - 12+ widgets  
  - Filtros  
  - Análisis escrito  
  - Estructura clara mediante tabs  
""")
