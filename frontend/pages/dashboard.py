import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import requests


def mostrar_dashboard():
    st.title("📊 Dashboard de Gestión de TI")
    
    API_BASE_URL = st.session_state.api_base_url
    
    # ✅ Cargar datos directamente desde la API
    try:
        response = requests.get(f"{API_BASE_URL}/api/v1/equipos/", timeout=5)
        equipos = response.json() if response.status_code == 200 else []
    except:
        equipos = []
    
    try:
        response = requests.get(f"{API_BASE_URL}/api/v1/mantenimientos/", timeout=5)
        mantenimientos = response.json() if response.status_code == 200 else []
    except:
        mantenimientos = []
    
    try:
        response = requests.get(f"{API_BASE_URL}/api/v1/proveedores/", timeout=5)
        proveedores = response.json() if response.status_code == 200 else []
    except:
        proveedores = []
    
    # Convertir a DataFrames
    df_equipos = pd.DataFrame(equipos) if equipos else pd.DataFrame()
    df_mantenimientos = pd.DataFrame(mantenimientos) if mantenimientos else pd.DataFrame()
    
    # Métricas principales
    st.subheader("📈 Métricas Principales")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_equipos = len(equipos) if equipos else 0
        st.metric("Total Equipos", total_equipos)
    
    with col2:
        if equipos:
            operativos = len([e for e in equipos if e.get('estado') == 'operativo'])
            st.metric("Equipos Operativos", operativos)
        else:
            st.metric("Equipos Operativos", 0)
    
    with col3:
        if mantenimientos:
            mantenimientos_pendientes = len([m for m in mantenimientos if not m.get('completado', False)])
            st.metric("Mantenimientos Pendientes", mantenimientos_pendientes)
        else:
            st.metric("Mantenimientos Pendientes", 0)
    
    with col4:
        if equipos:
            try:
                equipos_antiguos = len([e for e in equipos 
                                      if 'fecha_compra' in e and e['fecha_compra'] and
                                      (datetime.now().date() - datetime.strptime(e['fecha_compra'], '%Y-%m-%d').date()).days > 365*3])
                st.metric("Equipos > 3 años", equipos_antiguos)
            except:
                st.metric("Equipos > 3 años", 0)
        else:
            st.metric("Equipos > 3 años", 0)
    
    st.markdown("---")
    
    # Gráficos
    st.subheader("📊 Visualizaciones")
    col1, col2 = st.columns(2)
    
    with col1:
        if not df_equipos.empty and 'estado' in df_equipos.columns:
            estado_counts = df_equipos['estado'].value_counts()
            fig_estado = px.pie(
                values=estado_counts.values,
                names=estado_counts.index,
                title="Distribución por Estado de Equipos",
                color_discrete_sequence=px.colors.qualitative.Set3
            )
            fig_estado.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig_estado, use_container_width=True)
        else:
            st.info("No hay datos de equipos para mostrar gráficos")
    
    with col2:
        if not df_equipos.empty and 'tipo' in df_equipos.columns:
            tipo_counts = df_equipos['tipo'].value_counts().head(8)
            fig_tipo = px.bar(
                x=tipo_counts.values,
                y=tipo_counts.index,
                orientation='h',
                title="Top 8 Tipos de Equipos",
                color=tipo_counts.values,
                color_continuous_scale='Viridis'
            )
            fig_tipo.update_layout(xaxis_title="Cantidad", yaxis_title="Tipo de Equipo")
            st.plotly_chart(fig_tipo, use_container_width=True)
    
    # Segunda fila de gráficos
    col1, col2 = st.columns(2)
    
    with col1:
        if not df_mantenimientos.empty and 'tipo' in df_mantenimientos.columns:
            mantenimiento_counts = df_mantenimientos['tipo'].value_counts()
            fig_mantenimiento = px.pie(
                values=mantenimiento_counts.values,
                names=mantenimiento_counts.index,
                title="Distribución de Tipos de Mantenimiento",
                color_discrete_sequence=px.colors.qualitative.Pastel
            )
            fig_mantenimiento.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig_mantenimiento, use_container_width=True)
        else:
            st.info("No hay datos de mantenimientos")
    
    with col2:
        if not df_equipos.empty and 'ubicacion_actual' in df_equipos.columns:
            ubicacion_counts = df_equipos['ubicacion_actual'].value_counts().head(6)
            fig_ubicacion = px.bar(
                x=ubicacion_counts.values,
                y=ubicacion_counts.index,
                orientation='h',
                title="Top 6 Ubicaciones con más Equipos",
                color=ubicacion_counts.values,
                color_continuous_scale='Blues'
            )
            fig_ubicacion.update_layout(xaxis_title="Cantidad", yaxis_title="Ubicación")
            st.plotly_chart(fig_ubicacion, use_container_width=True)
        else:
            st.info("No hay datos de ubicaciones")
    
    # Tabla de mantenimientos próximos
    st.markdown("---")
    st.subheader("🔄 Próximos Mantenimientos")
    
    if mantenimientos:
        mantenimientos_pendientes = [m for m in mantenimientos if not m.get('completado', False)]
        
        if mantenimientos_pendientes:
            # Ordenar por fecha programada
            mantenimientos_pendientes.sort(key=lambda x: x.get('fecha_programada', ''))
            
            # Tomar los próximos 10
            proximos_mantenimientos = mantenimientos_pendientes[:10]
            df_proximos = pd.DataFrame(proximos_mantenimientos)
            
            # Mostrar columnas relevantes
            columnas_mostrar = ['id', 'equipo_id', 'tipo', 'fecha_programada', 'descripcion']
            columnas_disponibles = [col for col in columnas_mostrar if col in df_proximos.columns]
            
            st.dataframe(df_proximos[columnas_disponibles], use_container_width=True)
            
            # Resumen de costos pendientes
            costo_pendiente = sum(m.get('costo', 0) for m in mantenimientos_pendientes)
            st.metric("Costo Total Estimado de Mantenimientos Pendientes", f"${costo_pendiente:.2f}")
        else:
            st.success("🎉 No hay mantenimientos pendientes programados")
    else:
        st.info("No hay datos de mantenimientos disponibles")
    
    # Información rápida del sistema
    st.markdown("---")
    st.subheader("ℹ️ Información del Sistema")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Proveedores", len(proveedores) if proveedores else 0)
    
    with col2:
        if mantenimientos:
            completados = len([m for m in mantenimientos if m.get('completado', False)])
            st.metric("Mantenimientos Completados", completados)
        else:
            st.metric("Mantenimientos Completados", 0)
    
    with col3:
        if df_mantenimientos.empty:
            st.metric("Costo Total Mantenimientos", "$0.00")
        else:
            costo_total = df_mantenimientos['costo'].sum()
            st.metric("Costo Total Mantenimientos", f"${costo_total:.2f}")
