import streamlit as st
import pandas as pd
import requests
from datetime import datetime, date


def mostrar_mantenimiento():
    st.title("🔧 Gestión de Mantenimiento")
    
    API_BASE_URL = st.session_state.api_base_url
    
    tab1, tab2, tab3, tab4 = st.tabs(["📅 Programados", "➕ Nuevo", "✅ Completar", "📊 Historial"])
    
    # ========================================
    # TAB 1: PROGRAMADOS
    # ========================================
    with tab1:
        st.subheader("📅 Mantenimientos Programados y Pendientes")
        
        try:
            response = requests.get(f"{API_BASE_URL}/api/v1/mantenimientos/", timeout=5)
            mantenimientos = response.json() if response.status_code == 200 else []
        except:
            mantenimientos = []
            st.error("❌ Error al cargar mantenimientos")
        
        if mantenimientos:
            mantenimientos_pendientes = [m for m in mantenimientos if not m.get('completado', False)]
            
            if mantenimientos_pendientes:
                df_pendientes = pd.DataFrame(mantenimientos_pendientes)
                
                # Filtrar por fecha
                hoy = date.today()
                col1, col2 = st.columns(2)
                with col1:
                    fecha_filtro = st.date_input("Mostrar mantenimientos a partir de:", value=hoy)
                with col2:
                    mostrar_todos = st.checkbox("Mostrar todos los pendientes", value=False)
                
                if not mostrar_todos:
                    df_filtrado = df_pendientes[
                        pd.to_datetime(df_pendientes['fecha_programada']) >= pd.to_datetime(fecha_filtro)
                    ]
                else:
                    df_filtrado = df_pendientes
                
                # Mostrar columnas relevantes
                columnas_mostrar = ['id', 'equipo_id', 'tipo', 'fecha_programada', 'descripcion', 'costo']
                columnas_disponibles = [col for col in columnas_mostrar if col in df_filtrado.columns]
                
                st.dataframe(df_filtrado[columnas_disponibles], use_container_width=True)
                
                # Resumen
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total Pendientes", len(mantenimientos_pendientes))
                with col2:
                    proximos_7_dias = len([m for m in mantenimientos_pendientes 
                                         if (datetime.strptime(m['fecha_programada'], '%Y-%m-%d').date() - hoy).days <= 7])
                    st.metric("Próximos 7 días", proximos_7_dias)
                with col3:
                    costo_pendiente = sum(m.get('costo', 0) for m in mantenimientos_pendientes)
                    st.metric("Costo Pendiente", f"${costo_pendiente:.2f}")
            else:
                st.success("🎉 No hay mantenimientos pendientes")
        else:
            st.info("No hay datos de mantenimientos")
    
    # ========================================
    # TAB 2: NUEVO MANTENIMIENTO
    # ========================================
    with tab2:
        st.subheader("➕ Programar Nuevo Mantenimiento")
        
        try:
            response = requests.get(f"{API_BASE_URL}/api/v1/equipos/", timeout=5)
            equipos = response.json() if response.status_code == 200 else []
        except:
            equipos = []
        
        with st.form("nuevo_mantenimiento", clear_on_submit=True):
            col1, col2 = st.columns(2)
            
            with col1:
                # Selector de equipo
                if equipos:
                    equipos_options = {e['id']: f"{e['marca']} {e['modelo']} - {e['numero_serie']}" for e in equipos}
                    equipo_id = st.selectbox("Equipo*", 
                                           options=list(equipos_options.keys()),
                                           format_func=lambda x: equipos_options[x])
                else:
                    st.warning("⚠️ No hay equipos registrados")
                    equipo_id = st.number_input("ID Equipo*", min_value=1, value=1)
                
                tipo = st.selectbox("Tipo de Mantenimiento*", 
                                  ["preventivo", "correctivo", "calibracion", "limpieza"])
                fecha_programada = st.date_input("Fecha Programada*", min_value=date.today())
            
            with col2:
                descripcion = st.text_area("Descripción del Mantenimiento*", 
                                         placeholder="Describa el trabajo a realizar, partes a reemplazar, etc.",
                                         height=100)
                costo = st.number_input("Costo Estimado (USD)", min_value=0.0, value=0.0, step=10.0)
            
            submitted = st.form_submit_button("📅 Programar Mantenimiento")
            
            # ✅ TODO DENTRO DEL FORM - NO HAY BUCLE
            if submitted:
                if equipo_id and descripcion and fecha_programada:
                    data = {
                        "equipo_id": equipo_id,
                        "tipo": tipo,
                        "fecha_programada": fecha_programada.isoformat(),
                        "descripcion": descripcion,
                        "costo": costo
                    }
                    
                    try:
                        response = requests.post(
                            f"{API_BASE_URL}/api/v1/mantenimientos/", 
                            json=data,
                            timeout=10
                        )
                        
                        if response.status_code == 200:
                            # ✅ MENSAJE INSTANTÁNEO - SIN st.rerun()
                            st.success("✅ Mantenimiento programado correctamente")
                        else:
                            error_msg = response.json().get('detail', 'Error desconocido')
                            st.error(f"❌ Error: {error_msg}")
                    except Exception as e:
                        st.error(f"❌ Error de conexión: {str(e)}")
                else:
                    st.warning("⚠️ Complete los campos obligatorios (*)")
    
    # ========================================
    # TAB 3: COMPLETAR MANTENIMIENTO
    # ========================================
    with tab3:
        st.subheader("✅ Completar Mantenimiento")
        
        try:
            response = requests.get(f"{API_BASE_URL}/api/v1/mantenimientos/", timeout=5)
            mantenimientos = response.json() if response.status_code == 200 else []
        except:
            mantenimientos = []
        
        try:
            response = requests.get(f"{API_BASE_URL}/api/v1/equipos/", timeout=5)
            equipos = response.json() if response.status_code == 200 else []
        except:
            equipos = []
        
        if mantenimientos:
            mantenimientos_pendientes = [m for m in mantenimientos if not m.get('completado', False)]
            
            if mantenimientos_pendientes:
                mantenimientos_options = {
                    m['id']: f"Equipo {m['equipo_id']} - {m['tipo']} - {m['fecha_programada']}" 
                    for m in mantenimientos_pendientes
                }
                
                mantenimiento_id = st.selectbox(
                    "Seleccionar Mantenimiento", 
                    options=list(mantenimientos_options.keys()),
                    format_func=lambda x: mantenimientos_options[x],
                    key="completar_mantenimiento_select"
                )
                
                if mantenimiento_id:
                    mantenimiento = next((m for m in mantenimientos_pendientes if m['id'] == mantenimiento_id), None)
                    
                    if mantenimiento:
                        # Mostrar información del mantenimiento
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.write(f"**Tipo:** {mantenimiento['tipo']}")
                            st.write(f"**Fecha Programada:** {mantenimiento['fecha_programada']}")
                            st.write(f"**Descripción:** {mantenimiento['descripcion']}")
                        
                        with col2:
                            st.write(f"**Costo Estimado:** ${mantenimiento.get('costo', 0):.2f}")
                            
                            # Mostrar información del equipo
                            if equipos:
                                equipo = next((e for e in equipos if e['id'] == mantenimiento['equipo_id']), None)
                                if equipo:
                                    st.write(f"**Equipo:** {equipo['marca']} {equipo['modelo']}")
                                    st.write(f"**Serie:** {equipo['numero_serie']}")
                        
                        st.markdown("---")
                        st.subheader("Registrar Completación")
                        
                        with st.form("completar_form"):
                            costo_real = st.number_input(
                                "Costo Real (USD)", 
                                min_value=0.0, 
                                value=float(mantenimiento.get('costo', 0.0)),
                                step=10.0
                            )
                            observaciones = st.text_area(
                                "Observaciones del Mantenimiento Realizado",
                                placeholder="Detalles del trabajo realizado, piezas reemplazadas, etc."
                            )
                            
                            submitted = st.form_submit_button("✅ Marcar como Completado", type="primary")
                            
                            # ✅ TODO DENTRO DEL FORM - NO HAY BUCLE
                            if submitted:
                                try:
                                    # Endpoint específico para completar mantenimiento
                                    response = requests.put(
                                        f"{API_BASE_URL}/api/v1/mantenimientos/{mantenimiento_id}/completar",
                                        timeout=10
                                    )
                                    
                                    if response.status_code == 200:
                                        # ✅ MENSAJE INSTANTÁNEO - SIN st.rerun()
                                        st.success("✅ Mantenimiento completado correctamente")
                                    else:
                                        error_msg = response.json().get('detail', 'Error desconocido')
                                        st.error(f"❌ Error: {error_msg}")
                                except Exception as e:
                                    st.error(f"❌ Error de conexión: {str(e)}")
            else:
                st.info("No hay mantenimientos pendientes para completar")
        else:
            st.info("No hay datos de mantenimientos")
    
    # ========================================
    # TAB 4: HISTORIAL
    # ========================================
    with tab4:
        st.subheader("📊 Historial de Mantenimientos")
        
        try:
            response = requests.get(f"{API_BASE_URL}/api/v1/mantenimientos/", timeout=5)
            mantenimientos = response.json() if response.status_code == 200 else []
        except:
            mantenimientos = []
        
        if mantenimientos:
            df_mantenimientos = pd.DataFrame(mantenimientos)
            
            # Filtros
            col1, col2, col3 = st.columns(3)
            
            with col1:
                filtro_tipo = st.selectbox("Filtrar por Tipo", 
                                         ["Todos"] + list(df_mantenimientos['tipo'].unique()))
            
            with col2:
                filtro_completado = st.selectbox("Filtrar por Estado", 
                                               ["Todos", "Completados", "Pendientes"])
            
            with col3:
                # Filtro por rango de fechas
                try:
                    fecha_min = pd.to_datetime(df_mantenimientos['fecha_programada']).min().date()
                    fecha_max = pd.to_datetime(df_mantenimientos['fecha_programada']).max().date()
                except:
                    fecha_min = fecha_max = date.today()
                
                fecha_filtro = st.date_input(
                    "Rango de fechas", 
                    value=(fecha_min, fecha_max),
                    key="historial_fecha"
                )
            
            # Aplicar filtros
            filtered_df = df_mantenimientos.copy()
            
            if filtro_tipo != "Todos":
                filtered_df = filtered_df[filtered_df['tipo'] == filtro_tipo]
            
            if filtro_completado == "Completados":
                filtered_df = filtered_df[filtered_df['completado'] == True]
            elif filtro_completado == "Pendientes":
                filtered_df = filtered_df[filtered_df['completado'] == False]
            
            # Filtrar por fecha
            try:
                if isinstance(fecha_filtro, tuple) and len(fecha_filtro) == 2:
                    fecha_inicio, fecha_fin = fecha_filtro
                    filtered_df['fecha_programada_dt'] = pd.to_datetime(filtered_df['fecha_programada'])
                    filtered_df = filtered_df[
                        (filtered_df['fecha_programada_dt'] >= pd.to_datetime(fecha_inicio)) & 
                        (filtered_df['fecha_programada_dt'] <= pd.to_datetime(fecha_fin))
                    ]
                    filtered_df = filtered_df.drop(columns=['fecha_programada_dt'])
            except:
                pass
            
            # Mostrar datos
            columnas_mostrar = ['id', 'equipo_id', 'tipo', 'fecha_programada', 'completado', 'costo', 'descripcion']
            columnas_disponibles = [col for col in columnas_mostrar if col in filtered_df.columns]
            
            st.dataframe(filtered_df[columnas_disponibles], use_container_width=True)
            
            # Estadísticas
            if not filtered_df.empty:
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    costo_total = filtered_df['costo'].sum()
                    st.metric("Costo Total", f"${costo_total:.2f}")
                
                with col2:
                    completados = len(filtered_df[filtered_df['completado'] == True])
                    st.metric("Completados", completados)
                
                with col3:
                    avg_costo = filtered_df['costo'].mean()
                    st.metric("Costo Promedio", f"${avg_costo:.2f}")
                
                with col4:
                    st.metric("Registros", len(filtered_df))
        else:
            st.info("No hay historial de mantenimientos")
