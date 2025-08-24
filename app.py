import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings
warnings.filterwarnings('ignore')

# Configuración de la página
st.set_page_config(
    page_title="Análisis Energético Industrial",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Importar utilidades personalizadas
from utils.data_processor import DataProcessor
from utils.numerical_methods import NumericalMethods
from utils.visualizations import Visualizations
from utils.report_generator import ReportGenerator

def main():
    """
    Función principal que controla la aplicación de análisis energético
    """
    
    # Título principal del proyecto
    st.title("⚡ Proyecto Final Métodos Numéricos - Universidad Central")
    st.markdown("### Análisis de Consumo Energético Industrial")
    
    # Descripción del proyecto
    st.markdown("""
    ---
    ## 📋 Descripción General del Proyecto
    
    Esta aplicación permite analizar el consumo energético de procesos industriales utilizando 
    métodos de integración numérica avanzados. Los ingenieros pueden:
    
    - **Cargar datos reales** de consumo energético desde archivos CSV
    - **Simular escenarios** con datos generados algorítmicamente  
    - **Calcular consumo total** usando métodos de Trapecio y Simpson
    - **Detectar picos** de consumo para optimización
    - **Generar reportes** profesionales en PDF y CSV
    
    ### 🔧 Métodos Numéricos Implementados
    - **Regla del Trapecio**: Aproximación lineal por segmentos
    - **Regla de Simpson**: Aproximación parabólica más precisa
    - **Detección de Picos**: Algoritmos de análisis de señales
    
    ### 💻 Frameworks y Tecnologías
    - **Streamlit**: Interfaz web interactiva
    - **NumPy/SciPy**: Cálculos numéricos de alta precisión
    - **Plotly**: Visualizaciones dinámicas profesionales
    - **Pandas**: Procesamiento eficiente de datos
    - **ReportLab**: Generación de reportes PDF
    """)
    
    # Navegación entre páginas
    st.markdown("""
    ---
    ## 📖 Navegación del Sistema
    
    Utiliza la barra lateral para navegar entre las diferentes secciones:
    
    1. **🏠 Inicio** - Análisis principal y carga de datos
    2. **📚 Teoría de Métodos** - Fundamentos teóricos de integración numérica
    3. **📊 Análisis de Datos** - Análisis estadístico avanzado
    4. **⚖️ Comparativas** - Comparación de métodos y escenarios
    5. **📄 Reportes** - Generación y exportación de informes
    """)
    
    # Barra lateral para configuración
    st.sidebar.header("🔧 Configuración de Análisis")
    
    # Instanciar procesador de datos
    data_processor = DataProcessor()
    
    # Sección de carga de datos
    st.sidebar.subheader("📁 Fuente de Datos")
    data_source = st.sidebar.radio(
        "Seleccionar origen:",
        ["Cargar archivo CSV", "Generar datos simulados"],
        help="Elige si cargar datos reales o generar datos de prueba"
    )
    
    # Variables para almacenar datos
    df = None
    
    if data_source == "Cargar archivo CSV":
        # Widget para subir archivo
        uploaded_file = st.sidebar.file_uploader(
            "Subir archivo CSV",
            type=['csv'],
            help="El archivo debe contener columnas 'tiempo' y 'consumo'"
        )
        
        if uploaded_file is not None:
            try:
                df = data_processor.load_csv_data(uploaded_file)
                st.sidebar.success(f"✅ Archivo cargado: {len(df)} registros")
                # Guardar en session_state para uso en otras páginas
                st.session_state['df'] = df
                st.session_state['data_loaded'] = True
            except Exception as e:
                st.sidebar.error(f"❌ Error al cargar archivo: {str(e)}")
    
    else:
        # Parámetros para simulación
        st.sidebar.subheader("⚙️ Parámetros de Simulación")
        
        num_points = st.sidebar.slider(
            "Número de puntos temporales",
            min_value=100,
            max_value=2000,
            value=500,
            step=50,
            help="Cantidad de mediciones a simular"
        )
        
        time_range = st.sidebar.slider(
            "Rango temporal (horas)",
            min_value=1,
            max_value=48,
            value=24,
            help="Duración total del período analizado"
        )
        
        base_consumption = st.sidebar.slider(
            "Consumo base (kW)",
            min_value=50,
            max_value=500,
            value=200,
            help="Nivel mínimo de consumo energético"
        )
        
        noise_level = st.sidebar.slider(
            "Nivel de ruido (%)",
            min_value=5,
            max_value=50,
            value=15,
            help="Variabilidad aleatoria en las mediciones"
        )
        
        # Botón para generar datos
        if st.sidebar.button("🎲 Generar Datos Simulados", type="primary"):
            df = data_processor.generate_simulated_data(
                num_points, time_range, base_consumption, noise_level
            )
            st.sidebar.success(f"✅ Datos generados: {len(df)} puntos")
            # Guardar en session_state para uso en otras páginas
            st.session_state['df'] = df
            st.session_state['data_loaded'] = True
    
    # Si tenemos datos, proceder con el análisis
    if df is not None and len(df) > 0:
        
        # Instanciar clases de análisis
        numerical_methods = NumericalMethods()
        visualizations = Visualizations()
        
        # Mostrar estadísticas básicas
        st.markdown("---")
        st.subheader("📊 Estadísticas Básicas de los Datos")
        
        # Crear métricas en columnas
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "🔋 Consumo Promedio",
                f"{df['consumo'].mean():.2f} kW",
                help="Promedio aritmético del consumo"
            )
        
        with col2:
            st.metric(
                "⚡ Consumo Máximo", 
                f"{df['consumo'].max():.2f} kW",
                help="Pico máximo de consumo registrado"
            )
        
        with col3:
            st.metric(
                "📉 Consumo Mínimo",
                f"{df['consumo'].min():.2f} kW", 
                help="Valor mínimo de consumo"
            )
        
        with col4:
            st.metric(
                "📏 Puntos de Datos",
                f"{len(df):,}",
                help="Cantidad total de mediciones"
            )
        
        # Gráfica 1: Vista general de los datos
        st.markdown("---")
        st.subheader("📈 Gráfica 1: Perfil de Consumo Energético General")
        
        fig1 = visualizations.create_consumption_profile(df)
        st.plotly_chart(fig1, use_container_width=True)
        
        # Parámetros de integración en barra lateral
        st.sidebar.markdown("---")
        st.sidebar.subheader("🧮 Parámetros de Integración")
        
        integration_method = st.sidebar.selectbox(
            "Método de integración:",
            ["Ambos métodos", "Solo Trapecio", "Solo Simpson"],
            help="Seleccionar algoritmo de integración numérica"
        )
        
        # Botón para ejecutar cálculos
        if st.sidebar.button("🚀 Ejecutar Análisis Completo", type="primary"):
            
            # Calcular integraciones
            with st.spinner("Calculando integraciones numéricas..."):
                
                trapezoid_result = None
                simpson_result = None
                
                try:
                    if integration_method in ["Ambos métodos", "Solo Trapecio"]:
                        trapezoid_result = numerical_methods.trapezoidal_integration(
                            np.array(df['tiempo']), np.array(df['consumo'])
                        )
                except Exception as e:
                    st.error(f"Error en método Trapecio: {e}")
                
                try:
                    if integration_method in ["Ambos métodos", "Solo Simpson"]:
                        simpson_result = numerical_methods.simpson_integration(
                            np.array(df['tiempo']), np.array(df['consumo'])
                        )
                except Exception as e:
                    st.error(f"Error en método Simpson: {e}")
            
            # Detectar picos de consumo
            with st.spinner("Detectando picos de consumo..."):
                peaks_data = numerical_methods.detect_consumption_peaks(df)
            
            # Guardar resultados en session_state
            st.session_state['analysis_results'] = {
                'trapezoid_result': trapezoid_result,
                'simpson_result': simpson_result,
                'peaks_data': peaks_data,
                'integration_method': integration_method
            }
            
            # Mostrar resultados de integración
            st.markdown("---")
            st.subheader("🔬 Resultados de Integración Numérica")
            
            col1, col2 = st.columns(2)
            
            if integration_method in ["Ambos métodos", "Solo Trapecio"] and trapezoid_result is not None:
                with col1:
                    st.info("📐 **Método del Trapecio**")
                    st.metric(
                        "Consumo Total Integrado",
                        f"{trapezoid_result:.2f} kWh",
                        help="Integral calculada por regla del trapecio"
                    )
            
            if integration_method in ["Ambos métodos", "Solo Simpson"] and simpson_result is not None:
                with col2:
                    st.info("📊 **Método de Simpson**")
                    st.metric(
                        "Consumo Total Integrado", 
                        f"{simpson_result:.2f} kWh",
                        help="Integral calculada por regla de Simpson"
                    )
            
            # Comparación de métodos si ambos están calculados
            if integration_method == "Ambos métodos" and trapezoid_result is not None and simpson_result is not None:
                difference = abs(simpson_result - trapezoid_result)
                percentage_diff = (difference / trapezoid_result) * 100 if trapezoid_result != 0 else 0
                
                st.markdown("### 🔍 Comparación de Métodos")
                st.write(f"**Diferencia absoluta:** {difference:.4f} kWh")
                st.write(f"**Diferencia porcentual:** {percentage_diff:.3f}%")
                
                if percentage_diff < 1:
                    st.success("✅ Los métodos muestran excelente concordancia")
                elif percentage_diff < 5:
                    st.warning("⚠️ Diferencia moderada entre métodos")
                else:
                    st.error("❌ Diferencia significativa - revisar datos")
            
            # Gráfica 2: Comparación visual de métodos
            st.markdown("---")
            st.subheader("📈 Gráfica 2: Comparación Visual de Métodos de Integración")
            
            fig2 = visualizations.create_integration_comparison(
                df, trapezoid_result, simpson_result
            )
            st.plotly_chart(fig2, use_container_width=True)
            
            # Análisis de picos
            st.markdown("---")
            st.subheader("🎯 Análisis de Picos de Consumo")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric(
                    "🔺 Número de Picos",
                    len(peaks_data),
                    help="Cantidad total de picos detectados"
                )
            
            with col2:
                if len(peaks_data) > 0:
                    avg_peak = peaks_data['consumo'].mean()
                    st.metric(
                        "📊 Promedio de Picos",
                        f"{avg_peak:.2f} kW",
                        help="Valor promedio de los picos"
                    )
                
            with col3:
                if len(peaks_data) > 0:
                    max_peak = peaks_data['consumo'].max()
                    st.metric(
                        "⚡ Pico Máximo",
                        f"{max_peak:.2f} kW",
                        help="Mayor pico de consumo detectado"
                    )
            
            # Gráfica 3: Detección de picos
            st.markdown("---")
            st.subheader("📈 Gráfica 3: Detección Automática de Picos")
            
            fig3 = visualizations.create_peak_detection_plot(df, peaks_data)
            st.plotly_chart(fig3, use_container_width=True)
            
            # Gráfica 4: Distribución de consumo
            st.markdown("---") 
            st.subheader("📈 Gráfica 4: Distribución Estadística del Consumo")
            
            fig4 = visualizations.create_consumption_distribution(df)
            st.plotly_chart(fig4, use_container_width=True)
            
            # Gráfica 5: Análisis temporal por horas
            st.markdown("---")
            st.subheader("📈 Gráfica 5: Patrón de Consumo por Horas del Día")
            
            fig5 = visualizations.create_hourly_consumption_pattern(df)
            st.plotly_chart(fig5, use_container_width=True)
            
            # Mostrar información adicional en expander
            with st.expander("🔍 Ver Detalles de Picos Detectados"):
                if len(peaks_data) > 0:
                    st.dataframe(
                        peaks_data.round(2),
                        use_container_width=True,
                        hide_index=True
                    )
                else:
                    st.info("No se detectaron picos significativos en los datos")
            
            # Simulación de optimización
            st.markdown("---")
            st.subheader("🎛️ Simulación de Optimización Energética")
            
            optimization_percentage = st.slider(
                "Porcentaje de reducción en picos (%)",
                min_value=5,
                max_value=50,
                value=20,
                help="Simula la reducción de consumo en picos detectados"
            )
            
            # Aplicar optimización
            optimized_df = data_processor.apply_optimization(df, peaks_data, optimization_percentage)
            
            # Calcular nuevo consumo total
            optimized_trapezoid = None
            optimized_simpson = None
            
            try:
                if integration_method in ["Ambos métodos", "Solo Trapecio"]:
                    optimized_trapezoid = numerical_methods.trapezoidal_integration(
                        np.array(optimized_df['tiempo']), np.array(optimized_df['consumo'])
                    )
            except Exception as e:
                st.error(f"Error en optimización Trapecio: {e}")
            
            try:
                if integration_method in ["Ambos métodos", "Solo Simpson"]:
                    optimized_simpson = numerical_methods.simpson_integration(
                        np.array(optimized_df['tiempo']), np.array(optimized_df['consumo'])
                    )
            except Exception as e:
                st.error(f"Error en optimización Simpson: {e}")
            
            # Guardar datos optimizados en session_state
            st.session_state['optimized_df'] = optimized_df
            st.session_state['optimization_results'] = {
                'optimized_trapezoid': optimized_trapezoid,
                'optimized_simpson': optimized_simpson,
                'optimization_percentage': optimization_percentage
            }
            
            # Gráfica 6: Comparación antes/después optimización
            st.markdown("---")
            st.subheader("📈 Gráfica 6: Comparación Antes/Después de Optimización")
            
            fig6 = visualizations.create_optimization_comparison(df, optimized_df)
            st.plotly_chart(fig6, use_container_width=True)
            
            # Métricas de ahorro
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if trapezoid_result is not None and optimized_trapezoid is not None:
                    saving = trapezoid_result - optimized_trapezoid
                    percentage = (saving/trapezoid_result)*100 if trapezoid_result != 0 else 0
                    st.metric(
                        "💰 Ahorro Energético",
                        f"{saving:.2f} kWh",
                        delta=f"-{percentage:.1f}%",
                        help="Reducción total de consumo"
                    )
            
            with col2:
                if len(peaks_data) > 0:
                    reduced_peaks = len(peaks_data) * (optimization_percentage / 100)
                    st.metric(
                        "🎯 Picos Optimizados",
                        f"{reduced_peaks:.0f}",
                        help="Número de picos reducidos"
                    )
            
            with col3:
                avg_reduction = optimized_df['consumo'].mean() - df['consumo'].mean()
                st.metric(
                    "📊 Reducción Promedio",
                    f"{abs(avg_reduction):.2f} kW",
                    delta=f"{(avg_reduction/df['consumo'].mean())*100:.1f}%",
                    help="Cambio en consumo promedio"
                )
            
        else:
            st.info("👆 Configura los parámetros y presiona 'Ejecutar Análisis Completo' para comenzar")
    
    else:
        # Mostrar mensaje cuando no hay datos
        st.info("📁 Por favor, carga un archivo CSV o genera datos simulados para comenzar el análisis")
        
        # Mostrar ejemplo de formato CSV esperado
        st.markdown("---")
        st.subheader("📋 Formato de Archivo CSV Esperado")
        
        ejemplo_df = pd.DataFrame({
            'tiempo': [0, 0.5, 1.0, 1.5, 2.0],
            'consumo': [180.5, 195.2, 210.8, 188.3, 205.7]
        })
        
        st.write("El archivo CSV debe contener las siguientes columnas:")
        st.dataframe(ejemplo_df, hide_index=True)
        
        st.markdown("""
        **Especificaciones:**
        - **tiempo**: Valores numéricos en horas o minutos
        - **consumo**: Consumo energético en kW
        - **Separador**: Coma (,)
        - **Encoding**: UTF-8
        """)

if __name__ == "__main__":
    main()

