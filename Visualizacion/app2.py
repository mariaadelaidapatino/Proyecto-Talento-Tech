import streamlit as st
import pandas as pd
import plotly.express as px

# Configuración inicial de la página (Ancha para dashboards)
st.set_page_config(layout="wide")

# --- 1. SIMULACIÓN DE TUS DATOS (Reemplaza con tus archivos reales) ---
@st.cache_data
# df1: Marcas
def cargar_datos():
    datos= pd.read_csv('analisis_marcas.csv', sep=',', encoding='utf-8')
    df = pd.DataFrame(datos)
    df = df.sort_values("TOTAL MATRICULAS")
    return df

# df2: Electrolineras y matriculas por departamentos
def cargar_datos1():
    datos= pd.read_csv('analisis_territorial.csv', sep=',', encoding='utf-8')
    df = pd.DataFrame(datos)
    df = df.sort_values("TOTAL")
    return df


df_marcas=cargar_datos()
df_territorial = cargar_datos1()


# --- 2. BARRA LATERAL IZQUIERDA (Filtros Globales) ---
with st.sidebar:
    st.title("⚙️ Panel de Filtros")
    st.markdown("---")
    
    # Filtro de Año que afectará a todo el dashboard
    opciones_años = ['M.N 2024', 'M.N 2025', 'M.N 2026']
    año_seleccionado = st.selectbox(
        "Selecciona el año de análisis:",
        options=opciones_años,
        index=2  # Por defecto 2026
    )
    
    # Filtro dinámico de cantidad de marcas a ver
    top_n = st.slider("Ver el Top de Marcas:", min_value=3, max_value=10, value=5)

    st.markdown("---")
    st.caption("Dashboard de Movilidad Eléctrica")

# Limpiar el nombre del año para los títulos
nombre_año = año_seleccionado.replace("Matriculas ", "")

# --- 3. DISEÑO PRINCIPAL CON PESTAÑAS (TABS) ---
st.title("🚗 Dashboard Interactivo de Vehículos Eléctricos")
st.markdown(f"Análisis correspondiente al año **{nombre_año}**")

tab1, tab2 = st.tabs(["🏆 Análisis de Marcas", "🗺️ Análisis Territorial (Departamentos)"])

# -------------------------------------------------------------
# PESTAÑA 1: ANÁLISIS DE MARCAS
# -------------------------------------------------------------
with tab1:
    st.header(f"Ranking de Marcas Líderes ({nombre_año})")
    
    # Procesar Datos de Marcas (Ordenar y filtrar según el slider de la izquierda)
    df_marcas_filtrado = df_marcas.sort_values(by=año_seleccionado, ascending=False).head(top_n)
    
    # Gráfico de barras de marcas
    fig_marcas = px.bar(
        df_marcas_filtrado,
        x='MARCA',
        y=año_seleccionado,
        title=f"Top {top_n} Marcas Más Vendidas",
        labels={año_seleccionado: 'Vehículos Matriculados', 'MARCA': 'Marca'},
        text_auto=True,
        color=año_seleccionado,
        color_continuous_scale='Blues'
    )
    st.plotly_chart(fig_marcas, use_container_width=True)

# -------------------------------------------------------------
# PESTAÑA 2: ANÁLISIS TERRITORIAL (DEPARTAMENTOS)
# -------------------------------------------------------------
with tab2:
    st.header("Infraestructura vs matriculas por Región")
        
    # Usar columnas de Streamlit para poner dos gráficos uno al lado del otro
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader(f"Matriculas por Departamento en {nombre_año}")
        fig_depto = px.bar(
            df_territorial.sort_values(by=año_seleccionado, ascending=False),
            x='DEPARTAMENTO',
            y=año_seleccionado,
            color='DEPARTAMENTO',
            title="Distribución de Matriculas",
            labels={año_seleccionado: 'Unidades matriculadas'}
        )
        st.plotly_chart(fig_depto, use_container_width=True)
        
    with col2:
        st.subheader("Puntos de Carga (Electrolineras) por Departamento")
        fig_infra = px.pie(
            df_territorial,
            names='DEPARTAMENTO',
            values='# ELECTROLINERAS',
            title="Participación de Estaciones de Carga",
            hole=0.4, # Gráfico de dona
            color_discrete_sequence=px.colors.sequential.Plotly3
        )
        st.plotly_chart(fig_infra, use_container_width=True)
        
    # Gráfico de Dispersión / Correlación (¡Esto le da un toque muy analítico!)
    st.subheader("💡 ¿Más estaciones de carga equivalen a más Matriculas nuevas?")
    fig_scatter = px.scatter(
        df_territorial,
        x='# ELECTROLINERAS',
        y=año_seleccionado,
        text='DEPARTAMENTO',
        size=año_seleccionado,
        title="Correlación: Electrolineras vs Matriculas",
        labels={'ELECTROLINERAS': 'Número de Electrolineras', año_seleccionado: 'Matriculas del Año'}
    )
    fig_scatter.update_traces(textposition='top center')
    st.plotly_chart(fig_scatter, use_container_width=True)


#streamlit run app2.py