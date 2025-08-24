import streamlit as st
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd

# Configuración de la página
st.set_page_config(
    page_title="Teoría de Métodos Numéricos",
    page_icon="📚",
    layout="wide"
)

def main():
    """
    Página educativa sobre la teoría de métodos de integración numérica
    """
    
    st.title("📚 Teoría de Métodos de Integración Numérica")
    st.markdown("### Fundamentos Teóricos y Aplicaciones en Análisis Energético")
    
    # Introducción
    st.markdown("""
    ---
    ## 🎯 Introducción a la Integración Numérica
    
    La **integración numérica** es una técnica fundamental en ingeniería para calcular el área bajo 
    una curva cuando no es posible obtener una solución analítica exacta. En el contexto del 
    análisis energético industrial, estos métodos nos permiten calcular el **consumo total de energía** 
    a partir de mediciones discretas de potencia.
    
    ### ⚡ Aplicación en Análisis Energético
    
    Cuando tenemos mediciones de potencia P(t) en función del tiempo, la energía total consumida se calcula como:
    
    **E = ∫ P(t) dt**
    
    Donde:
    - **E** = Energía total (kWh)
    - **P(t)** = Potencia instantánea (kW)
    - **t** = Tiempo (horas)
    """)
    
    # Sección de métodos
    tab1, tab2, tab3, tab4 = st.tabs([
        "🔺 Regla del Trapecio", 
        "📊 Regla de Simpson", 
        "⚖️ Comparación de Métodos", 
        "🎯 Aplicaciones Industriales"
    ])
    
    with tab1:
        show_trapezoidal_theory()
    
    with tab2:
        show_simpson_theory()
    
    with tab3:
        show_method_comparison()
    
    with tab4:
        show_industrial_applications()

def show_trapezoidal_theory():
    """Mostrar teoría de la regla del trapecio"""
    
    st.subheader("🔺 Regla del Trapecio - Fundamentos Teóricos")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("""
        ### 📐 Principio Matemático
        
        La regla del trapecio aproxima el área bajo una curva dividiendo el intervalo 
        en segmentos y calculando el área de trapecios formados por puntos consecutivos.
        
        **Fórmula General:**
        ```
        ∫[a,b] f(x)dx ≈ (b-a)/2 * [f(a) + f(b)]
        ```
        
        **Fórmula Compuesta:**
        ```
        ∫[a,b] f(x)dx ≈ h/2 * [f(x₀) + 2f(x₁) + 2f(x₂) + ... + 2f(xₙ₋₁) + f(xₙ)]
        ```
        
        **Donde:**
        - h = (b-a)/n es el espaciado entre puntos
        - n es el número de subintervalos
        
        ### ⚡ Aplicación en Energía
        
        Para calcular energía consumida desde mediciones de potencia:
        ```
        E = h/2 * [P(t₀) + 2P(t₁) + 2P(t₂) + ... + 2P(tₙ₋₁) + P(tₙ)]
        ```
        """)
    
    with col2:
        st.markdown("#### 📊 Características")
        st.info("""
        **Ventajas:**
        - Simple de implementar
        - Computacionalmente eficiente
        - Buena precisión para funciones suaves
        
        **Desventajas:**
        - Error de orden O(h²)
        - Menos preciso que Simpson
        - Requiere más puntos para alta precisión
        """)
        
        # Ejemplo visual
        st.markdown("#### 🎨 Visualización")
        create_trapezoidal_visualization()

def show_simpson_theory():
    """Mostrar teoría de la regla de Simpson"""
    
    st.subheader("📊 Regla de Simpson - Fundamentos Teóricos")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("""
        ### 📐 Principio Matemático
        
        La regla de Simpson aproxima la función usando parábolas en lugar de líneas rectas,
        proporcionando mayor precisión que el método del trapecio.
        
        **Fórmula Simple (Simpson 1/3):**
        ```
        ∫[a,b] f(x)dx ≈ (b-a)/6 * [f(a) + 4f((a+b)/2) + f(b)]
        ```
        
        **Fórmula Compuesta:**
        ```
        ∫[a,b] f(x)dx ≈ h/3 * [f(x₀) + 4f(x₁) + 2f(x₂) + 4f(x₃) + ... + f(xₙ)]
        ```
        
        **Donde:**
        - n debe ser par
        - h = (b-a)/n
        - Los coeficientes alternan: 1, 4, 2, 4, 2, ..., 4, 1
        
        ### ⚡ Aplicación en Energía
        
        Para cálculo energético con mayor precisión:
        ```
        E = h/3 * [P(t₀) + 4P(t₁) + 2P(t₂) + 4P(t₃) + ... + P(tₙ)]
        ```
        """)
    
    with col2:
        st.markdown("#### 📈 Características")
        st.success("""
        **Ventajas:**
        - Mayor precisión (error O(h⁴))
        - Ideal para funciones suaves
        - Menos puntos para misma precisión
        
        **Desventajas:**
        - Requiere número par de intervalos
        - Más complejo computacionalmente
        - Sensible a discontinuidades
        """)
        
        # Ejemplo visual
        st.markdown("#### 🎨 Visualización")
        create_simpson_visualization()

def show_method_comparison():
    """Comparación entre métodos"""
    
    st.subheader("⚖️ Comparación de Métodos")
    
    # Tabla comparativa
    comparison_data = {
        'Aspecto': [
            'Orden de Error',
            'Precisión Típica',
            'Complejidad Computacional',
            'Requisitos de Datos',
            'Estabilidad Numérica',
            'Uso Recomendado'
        ],
        'Regla del Trapecio': [
            'O(h²)',
            'Moderada',
            'Baja',
            'Puntos equiespaciados',
            'Muy estable',
            'Análisis rápido, datos ruidosos'
        ],
        'Regla de Simpson': [
            'O(h⁴)',
            'Alta',
            'Media',
            'Número par de intervalos',
            'Estable',
            'Análisis preciso, funciones suaves'
        ]
    }
    
    comparison_df = pd.DataFrame(comparison_data)
    st.dataframe(comparison_df, hide_index=True, use_container_width=True)
    
    # Análisis de convergencia
    st.markdown("### 📈 Análisis de Convergencia")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        #### 🔺 Regla del Trapecio
        - **Error** proporcional a h²
        - **Convergencia** cuadrática
        - Para reducir error a la mitad, se necesitan 4x más puntos
        """)
    
    with col2:
        st.markdown("""
        #### 📊 Regla de Simpson  
        - **Error** proporcional a h⁴
        - **Convergencia** cuártica
        - Para reducir error a la mitad, se necesitan 2.8x más puntos
        """)
    
    # Gráfica de convergencia teórica
    create_convergence_comparison()

def show_industrial_applications():
    """Aplicaciones industriales de los métodos"""
    
    st.subheader("🎯 Aplicaciones Industriales")
    
    # Casos de uso por industria
    st.markdown("### 🏭 Casos de Uso por Sector")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        #### ⚙️ Manufactura
        - **Monitoreo de consumo** en líneas de producción
        - **Optimización energética** de procesos
        - **Cálculo de costos** operativos
        - **Detección de ineficiencias** en equipos
        """)
        
        st.markdown("""
        #### 🏗️ Construcción e Infraestructura
        - **Análisis de demanda** en edificios
        - **Evaluación de sistemas HVAC**
        - **Monitoreo de iluminación**
        - **Gestión de cargas** eléctricas
        """)
    
    with col2:
        st.markdown("""
        #### 🔋 Energía y Utilities
        - **Integración de datos** de medidores
        - **Cálculo de facturación** energética
        - **Análisis de calidad** de potencia
        - **Predicción de demanda**
        """)
        
        st.markdown("""
        #### 🚗 Transporte
        - **Consumo de vehículos** eléctricos
        - **Eficiencia de motores**
        - **Análisis de ciclos** de conducción
        - **Optimización de rutas**
        """)
    
    # Beneficios cuantificables
    st.markdown("### 📊 Beneficios Cuantificables")
    
    benefits_data = {
        'Beneficio': [
            'Reducción de Costos Energéticos',
            'Mejora en Eficiencia Operacional',
            'Tiempo de Análisis',
            'Precisión en Cálculos',
            'ROI Típico de Implementación'
        ],
        'Rango Típico': [
            '10-30%',
            '15-25%',
            '90% reducción vs manual',
            '±2-5% error',
            '200-500% en 2 años'
        ],
        'Método Recomendado': [
            'Simpson para alta precisión',
            'Trapecio para monitoreo continuo',
            'Trapecio para tiempo real',
            'Simpson para facturación',
            'Híbrido según aplicación'
        ]
    }
    
    benefits_df = pd.DataFrame(benefits_data)
    st.dataframe(benefits_df, hide_index=True, use_container_width=True)
    
    # Recomendaciones de implementación
    st.markdown("### 💡 Recomendaciones de Implementación")
    
    st.success("""
    **Para Sistemas de Tiempo Real:**
    - Use regla del trapecio para respuesta rápida
    - Implemente buffers circulares para datos históricos
    - Configure alertas basadas en umbrales de consumo
    """)
    
    st.info("""
    **Para Análisis Detallado:**
    - Use regla de Simpson para máxima precisión
    - Implemente validación de datos y filtrado de ruido
    - Archive resultados para análisis de tendencias
    """)
    
    st.warning("""
    **Consideraciones de Hardware:**
    - Mínimo 1 GB RAM para datasets grandes (>100k puntos)
    - Procesador multi-core recomendado para análisis paralelo
    - Almacenamiento SSD para acceso rápido a datos históricos
    """)

def create_trapezoidal_visualization():
    """Crear visualización de la regla del trapecio"""
    
    # Función ejemplo
    x = np.linspace(0, 4, 100)
    y = 2 + np.sin(x) + 0.5 * np.cos(2*x)
    
    # Puntos para trapecio
    x_trap = np.linspace(0, 4, 5)
    y_trap = 2 + np.sin(x_trap) + 0.5 * np.cos(2*x_trap)
    
    fig = go.Figure()
    
    # Función original
    fig.add_trace(go.Scatter(
        x=x, y=y,
        mode='lines',
        name='f(x) = 2 + sin(x) + 0.5cos(2x)',
        line=dict(color='blue', width=3)
    ))
    
    # Aproximación trapezoidal
    for i in range(len(x_trap)-1):
        fig.add_trace(go.Scatter(
            x=[x_trap[i], x_trap[i+1], x_trap[i+1], x_trap[i], x_trap[i]],
            y=[0, 0, y_trap[i+1], y_trap[i], 0],
            fill='toself',
            fillcolor='rgba(255,0,0,0.3)',
            line=dict(color='red', width=2),
            name=f'Trapecio {i+1}' if i == 0 else '',
            showlegend=i == 0
        ))
    
    # Puntos de evaluación
    fig.add_trace(go.Scatter(
        x=x_trap, y=y_trap,
        mode='markers',
        name='Puntos de Evaluación',
        marker=dict(color='red', size=8)
    ))
    
    fig.update_layout(
        title="Aproximación por Regla del Trapecio",
        xaxis_title="x",
        yaxis_title="f(x)",
        height=300,
        showlegend=False
    )
    
    st.plotly_chart(fig, use_container_width=True)

def create_simpson_visualization():
    """Crear visualización de la regla de Simpson"""
    
    # Función ejemplo
    x = np.linspace(0, 4, 100)
    y = 2 + np.sin(x) + 0.5 * np.cos(2*x)
    
    # Puntos para Simpson (número par de intervalos)
    x_simp = np.linspace(0, 4, 5)
    y_simp = 2 + np.sin(x_simp) + 0.5 * np.cos(2*x_simp)
    
    fig = go.Figure()
    
    # Función original
    fig.add_trace(go.Scatter(
        x=x, y=y,
        mode='lines',
        name='f(x) = 2 + sin(x) + 0.5cos(2x)',
        line=dict(color='blue', width=3)
    ))
    
    # Aproximación parabólica (Simpson)
    for i in range(0, len(x_simp)-2, 2):
        # Crear parábola para cada par de intervalos
        x_parab = np.linspace(x_simp[i], x_simp[i+2], 50)
        # Ajustar parábola que pase por 3 puntos
        x_points = x_simp[i:i+3]
        y_points = y_simp[i:i+3]
        
        # Coeficientes de la parábola
        A = np.vstack([x_points**2, x_points, np.ones(len(x_points))]).T
        coeffs = np.linalg.solve(A, y_points)
        
        y_parab = coeffs[0] * x_parab**2 + coeffs[1] * x_parab + coeffs[2]
        
        fig.add_trace(go.Scatter(
            x=x_parab, y=y_parab,
            mode='lines',
            name='Parábola Simpson' if i == 0 else '',
            line=dict(color='green', width=2, dash='dash'),
            showlegend=i == 0
        ))
        
        # Área bajo la parábola
        x_fill = np.concatenate([[x_parab[0]], x_parab, [x_parab[-1]]])
        y_fill = np.concatenate([[0], y_parab, [0]])
        
        fig.add_trace(go.Scatter(
            x=x_fill, y=y_fill,
            fill='toself',
            fillcolor='rgba(0,255,0,0.3)',
            line=dict(color='green', width=0),
            name='Área Simpson' if i == 0 else '',
            showlegend=i == 0
        ))
    
    # Puntos de evaluación
    fig.add_trace(go.Scatter(
        x=x_simp, y=y_simp,
        mode='markers',
        name='Puntos de Evaluación',
        marker=dict(color='green', size=8)
    ))
    
    fig.update_layout(
        title="Aproximación por Regla de Simpson",
        xaxis_title="x",
        yaxis_title="f(x)",
        height=300,
        showlegend=False
    )
    
    st.plotly_chart(fig, use_container_width=True)

def create_convergence_comparison():
    """Crear gráfica de comparación de convergencia"""
    
    # Simular análisis de convergencia
    n_points = np.array([10, 20, 40, 80, 160, 320])
    h_values = 1.0 / n_points
    
    # Errores simulados (proporcionales a los órdenes teóricos)
    error_trapezoid = 0.1 * h_values**2
    error_simpson = 0.01 * h_values**4
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=n_points, y=error_trapezoid,
        mode='lines+markers',
        name='Regla del Trapecio (O(h²))',
        line=dict(color='red', width=2),
        marker=dict(size=8)
    ))
    
    fig.add_trace(go.Scatter(
        x=n_points, y=error_simpson,
        mode='lines+markers',
        name='Regla de Simpson (O(h⁴))',
        line=dict(color='blue', width=2),
        marker=dict(size=8)
    ))
    
    fig.update_layout(
        title="Convergencia de Métodos de Integración",
        xaxis_title="Número de Puntos",
        yaxis_title="Error Relativo",
        xaxis_type="log",
        yaxis_type="log",
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)

if __name__ == "__main__":
    main()