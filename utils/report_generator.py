import pandas as pd
import numpy as np
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.graphics.shapes import Drawing
from reportlab.graphics.charts.linecharts import HorizontalLineChart
from reportlab.graphics.charts.barcharts import VerticalBarChart
import io
import streamlit as st
from datetime import datetime

class ReportGenerator:
    """
    Clase para generar reportes profesionales en PDF y CSV
    del análisis energético industrial
    """
    
    def __init__(self):
        """Inicializar el generador de reportes"""
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Configurar estilos personalizados para el reporte"""
        # Estilo para título principal
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Title'],
            fontSize=18,
            textColor=colors.HexColor('#1f77b4'),
            spaceAfter=20,
            alignment=1  # Centrado
        ))
        
        # Estilo para subtítulos
        self.styles.add(ParagraphStyle(
            name='CustomHeading',
            parent=self.styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#2f2f2f'),
            spaceBefore=15,
            spaceAfter=10
        ))
        
        # Estilo para texto destacado
        self.styles.add(ParagraphStyle(
            name='Highlight',
            parent=self.styles['Normal'],
            fontSize=11,
            textColor=colors.HexColor('#d62728'),
            fontName='Helvetica-Bold'
        ))
    
    def generate_csv_report(self, df: pd.DataFrame, peaks_data: pd.DataFrame, 
                           analysis_results: dict) -> io.StringIO:
        """
        Generar reporte en formato CSV con todos los datos del análisis
        
        Args:
            df: DataFrame con datos originales
            peaks_data: DataFrame con picos detectados
            analysis_results: Diccionario con resultados del análisis
            
        Returns:
            StringIO object con contenido CSV
        """
        
        output = io.StringIO()
        
        # Escribir encabezado del reporte
        output.write("REPORTE DE ANÁLISIS ENERGÉTICO INDUSTRIAL\n")
        output.write("Proyecto Final Métodos Numéricos - Universidad Central\n")
        output.write(f"Fecha de generación: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        output.write("="*50 + "\n\n")
        
        # Sección 1: Resumen ejecutivo
        output.write("RESUMEN EJECUTIVO\n")
        output.write("-"*20 + "\n")
        
        # Métricas principales
        total_energy_trapezoid = analysis_results.get('trapezoid_result', 0)
        total_energy_simpson = analysis_results.get('simpson_result', 0)
        num_peaks = len(peaks_data)
        avg_consumption = df['consumo'].mean()
        max_consumption = df['consumo'].max()
        
        output.write(f"Consumo Total (Trapecio):,{total_energy_trapezoid:.2f} kWh\n")
        output.write(f"Consumo Total (Simpson):,{total_energy_simpson:.2f} kWh\n")
        output.write(f"Consumo Promedio:,{avg_consumption:.2f} kW\n")
        output.write(f"Consumo Máximo:,{max_consumption:.2f} kW\n")
        output.write(f"Número de Picos Detectados:,{num_peaks}\n")
        output.write(f"Puntos de Datos Analizados:,{len(df)}\n")
        output.write("\n")
        
        # Sección 2: Datos originales
        output.write("DATOS ORIGINALES DE CONSUMO\n")
        output.write("-"*30 + "\n")
        output.write("Tiempo (h),Consumo (kW)\n")
        
        for _, row in df.iterrows():
            output.write(f"{row['tiempo']:.3f},{row['consumo']:.3f}\n")
        
        output.write("\n")
        
        # Sección 3: Picos detectados
        if len(peaks_data) > 0:
            output.write("PICOS DE CONSUMO DETECTADOS\n")
            output.write("-"*30 + "\n")
            output.write("Tiempo (h),Consumo (kW),Prominencia,Índice\n")
            
            for _, peak in peaks_data.iterrows():
                output.write(f"{peak['tiempo']:.3f},{peak['consumo']:.3f},"
                           f"{peak.get('prominencia', 0):.3f},{peak.get('indice', 0)}\n")
            output.write("\n")
        
        # Sección 4: Análisis estadístico
        output.write("ANÁLISIS ESTADÍSTICO\n")
        output.write("-"*20 + "\n")
        
        stats = df['consumo'].describe()
        for stat_name, stat_value in stats.items():
            output.write(f"{stat_name}:,{stat_value:.3f}\n")
        
        output.write("\n")
        
        # Sección 5: Resultados de integración
        output.write("RESULTADOS DE INTEGRACIÓN NUMÉRICA\n")
        output.write("-"*35 + "\n")
        output.write("Método,Resultado (kWh),Error Estimado (%)\n")
        
        if total_energy_trapezoid > 0:
            output.write(f"Trapecio,{total_energy_trapezoid:.4f},N/A\n")
        
        if total_energy_simpson > 0:
            output.write(f"Simpson,{total_energy_simpson:.4f},N/A\n")
            
            if total_energy_trapezoid > 0:
                error_pct = abs(total_energy_simpson - total_energy_trapezoid) / total_energy_trapezoid * 100
                output.write(f"Diferencia entre métodos:,{error_pct:.3f}%\n")
        
        output.write("\n")
        
        # Resetear posición del StringIO
        output.seek(0)
        return output
    
    def generate_pdf_report(self, df: pd.DataFrame, peaks_data: pd.DataFrame,
                           analysis_results: dict, optimization_results: dict = None) -> io.BytesIO:
        """
        Generar reporte profesional en formato PDF
        
        Args:
            df: DataFrame con datos originales
            peaks_data: DataFrame con picos detectados
            analysis_results: Diccionario con resultados del análisis
            optimization_results: Diccionario con resultados de optimización
            
        Returns:
            BytesIO object con contenido PDF
        """
        
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        story = []
        
        # Página 1: Portada y resumen ejecutivo
        self._add_cover_page(story, df, analysis_results)
        
        # Página 2: Análisis detallado
        story.append(PageBreak())
        self._add_detailed_analysis(story, df, peaks_data, analysis_results)
        
        # Página 3: Resultados de integración
        story.append(PageBreak())
        self._add_integration_results(story, analysis_results)
        
        # Página 4: Optimización (si disponible)
        if optimization_results:
            story.append(PageBreak())
            self._add_optimization_results(story, optimization_results)
        
        # Página 5: Conclusiones y recomendaciones
        story.append(PageBreak())
        self._add_conclusions(story, df, peaks_data, analysis_results)
        
        # Construir el documento
        doc.build(story)
        buffer.seek(0)
        return buffer
    
    def _add_cover_page(self, story, df: pd.DataFrame, analysis_results: dict):
        """Agregar página de portada al reporte"""
        
        # Título principal
        title = Paragraph(
            "REPORTE DE ANÁLISIS ENERGÉTICO INDUSTRIAL",
            self.styles['CustomTitle']
        )
        story.append(title)
        story.append(Spacer(1, 0.3*inch))
        
        # Subtítulo
        subtitle = Paragraph(
            "Proyecto Final Métodos Numéricos - Universidad Central",
            self.styles['CustomHeading']
        )
        story.append(subtitle)
        story.append(Spacer(1, 0.5*inch))
        
        # Información del proyecto
        info_data = [
            ['Fecha de Análisis:', datetime.now().strftime('%d de %B de %Y')],
            ['Período Analizado:', f"{df['tiempo'].min():.1f} - {df['tiempo'].max():.1f} horas"],
            ['Puntos de Datos:', f"{len(df):,}"],
            ['Duración Total:', f"{df['tiempo'].max() - df['tiempo'].min():.1f} horas"],
            ['Método de Integración:', "Trapecio y Simpson"]
        ]
        
        info_table = Table(info_data, colWidths=[2*inch, 3*inch])
        info_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f0f2f6')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        
        story.append(info_table)
        story.append(Spacer(1, 0.5*inch))
        
        # Resumen ejecutivo
        executive_summary = Paragraph(
            "<b>RESUMEN EJECUTIVO</b>",
            self.styles['CustomHeading']
        )
        story.append(executive_summary)
        
        # Métricas principales
        trapezoid_result = analysis_results.get('trapezoid_result', 0)
        simpson_result = analysis_results.get('simpson_result', 0)
        
        summary_text = f"""
        <para>
        Este reporte presenta un análisis comprehensivo del consumo energético industrial 
        utilizando métodos de integración numérica avanzados. Los principales hallazgos incluyen:
        </para>
        <para>
        • <b>Consumo Total (Trapecio):</b> {trapezoid_result:.2f} kWh<br/>
        • <b>Consumo Total (Simpson):</b> {simpson_result:.2f} kWh<br/>
        • <b>Consumo Promedio:</b> {df['consumo'].mean():.2f} kW<br/>
        • <b>Consumo Máximo:</b> {df['consumo'].max():.2f} kW<br/>
        • <b>Desviación Estándar:</b> {df['consumo'].std():.2f} kW
        </para>
        """
        
        summary_para = Paragraph(summary_text, self.styles['Normal'])
        story.append(summary_para)
    
    def _add_detailed_analysis(self, story, df: pd.DataFrame, peaks_data: pd.DataFrame, analysis_results: dict):
        """Agregar análisis detallado al reporte"""
        
        title = Paragraph("ANÁLISIS DETALLADO DE CONSUMO", self.styles['CustomHeading'])
        story.append(title)
        
        # Estadísticas descriptivas
        stats = df['consumo'].describe()
        
        stats_data = [['Estadística', 'Valor (kW)']]
        for stat_name, stat_value in stats.items():
            stats_data.append([stat_name.title(), f"{stat_value:.3f}"])
        
        stats_table = Table(stats_data, colWidths=[2*inch, 1.5*inch])
        stats_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1f77b4')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        
        story.append(stats_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Análisis de picos
        peaks_title = Paragraph("ANÁLISIS DE PICOS DE CONSUMO", self.styles['CustomHeading'])
        story.append(peaks_title)
        
        if len(peaks_data) > 0:
            peaks_text = f"""
            <para>
            Se detectaron <b>{len(peaks_data)} picos</b> significativos de consumo energético.
            El pico más alto alcanzó <b>{peaks_data['consumo'].max():.2f} kW</b> en el tiempo 
            <b>{peaks_data.loc[peaks_data['consumo'].idxmax(), 'tiempo']:.2f} horas</b>.
            </para>
            <para>
            Los picos representan oportunidades de optimización energética que podrían resultar
            en ahorros significativos mediante la implementación de estrategias de gestión de demanda.
            </para>
            """
            
            # Tabla de top 5 picos
            top_peaks = peaks_data.head(5)
            peaks_table_data = [['Ranking', 'Tiempo (h)', 'Consumo (kW)', 'Prominencia']]
            
            for i, (_, peak) in enumerate(top_peaks.iterrows()):
                peaks_table_data.append([
                    f"#{i+1}",
                    f"{peak['tiempo']:.2f}",
                    f"{peak['consumo']:.2f}",
                    f"{peak.get('prominencia', 0):.3f}"
                ])
            
            peaks_table = Table(peaks_table_data, colWidths=[0.8*inch, 1.2*inch, 1.2*inch, 1.2*inch])
            peaks_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#d62728')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ]))
            
            story.append(Paragraph(peaks_text, self.styles['Normal']))
            story.append(Spacer(1, 0.2*inch))
            story.append(peaks_table)
            
        else:
            no_peaks_text = """
            <para>
            No se detectaron picos significativos de consumo en el período analizado,
            lo que sugiere un consumo energético relativamente estable.
            </para>
            """
            story.append(Paragraph(no_peaks_text, self.styles['Normal']))
    
    def _add_integration_results(self, story, analysis_results: dict):
        """Agregar resultados de integración numérica"""
        
        title = Paragraph("RESULTADOS DE INTEGRACIÓN NUMÉRICA", self.styles['CustomHeading'])
        story.append(title)
        
        # Explicación teórica
        theory_text = """
        <para>
        <b>Métodos de Integración Implementados:</b>
        </para>
        <para>
        <b>1. Regla del Trapecio:</b> Aproxima la integral dividiendo el área bajo la curva 
        en trapecios. Es un método de primer orden con error O(h²).
        </para>
        <para>
        <b>2. Regla de Simpson:</b> Utiliza aproximaciones parabólicas para mayor precisión.
        Es un método de tercer orden con error O(h⁴).
        </para>
        """
        
        story.append(Paragraph(theory_text, self.styles['Normal']))
        story.append(Spacer(1, 0.2*inch))
        
        # Resultados
        trapezoid_result = analysis_results.get('trapezoid_result', 0)
        simpson_result = analysis_results.get('simpson_result', 0)
        
        if trapezoid_result > 0 and simpson_result > 0:
            difference = abs(simpson_result - trapezoid_result)
            relative_error = (difference / trapezoid_result) * 100
            
            results_data = [
                ['Método', 'Resultado (kWh)', 'Error Relativo (%)'],
                ['Trapecio', f"{trapezoid_result:.4f}", 'Referencia'],
                ['Simpson', f"{simpson_result:.4f}", f"{relative_error:.3f}%"],
                ['Diferencia Absoluta', f"{difference:.4f}", '-']
            ]
            
            results_table = Table(results_data, colWidths=[1.5*inch, 1.5*inch, 1.5*inch])
            results_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2ca02c')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ]))
            
            story.append(results_table)
            
            # Interpretación
            if relative_error < 1:
                interpretation = "Excelente concordancia entre métodos"
                color = 'green'
            elif relative_error < 5:
                interpretation = "Buena concordancia entre métodos"
                color = 'orange'
            else:
                interpretation = "Diferencia significativa - revisar datos"
                color = 'red'
            
            interp_text = f"""
            <para>
            <b>Interpretación:</b> {interpretation} (Error relativo: {relative_error:.3f}%)
            </para>
            """
            
            story.append(Spacer(1, 0.2*inch))
            story.append(Paragraph(interp_text, self.styles['Normal']))
    
    def _add_optimization_results(self, story, optimization_results: dict):
        """Agregar resultados de optimización"""
        
        title = Paragraph("RESULTADOS DE OPTIMIZACIÓN ENERGÉTICA", self.styles['CustomHeading'])
        story.append(title)
        
        # Métricas de optimización
        savings_kwh = optimization_results.get('energia_ahorrada_kwh', 0)
        efficiency_improvement = optimization_results.get('mejora_eficiencia_pct', 0)
        peak_reduction = optimization_results.get('reduccion_picos_pct', 0)
        
        optimization_text = f"""
        <para>
        <b>Resultados de la Simulación de Optimización:</b>
        </para>
        <para>
        • <b>Ahorro Energético:</b> {savings_kwh:.2f} kWh<br/>
        • <b>Mejora de Eficiencia:</b> {efficiency_improvement:.1f}%<br/>
        • <b>Reducción de Picos:</b> {peak_reduction:.1f}%<br/>
        • <b>Factor de Mejora:</b> {optimization_results.get('factor_mejora', 1):.2f}x
        </para>
        """
        
        story.append(Paragraph(optimization_text, self.styles['Normal']))
    
    def _add_conclusions(self, story, df: pd.DataFrame, peaks_data: pd.DataFrame, analysis_results: dict):
        """Agregar conclusiones y recomendaciones"""
        
        title = Paragraph("CONCLUSIONES Y RECOMENDACIONES", self.styles['CustomHeading'])
        story.append(title)
        
        # Análisis de eficiencia
        factor_demanda = df['consumo'].mean() / df['consumo'].max()
        cv = df['consumo'].std() / df['consumo'].mean() * 100
        
        conclusions_text = f"""
        <para>
        <b>Análisis de Eficiencia Energética:</b>
        </para>
        <para>
        • <b>Factor de Demanda:</b> {factor_demanda:.3f} 
        {'(Excelente)' if factor_demanda > 0.8 else '(Bueno)' if factor_demanda > 0.6 else '(Mejorable)'}
        </para>
        <para>
        • <b>Coeficiente de Variación:</b> {cv:.1f}% 
        {'(Estable)' if cv < 20 else '(Moderadamente Variable)' if cv < 40 else '(Muy Variable)'}
        </para>
        <para>
        • <b>Picos Detectados:</b> {len(peaks_data)} 
        {'(Pocos)' if len(peaks_data) < 5 else '(Moderados)' if len(peaks_data) < 15 else '(Muchos)'}
        </para>
        """
        
        story.append(Paragraph(conclusions_text, self.styles['Normal']))
        
        # Recomendaciones
        recommendations_title = Paragraph("RECOMENDACIONES", self.styles['CustomHeading'])
        story.append(recommendations_title)
        
        recommendations = []
        
        if len(peaks_data) > 10:
            recommendations.append("Implementar sistema de gestión de demanda para reducir picos")
        
        if factor_demanda < 0.6:
            recommendations.append("Optimizar distribución de cargas para mejorar factor de demanda")
        
        if cv > 30:
            recommendations.append("Analizar causas de alta variabilidad en el consumo")
        
        recommendations.extend([
            "Monitoreo continuo del consumo energético",
            "Implementar sistemas de control automático",
            "Capacitación del personal en eficiencia energética",
            "Evaluación periódica de equipos y procesos"
        ])
        
        rec_text = "<para><b>Recomendaciones Específicas:</b></para>"
        for i, rec in enumerate(recommendations, 1):
            rec_text += f"<para>{i}. {rec}</para>"
        
        story.append(Paragraph(rec_text, self.styles['Normal']))
    
    def export_data_tables(self, df: pd.DataFrame, peaks_data: pd.DataFrame) -> dict:
        """
        Exportar tablas de datos para descarga
        
        Returns:
            Diccionario con DataFrames listos para exportar
        """
        
        # Preparar datos originales con estadísticas
        df_export = df.copy()
        df_export['energia_acumulada'] = np.cumsum(
            df_export['consumo'] * np.diff(df_export['tiempo'], prepend=0)
        )
        
        # Preparar estadísticas por intervalos
        df_export['intervalo_hora'] = np.floor(df_export['tiempo'])
        stats_hourly = df_export.groupby('intervalo_hora')['consumo'].agg([
            'mean', 'std', 'min', 'max', 'count'
        ]).reset_index()
        stats_hourly.columns = ['Hora', 'Promedio_kW', 'DesviacionEst_kW', 
                               'Minimo_kW', 'Maximo_kW', 'NumMediciones']
        
        # Preparar resumen de picos
        if len(peaks_data) > 0:
            peaks_export = peaks_data.copy()
            peaks_export['ranking'] = range(1, len(peaks_export) + 1)
            peaks_export = peaks_export[['ranking', 'tiempo', 'consumo', 'prominencia']]
            peaks_export.columns = ['Ranking', 'Tiempo_h', 'Consumo_kW', 'Prominencia']
        else:
            peaks_export = pd.DataFrame(columns=['Ranking', 'Tiempo_h', 'Consumo_kW', 'Prominencia'])
        
        return {
            'datos_completos': df_export,
            'estadisticas_horarias': stats_hourly,
            'picos_detectados': peaks_export
        }
