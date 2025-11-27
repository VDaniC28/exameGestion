import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import requests
import io
import os
from utils.report_generator import generate_pdf_report, generate_excel_report


def mostrar_reportes():
    st.title("📈 Reportes y Análisis")
    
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
    
    df_equipos = pd.DataFrame(equipos) if equipos else pd.DataFrame()
    df_mantenimientos = pd.DataFrame(mantenimientos) if mantenimientos else pd.DataFrame()
    df_proveedores = pd.DataFrame(proveedores) if proveedores else pd.DataFrame()
    
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Dashboard Analítico", "📋 Reportes Predefinidos", "📤 Exportar Datos", "🔍 Análisis Personalizado"])
    
    with tab1:
        st.header("📊 Análisis Visual de Datos")
        
        if df_equipos.empty:
            st.info("No hay datos de equipos para mostrar análisis")
            return
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Gráfico de equipos por tipo
            if 'tipo' in df_equipos.columns and not df_equipos.empty:
                tipo_counts = df_equipos['tipo'].value_counts()
                fig_tipo = px.pie(
                    values=tipo_counts.values,
                    names=tipo_counts.index,
                    title="Distribución de Equipos por Tipo",
                    color_discrete_sequence=px.colors.qualitative.Set3
                )
                fig_tipo.update_traces(textposition='inside', textinfo='percent+label')
                st.plotly_chart(fig_tipo, use_container_width=True)
            else:
                st.info("No hay datos de tipos de equipos")
            
            # Gráfico de equipos por estado
            if 'estado' in df_equipos.columns and not df_equipos.empty:
                estado_counts = df_equipos['estado'].value_counts()
                fig_estado = px.bar(
                    x=estado_counts.values,
                    y=estado_counts.index,
                    orientation='h',
                    title="Equipos por Estado",
                    color=estado_counts.values,
                    color_continuous_scale='Viridis',
                    labels={'x': 'Cantidad', 'y': 'Estado'}
                )
                st.plotly_chart(fig_estado, use_container_width=True)
            else:
                st.info("No hay datos de estados de equipos")
        
        with col2:
            # Gráfico de equipos por ubicación (top 10)
            if 'ubicacion_actual' in df_equipos.columns and not df_equipos.empty:
                ubicacion_counts = df_equipos['ubicacion_actual'].value_counts().head(10)
                if not ubicacion_counts.empty:
                    fig_ubicacion = px.bar(
                        x=ubicacion_counts.values,
                        y=ubicacion_counts.index,
                        orientation='h',
                        title="Top 10 Ubicaciones con más Equipos",
                        color=ubicacion_counts.values,
                        color_continuous_scale='Blues',
                        labels={'x': 'Cantidad', 'y': 'Ubicación'}
                    )
                    st.plotly_chart(fig_ubicacion, use_container_width=True)
                else:
                    st.info("No hay datos de ubicaciones")
            else:
                st.info("No hay datos de ubicaciones")
            
            # Gráfico de mantenimientos por tipo
            if not df_mantenimientos.empty and 'tipo' in df_mantenimientos.columns:
                mantenimiento_counts = df_mantenimientos['tipo'].value_counts()
                fig_mantenimiento = px.pie(
                    values=mantenimiento_counts.values,
                    names=mantenimiento_counts.index,
                    title="Distribución de Mantenimientos por Tipo",
                    color_discrete_sequence=px.colors.qualitative.Pastel
                )
                fig_mantenimiento.update_traces(textposition='inside', textinfo='percent+label')
                st.plotly_chart(fig_mantenimiento, use_container_width=True)
            else:
                st.info("No hay datos de mantenimientos")
        
        # Segunda fila de gráficos
        st.markdown("---")
        st.subheader("📈 Análisis de Tendencia")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Análisis de antigüedad de equipos
            if 'fecha_compra' in df_equipos.columns and not df_equipos.empty:
                try:
                    df_equipos['fecha_compra_dt'] = pd.to_datetime(df_equipos['fecha_compra'])
                    df_equipos['antiguedad_años'] = (datetime.now() - df_equipos['fecha_compra_dt']).dt.days / 365.25
                    
                    # Crear rangos de antigüedad
                    bins = [0, 1, 3, 5, 10, 100]
                    labels = ['<1 año', '1-3 años', '3-5 años', '5-10 años', '>10 años']
                    df_equipos['rango_antiguedad'] = pd.cut(df_equipos['antiguedad_años'], bins=bins, labels=labels, right=False)
                    
                    antiguedad_counts = df_equipos['rango_antiguedad'].value_counts().sort_index()
                    
                    fig_antiguedad = px.bar(
                        x=antiguedad_counts.index,
                        y=antiguedad_counts.values,
                        title="Distribución por Antigüedad de Equipos",
                        color=antiguedad_counts.values,
                        color_continuous_scale='Reds',
                        labels={'x': 'Rango de Antigüedad', 'y': 'Cantidad'}
                    )
                    st.plotly_chart(fig_antiguedad, use_container_width=True)
                except Exception as e:
                    st.info("No se pudo calcular la antigüedad de los equipos")
        
        with col2:
            # Costos de mantenimiento por mes (si hay datos)
            if not df_mantenimientos.empty and 'fecha_programada' in df_mantenimientos.columns and 'costo' in df_mantenimientos.columns:
                try:
                    df_mantenimientos['fecha_programada_dt'] = pd.to_datetime(df_mantenimientos['fecha_programada'])
                    df_mantenimientos['mes'] = df_mantenimientos['fecha_programada_dt'].dt.to_period('M')
                    
                    costos_mensuales = df_mantenimientos.groupby('mes')['costo'].sum().reset_index()
                    costos_mensuales['mes'] = costos_mensuales['mes'].astype(str)
                    
                    if not costos_mensuales.empty:
                        fig_costos_mensuales = px.line(
                            costos_mensuales,
                            x='mes',
                            y='costo',
                            title="Evolución de Costos de Mantenimiento por Mes",
                            markers=True,
                            labels={'mes': 'Mes', 'costo': 'Costo Total (USD)'}
                        )
                        st.plotly_chart(fig_costos_mensuales, use_container_width=True)
                except Exception as e:
                    st.info("No se pudo generar el análisis de costos mensuales")
    
    with tab2:
        st.header("📋 Reportes Predefinidos")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📋 Reporte de Inventario")
            if st.button("🖨️ Generar Reporte de Inventario Completo", key="inventario_pdf"):
                with st.spinner("Generando reporte de inventario..."):
                    try:
                        if not df_equipos.empty:
                            pdf_path = generate_pdf_report(df_equipos, "Reporte de Inventario de Equipos TI")
                            with open(pdf_path, "rb") as file:
                                st.download_button(
                                    label="📥 Descargar Reporte PDF",
                                    data=file,
                                    file_name=f"reporte_inventario_{datetime.now().strftime('%Y%m%d')}.pdf",
                                    mime="application/pdf",
                                    key="download_inventario"
                                )
                            # Limpiar archivo temporal
                            try:
                                os.remove(pdf_path)
                            except:
                                pass
                        else:
                            st.warning("No hay datos de equipos para generar el reporte")
                    except Exception as e:
                        st.error(f"❌ Error generando PDF: {str(e)}")
            
            st.subheader("💰 Reporte de Costos")
            if st.button("💸 Generar Reporte de Costos de Mantenimiento", key="costos_report"):
                if not df_mantenimientos.empty:
                    # Calcular métricas de costos
                    costo_total = df_mantenimientos['costo'].sum()
                    costo_promedio = df_mantenimientos['costo'].mean()
                    mantenimientos_con_costo = len(df_mantenimientos[df_mantenimientos['costo'] > 0])
                    
                    col_met1, col_met2, col_met3 = st.columns(3)
                    with col_met1:
                        st.metric("Costo Total", f"${costo_total:,.2f}")
                    with col_met2:
                        st.metric("Costo Promedio", f"${costo_promedio:,.2f}")
                    with col_met3:
                        st.metric("Mant. con Costo", mantenimientos_con_costo)
                    
                    # Gráfico de costos por tipo
                    if 'tipo' in df_mantenimientos.columns:
                        costos_por_tipo = df_mantenimientos.groupby('tipo')['costo'].sum().sort_values(ascending=False)
                        if not costos_por_tipo.empty:
                            fig_costos = px.bar(
                                x=costos_por_tipo.values,
                                y=costos_por_tipo.index,
                                orientation='h',
                                title="Costos de Mantenimiento por Tipo",
                                color=costos_por_tipo.values,
                                color_continuous_scale='Greens',
                                labels={'x': 'Costo Total (USD)', 'y': 'Tipo de Mantenimiento'}
                            )
                            st.plotly_chart(fig_costos, use_container_width=True)
                else:
                    st.info("No hay datos de mantenimientos para análisis de costos")
        
        with col2:
            st.subheader("🏢 Reporte por Ubicación")
            if not df_equipos.empty and 'ubicacion_actual' in df_equipos.columns:
                ubicaciones = df_equipos['ubicacion_actual'].unique()
                if len(ubicaciones) > 0:
                    ubicacion_seleccionada = st.selectbox("Seleccionar Ubicación", ubicaciones, key="ubicacion_report")
                    
                    if ubicacion_seleccionada:
                        equipos_ubicacion = df_equipos[df_equipos['ubicacion_actual'] == ubicacion_seleccionada]
                        st.write(f"**Total equipos en {ubicacion_seleccionada}:** {len(equipos_ubicacion)}")
                        
                        # Mostrar resumen por estado
                        if 'estado' in equipos_ubicacion.columns:
                            estado_counts = equipos_ubicacion['estado'].value_counts()
                            cols_estado = st.columns(4)
                            for i, (estado, count) in enumerate(estado_counts.items()):
                                with cols_estado[i % 4]:
                                    st.metric(estado.title(), count)
                        
                        st.dataframe(equipos_ubicacion[['numero_serie', 'tipo', 'marca', 'modelo', 'estado']])
                else:
                    st.info("No hay ubicaciones disponibles")
            else:
                st.info("No hay datos de ubicaciones")
            
            st.subheader("🔧 Reporte de Mantenimientos Pendientes")
            if mantenimientos:
                mantenimientos_pendientes = [m for m in mantenimientos if not m.get('completado', False)]
                st.metric("Mantenimientos Pendientes", len(mantenimientos_pendientes))
                
                if mantenimientos_pendientes:
                    df_pendientes = pd.DataFrame(mantenimientos_pendientes)
                    
                    # Mostrar próximos mantenimientos (ordenados por fecha)
                    df_pendientes['fecha_programada_dt'] = pd.to_datetime(df_pendientes['fecha_programada'])
                    df_pendientes = df_pendientes.sort_values('fecha_programada_dt')
                    
                    columnas_mostrar = ['id', 'equipo_id', 'tipo', 'fecha_programada', 'descripcion', 'costo']
                    columnas_disponibles = [col for col in columnas_mostrar if col in df_pendientes.columns]
                    
                    st.dataframe(df_pendientes[columnas_disponibles].head(10))
                    
                    # Costo total pendiente
                    costo_pendiente = df_pendientes['costo'].sum()
                    st.metric("Costo Total Pendiente", f"${costo_pendiente:,.2f}")
            else:
                st.info("No hay datos de mantenimientos")
    
    with tab3:
        st.header("📤 Exportar Datos")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📊 Exportar a Excel")
            if st.button("💾 Generar Reporte Excel Completo", key="excel_full"):
                with st.spinner("Generando archivo Excel completo..."):
                    try:
                        excel_path = generate_excel_report(
                            df_equipos, 
                            df_mantenimientos, 
                            df_proveedores=df_proveedores
                        )
                        with open(excel_path, "rb") as file:
                            st.download_button(
                                label="📥 Descargar Excel Completo",
                                data=file,
                                file_name=f"reporte_completo_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx",
                                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                                key="download_excel_full"
                            )
                        # Limpiar archivo temporal
                        try:
                            os.remove(excel_path)
                        except:
                            pass
                    except Exception as e:
                        st.error(f"❌ Error generando Excel: {str(e)}")
            
            st.subheader("📋 Exportar Datos Individuales")
            
            # Exportar equipos a CSV
            if not df_equipos.empty:
                csv_equipos = df_equipos.to_csv(index=False)
                st.download_button(
                    label="📥 Descargar Equipos (CSV)",
                    data=csv_equipos,
                    file_name=f"equipos_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv",
                    key="download_equipos_csv"
                )
            
            # Exportar mantenimientos a CSV
            if not df_mantenimientos.empty:
                csv_mantenimientos = df_mantenimientos.to_csv(index=False)
                st.download_button(
                    label="📥 Descargar Mantenimientos (CSV)",
                    data=csv_mantenimientos,
                    file_name=f"mantenimientos_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv",
                    key="download_mantenimientos_csv"
                )
            
            # Exportar proveedores a CSV
            if not df_proveedores.empty:
                csv_proveedores = df_proveedores.to_csv(index=False)
                st.download_button(
                    label="📥 Descargar Proveedores (CSV)",
                    data=csv_proveedores,
                    file_name=f"proveedores_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv",
                    key="download_proveedores_csv"
                )
        
        with col2:
            st.subheader("📄 Exportar a PDF")
            reporte_type = st.selectbox("Tipo de Reporte PDF", 
                                      ["Inventario Completo", "Equipos por Estado", "Mantenimientos Programados"],
                                      key="pdf_type")
            
            if st.button("🖨️ Generar PDF Personalizado", key="pdf_custom"):
                with st.spinner("Generando PDF personalizado..."):
                    try:
                        if reporte_type == "Inventario Completo":
                            if not df_equipos.empty:
                                pdf_path = generate_pdf_report(df_equipos, "Inventario Completo de Equipos")
                                df_export = df_equipos
                            else:
                                st.warning("No hay datos de equipos")
                                return
                        elif reporte_type == "Equipos por Estado":
                            if not df_equipos.empty and 'estado' in df_equipos.columns:
                                # Agrupar por estado para el reporte
                                df_export = df_equipos.groupby('estado').size().reset_index(name='cantidad')
                                pdf_path = generate_pdf_report(df_export, "Equipos por Estado")
                            else:
                                st.warning("No hay datos de estados de equipos")
                                return
                        else:  # Mantenimientos Programados
                            if not df_mantenimientos.empty:
                                # Filtrar mantenimientos no completados
                                df_pendientes = df_mantenimientos[df_mantenimientos['completado'] == False]
                                if not df_pendientes.empty:
                                    pdf_path = generate_pdf_report(df_pendientes, "Mantenimientos Programados Pendientes")
                                    df_export = df_pendientes
                                else:
                                    st.warning("No hay mantenimientos pendientes")
                                    return
                            else:
                                st.warning("No hay datos de mantenimientos")
                                return
                        
                        with open(pdf_path, "rb") as file:
                            st.download_button(
                                label="📥 Descargar PDF",
                                data=file,
                                file_name=f"reporte_{reporte_type.lower().replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}.pdf",
                                mime="application/pdf",
                                key="download_pdf_custom"
                            )
                        # Limpiar archivo temporal
                        try:
                            os.remove(pdf_path)
                        except:
                            pass
                    except Exception as e:
                        st.error(f"❌ Error generando PDF: {str(e)}")
            
            st.subheader("📊 Estadísticas Rápidas")
            if not df_equipos.empty:
                st.metric("Total Equipos", len(df_equipos))
                if 'estado' in df_equipos.columns:
                    operativos = len(df_equipos[df_equipos['estado'] == 'operativo'])
                    st.metric("Equipos Operativos", operativos)
            
            if not df_mantenimientos.empty:
                pendientes = len(df_mantenimientos[df_mantenimientos['completado'] == False])
                st.metric("Mant. Pendientes", pendientes)
                costo_total = df_mantenimientos['costo'].sum()
                st.metric("Costo Total Mant.", f"${costo_total:,.2f}")
    
    with tab4:
        st.header("🔍 Análisis Personalizado")
        
        st.subheader("⚙️ Configurar Análisis")
        col1, col2 = st.columns(2)
        
        with col1:
            dimension = st.selectbox("Dimensión de Análisis", 
                                   ['tipo', 'estado', 'ubicacion_actual', 'marca'],
                                   key="dimension_analisis")
            metrica = st.selectbox("Métrica", 
                                 ['conteo', 'antiguedad_promedio', 'costo_mantenimiento'],
                                 key="metrica_analisis")
        
        with col2:
            tipo_grafico = st.selectbox("Tipo de Gráfico", 
                                      ['barra', 'linea', 'torta', 'dispersion'],
                                      key="tipo_grafico")
            agregar_tendencia = st.checkbox("Agregar línea de tendencia", key="tendencia")
        
        if st.button("🔄 Generar Análisis Personalizado", key="gen_analisis"):
            with st.spinner("Generando análisis personalizado..."):
                try:
                    if df_equipos.empty:
                        st.warning("No hay datos de equipos para análisis")
                        return
                    
                    if dimension in df_equipos.columns:
                        if metrica == 'conteo':
                            datos_agrupados = df_equipos[dimension].value_counts().sort_values(ascending=False)
                            
                            if tipo_grafico == 'barra':
                                fig = px.bar(
                                    x=datos_agrupados.values,
                                    y=datos_agrupados.index,
                                    orientation='h',
                                    title=f"Distribución por {dimension.title()}",
                                    color=datos_agrupados.values,
                                    color_continuous_scale='Viridis',
                                    labels={'x': 'Cantidad', 'y': dimension.title()}
                                )
                            elif tipo_grafico == 'torta':
                                fig = px.pie(
                                    values=datos_agrupados.values,
                                    names=datos_agrupados.index,
                                    title=f"Distribución por {dimension.title()}"
                                )
                            elif tipo_grafico == 'linea':
                                fig = px.line(
                                    x=datos_agrupados.index,
                                    y=datos_agrupados.values,
                                    title=f"Distribución por {dimension.title()}",
                                    markers=True,
                                    labels={'x': dimension.title(), 'y': 'Cantidad'}
                                )
                            else:  # dispersion
                                fig = px.scatter(
                                    x=datos_agrupados.index,
                                    y=datos_agrupados.values,
                                    title=f"Distribución por {dimension.title()}",
                                    labels={'x': dimension.title(), 'y': 'Cantidad'}
                                )
                            
                            if agregar_tendencia and tipo_grafico in ['linea', 'dispersion']:
                                fig.add_trace(go.Scatter(
                                    x=datos_agrupados.index,
                                    y=datos_agrupados.rolling(window=2).mean() if len(datos_agrupados) > 1 else datos_agrupados.values,
                                    mode='lines',
                                    name='Tendencia',
                                    line=dict(dash='dash', color='red')
                                ))
                            
                            st.plotly_chart(fig, use_container_width=True)
                            st.success("✅ Análisis generado exitosamente")
                        else:
                            st.info("Métrica no implementada aún")
                    else:
                        st.warning(f"La dimensión '{dimension}' no está disponible en los datos")
                        
                except Exception as e:
                    st.error(f"❌ Error generando análisis: {str(e)}")
        
        # Análisis avanzado de correlación
        st.markdown("---")
        st.subheader("📊 Análisis de Correlación")
        
        if st.button("🔍 Analizar Correlaciones", key="correlacion"):
            with st.spinner("Analizando correlaciones..."):
                try:
                    # Crear dataset combinado para análisis
                    if not df_equipos.empty and not df_mantenimientos.empty:
                        # Contar mantenimientos por equipo
                        mant_por_equipo = df_mantenimientos.groupby('equipo_id').size().reset_index(name='total_mantenimientos')
                        
                        # Combinar con datos de equipos
                        df_analisis = df_equipos.merge(mant_por_equipo, left_on='id', right_on='equipo_id', how='left')
                        df_analisis['total_mantenimientos'] = df_analisis['total_mantenimientos'].fillna(0)
                        
                        # Calcular antigüedad si es posible
                        if 'fecha_compra' in df_analisis.columns:
                            df_analisis['fecha_compra_dt'] = pd.to_datetime(df_analisis['fecha_compra'])
                            df_analisis['antiguedad_dias'] = (datetime.now() - df_analisis['fecha_compra_dt']).dt.days
                            
                            # Gráfico de dispersión: Antigüedad vs Mantenimientos
                            fig_corr = px.scatter(
                                df_analisis,
                                x='antiguedad_dias',
                                y='total_mantenimientos',
                                title="Correlación: Antigüedad vs Número de Mantenimientos",
                                color='tipo',
                                hover_data=['marca', 'modelo', 'estado'],
                                labels={'antiguedad_dias': 'Antigüedad (días)', 'total_mantenimientos': 'Total Mantenimientos'}
                            )
                            st.plotly_chart(fig_corr, use_container_width=True)
                            
                            # Calcular correlación
                            correlacion = df_analisis['antiguedad_dias'].corr(df_analisis['total_mantenimientos'])
                            st.metric("Coeficiente de Correlación", f"{correlacion:.2f}")
                        else:
                            st.info("No se puede calcular la correlación sin fechas de compra")
                    else:
                        st.info("Se necesitan datos de equipos y mantenimientos para el análisis de correlación")
                        
                except Exception as e:
                    st.error(f"Error en análisis de correlación: {str(e)}")
