import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from utils.numerical_methods import NumericalMethods
from utils.visualizations import Visualizations
import warnings
warnings.filterwarnings('ignore')

# Configuración de la página
st.set_page_config(
    page_title="Análisis Comparativo",
    page_icon="⚖️",
    layout="wide"
)

def main():
    """
    Página de análisis comparativo entre métodos y escenarios
    """
    
    st.title("⚖️ Análisis Comparativo de Métodos y Escenarios")
    st.markdown("### Comparación Detallada de Resultados y Metodologías")
    
    # Verificar si hay datos cargados
    if 'df' not in st.session_state or st.session_state.get('df') is None:
        st.warning("⚠️ No hay datos cargados. Por favor, ve a la página principal y carga datos primero.")
        st.stop()
    
    df = st.session_state['df']
    
    # Instanciar clases necesarias
    numerical_methods = NumericalMethods()
    visualizations = Visualizations()
    
    # Sidebar para configuración
    st.sidebar.header("🔧 Configuración Comparativa")
    
    # Tipo de comparación
    comparison_type = st.sidebar.selectbox(
        "Tipo de Comparación:",
        ["Métodos de Integración", "Escenarios de Optimización", "Análisis de Sensibilidad", 
         "Benchmarking de Algoritmos", "Comparación Temporal", "Análisis de Costos"]
    )
    
    # Parámetros específicos según el tipo
    if comparison_type == "Métodos de Integración":
        show_integration_comparison(df, numerical_methods, visualizations)
    elif comparison_type == "Escenarios de Optimización":
        show_optimization_scenarios(df, numerical_methods, visualizations)
    elif comparison_type == "Análisis de Sensibilidad":
        show_sensitivity_analysis(df, numerical_methods)
    elif comparison_type == "Benchmarking de Algoritmos":
        show_algorithm_benchmarking(df, numerical_methods)
    elif comparison_type == "Comparación Temporal":
        show_temporal_comparison(df, visualizations)
    elif comparison_type == "Análisis de Costos":
        show_cost_analysis(df, numerical_methods)

def show_integration_comparison(df, numerical_methods, visualizations):
    """Comparación detallada de métodos de integración"""
    
    st.subheader("🔬 Comparación Detallada de Métodos de Integración")
    
    # Parámetros de comparación
    col1, col2, col3 = st.columns(3)
    
    with col1:
        n_subdivisions = st.slider("Subdivisiones para análisis", 5, 100, 20)
    
    with col2:
        include_adaptive = st.checkbox("Incluir métodos adaptativos", value=True)
    
    with col3:
        show_error_analysis = st.checkbox("Mostrar análisis de error", value=True)
    
    # Ejecutar comparación
    if st.button("🚀 Ejecutar Comparación de Métodos", type="primary"):
        
        # Crear diferentes subdivisiones para análisis
        subdivision_sizes = np.logspace(np.log10(5), np.log10(min(100, len(df)//2)), n_subdivisions).astype(int)
        
        results_data = []
        
        for n in subdivision_sizes:
            # Seleccionar puntos uniformemente distribuidos
            indices = np.linspace(0, len(df)-1, n).astype(int)
            time_subset = df['tiempo'].iloc[indices].values
            consumption_subset = df['consumo'].iloc[indices].values
            
            # Método del Trapecio
            try:
                trap_result = numerical_methods.trapezoidal_integration(time_subset, consumption_subset)
            except:
                trap_result = np.nan
            
            # Método de Simpson
            try:
                simp_result = numerical_methods.simpson_integration(time_subset, consumption_subset)
            except:
                simp_result = np.nan
            
            # Método adaptativo (si está habilitado)
            if include_adaptive:
                try:
                    adaptive_result, subdivisions = numerical_methods.adaptive_simpson_integration(
                        time_subset, consumption_subset
                    )
                except:
                    adaptive_result = np.nan
                    subdivisions = 0
            else:
                adaptive_result = np.nan
                subdivisions = 0
            
            results_data.append({
                'n_points': n,
                'trapezoid': trap_result,
                'simpson': simp_result,
                'adaptive': adaptive_result,
                'subdivisions': subdivisions
            })
        
        results_df = pd.DataFrame(results_data)
        
        # Gráfica 23: Convergencia de métodos
        st.markdown("#### 📈 Gráfica 23: Análisis de Convergencia")
        
        fig_convergence = go.Figure()
        
        # Trapecio
        fig_convergence.add_trace(go.Scatter(
            x=results_df['n_points'],
            y=results_df['trapezoid'],
            mode='lines+markers',
            name='Método Trapecio',
            line=dict(color='red', width=2),
            marker=dict(size=6)
        ))
        
        # Simpson
        valid_simpson = ~np.isnan(results_df['simpson'])
        fig_convergence.add_trace(go.Scatter(
            x=results_df.loc[valid_simpson, 'n_points'],
            y=results_df.loc[valid_simpson, 'simpson'],
            mode='lines+markers',
            name='Método Simpson',
            line=dict(color='blue', width=2),
            marker=dict(size=6)
        ))
        
        # Adaptativo
        if include_adaptive:
            valid_adaptive = ~np.isnan(results_df['adaptive'])
            fig_convergence.add_trace(go.Scatter(
                x=results_df.loc[valid_adaptive, 'n_points'],
                y=results_df.loc[valid_adaptive, 'adaptive'],
                mode='lines+markers',
                name='Método Adaptativo',
                line=dict(color='green', width=2),
                marker=dict(size=6)
            ))
        
        fig_convergence.update_layout(
            title="Convergencia de Métodos de Integración",
            xaxis_title="Número de Puntos",
            yaxis_title="Energía Total (kWh)",
            height=500,
            xaxis_type="log"
        )
        
        st.plotly_chart(fig_convergence, use_container_width=True)
        
        # Análisis de error si está habilitado
        if show_error_analysis and len(results_df) > 0:
            
            # Usar el resultado con más puntos como referencia
            reference_value = results_df['simpson'].iloc[-1] if not np.isnan(results_df['simpson'].iloc[-1]) else results_df['trapezoid'].iloc[-1]
            
            # Calcular errores relativos
            results_df['error_trap'] = np.abs(results_df['trapezoid'] - reference_value) / reference_value * 100
            results_df['error_simp'] = np.abs(results_df['simpson'] - reference_value) / reference_value * 100
            
            if include_adaptive:
                results_df['error_adapt'] = np.abs(results_df['adaptive'] - reference_value) / reference_value * 100
            
            # Gráfica 24: Análisis de error
            st.markdown("#### 📈 Gráfica 24: Análisis de Error Relativo")
            
            fig_error = go.Figure()
            
            fig_error.add_trace(go.Scatter(
                x=results_df['n_points'],
                y=results_df['error_trap'],
                mode='lines+markers',
                name='Error Trapecio',
                line=dict(color='red', width=2)
            ))
            
            valid_simpson = ~np.isnan(results_df['error_simp'])
            fig_error.add_trace(go.Scatter(
                x=results_df.loc[valid_simpson, 'n_points'],
                y=results_df.loc[valid_simpson, 'error_simp'],
                mode='lines+markers',
                name='Error Simpson',
                line=dict(color='blue', width=2)
            ))
            
            if include_adaptive:
                valid_adaptive = ~np.isnan(results_df['error_adapt'])
                fig_error.add_trace(go.Scatter(
                    x=results_df.loc[valid_adaptive, 'n_points'],
                    y=results_df.loc[valid_adaptive, 'error_adapt'],
                    mode='lines+markers',
                    name='Error Adaptativo',
                    line=dict(color='green', width=2)
                ))
            
            fig_error.update_layout(
                title="Error Relativo vs Número de Puntos",
                xaxis_title="Número de Puntos",
                yaxis_title="Error Relativo (%)",
                height=500,
                xaxis_type="log",
                yaxis_type="log"
            )
            
            st.plotly_chart(fig_error, use_container_width=True)
        
        # Tabla comparativa de resultados finales
        st.markdown("#### 📊 Resumen Comparativo")
        
        final_results = results_df.iloc[-1]
        
        comparison_data = {
            'Método': ['Trapecio', 'Simpson', 'Adaptativo'],
            'Resultado (kWh)': [
                final_results['trapezoid'],
                final_results['simpson'] if not np.isnan(final_results['simpson']) else 'N/A',
                final_results['adaptive'] if include_adaptive and not np.isnan(final_results['adaptive']) else 'N/A'
            ],
            'Error Relativo (%)': [
                final_results['error_trap'] if 'error_trap' in final_results else 'N/A',
                final_results['error_simp'] if 'error_simp' in final_results and not np.isnan(final_results['error_simp']) else 'N/A',
                final_results['error_adapt'] if include_adaptive and 'error_adapt' in final_results and not np.isnan(final_results['error_adapt']) else 'N/A'
            ]
        }
        
        comparison_df = pd.DataFrame(comparison_data)
        st.dataframe(comparison_df, hide_index=True, use_container_width=True)

def show_optimization_scenarios(df, numerical_methods, visualizations):
    """Comparación de escenarios de optimización"""
    
    st.subheader("🎯 Comparación de Escenarios de Optimización")
    
    # Detectar picos primero
    peaks_data = numerical_methods.detect_consumption_peaks(df)
    
    if len(peaks_data) == 0:
        st.warning("No se detectaron picos en los datos. No es posible realizar optimización.")
        return
    
    # Configurar escenarios
    scenarios = {
        'Conservador': {'reduction': 10, 'color': '#2ca02c'},
        'Moderado': {'reduction': 20, 'color': '#ff7f0e'},
        'Agresivo': {'reduction': 35, 'color': '#d62728'},
        'Extremo': {'reduction': 50, 'color': '#9467bd'}
    }
    
    st.markdown("#### 🎮 Configuración de Escenarios")
    
    # Permitir personalización de escenarios
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        scenarios['Conservador']['reduction'] = st.slider("Conservador (%)", 5, 25, 10)
    
    with col2:
        scenarios['Moderado']['reduction'] = st.slider("Moderado (%)", 15, 35, 20)
    
    with col3:
        scenarios['Agresivo']['reduction'] = st.slider("Agresivo (%)", 25, 45, 35)
    
    with col4:
        scenarios['Extremo']['reduction'] = st.slider("Extremo (%)", 35, 60, 50)
    
    # Ejecutar análisis de escenarios
    if st.button("🚀 Analizar Escenarios", type="primary"):
        
        # Calcular energía original
        original_energy = numerical_methods.trapezoidal_integration(
            df['tiempo'].values, df['consumo'].values
        )
        
        # Gráfica 25: Comparación de escenarios
        st.markdown("#### 📈 Gráfica 25: Comparación de Escenarios de Optimización")
        
        fig_scenarios = go.Figure()
        
        # Datos originales
        fig_scenarios.add_trace(go.Scatter(
            x=df['tiempo'], y=df['consumo'],
            mode='lines', name='Original',
            line=dict(color='black', width=3)
        ))
        
        scenario_results = {}
        
        for scenario_name, scenario_config in scenarios.items():
            # Aplicar optimización
            from utils.data_processor import DataProcessor
            data_processor = DataProcessor()
            
            optimized_df = data_processor.apply_optimization(
                df, peaks_data, scenario_config['reduction']
            )
            
            # Calcular energía optimizada
            optimized_energy = numerical_methods.trapezoidal_integration(
                optimized_df['tiempo'].values, optimized_df['consumo'].values
            )
            
            # Guardar resultados
            scenario_results[scenario_name] = {
                'original_energy': original_energy,
                'optimized_energy': optimized_energy,
                'savings': original_energy - optimized_energy,
                'savings_pct': ((original_energy - optimized_energy) / original_energy) * 100,
                'reduction_pct': scenario_config['reduction']
            }
            
            # Agregar a la gráfica
            fig_scenarios.add_trace(go.Scatter(
                x=optimized_df['tiempo'], y=optimized_df['consumo'],
                mode='lines', name=f'{scenario_name} (-{scenario_config["reduction"]}%)',
                line=dict(color=scenario_config['color'], width=2),
                opacity=0.8
            ))
        
        fig_scenarios.update_layout(
            title="Comparación de Escenarios de Optimización Energética",
            xaxis_title="Tiempo (horas)",
            yaxis_title="Consumo (kW)",
            height=500
        )
        
        st.plotly_chart(fig_scenarios, use_container_width=True)
        
        # Gráfica 26: Análisis de ahorros
        st.markdown("#### 📈 Gráfica 26: Análisis de Ahorros por Escenario")
        
        fig_savings = make_subplots(
            rows=1, cols=2,
            subplot_titles=['Ahorros Absolutos (kWh)', 'Ahorros Relativos (%)'],
            specs=[[{"type": "bar"}, {"type": "bar"}]]
        )
        
        scenario_names = list(scenario_results.keys())
        savings_abs = [scenario_results[name]['savings'] for name in scenario_names]
        savings_pct = [scenario_results[name]['savings_pct'] for name in scenario_names]
        colors = [scenarios[name]['color'] for name in scenario_names]
        
        # Ahorros absolutos
        fig_savings.add_trace(
            go.Bar(x=scenario_names, y=savings_abs, marker_color=colors, name='Ahorros (kWh)'),
            row=1, col=1
        )
        
        # Ahorros relativos
        fig_savings.add_trace(
            go.Bar(x=scenario_names, y=savings_pct, marker_color=colors, name='Ahorros (%)'),
            row=1, col=2
        )
        
        fig_savings.update_layout(height=400, showlegend=False)
        st.plotly_chart(fig_savings, use_container_width=True)
        
        # Tabla comparativa detallada
        st.markdown("#### 📊 Tabla Comparativa Detallada")
        
        comparison_data = []
        for scenario_name, results in scenario_results.items():
            comparison_data.append({
                'Escenario': scenario_name,
                'Reducción Aplicada (%)': results['reduction_pct'],
                'Energía Original (kWh)': f"{results['original_energy']:.2f}",
                'Energía Optimizada (kWh)': f"{results['optimized_energy']:.2f}",
                'Ahorro (kWh)': f"{results['savings']:.2f}",
                'Ahorro (%)': f"{results['savings_pct']:.1f}",
                'ROI Estimado': f"{results['savings_pct'] * 2:.1f}%"  # ROI simplificado
            })
        
        comparison_df = pd.DataFrame(comparison_data)
        st.dataframe(comparison_df, hide_index=True, use_container_width=True)
        
        # Análisis de costo-beneficio
        st.markdown("#### 💰 Análisis Costo-Beneficio")
        
        # Parámetros económicos
        col1, col2, col3 = st.columns(3)
        
        with col1:
            costo_kwh = st.number_input("Costo energía ($/kWh)", value=0.12, format="%.3f")
        
        with col2:
            costo_implementacion = st.number_input("Costo implementación ($)", value=10000)
        
        with col3:
            dias_operacion = st.number_input("Días operación/año", value=250)
        
        # Calcular ROI para cada escenario
        roi_data = []
        for scenario_name, results in scenario_results.items():
            ahorro_diario = results['savings'] * costo_kwh
            ahorro_anual = ahorro_diario * dias_operacion
            roi_years = costo_implementacion / ahorro_anual if ahorro_anual > 0 else float('inf')
            
            roi_data.append({
                'Escenario': scenario_name,
                'Ahorro Diario ($)': f"{ahorro_diario:.2f}",
                'Ahorro Anual ($)': f"{ahorro_anual:,.0f}",
                'Payback (años)': f"{roi_years:.1f}" if roi_years != float('inf') else ">10"
            })
        
        roi_df = pd.DataFrame(roi_data)
        st.dataframe(roi_df, hide_index=True, use_container_width=True)

def show_sensitivity_analysis(df, numerical_methods):
    """Análisis de sensibilidad de parámetros"""
    
    st.subheader("🎚️ Análisis de Sensibilidad")
    
    # Parámetros para análisis de sensibilidad
    st.markdown("#### ⚙️ Configuración del Análisis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        param_type = st.selectbox(
            "Parámetro a analizar:",
            ["Nivel de ruido", "Número de puntos", "Ventana de detección", "Umbral de picos"]
        )
    
    with col2:
        n_variations = st.slider("Número de variaciones", 5, 20, 10)
    
    if st.button("🔬 Ejecutar Análisis de Sensibilidad", type="primary"):
        
        # Gráfica 27: Análisis de sensibilidad
        st.markdown("#### 📈 Gráfica 27: Análisis de Sensibilidad de Parámetros")
        
        if param_type == "Nivel de ruido":
            # Variar nivel de ruido
            noise_levels = np.linspace(0, 0.3, n_variations)
            results = []
            
            original_consumption = df['consumo'].values
            
            for noise_level in noise_levels:
                # Agregar ruido
                noise = np.random.normal(0, noise_level * np.std(original_consumption), len(original_consumption))
                noisy_consumption = original_consumption + noise
                
                # Calcular integral
                energy = numerical_methods.trapezoidal_integration(df['tiempo'].values, noisy_consumption)
                
                # Detectar picos
                df_noisy = df.copy()
                df_noisy['consumo'] = noisy_consumption
                peaks = numerical_methods.detect_consumption_peaks(df_noisy)
                
                results.append({
                    'param_value': noise_level,
                    'energy': energy,
                    'num_peaks': len(peaks)
                })
            
            param_name = "Nivel de Ruido"
            param_unit = "(σ relativa)"
            
        elif param_type == "Número de puntos":
            # Variar número de puntos por submuestreo
            n_points_range = np.logspace(np.log10(50), np.log10(len(df)), n_variations).astype(int)
            results = []
            
            for n_points in n_points_range:
                # Submuestrear datos
                indices = np.linspace(0, len(df)-1, n_points).astype(int)
                time_subset = df['tiempo'].iloc[indices].values
                consumption_subset = df['consumo'].iloc[indices].values
                
                # Calcular integral
                energy = numerical_methods.trapezoidal_integration(time_subset, consumption_subset)
                
                # Detectar picos
                df_subset = pd.DataFrame({'tiempo': time_subset, 'consumo': consumption_subset})
                peaks = numerical_methods.detect_consumption_peaks(df_subset)
                
                results.append({
                    'param_value': n_points,
                    'energy': energy,
                    'num_peaks': len(peaks)
                })
            
            param_name = "Número de Puntos"
            param_unit = "(puntos)"
        
        results_df = pd.DataFrame(results)
        
        # Crear gráfica de sensibilidad
        fig_sensitivity = make_subplots(
            rows=2, cols=1,
            subplot_titles=[f'Energía Total vs {param_name}', f'Número de Picos vs {param_name}'],
            shared_xaxis=True
        )
        
        # Energía vs parámetro
        fig_sensitivity.add_trace(
            go.Scatter(x=results_df['param_value'], y=results_df['energy'],
                      mode='lines+markers', name='Energía Total'),
            row=1, col=1
        )
        
        # Picos vs parámetro
        fig_sensitivity.add_trace(
            go.Scatter(x=results_df['param_value'], y=results_df['num_peaks'],
                      mode='lines+markers', name='Número de Picos'),
            row=2, col=1
        )
        
        fig_sensitivity.update_layout(
            title=f"Análisis de Sensibilidad - {param_name}",
            xaxis2_title=f"{param_name} {param_unit}",
            height=600
        )
        
        st.plotly_chart(fig_sensitivity, use_container_width=True)
        
        # Calcular sensibilidad numérica
        energy_sensitivity = np.std(results_df['energy']) / np.mean(results_df['energy']) * 100
        peaks_sensitivity = np.std(results_df['num_peaks']) / np.mean(results_df['num_peaks']) * 100 if np.mean(results_df['num_peaks']) > 0 else 0
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Sensibilidad Energía", f"{energy_sensitivity:.2f}%", 
                     "Alta" if energy_sensitivity > 10 else "Baja")
        
        with col2:
            st.metric("Sensibilidad Picos", f"{peaks_sensitivity:.2f}%",
                     "Alta" if peaks_sensitivity > 20 else "Baja")

def show_algorithm_benchmarking(df, numerical_methods):
    """Benchmarking de algoritmos"""
    
    st.subheader("⚡ Benchmarking de Algoritmos")
    
    # Configuración del benchmark
    col1, col2 = st.columns(2)
    
    with col1:
        n_iterations = st.slider("Iteraciones para benchmark", 10, 100, 50)
    
    with col2:
        data_sizes = st.multiselect(
            "Tamaños de datos a evaluar:",
            [100, 250, 500, 1000, len(df)],
            default=[100, 500, len(df)]
        )
    
    if st.button("🏃‍♂️ Ejecutar Benchmark", type="primary"):
        
        import time
        
        benchmark_results = []
        
        # Progress bar
        progress_bar = st.progress(0)
        total_tests = len(data_sizes) * 2  # Trapecio y Simpson
        current_test = 0
        
        for size in data_sizes:
            # Submuestrear datos
            indices = np.linspace(0, len(df)-1, min(size, len(df))).astype(int)
            time_subset = df['tiempo'].iloc[indices].values
            consumption_subset = df['consumo'].iloc[indices].values
            
            # Benchmark Trapecio
            trap_times = []
            trap_results = []
            
            for _ in range(n_iterations):
                start_time = time.time()
                result = numerical_methods.trapezoidal_integration(time_subset, consumption_subset)
                end_time = time.time()
                
                trap_times.append(end_time - start_time)
                trap_results.append(result)
            
            current_test += 1
            progress_bar.progress(current_test / total_tests)
            
            # Benchmark Simpson
            simp_times = []
            simp_results = []
            
            for _ in range(n_iterations):
                start_time = time.time()
                try:
                    result = numerical_methods.simpson_integration(time_subset, consumption_subset)
                    end_time = time.time()
                    simp_times.append(end_time - start_time)
                    simp_results.append(result)
                except:
                    # Si falla Simpson, usar tiempo alto
                    simp_times.append(np.nan)
                    simp_results.append(np.nan)
            
            current_test += 1
            progress_bar.progress(current_test / total_tests)
            
            # Guardar resultados
            benchmark_results.append({
                'data_size': size,
                'method': 'Trapecio',
                'mean_time': np.mean(trap_times),
                'std_time': np.std(trap_times),
                'mean_result': np.mean(trap_results),
                'std_result': np.std(trap_results)
            })
            
            if not all(np.isnan(simp_times)):
                benchmark_results.append({
                    'data_size': size,
                    'method': 'Simpson',
                    'mean_time': np.nanmean(simp_times),
                    'std_time': np.nanstd(simp_times),
                    'mean_result': np.nanmean(simp_results),
                    'std_result': np.nanstd(simp_results)
                })
        
        progress_bar.empty()
        
        benchmark_df = pd.DataFrame(benchmark_results)
        
        # Gráfica 28: Benchmark de rendimiento
        st.markdown("#### 📈 Gráfica 28: Benchmark de Rendimiento")
        
        fig_benchmark = make_subplots(
            rows=1, cols=2,
            subplot_titles=['Tiempo de Ejecución', 'Estabilidad de Resultados']
        )
        
        # Tiempo de ejecución
        for method in benchmark_df['method'].unique():
            method_data = benchmark_df[benchmark_df['method'] == method]
            
            fig_benchmark.add_trace(
                go.Scatter(x=method_data['data_size'], y=method_data['mean_time'],
                          mode='lines+markers', name=f'{method} - Tiempo',
                          error_y=dict(type='data', array=method_data['std_time'])),
                row=1, col=1
            )
        
        # Estabilidad (coeficiente de variación)
        for method in benchmark_df['method'].unique():
            method_data = benchmark_df[benchmark_df['method'] == method]
            cv = (method_data['std_result'] / method_data['mean_result']) * 100
            
            fig_benchmark.add_trace(
                go.Scatter(x=method_data['data_size'], y=cv,
                          mode='lines+markers', name=f'{method} - CV%'),
                row=1, col=2
            )
        
        fig_benchmark.update_layout(height=500, title_text="Benchmark de Algoritmos de Integración")
        st.plotly_chart(fig_benchmark, use_container_width=True)
        
        # Tabla de resultados
        st.markdown("#### 📊 Resultados del Benchmark")
        
        # Formatear tabla para mostrar
        display_df = benchmark_df.copy()
        display_df['mean_time'] = display_df['mean_time'].apply(lambda x: f"{x*1000:.3f} ms")
        display_df['mean_result'] = display_df['mean_result'].apply(lambda x: f"{x:.2f} kWh")
        display_df['cv_result'] = ((display_df['std_result'] / benchmark_df['mean_result']) * 100).apply(lambda x: f"{x:.3f}%")
        
        display_df = display_df[['data_size', 'method', 'mean_time', 'mean_result', 'cv_result']]
        display_df.columns = ['Tamaño Datos', 'Método', 'Tiempo Promedio', 'Resultado Promedio', 'CV Resultado']
        
        st.dataframe(display_df, hide_index=True, use_container_width=True)

def show_temporal_comparison(df, visualizations):
    """Comparación temporal de períodos"""
    
    st.subheader("📅 Comparación Temporal de Períodos")
    
    # Configurar períodos
    total_duration = df['tiempo'].max() - df['tiempo'].min()
    
    col1, col2 = st.columns(2)
    
    with col1:
        period_type = st.selectbox(
            "Tipo de división:",
            ["Por horas", "Por días", "Por segmentos personalizados"]
        )
    
    with col2:
        if period_type == "Por horas":
            period_size = st.slider("Horas por período", 1, 12, 4)
        elif period_type == "Por días":
            period_size = st.slider("Horas por día", 8, 24, 24)
        else:
            n_segments = st.slider("Número de segmentos", 2, 10, 4)
    
    if st.button("📊 Analizar Períodos", type="primary"):
        
        # Dividir datos en períodos
        periods_data = []
        
        if period_type in ["Por horas", "Por días"]:
            period_duration = period_size
            n_periods = int(total_duration / period_duration)
            
            for i in range(n_periods):
                start_time = df['tiempo'].min() + i * period_duration
                end_time = start_time + period_duration
                
                period_mask = (df['tiempo'] >= start_time) & (df['tiempo'] < end_time)
                period_df = df[period_mask]
                
                if len(period_df) > 0:
                    periods_data.append({
                        'period': i + 1,
                        'start_time': start_time,
                        'end_time': end_time,
                        'df': period_df,
                        'duration': period_duration
                    })
        
        else:  # Segmentos personalizados
            segment_duration = total_duration / n_segments
            
            for i in range(n_segments):
                start_time = df['tiempo'].min() + i * segment_duration
                end_time = start_time + segment_duration
                
                period_mask = (df['tiempo'] >= start_time) & (df['tiempo'] < end_time)
                period_df = df[period_mask]
                
                if len(period_df) > 0:
                    periods_data.append({
                        'period': i + 1,
                        'start_time': start_time,
                        'end_time': end_time,
                        'df': period_df,
                        'duration': segment_duration
                    })
        
        # Gráfica 29: Comparación temporal de períodos
        st.markdown("#### 📈 Gráfica 29: Comparación Temporal de Períodos")
        
        fig_temporal = go.Figure()
        
        colors = px.colors.qualitative.Set3
        
        for i, period_data in enumerate(periods_data):
            period_df = period_data['df']
            color = colors[i % len(colors)]
            
            fig_temporal.add_trace(go.Scatter(
                x=period_df['tiempo'],
                y=period_df['consumo'],
                mode='lines',
                name=f'Período {period_data["period"]}',
                line=dict(color=color, width=2)
            ))
            
            # Línea vertical para separar períodos
            if i < len(periods_data) - 1:
                fig_temporal.add_vline(
                    x=period_data['end_time'],
                    line_dash="dash",
                    line_color="gray",
                    opacity=0.5
                )
        
        fig_temporal.update_layout(
            title="Comparación Temporal de Períodos de Consumo",
            xaxis_title="Tiempo (horas)",
            yaxis_title="Consumo (kW)",
            height=500
        )
        
        st.plotly_chart(fig_temporal, use_container_width=True)
        
        # Análisis estadístico por período
        st.markdown("#### 📊 Análisis Estadístico por Período")
        
        period_stats = []
        numerical_methods = NumericalMethods()
        
        for period_data in periods_data:
            period_df = period_data['df']
            
            if len(period_df) > 1:
                energy = numerical_methods.trapezoidal_integration(
                    period_df['tiempo'].values, period_df['consumo'].values
                )
                
                period_stats.append({
                    'Período': period_data['period'],
                    'Duración (h)': f"{period_data['duration']:.1f}",
                    'Energía (kWh)': f"{energy:.2f}",
                    'Potencia Media (kW)': f"{period_df['consumo'].mean():.2f}",
                    'Potencia Máx (kW)': f"{period_df['consumo'].max():.2f}",
                    'Potencia Mín (kW)': f"{period_df['consumo'].min():.2f}",
                    'Desv. Estándar (kW)': f"{period_df['consumo'].std():.2f}"
                })
        
        period_stats_df = pd.DataFrame(period_stats)
        st.dataframe(period_stats_df, hide_index=True, use_container_width=True)

def show_cost_analysis(df, numerical_methods):
    """Análisis comparativo de costos"""
    
    st.subheader("💰 Análisis Comparativo de Costos")
    
    # Parámetros económicos
    st.markdown("#### ⚙️ Parámetros Económicos")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        tarifa_base = st.number_input("Tarifa base ($/kWh)", value=0.10, format="%.4f")
    
    with col2:
        tarifa_pico = st.number_input("Tarifa pico ($/kWh)", value=0.18, format="%.4f")
    
    with col3:
        hora_inicio_pico = st.slider("Hora inicio pico", 0, 23, 18)
    
    with col4:
        hora_fin_pico = st.slider("Hora fin pico", 0, 23, 22)
    
    # Costos de implementación
    st.markdown("#### 💼 Costos de Implementación")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        costo_sistema_control = st.number_input("Sistema de control ($)", value=15000)
    
    with col2:
        costo_instalacion = st.number_input("Instalación ($)", value=5000)
    
    with col3:
        costo_mantenimiento_anual = st.number_input("Mantenimiento anual ($)", value=2000)
    
    if st.button("💡 Analizar Costos", type="primary"):
        
        # Calcular tarifas por hora
        df_cost = df.copy()
        df_cost['hora'] = df_cost['tiempo'] % 24
        
        # Aplicar tarifas según hora
        tarifa_aplicada = np.where(
            (df_cost['hora'] >= hora_inicio_pico) & (df_cost['hora'] <= hora_fin_pico),
            tarifa_pico,
            tarifa_base
        )
        
        df_cost['tarifa'] = tarifa_aplicada
        df_cost['costo_incremental'] = df_cost['consumo'] * tarifa_aplicada * np.diff(df_cost['tiempo'], prepend=0)
        df_cost['costo_acumulado'] = df_cost['costo_incremental'].cumsum()
        
        # Gráfica 30: Análisis de costos detallado
        st.markdown("#### 📈 Gráfica 30: Análisis Integral de Costos Energéticos")
        
        fig_cost = make_subplots(
            rows=3, cols=1,
            subplot_titles=['Consumo y Tarifas por Hora', 'Costo Incremental', 'Costo Acumulado'],
            shared_xaxis=True,
            vertical_spacing=0.08
        )
        
        # Consumo y tarifas
        fig_cost.add_trace(
            go.Scatter(x=df_cost['tiempo'], y=df_cost['consumo'], 
                      mode='lines', name='Consumo', line=dict(color='blue')),
            row=1, col=1
        )
        
        # Área de tarifas pico
        fig_cost.add_vrect(
            x0=hora_inicio_pico, x1=hora_fin_pico,
            fillcolor="red", opacity=0.2,
            annotation_text="Tarifa Pico",
            row=1, col=1
        )
        
        # Costo incremental
        fig_cost.add_trace(
            go.Scatter(x=df_cost['tiempo'], y=df_cost['costo_incremental'],
                      mode='lines', name='Costo Incremental', line=dict(color='orange')),
            row=2, col=1
        )
        
        # Costo acumulado
        fig_cost.add_trace(
            go.Scatter(x=df_cost['tiempo'], y=df_cost['costo_acumulado'],
                      mode='lines', fill='tonexty', name='Costo Acumulado', 
                      line=dict(color='red')),
            row=3, col=1
        )
        
        fig_cost.update_layout(
            height=800,
            title_text="Análisis Integral de Costos Energéticos",
            xaxis3_title="Tiempo (horas)"
        )
        
        st.plotly_chart(fig_cost, use_container_width=True)
        
        # Resumen de costos
        costo_total = df_cost['costo_acumulado'].iloc[-1]
        costo_pico = df_cost[df_cost['tarifa'] == tarifa_pico]['costo_incremental'].sum()
        costo_base = costo_total - costo_pico
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Costo Total", f"${costo_total:.2f}")
        
        with col2:
            st.metric("Costo en Pico", f"${costo_pico:.2f}", 
                     f"{(costo_pico/costo_total*100):.1f}%")
        
        with col3:
            st.metric("Costo Base", f"${costo_base:.2f}",
                     f"{(costo_base/costo_total*100):.1f}%")
        
        with col4:
            ahorro_potencial = costo_pico * 0.3  # 30% de reducción estimada
            st.metric("Ahorro Potencial", f"${ahorro_potencial:.2f}",
                     f"{(ahorro_potencial/costo_total*100):.1f}%")

if __name__ == "__main__":
    main()
