import streamlit as st
import pandas as pd
import requests


def mostrar_proveedores():
    st.title("🏢 Gestión de Proveedores")
    
    API_BASE_URL = st.session_state.api_base_url
    
    tab1, tab2, tab3 = st.tabs(["📋 Lista", "➕ Nuevo", "✏️ Editar"])
    
    # ========================================
    # TAB 1: LISTA DE PROVEEDORES
    # ========================================
    with tab1:
        st.subheader("📋 Proveedores Registrados")
        
        try:
            response = requests.get(f"{API_BASE_URL}/api/v1/proveedores/", timeout=5)
            proveedores = response.json() if response.status_code == 200 else []
        except:
            proveedores = []
            st.error("❌ Error al cargar proveedores")
        
        try:
            response = requests.get(f"{API_BASE_URL}/api/v1/equipos/", timeout=5)
            equipos = response.json() if response.status_code == 200 else []
        except:
            equipos = []
        
        if proveedores:
            df = pd.DataFrame(proveedores)
            
            # Mostrar solo columnas relevantes
            columnas_mostrar = ['id', 'nombre', 'contacto', 'telefono', 'email', 'direccion']
            columnas_disponibles = [col for col in columnas_mostrar if col in df.columns]
            
            st.dataframe(df[columnas_disponibles], use_container_width=True)
            
            # Estadísticas
            st.subheader("📊 Resumen")
            col1, col2 = st.columns(2)
            
            with col1:
                st.metric("Total Proveedores", len(df))
            
            with col2:
                # Contar equipos por proveedor
                equipos_por_proveedor = {}
                if equipos:
                    for equipo in equipos:
                        prov_id = equipo.get('proveedor_id')
                        if prov_id:
                            equipos_por_proveedor[prov_id] = equipos_por_proveedor.get(prov_id, 0) + 1
                
                if equipos_por_proveedor:
                    max_equipos = max(equipos_por_proveedor.values())
                    st.metric("Máx. Equipos por Proveedor", max_equipos)
                else:
                    st.metric("Máx. Equipos por Proveedor", 0)
        else:
            st.info("No hay proveedores registrados")
    
    # ========================================
    # TAB 2: NUEVO PROVEEDOR
    # ========================================
    with tab2:
        st.subheader("➕ Registrar Nuevo Proveedor")
        
        with st.form("nuevo_proveedor", clear_on_submit=True):
            col1, col2 = st.columns(2)
            
            with col1:
                nombre = st.text_input("Nombre del Proveedor*", placeholder="Tecnología Integral S.A.")
                contacto = st.text_input("Persona de Contacto*", placeholder="Juan Pérez")
                telefono = st.text_input("Teléfono", placeholder="987654321")
            
            with col2:
                email = st.text_input("Email", placeholder="contacto@proveedor.com")
                direccion = st.text_area("Dirección", placeholder="Av. Principal 123, Ciudad", height=100)
            
            submitted = st.form_submit_button("💾 Guardar Proveedor")
            
            # ✅ TODO DENTRO DEL FORM - NO HAY BUCLE
            if submitted:
                if nombre and contacto:
                    data = {
                        "nombre": nombre,
                        "contacto": contacto,
                        "telefono": telefono or "",
                        "email": email or "",
                        "direccion": direccion or ""
                    }
                    
                    try:
                        response = requests.post(
                            f"{API_BASE_URL}/api/v1/proveedores/", 
                            json=data,
                            timeout=10
                        )
                        
                        if response.status_code == 200:
                            # ✅ MENSAJE INSTANTÁNEO - SIN st.rerun()
                            st.success("✅ Proveedor registrado correctamente")
                        else:
                            error_msg = response.json().get('detail', 'Error desconocido')
                            st.error(f"❌ Error: {error_msg}")
                    except Exception as e:
                        st.error(f"❌ Error de conexión: {str(e)}")
                else:
                    st.warning("⚠️ Los campos marcados con * son obligatorios")
    
    # ========================================
    # TAB 3: EDITAR PROVEEDOR
    # ========================================
    with tab3:
        st.subheader("✏️ Editar Proveedor Existente")
        
        try:
            response = requests.get(f"{API_BASE_URL}/api/v1/proveedores/", timeout=5)
            proveedores = response.json() if response.status_code == 200 else []
        except:
            proveedores = []
        
        try:
            response = requests.get(f"{API_BASE_URL}/api/v1/equipos/", timeout=5)
            equipos = response.json() if response.status_code == 200 else []
        except:
            equipos = []
        
        if proveedores:
            proveedores_options = {p['id']: f"{p['nombre']} - {p['contacto']}" for p in proveedores}
            
            proveedor_id = st.selectbox(
                "Seleccionar Proveedor", 
                options=list(proveedores_options.keys()),
                format_func=lambda x: proveedores_options[x],
                key="editar_proveedor_select"
            )
            
            if proveedor_id:
                proveedor = next((p for p in proveedores if p['id'] == proveedor_id), None)
                
                if proveedor:
                    with st.form("editar_proveedor_form"):
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            nombre = st.text_input("Nombre*", value=proveedor.get('nombre', ''))
                            contacto = st.text_input("Contacto*", value=proveedor.get('contacto', ''))
                            telefono = st.text_input("Teléfono", value=proveedor.get('telefono', ''))
                        
                        with col2:
                            email = st.text_input("Email", value=proveedor.get('email', ''))
                            direccion = st.text_area("Dirección", value=proveedor.get('direccion', ''), height=100)
                        
                        # Mostrar equipos asociados
                        if equipos:
                            equipos_asociados = [e for e in equipos if e.get('proveedor_id') == proveedor_id]
                            st.info(f"📦 **Equipos asociados:** {len(equipos_asociados)}")
                        
                        submitted = st.form_submit_button("💾 Actualizar Proveedor")
                        
                        # ✅ TODO DENTRO DEL FORM - NO HAY BUCLE
                        if submitted:
                            if nombre and contacto:
                                data = {
                                    "nombre": nombre,
                                    "contacto": contacto,
                                    "telefono": telefono,
                                    "email": email,
                                    "direccion": direccion
                                }
                                
                                try:
                                    response = requests.put(
                                        f"{API_BASE_URL}/api/v1/proveedores/{proveedor_id}", 
                                        json=data,
                                        timeout=10
                                    )
                                    
                                    if response.status_code == 200:
                                        # ✅ MENSAJE INSTANTÁNEO - SIN st.rerun()
                                        st.success("✅ Proveedor actualizado correctamente")
                                    else:
                                        error_msg = response.json().get('detail', 'Error desconocido')
                                        st.error(f"❌ Error: {error_msg}")
                                except Exception as e:
                                    st.error(f"❌ Error de conexión: {str(e)}")
                            else:
                                st.warning("⚠️ Los campos marcados con * son obligatorios")
                else:
                    st.warning("Proveedor no encontrado")
        else:
            st.info("No hay proveedores registrados para editar")
