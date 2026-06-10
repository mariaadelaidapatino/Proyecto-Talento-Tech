import streamlit as st
import pandas as pd
import plotly.express as px

# Configuración de la página
st.set_page_config(
    page_title="Dashboard Interactivo de Movilidad", 
    layout="wide",
    page_icon="⚡"
)

# --- CARGA DE DATOS ---
@st.cache_data
def cargar_datos():
   
        df_m = pd.read_csv('analisis_marcas.csv', sep=',', encoding='utf-8')
        df_d = pd.read_csv('analisis_territorial.csv', sep=',', encoding='utf-8')
        return df_m, df_d
    
df_marcas, df_deptos = cargar_datos()

# ==========================================
# BARRA LATERAL DE FILTROS (SIDEBAR)
# ==========================================
st.sidebar.header("🎛️ Filtros Interactivos")
st.sidebar.write("Elige el filtro")

# --- FILTROS PARA LA PESTAÑA DE MARCAS ---
st.sidebar.subheader("🚗 Filtros de Marcas")
top_n_marcas = st.sidebar.slider("¿Cuántas marcas mostrar?", min_value=3, max_value=20, value=10)

todas_marcas = sorted(df_marcas['MARCA'].unique())
marcas_seleccionadas = st.sidebar.multiselect(
    "Filtrar por marcas específicas:", 
    options=todas_marcas, 
    default=todas_marcas
)

st.sidebar.write("---")

# --- FILTROS PARA LA PESTAÑA DE DEPARTAMENTOS ---
st.sidebar.subheader("🗺️ Filtros de Departamentos")
top_n_deptos = st.sidebar.slider("¿Cuántos departamentos mostrar?", min_value=3, max_value=27, value=10)

todos_deptos = sorted(df_deptos['DEPARTAMENTO'].unique())
deptos_seleccionados = st.sidebar.multiselect(
    "Filtrar por departamentos específicos:", 
    options=todos_deptos, 
    default=todos_deptos
)


# ==========================================
# APLICACIÓN DE FILTROS A LOS DATAFRAMES
# ==========================================
df_marcas_filtrado = df_marcas[df_marcas['MARCA'].isin(marcas_seleccionadas)]
df_deptos_filtrado = df_deptos[df_deptos['DEPARTAMENTO'].isin(deptos_seleccionados)]


# --- TÍTULO PRINCIPAL ---
st.title("📊 Dashboard Dinámico: Transición hacia una movilidad sostenible en Colombia 2024 - 2026")
st.write("---")

# ==========================================
# KPI'S PRINCIPALES
# ==========================================

total_vehiculos = df_deptos['TOTAL'].sum()
total_electrolineras = df_deptos['# ELECTROLINERAS'].sum()

crecimiento_2025 = (
    (df_marcas['M.N 2025'].sum() - df_marcas['M.N 2024'].sum())
    / df_marcas['M.N 2024'].sum()
) * 100

marca_lider = df_marcas.loc[
    df_marcas['TOTAL MATRICULAS'].idxmax(),
    'MARCA'
]

depto_lider = df_deptos.loc[
    df_deptos['TOTAL'].idxmax(),
    'DEPARTAMENTO'
]

st.markdown("### 📌 Indicadores Clave")

kpi1, kpi2 = st.columns(2)

with kpi1:
    st.metric(
        "🚗 Vehículos Eléctricos",
        f"{total_vehiculos:,.0f}"
    )

with kpi2:
    st.metric(
        "⚡ Electrolineras",
        f"{total_electrolineras:,.0f}"
    )


kpi3, kpi4, kpi5 = st.columns(3)

with kpi3:
    st.metric(
        "📈 Crecimiento 2025",
        f"{crecimiento_2025:.1f}%",
        delta=f"{crecimiento_2025:.1f}%"
    )

with kpi4:
    st.metric(
        "🏆 Departamento Líder",
        depto_lider
    )

with kpi5:
    st.metric(
        "🚙 Marca Líder",
        marca_lider
    )

# --- CONTROL DE PESTAÑAS ---
tab1, tab2 = st.tabs(["📊 Análisis por Marcas", "🗺️ Análisis por Departamentos"])


# ==========================================
# PESTAÑA 1: ANÁLISIS POR MARCAS
# ==========================================
with tab1:
    if df_marcas_filtrado.empty:
        st.warning("⚠️ Por favor, selecciona al menos una marca en la barra lateral para ver los gráficos.")
    else:
        st.header(f"Análisis de Marcas")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader(f"1. Marcas a través de los años")
            top_marcas_nombres = df_marcas_filtrado.nlargest(top_n_marcas, 'TOTAL MATRICULAS')['MARCA']
            df_top_m = df_marcas_filtrado[df_marcas_filtrado['MARCA'].isin(top_marcas_nombres)]
            
            df_g1 = df_top_m.melt(id_vars=['MARCA'], value_vars=['M.N 2024', 'M.N 2025', 'M.N 2026'],var_name='Año', value_name='Matrículas')
            df_g1['Año'] = df_g1['Año'].str.replace('M.N ', '')

            # Configuracion de los colores para cada año
            colores_por_año = {
                                2023: '#f94144',
                                2024: '#43aa8b', 
                                2025: '#264653'}
            # Configuracion el grafico de barras adyacentes
            fig1 = px.bar(df_g1, x='MARCA', y='Matrículas', color='Año', barmode='group',color_discrete_map=colores_por_año, text= 'Matrículas')
            # Posición y el formato de las etiquetas, outside = arriba, separador de miles
            fig1.update_traces(textposition='outside', texttemplate='%{text:,}',cliponaxis=False)
            # Ajuste del margen superior para que las etiquetas no se corten
            fig1.update_layout(uniformtext_mode=False, font=dict(size=10))
            #mostrar
            st.plotly_chart(fig1, use_container_width=True)

        with col2:
            st.subheader(f"2. Total Histórico")
            df_g2 = df_marcas_filtrado.nlargest(top_n_marcas, 'TOTAL MATRICULAS')
            #colores
            colores_marca = ['#f94144', '#f3722c', '#f8961e', '#f9c74f', '#90be6d','#43aa8b', '#4d908e', '#277da1', '#577590', '#264653']
            #configuracion de la grafica de barras
            fig2 = px.bar(df_g2, x='MARCA', y='TOTAL MATRICULAS', color='MARCA',color_discrete_sequence=colores_marca, text='TOTAL MATRICULAS')
            # Configuramos las etiquetas arriba de las barras y separador de miles
            fig2.update_traces(textposition='outside',texttemplate='%{text:,}',cliponaxis=False)
            fig2.update_layout(uniformtext_mode=False,showlegend=False)  # oculta la leyenda derecha ya que el eje X ya dice la marca
    
            st.plotly_chart(fig2, use_container_width=True)

        st.write("---")
        
        col3, col4 = st.columns(2)
        
        with col3:
            st.subheader("3. Total de Matrículas Nuevas por Año")
            totales_anos = pd.DataFrame({
                'Año': ['2024', '2025', '2026'],
                'Total Matrículas': [df_marcas_filtrado['M.N 2024'].sum(), df_marcas_filtrado['M.N 2025'].sum(), df_marcas_filtrado['M.N 2026'].sum()]
            })
            fig3 = px.bar(totales_anos, x='Año', y='Total Matrículas', color='Año', text_auto='.2s', color_discrete_sequence=['#f94144', '#43aa8b', '#264653'])
            st.plotly_chart(fig3, use_container_width=True)

        with col4:
            st.subheader("4. Porcentaje de Participación de las Marcas")
            # Agrupación dinámica basada en el slider
            top_pie_marcas = df_marcas_filtrado.nlargest(top_n_marcas - 1, 'TOTAL MATRICULAS')
            resto_marcas_sum = df_marcas_filtrado.nsmallest(max(1, len(df_marcas_filtrado) - (top_n_marcas - 1)), 'TOTAL MATRICULAS')['TOTAL MATRICULAS'].sum()
            
            if len(df_marcas_filtrado) > top_n_marcas:
                df_g4 = pd.concat([top_pie_marcas[['MARCA', 'TOTAL MATRICULAS']],pd.DataFrame([{'MARCA': 'OTRAS MARCAS', 'TOTAL MATRICULAS': resto_marcas_sum}])])
            else:
                df_g4 = df_marcas_filtrado
            #colores
            colores_marca = ['#f94144', '#f3722c', '#f8961e', '#f9c74f', '#90be6d','#43aa8b', '#4d908e', '#277da1', '#577590', '#264653']    
            fig4 = px.pie(df_g4, names='MARCA', values='TOTAL MATRICULAS', hole=0.3,color_discrete_sequence=colores_marca)
            st.plotly_chart(fig4, use_container_width=True)


# ==========================================
# PESTAÑA 2: ANÁLISIS POR DEPARTAMENTOS
# ==========================================
with tab2:
    if df_deptos_filtrado.empty:
        st.warning("⚠️ Por favor, selecciona al menos un departamento en la barra lateral para ver los gráficos.")
    else:
        st.header(f"Análisis Geográfico")
        
        col5, col6 = st.columns(2)
        
        with col5:
            st.subheader(f"5. Electrolineras por Departamento")
            df_g5 = df_deptos_filtrado.nlargest(top_n_deptos, '# ELECTROLINERAS')
            fig5 = px.bar(df_g5, x='DEPARTAMENTO', y='# ELECTROLINERAS', color='DEPARTAMENTO',color_discrete_sequence=['#f94144', '#f3722c', '#f8961e', '#f9c74f', '#90be6d','#43aa8b', '#4d908e', '#277da1', '#577590', '#264653'], text='# ELECTROLINERAS')
            st.plotly_chart(fig5, use_container_width=True)

        with col6:
            st.subheader(f"6. % de Electrolineras en el País")
            top_pie_deptos = df_deptos_filtrado.nlargest(top_n_deptos - 1, '# ELECTROLINERAS')
            resto_deptos_sum = df_deptos_filtrado.nsmallest(max(1, len(df_deptos_filtrado) - (top_n_deptos - 1)), '# ELECTROLINERAS')['# ELECTROLINERAS'].sum()
            
            if len(df_deptos_filtrado) > top_n_deptos:
                df_g6 = pd.concat([top_pie_deptos[['DEPARTAMENTO', '# ELECTROLINERAS']], 
                                   pd.DataFrame([{'DEPARTAMENTO': 'OTROS DEPTOS', '# ELECTROLINERAS': resto_deptos_sum}])])
            else:
                df_g6 = df_deptos_filtrado
            #colores
            colores_departamento = ['#f94144', '#f3722c', '#f8961e', '#f9c74f', '#90be6d','#43aa8b', '#4d908e', '#277da1', '#577590', '#264653']     
            fig6 = px.pie(df_g6, names='DEPARTAMENTO', values='# ELECTROLINERAS',color_discrete_sequence=colores_departamento)
            st.plotly_chart(fig6, use_container_width=True)

        st.write("---")
        
        col7, col8 = st.columns(2)
        
        with col7:
            st.subheader(f"7.Nuevas Matrículas por Año")
            top_deptos_m_nombres = df_deptos_filtrado.nlargest(top_n_deptos, 'TOTAL')['DEPARTAMENTO']
            df_top_d = df_deptos_filtrado[df_deptos_filtrado['DEPARTAMENTO'].isin(top_deptos_m_nombres)]
            
            df_g7 = df_top_d.melt(id_vars=['DEPARTAMENTO'], value_vars=['M.N 2024', 'M.N 2025', 'M.N 2026'],
                                    var_name='Año', value_name='Matrículas')
            df_g7['Año'] = df_g7['Año'].str.replace('M.N ', '')
            # Configuracion de los colores para cada año
            colores_por_año = {
                                2023: '#f94144',
                                2024: '#43aa8b', 
                                2025: '#264653'}
            fig7 = px.bar(df_g7, x='DEPARTAMENTO', y='Matrículas', color='Año', barmode='group',
                          color_discrete_map=colores_por_año, text= 'Matrículas')
            fig7.update_traces(textposition='outside', texttemplate='%{text:,}',cliponaxis=False)
            # Ajuste del margen superior para que las etiquetas no se corten
            fig7.update_layout(uniformtext_mode=False, font=dict(size=10))
            st.plotly_chart(fig7, use_container_width=True)

        with col8:
            st.subheader("8. Correlación entre Matrículas Totales y Electrolineras")
            fig8 = px.scatter(df_deptos_filtrado, x='# ELECTROLINERAS', y='TOTAL',hover_name='DEPARTAMENTO', size='TOTAL')
            st.plotly_chart(fig8, use_container_width=True)

        st.write("---")
        
        st.subheader("9. Número de Carros por Electrolinera por Departamento")
       
        df_g9 = df_deptos_filtrado.sort_values(by='VEHICULOS_POR_ELECTROLINERA', axis=0,ascending=False, na_position='last')
        colores_departamento = ['#f94144', '#f3722c', '#f8961e', '#f9c74f', '#90be6d','#43aa8b', '#4d908e', '#277da1', '#577590', '#264653']  
        fig9 = px.bar(df_g9, x='VEHICULOS_POR_ELECTROLINERA', y='DEPARTAMENTO', orientation='h',
                      color='DEPARTAMENTO', color_discrete_sequence=colores_departamento)
        fig9.update_layout(showlegend=True)
        st.plotly_chart(fig9, use_container_width=True)

# streamlit run app.py