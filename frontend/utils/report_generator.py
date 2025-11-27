import pandas as pd
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from datetime import datetime
import os
import io

def generate_pdf_report(df, title="Reporte", include_charts=False):
    """Genera un reporte PDF del inventario de equipos - MEJORADO"""
    try:
        filename = f"reporte_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        doc = SimpleDocTemplate(filename, pagesize=A4, topMargin=0.5*inch)
        
        styles = getSampleStyleSheet()
        story = []
        
        # Título principal
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Title'],
            fontSize=18,
            spaceAfter=20,
            alignment=1,  # Centrado
            textColor=colors.HexColor('#2C3E50')
        )
        title_text = Paragraph(f"<b>{title}</b>", title_style)
        story.append(title_text)
        
        # Información de la organización
        org_style = ParagraphStyle(
            'OrgStyle',
            parent=styles['Normal'],
            fontSize=10,
            alignment=1,
            textColor=colors.HexColor('#7F8C8D')
        )
        org_text = Paragraph("Universidad Pública - Departamento de TI", org_style)
        story.append(org_text)
        
        # Fecha de generación
        date_style = ParagraphStyle(
            'CustomNormal',
            parent=styles['Normal'],
            fontSize=9,
            alignment=1
        )
        date_text = Paragraph(f"Generado el: {datetime.now().strftime('%d/%m/%Y a las %H:%M')}", date_style)
        story.append(date_text)
        story.append(Spacer(1, 25))
        
        # Estadísticas resumen
        if not df.empty:
            stats_style = ParagraphStyle(
                'StatsStyle',
                parent=styles['Normal'],
                fontSize=10,
                backColor=colors.HexColor('#F8F9FA'),
                borderPadding=10,
                spaceAfter=15
            )
            
            stats_text = f"""
            <b>RESUMEN ESTADÍSTICO</b><br/>
            • Total de registros: <b>{len(df):,}</b><br/>
            """
            
            # Agregar estadísticas específicas según el tipo de datos
            if 'estado' in df.columns:
                estados = df['estado'].value_counts()
                stats_text += "• <b>Distribución por Estado:</b><br/>"
                for estado, count in estados.items():
                    stats_text += f"&nbsp;&nbsp;{estado.title()}: {count}<br/>"
            
            if 'tipo' in df.columns:
                tipos = df['tipo'].value_counts().head(5)
                stats_text += "• <b>Top 5 Tipos:</b><br/>"
                for tipo, count in tipos.items():
                    stats_text += f"&nbsp;&nbsp;{tipo}: {count}<br/>"
            
            if 'costo' in df.columns:
                costo_total = df['costo'].sum()
                stats_text += f"• <b>Costo Total:</b> ${costo_total:,.2f}<br/>"
            
            stats = Paragraph(stats_text, stats_style)
            story.append(stats)
            story.append(Spacer(1, 20))
        
        # Preparar datos para la tabla
        if not df.empty:
            # Seleccionar columnas más relevantes según el tipo de datos
            if 'numero_serie' in df.columns:  # Es un reporte de equipos
                display_columns = ['id', 'numero_serie', 'tipo', 'marca', 'modelo', 'estado', 'ubicacion_actual']
            elif 'equipo_id' in df.columns:  # Es un reporte de mantenimientos
                display_columns = ['id', 'equipo_id', 'tipo', 'fecha_programada', 'completado', 'costo']
            elif 'nombre' in df.columns:  # Es un reporte de proveedores
                display_columns = ['id', 'nombre', 'contacto', 'telefono', 'email']
            else:
                display_columns = df.columns.tolist()[:6]  # Primeras 6 columnas
            
            columns_to_show = [col for col in display_columns if col in df.columns]
            
            # Limitar a 8 columnas máximo para mejor visualización
            columns_to_show = columns_to_show[:8]
            
            # Preparar datos de la tabla
            data = [[col.upper().replace('_', ' ') for col in columns_to_show]]  # Encabezados en mayúsculas
            
            for _, row in df.iterrows():
                row_data = []
                for col in columns_to_show:
                    value = row[col]
                    if pd.isna(value):
                        row_data.append('')
                    elif isinstance(value, bool):
                        row_data.append('Sí' if value else 'No')
                    elif col == 'costo' and isinstance(value, (int, float)):
                        row_data.append(f"${value:,.2f}")
                    elif col in ['fecha_compra', 'fecha_programada'] and isinstance(value, str):
                        # Formatear fecha
                        try:
                            fecha = datetime.strptime(value, '%Y-%m-%d')
                            row_data.append(fecha.strftime('%d/%m/%Y'))
                        except:
                            row_data.append(str(value))
                    else:
                        # Truncar texto largo
                        text = str(value)
                        if len(text) > 30:
                            text = text[:27] + '...'
                        row_data.append(text)
                data.append(row_data)
            
            # Crear tabla con estilo mejorado
            table = Table(data, repeatRows=1)
            table.setStyle(TableStyle([
                # Encabezados
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2E86AB')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 9),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
                ('TOPPADDING', (0, 0), (-1, 0), 8),
                
                # Filas de datos
                ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#FFFFFF')),
                ('TEXTCOLOR', (0, 1), (-1, -1), colors.HexColor('#2C3E50')),
                ('ALIGN', (0, 1), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
                ('TOPPADDING', (0, 1), (-1, -1), 4),
                
                # Grid y bordes
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#DEE2E6')),
                ('LINEBELOW', (0, 0), (-1, 0), 1, colors.HexColor('#1A5276')),
                
                # Alternar colores de filas
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F8F9FA')])
            ]))
            
            story.append(table)
            
            # Nota al pie
            if len(df) > 50:
                note_style = ParagraphStyle(
                    'NoteStyle',
                    parent=styles['Normal'],
                    fontSize=7,
                    textColor=colors.HexColor('#7F8C8D'),
                    alignment=1
                )
                note_text = Paragraph(f"<i>Mostrando {len(df)} registros. Para ver el dataset completo exporte a Excel.</i>", note_style)
                story.append(Spacer(1, 10))
                story.append(note_text)
        
        else:
            # Mensaje cuando no hay datos
            empty_style = ParagraphStyle(
                'EmptyStyle',
                parent=styles['Normal'],
                fontSize=12,
                textColor=colors.HexColor('#7F8C8D'),
                alignment=1
            )
            empty_text = Paragraph("No hay datos disponibles para mostrar en el reporte.", empty_style)
            story.append(empty_text)
        
        # Pie de página
        story.append(Spacer(1, 20))
        footer_style = ParagraphStyle(
            'FooterStyle',
            parent=styles['Normal'],
            fontSize=7,
            textColor=colors.HexColor('#95A5A6'),
            alignment=1
        )
        footer_text = Paragraph(
            f"Sistema de Gestión de TI - Página 1 - Generado automáticamente", 
            footer_style
        )
        story.append(footer_text)
        
        doc.build(story)
        return filename
        
    except Exception as e:
        # Crear un PDF de error si falla la generación
        error_filename = f"error_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        c = canvas.Canvas(error_filename, pagesize=A4)
        c.drawString(100, 750, f"Error generando reporte: {str(e)}")
        c.save()
        return error_filename

def generate_excel_report(df_equipos, df_mantenimientos=None, df_proveedores=None):
    """Genera un reporte Excel completo - MEJORADO"""
    try:
        filename = f"reporte_completo_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            # Hoja de equipos
            if not df_equipos.empty:
                # Formatear columnas de fecha si existen
                if 'fecha_compra' in df_equipos.columns:
                    df_equipos['fecha_compra'] = pd.to_datetime(df_equipos['fecha_compra']).dt.strftime('%d/%m/%Y')
                
                df_equipos.to_excel(writer, sheet_name='Equipos', index=False)
                
                # Autoajustar columnas
                worksheet = writer.sheets['Equipos']
                for column in worksheet.columns:
                    max_length = 0
                    column_letter = column[0].column_letter
                    for cell in column:
                        try:
                            if len(str(cell.value)) > max_length:
                                max_length = len(str(cell.value))
                        except:
                            pass
                    adjusted_width = min(max_length + 2, 50)
                    worksheet.column_dimensions[column_letter].width = adjusted_width
            
            # Hoja de mantenimientos
            if df_mantenimientos is not None and not df_mantenimientos.empty:
                # Formatear columnas de fecha si existen
                if 'fecha_programada' in df_mantenimientos.columns:
                    df_mantenimientos['fecha_programada'] = pd.to_datetime(df_mantenimientos['fecha_programada']).dt.strftime('%d/%m/%Y')
                if 'fecha_completado' in df_mantenimientos.columns:
                    df_mantenimientos['fecha_completado'] = pd.to_datetime(df_mantenimientos['fecha_completado']).dt.strftime('%d/%m/%Y %H:%M')
                
                # Formatear columna de costo
                if 'costo' in df_mantenimientos.columns:
                    df_mantenimientos['costo'] = df_mantenimientos['costo'].apply(lambda x: f"${x:,.2f}" if pd.notna(x) else "$0.00")
                
                df_mantenimientos.to_excel(writer, sheet_name='Mantenimientos', index=False)
                
                # Autoajustar columnas
                worksheet = writer.sheets['Mantenimientos']
                for column in worksheet.columns:
                    max_length = 0
                    column_letter = column[0].column_letter
                    for cell in column:
                        try:
                            if len(str(cell.value)) > max_length:
                                max_length = len(str(cell.value))
                        except:
                            pass
                    adjusted_width = min(max_length + 2, 50)
                    worksheet.column_dimensions[column_letter].width = adjusted_width
            
            # Hoja de proveedores
            if df_proveedores is not None and not df_proveedores.empty:
                df_proveedores.to_excel(writer, sheet_name='Proveedores', index=False)
                
                # Autoajustar columnas
                worksheet = writer.sheets['Proveedores']
                for column in worksheet.columns:
                    max_length = 0
                    column_letter = column[0].column_letter
                    for cell in column:
                        try:
                            if len(str(cell.value)) > max_length:
                                max_length = len(str(cell.value))
                        except:
                            pass
                    adjusted_width = min(max_length + 2, 50)
                    worksheet.column_dimensions[column_letter].width = adjusted_width
            
            # Hoja de resumen ejecutivo
            summary_data = []
            summary_data.append(['REPORTE EJECUTIVO - SISTEMA DE GESTIÓN DE TI', ''])
            summary_data.append(['Universidad Pública', ''])
            summary_data.append([f'Generado el: {datetime.now().strftime("%d/%m/%Y a las %H:%M")}', ''])
            summary_data.append(['', ''])
            
            # Resumen de equipos
            if not df_equipos.empty:
                summary_data.append(['INVENTARIO DE EQUIPOS', ''])
                summary_data.append(['Total de equipos registrados', len(df_equipos)])
                
                if 'estado' in df_equipos.columns:
                    estados = df_equipos['estado'].value_counts()
                    for estado, count in estados.items():
                        summary_data.append([f'  - Equipos {estado}', count])
                
                if 'tipo' in df_equipos.columns:
                    tipos = df_equipos['tipo'].value_counts().head(5)
                    summary_data.append(['Top 5 tipos de equipos', ''])
                    for tipo, count in tipos.items():
                        summary_data.append([f'  - {tipo}', count])
                
                summary_data.append(['', ''])
            
            # Resumen de mantenimientos
            if df_mantenimientos is not None and not df_mantenimientos.empty:
                summary_data.append(['MANTENIMIENTOS', ''])
                summary_data.append(['Total de mantenimientos', len(df_mantenimientos)])
                
                mantenimientos_pendientes = len(df_mantenimientos[df_mantenimientos['completado'] == False])
                summary_data.append(['Mantenimientos pendientes', mantenimientos_pendientes])
                
                if 'costo' in df_mantenimientos.columns:
                    costo_total = df_mantenimientos['costo'].sum()
                    summary_data.append(['Costo total de mantenimientos', f"${costo_total:,.2f}"])
                
                if 'tipo' in df_mantenimientos.columns:
                    tipos_mant = df_mantenimientos['tipo'].value_counts()
                    summary_data.append(['Distribución por tipo', ''])
                    for tipo, count in tipos_mant.items():
                        summary_data.append([f'  - {tipo}', count])
                
                summary_data.append(['', ''])
            
            # Resumen de proveedores
            if df_proveedores is not None and not df_proveedores.empty:
                summary_data.append(['PROVEEDORES', ''])
                summary_data.append(['Total de proveedores', len(df_proveedores)])
            
            # Crear DataFrame del resumen y guardar
            if summary_data:
                df_summary = pd.DataFrame(summary_data, columns=['Métrica', 'Valor'])
                df_summary.to_excel(writer, sheet_name='Resumen Ejecutivo', index=False)
                
                # Autoajustar columnas
                worksheet = writer.sheets['Resumen Ejecutivo']
                for column in worksheet.columns:
                    max_length = 0
                    column_letter = column[0].column_letter
                    for cell in column:
                        try:
                            if len(str(cell.value)) > max_length:
                                max_length = len(str(cell.value))
                        except:
                            pass
                    adjusted_width = min(max_length + 2, 50)
                    worksheet.column_dimensions[column_letter].width = adjusted_width
        
        return filename
        
    except Exception as e:
        # Crear un Excel básico con error si falla
        error_filename = f"error_excel_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        error_df = pd.DataFrame({'Error': [f'Error generando reporte: {str(e)}']})
        error_df.to_excel(error_filename, index=False)
        return error_filename

def generate_equipment_age_report(df_equipos):
    """Genera un reporte especializado de antigüedad de equipos"""
    if df_equipos.empty or 'fecha_compra' not in df_equipos.columns:
        return None
    
    try:
        # Calcular antigüedad
        df_equipos['fecha_compra_dt'] = pd.to_datetime(df_equipos['fecha_compra'])
        df_equipos['antiguedad_años'] = (datetime.now() - df_equipos['fecha_compra_dt']).dt.days / 365.25
        
        # Crear rangos de antigüedad
        bins = [0, 1, 3, 5, 7, 10, 100]
        labels = ['<1 año', '1-3 años', '3-5 años', '5-7 años', '7-10 años', '>10 años']
        df_equipos['rango_antiguedad'] = pd.cut(df_equipos['antiguedad_años'], bins=bins, labels=labels, right=False)
        
        # Generar reporte
        report_title = "Reporte de Antigüedad de Equipos"
        return generate_pdf_report(df_equipos[['numero_serie', 'tipo', 'marca', 'modelo', 'fecha_compra', 'antiguedad_años', 'rango_antiguedad']], 
                                 report_title)
    
    except Exception as e:
        return None