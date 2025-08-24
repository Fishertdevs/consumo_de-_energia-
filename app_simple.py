import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# Configuración de la página
st.set_page_config(
    page_title="Análisis de Consumo Energético",
    page_icon="⚡",
    layout="wide"
)

st.title("⚡ Análisis de Consumo Energético Industrial")
st.markdown("### Análisis usando Métodos de Integración Numérica")

# Funciones de integración numérica
def trapecio_simple(x, y):
    """Regla del trapecio para integración numérica"""
    if len(x) != len(y) or len(x) < 2:
        return 0
    
    total = 0
    for i in range(len(x) - 1):
        h = x[i + 1] - x[i]
        total += h * (y[i] + y[i + 1]) / 2
    return total

def simpson_simple(x, y):
    """Regla de Simpson para integración numérica"""
    if len(x) != len(y) or len(x) < 3:
        return 0
    
    n = len(x) - 1
    if n % 2 != 0:  # Si n no es par, usar solo n-1 puntos
        n -= 1
        x = x[:n+1]
        y = y[:n+1]
    
    h = (x[-1] - x[0]) / n
    
    # Suma de términos pares
    suma_pares = sum(y[2*i] for i in range(1, n//2))
    
    # Suma de términos impares
    suma_impares = sum(y[2*i-1] for i in range(1, (n//2)+1))
    
    integral = (h/3) * (y[0] + 4*suma_impares + 2*suma_pares + y[n])
    return integral

def generar_datos_simulados(horas=24):
    """Genera datos simulados de consumo energético"""
    tiempo = np.linspace(0, horas, horas*4)  # Un punto cada 15 minutos
    
    # Patrón base con variaciones
    base = 50 + 30 * np.sin(2 * np.pi * tiempo / 24)  # Ciclo diario
    picos = 20 * np.sin(4 * np.pi * tiempo / 24)  # Picos adicionales
    ruido = np.random.normal(0, 5, len(tiempo))  # Ruido aleatorio
    
    consumo = base + picos + ruido
    consumo = np.maximum(consumo, 10)  # Mínimo 10 kW
    
    return pd.DataFrame({
        'tiempo': tiempo,
        'consumo': consumo
    })

# Sidebar para configuración
st.sidebar.header("⚙️ Configuración")

# Opción de datos
opcion_datos = st.sidebar.radio(
    "Fuente de datos:",
    ["Generar datos simulados", "Subir archivo CSV"]
)

df = None

if opcion_datos == "Subir archivo CSV":
    archivo = st.sidebar.file_uploader(
        "Subir archivo CSV",
        type=['csv'],
        help="El archivo debe tener columnas 'tiempo' y 'consumo'"
    )
    
    if archivo:
        try:
            df = pd.read_csv(archivo)
            if 'tiempo' not in df.columns or 'consumo' not in df.columns:
                st.error("El archivo debe tener columnas 'tiempo' y 'consumo'")
                df = None
            else:
                st.sidebar.success(f"Archivo cargado: {len(df)} puntos")
        except Exception as e:
            st.error(f"Error al cargar archivo: {e}")

else:
    horas = st.sidebar.slider("Horas de simulación", 12, 48, 24)
    if st.sidebar.button("Generar datos"):
        df = generar_datos_simulados(horas)
        st.sidebar.success(f"Datos generados: {len(df)} puntos")

# Análisis principal
if df is not None and len(df) > 1:
    
    # Limpiar datos
    df = df.dropna()
    df = df[df['consumo'] > 0]
    
    if len(df) < 2:
        st.error("Datos insuficientes para el análisis")
    else:
        # Mostrar datos básicos
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("📊 Total de puntos", len(df))
        
        with col2:
            st.metric("⚡ Consumo promedio", f"{df['consumo'].mean():.1f} kW")
        
        with col3:
            st.metric("📈 Consumo máximo", f"{df['consumo'].max():.1f} kW")
        
        # Gráfica de consumo
        st.subheader("📈 Consumo Energético en el Tiempo")
        
        fig = px.line(df, x='tiempo', y='consumo', 
                     title="Consumo Energético vs Tiempo",
                     labels={'tiempo': 'Tiempo (horas)', 'consumo': 'Consumo (kW)'})
        fig.update_traces(line_color='#1f77b4')
        st.plotly_chart(fig, use_container_width=True)
        
        # Cálculos de integración
        st.subheader("🧮 Cálculo de Consumo Total")
        
        x = np.array(df['tiempo'])
        y = np.array(df['consumo'])
        
        # Botón para calcular
        if st.button("Calcular Consumo Total", type="primary"):
            
            # Cálculos
            resultado_trapecio = trapecio_simple(x, y)
            resultado_simpson = simpson_simple(x, y)
            
            # Mostrar resultados
            col1, col2 = st.columns(2)
            
            with col1:
                st.info("**Método del Trapecio**")
                st.metric("Consumo Total", f"{resultado_trapecio:.2f} kWh")
                
                # Explicación simple
                st.write("📐 **¿Cómo funciona?**")
                st.write("Divide el área bajo la curva en trapecios y suma sus áreas.")
            
            with col2:
                st.info("**Método de Simpson**")
                st.metric("Consumo Total", f"{resultado_simpson:.2f} kWh")
                
                # Explicación simple
                st.write("📊 **¿Cómo funciona?**")
                st.write("Usa parábolas para aproximar mejor las curvas suaves.")
            
            # Comparación
            if resultado_trapecio > 0 and resultado_simpson > 0:
                diferencia = abs(resultado_simpson - resultado_trapecio)
                porcentaje = (diferencia / resultado_trapecio) * 100
                
                st.markdown("---")
                st.subheader("🔍 Comparación de Métodos")
                st.write(f"**Diferencia:** {diferencia:.2f} kWh ({porcentaje:.2f}%)")
                
                if porcentaje < 2:
                    st.success("✅ Ambos métodos dan resultados muy similares")
                elif porcentaje < 10:
                    st.warning("⚠️ Diferencia moderada entre métodos")
                else:
                    st.error("❌ Gran diferencia - revisar datos")
            
            # Gráfica comparativa
            st.subheader("📊 Visualización de los Métodos")
            
            # Crear gráfica con áreas
            fig = go.Figure()
            
            # Línea original
            fig.add_trace(go.Scatter(x=x, y=y, mode='lines', name='Consumo Real', 
                                   line=dict(color='blue', width=3)))
            
            # Área bajo la curva
            fig.add_trace(go.Scatter(x=x, y=y, fill='tozeroy', fillcolor='rgba(0,100,255,0.2)',
                                   mode='none', name='Área = Consumo Total'))
            
            fig.update_layout(
                title="Área bajo la curva = Consumo Total de Energía",
                xaxis_title="Tiempo (horas)",
                yaxis_title="Consumo (kW)",
                height=400
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
            # Información adicional
            st.markdown("---")
            st.subheader("ℹ️ Información Adicional")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**📊 Estadísticas básicas:**")
                st.write(f"• Tiempo total: {x[-1] - x[0]:.1f} horas")
                st.write(f"• Consumo mínimo: {np.min(y):.1f} kW")
                st.write(f"• Desviación estándar: {np.std(y):.1f} kW")
            
            with col2:
                st.write("**🎯 ¿Por qué integrar?**")
                st.write("• El consumo varía con el tiempo")
                st.write("• La integral nos da el total exacto")
                st.write("• Útil para facturación y eficiencia")

else:
    st.info("👆 Selecciona una fuente de datos en la barra lateral para comenzar")

# Footer
st.markdown("---")
st.markdown("**Análisis de Consumo Energético Industrial** | Métodos de Integración Numérica")