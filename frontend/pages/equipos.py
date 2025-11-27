import streamlit as st
import pandas as pd
import requests
from datetime import date, datetime


def convert_date_to_string(fecha):
    """Convertir fecha a string ISO format"""
    if fecha is None:
        return None
    if isinstance(fecha, str):
        return fecha
    if isinstance(fecha, (date, datetime)):
        return fecha.strftime('%Y-%m-%d')
    return str(fecha)


def mostrar_equipos():
    st.title("💻 Gestión de Equipos")
    
    API_BASE_URL = st.session_state.api_base_url
    
    tab1, tab2, tab3 = st.tabs(["📋 Inventario", "➕ Nuevo Equipo", "✏️ Editar"])
    
    # ========================================
    # TAB 1: INVENTARIO
    # ========================================
    with tab1:
        try:
            response = requests.get(f"{API_BASE_URL}/api/v1/equipos/", timeout=5)
            equipos = response.json() if response.status_code == 200 else []
        except:
            equipos = []
            st.error("❌ Error al cargar equipos")
        
        if equipos:
            df = pd.DataFrame(equipos)
            
            # Filtros
            col1, col2, col3 = st.columns(3)
            with col1:
                filtro_estado = st.selectbox("Filtrar por Estado", 
                                           ["Todos"] + list(df['estado'].unique()))
            with col2:
                filtro_tipo = st.selectbox("Filtrar por Tipo", 
                                         ["Todos"] + list(df['tipo'].unique()))
            with col3:
                filtro_ubicacion = st.selectbox("Filtrar por Ubicación", 
                                              ["Todos"] + list(df['ubicacion_actual'].unique()))
            
            # Aplicar filtros
            filtered_df = df.copy()
            if filtro_estado != "Todos":
                filtered_df = filtered_df[filtered_df['estado'] == filtro_estado]
            if filtro_tipo != "Todos":
                filtered_df = filtered_df[filtered_df['tipo'] == filtro_tipo]
            if filtro_ubicacion != "Todos":
                filtered_df = filtered_df[filtered_df['ubicacion_actual'] == filtro_ubicacion]
            
            # Mostrar datos
            columnas_mostrar = ['id', 'numero_serie', 'tipo', 'marca', 'modelo', 'estado', 'ubicacion_actual', 'fecha_compra']
            columnas_disponibles = [col for col in columnas_mostrar if col in filtered_df.columns]
            
            st.dataframe(filtered_df[columnas_disponibles], use_container_width=True)
            
            # Estadísticas rápidas
            st.subheader("📊 Resumen por Estado")
            estado_counts = filtered_df['estado'].value_counts()
            cols = st.columns(min(len(estado_counts), 5))
            for i, (estado, count) in enumerate(estado_counts.items()):
                with cols[i % len(cols)]:
                    st.metric(estado.title(), count)
        else:
            st.info("No hay equipos registrados")
    
    # ========================================
    # TAB 2: NUEVO EQUIPO
    # ========================================
    with tab2:
        try:
            response = requests.get(f"{API_BASE_URL}/api/v1/proveedores/", timeout=5)
            proveedores = response.json() if response.status_code == 200 else []
        except:
            proveedores = []
        
        with st.form("nuevo_equipo", clear_on_submit=True):
            st.subheader("📝 Registrar Nuevo Equipo")
            
            col1, col2 = st.columns(2)
            
            with col1:
                numero_serie = st.text_input("Número de Serie*", placeholder="SN001")
                tipo = st.selectbox("Tipo de Equipo*", 
                                  ["Computadora", "Laptop", "Servidor", "Impresora", "Switch", "Router", "Otro"])
                marca = st.text_input("Marca*", placeholder="Dell, HP, Cisco, etc.")
                modelo = st.text_input("Modelo*", placeholder="OptiPlex 7070, EliteBook, etc.")
            
            with col2:
                fecha_compra = st.date_input("Fecha de Compra*")
                ubicacion_actual = st.text_input("Ubicación Actual*", placeholder="Laboratorio A-201, etc.")
                estado = st.selectbox("Estado*", 
                                    ["operativo", "mantenimiento", "baja", "reparacion", "almacen"])
                
                # Selector de proveedor
                if proveedores:
                    proveedores_options = {p['id']: f"{p['nombre']} - {p['contacto']}" for p in proveedores}
                    proveedor_id = st.selectbox("Proveedor*", 
                                              options=list(proveedores_options.keys()),
                                              format_func=lambda x: proveedores_options[x])
                else:
                    st.warning("⚠️ No hay proveedores registrados. Registra uno primero.")
                    proveedor_id = st.number_input("ID Proveedor*", min_value=1, value=1)
            
            submitted = st.form_submit_button("💾 Guardar Equipo")
            
            # ✅ TODO DENTRO DEL FORM - NO HAY BUCLE
            if submitted:
                if all([numero_serie, tipo, marca, modelo, ubicacion_actual]):
                    data = {
                        "numero_serie": numero_serie,
                        "tipo": tipo,
                        "marca": marca,
                        "modelo": modelo,
                        "fecha_compra": convert_date_to_string(fecha_compra),
                        "proveedor_id": proveedor_id,
                        "ubicacion_actual": ubicacion_actual,
                        "estado": estado
                    }
                    
                    try:
                        response = requests.post(
                            f"{API_BASE_URL}/api/v1/equipos/", 
                            json=data,
                            timeout=10
                        )
                        
                        if response.status_code == 200:
                            # ✅ MENSAJE INSTANTÁNEO - SIN st.rerun()
                            st.success("✅ Equipo registrado correctamente")
                        else:
                            error_msg = response.json().get('detail', 'Error desconocido')
                            st.error(f"❌ Error: {error_msg}")
                    except Exception as e:
                        st.error(f"❌ Error de conexión: {str(e)}")
                else:
                    st.warning("⚠️ Complete todos los campos obligatorios (*)")
    
    # ========================================
    # TAB 3: EDITAR EQUIPO
    # ========================================
    with tab3:
        st.subheader("✏️ Editar Equipo Existente")
        
        try:
            response = requests.get(f"{API_BASE_URL}/api/v1/equipos/", timeout=5)
            equipos = response.json() if response.status_code == 200 else []
        except:
            equipos = []
        
        try:
            response = requests.get(f"{API_BASE_URL}/api/v1/proveedores/", timeout=5)
            proveedores = response.json() if response.status_code == 200 else []
        except:
            proveedores = []
        
        if equipos:
            equipos_options = {e['id']: f"{e['marca']} {e['modelo']} - {e['numero_serie']}" for e in equipos}
            
            equipo_id = st.selectbox(
                "Seleccionar Equipo", 
                options=list(equipos_options.keys()),
                format_func=lambda x: equipos_options[x],
                key="editar_equipo_select"
            )
            
            if equipo_id:
                equipo = next((e for e in equipos if e['id'] == equipo_id), None)
                
                if equipo:
                    with st.form("editar_equipo_form"):
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            numero_serie = st.text_input("Número de Serie*", value=equipo.get('numero_serie', ''))
                            
                            tipos = ["Computadora", "Laptop", "Servidor", "Impresora", "Switch", "Router", "Otro"]
                            tipo_actual = equipo.get('tipo', 'Computadora')
                            tipo_index = tipos.index(tipo_actual) if tipo_actual in tipos else 0
                            tipo = st.selectbox("Tipo de Equipo*", tipos, index=tipo_index)
                            
                            marca = st.text_input("Marca*", value=equipo.get('marca', ''))
                            modelo = st.text_input("Modelo*", value=equipo.get('modelo', ''))
                        
                        with col2:
                            # Manejar fecha de compra
                            try:
                                fecha_compra_val = datetime.strptime(equipo['fecha_compra'], '%Y-%m-%d').date()
                            except:
                                fecha_compra_val = datetime.now().date()
                            
                            fecha_compra = st.date_input("Fecha de Compra*", value=fecha_compra_val)
                            ubicacion_actual = st.text_input("Ubicación Actual*", value=equipo.get('ubicacion_actual', ''))
                            
                            estados = ["operativo", "mantenimiento", "baja", "reparacion", "almacen"]
                            estado_actual = equipo.get('estado', 'operativo')
                            estado_index = estados.index(estado_actual) if estado_actual in estados else 0
                            estado = st.selectbox("Estado*", estados, index=estado_index)
                            
                            # Selector de proveedor
                            if proveedores:
                                proveedores_options = {p['id']: p['nombre'] for p in proveedores}
                                proveedor_actual = equipo.get('proveedor_id', 1)
                                
                                try:
                                    proveedor_index = list(proveedores_options.keys()).index(proveedor_actual)
                                except:
                                    proveedor_index = 0
                                
                                proveedor_id = st.selectbox(
                                    "Proveedor*", 
                                    options=list(proveedores_options.keys()),
                                    format_func=lambda x: proveedores_options[x],
                                    index=proveedor_index
                                )
                            else:
                                proveedor_id = st.number_input("ID Proveedor*", min_value=1, value=equipo.get('proveedor_id', 1))
                        
                        submitted = st.form_submit_button("💾 Actualizar Equipo")
                        
                        # ✅ TODO DENTRO DEL FORM - NO HAY BUCLE
                        if submitted:
                            data = {
                                "numero_serie": numero_serie,
                                "tipo": tipo,
                                "marca": marca,
                                "modelo": modelo,
                                "fecha_compra": convert_date_to_string(fecha_compra),
                                "proveedor_id": proveedor_id,
                                "ubicacion_actual": ubicacion_actual,
                                "estado": estado
                            }
                            
                            try:
                                response = requests.put(
                                    f"{API_BASE_URL}/api/v1/equipos/{equipo_id}", 
                                    json=data,
                                    timeout=10
                                )
                                
                                if response.status_code == 200:
                                    # ✅ MENSAJE INSTANTÁNEO - SIN st.rerun()
                                    st.success("✅ Equipo actualizado correctamente")
                                else:
                                    error_msg = response.json().get('detail', 'Error desconocido')
                                    st.error(f"❌ Error: {error_msg}")
                            except Exception as e:
                                st.error(f"❌ Error de conexión: {str(e)}")
                else:
                    st.warning("Equipo no encontrado")
        else:
            st.info("No hay equipos registrados para editar")
