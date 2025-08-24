import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import seaborn as sns
from scipy import stats, signal
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
import warnings
warnings.filterwarnings('ignore')

# Configuración de la página
st.set_page_config(
    page_title="Análisis Avanzado de Datos",
    page_icon="📊",
    layout="wide"
)

def main():
    """
    Página de análisis avanzado de datos energéticos
    """
    
    st.title("📊 Análisis Avanzado de Datos Energéticos")
    st.markdown("### Análisis Estadístico y Visualizaciones Especializadas")
    
    # Verificar si hay datos cargados
    if 'df' not in st.session_state or st.session_state.get('df') is None:
        st.warning("⚠️ No hay datos cargados. Por favor, ve a la página principal y carga datos primero.")
        st.stop()
    
    df = st.session_state['df']
    
    # Sidebar para configuraciones de análisis
    st.sidebar.header("🔧 Configuración de Análisis")
    
    # Selección de tipo de análisis
    analisis_tipo = st.sidebar.selectbox(
        "Tipo de Análisis:",
        ["Análisis Estadístico Completo", "Análisis Temporal", "Análisis de Frecuencias", 
         "Análisis de Correlaciones", "Detección de Anomalías", "Análisis Predictivo"]
    )
    
    # Parámetros adicionales
    ventana_suavizado = st.sidebar.slider("Ventana de suavizado", 5, 50, 20)
    nivel_confianza = st.sidebar.slider("Nivel de confianza (%)", 90, 99, 95)
    
    # Crear tabs para diferentes análisis
    if analisis_tipo == "Análisis Estadístico Completo":
        show_statistical_analysis(df, ventana_suavizado, nivel_confianza)
    elif analisis_tipo == "Análisis Temporal":
        show_temporal_analysis(df, ventana_suavizado)
    elif analisis_tipo == "Análisis de Frecuencias":
        show_frequency_analysis(df)
    elif analisis_tipo == "Análisis de Correlaciones":
        show_correlation_analysis(df)
    elif analisis_tipo == "Detección de Anomalías":
        show_anomaly_detection(df, nivel_confianza)
    elif analisis_tipo == "Análisis Predictivo":
        show_predictive_analysis(df, ventana_suavizado)

def show_statistical_analysis(df, ventana_suavizado, nivel_confianza):
    """Mostrar análisis estadístico completo"""
    
    st.subheader("📈 Análisis Estadístico Completo")
    
    # Estadísticas descriptivas extendidas
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("#### 📋 Estadísticas Descriptivas Detalladas")
        
        stats_data = {
            'Métrica': ['Media', 'Mediana', 'Moda', 'Desviación Estándar', 'Varianza', 
                       'Asimetría', 'Curtosis', 'Rango', 'IQR', 'CV (%)'],
            'Valor': [
                df['consumo'].mean(),
                df['consumo'].median(),
                df['consumo'].mode().iloc[0] if not df['consumo'].mode().empty else np.nan,
                df['consumo'].std(),
                df['consumo'].var(),
                df['consumo'].skew(),
                df['consumo'].kurtosis(),
                df['consumo'].max() - df['consumo'].min(),
                df['consumo'].quantile(0.75) - df['consumo'].quantile(0.25),
                (df['consumo'].std() / df['consumo'].mean()) * 100
            ]
        }
        
        stats_df = pd.DataFrame(stats_data)
        stats_df['Valor'] = stats_df['Valor'].round(3)
        st.dataframe(stats_df, hide_index=True, use_container_width=True)
    
    with col2:
        st.markdown("#### 🎯 Interpretación Estadística")
        
        skewness = df['consumo'].skew()
        kurtosis = df['consumo'].kurtosis()
        cv = (df['consumo'].std() / df['consumo'].mean()) * 100
        
        if abs(skewness) < 0.5:
            skew_interp = "Distribución simétrica"
        elif skewness > 0.5:
            skew_interp = "Sesgo positivo (cola derecha)"
        else:
            skew_interp = "Sesgo negativo (cola izquierda)"
        
        if kurtosis < 3:
            kurt_interp = "Distribución platicúrtica"
        elif kurtosis > 3:
            kurt_interp = "Distribución leptocúrtica"
        else:
            kurt_interp = "Distribución mesocúrtica"
        
        if cv < 15:
            cv_interp = "Baja variabilidad"
        elif cv < 35:
            cv_interp = "Variabilidad moderada"
        else:
            cv_interp = "Alta variabilidad"
        
        st.info(f"""
        **Asimetría:** {skew_interp}
        
        **Curtosis:** {kurt_interp}
        
        **Variabilidad:** {cv_interp}
        """)
    
    # Gráfica 13: Análisis de distribución completo
    st.markdown("#### 📊 Gráfica 13: Análisis de Distribución Completa")
    
    fig_dist = make_subplots(
        rows=2, cols=2,
        subplot_titles=['Histograma con Curva Normal', 'Q-Q Plot', 'Box Plot Detallado', 'Densidad Kernel'],
        specs=[[{"secondary_y": True}, {"type": "scatter"}],
               [{"type": "box"}, {"type": "scatter"}]]
    )
    
    # Histograma con curva normal
    fig_dist.add_trace(
        go.Histogram(x=df['consumo'], nbinsx=30, name='Histograma', opacity=0.7),
        row=1, col=1
    )
    
    # Curva normal teórica
    x_norm = np.linspace(df['consumo'].min(), df['consumo'].max(), 100)
    y_norm = stats.norm.pdf(x_norm, df['consumo'].mean(), df['consumo'].std())
    y_norm_scaled = y_norm * len(df) * (df['consumo'].max() - df['consumo'].min()) / 30
    
    fig_dist.add_trace(
        go.Scatter(x=x_norm, y=y_norm_scaled, mode='lines', name='Normal Teórica'),
        row=1, col=1
    )
    
    # Q-Q Plot
    theoretical_quantiles = stats.norm.ppf(np.linspace(0.01, 0.99, len(df)))
    sample_quantiles = np.sort(df['consumo'])
    
    fig_dist.add_trace(
        go.Scatter(x=theoretical_quantiles, y=sample_quantiles, mode='markers', name='Q-Q Plot'),
        row=1, col=2
    )
    
    # Línea de referencia para Q-Q plot
    min_q, max_q = min(theoretical_quantiles), max(theoretical_quantiles)
    fig_dist.add_trace(
        go.Scatter(x=[min_q, max_q], y=[min_q*df['consumo'].std() + df['consumo'].mean(), 
                                        max_q*df['consumo'].std() + df['consumo'].mean()], 
                  mode='lines', name='Línea de Referencia'),
        row=1, col=2
    )
    
    # Box plot detallado
    fig_dist.add_trace(
        go.Box(y=df['consumo'], name='Distribución', boxpoints='outliers'),
        row=2, col=1
    )
    
    # Densidad kernel
    from scipy.stats import gaussian_kde
    kde = gaussian_kde(df['consumo'])
    x_kde = np.linspace(df['consumo'].min(), df['consumo'].max(), 200)
    y_kde = kde(x_kde)
    
    fig_dist.add_trace(
        go.Scatter(x=x_kde, y=y_kde, mode='lines', fill='tonexty', name='Densidad Kernel'),
        row=2, col=2
    )
    
    fig_dist.update_layout(height=800, showlegend=True, 
                          title_text="Análisis Completo de Distribución del Consumo")
    
    st.plotly_chart(fig_dist, use_container_width=True)
    
    # Test de normalidad
    st.markdown("#### 🧪 Tests de Normalidad")
    
    col1, col2, col3 = st.columns(3)
    
    # Shapiro-Wilk test
    if len(df) <= 5000:  # Shapiro-Wilk tiene límite de muestras
        shapiro_stat, shapiro_p = stats.shapiro(df['consumo'])
        with col1:
            st.metric("Shapiro-Wilk", f"p-value: {shapiro_p:.4f}", 
                     "Normal" if shapiro_p > 0.05 else "No Normal")
    
    # Kolmogorov-Smirnov test
    ks_stat, ks_p = stats.kstest(df['consumo'], 'norm', 
                                args=(df['consumo'].mean(), df['consumo'].std()))
    with col2:
        st.metric("Kolmogorov-Smirnov", f"p-value: {ks_p:.4f}", 
                 "Normal" if ks_p > 0.05 else "No Normal")
    
    # Anderson-Darling test
    ad_stat, ad_critical, ad_sig = stats.anderson(df['consumo'], 'norm')
    with col3:
        st.metric("Anderson-Darling", f"Estadístico: {ad_stat:.4f}", 
                 "Normal" if ad_stat < ad_critical[2] else "No Normal")

def show_temporal_analysis(df, ventana_suavizado):
    """Mostrar análisis temporal avanzado"""
    
    st.subheader("⏰ Análisis Temporal Avanzado")
    
    # Preparar datos temporales
    df_temp = df.copy()
    df_temp['media_movil'] = df_temp['consumo'].rolling(window=ventana_suavizado).mean()
    df_temp['std_movil'] = df_temp['consumo'].rolling(window=ventana_suavizado).std()
    df_temp['trend'] = signal.detrend(df_temp['consumo'])
    
    # Gráfica 14: Análisis de tendencias y estacionalidad
    st.markdown("#### 📈 Gráfica 14: Descomposición Temporal")
    
    fig_temporal = make_subplots(
        rows=4, cols=1,
        subplot_titles=['Serie Original', 'Tendencia (Media Móvil)', 'Componente Detrendizado', 'Volatilidad'],
        shared_xaxis=True,
        vertical_spacing=0.08
    )
    
    # Serie original
    fig_temporal.add_trace(
        go.Scatter(x=df_temp['tiempo'], y=df_temp['consumo'], mode='lines', name='Original'),
        row=1, col=1
    )
    
    # Tendencia
    fig_temporal.add_trace(
        go.Scatter(x=df_temp['tiempo'], y=df_temp['media_movil'], mode='lines', name='Tendencia'),
        row=2, col=1
    )
    
    # Componente detrendizado
    fig_temporal.add_trace(
        go.Scatter(x=df_temp['tiempo'], y=df_temp['trend'], mode='lines', name='Sin Tendencia'),
        row=3, col=1
    )
    
    # Volatilidad
    fig_temporal.add_trace(
        go.Scatter(x=df_temp['tiempo'], y=df_temp['std_movil'], mode='lines', name='Volatilidad'),
        row=4, col=1
    )
    
    fig_temporal.update_layout(height=800, title_text="Descomposición Temporal del Consumo Energético")
    st.plotly_chart(fig_temporal, use_container_width=True)
    
    # Gráfica 15: Análisis de autocorrelación
    st.markdown("#### 📈 Gráfica 15: Función de Autocorrelación")
    
    # Calcular autocorrelación
    max_lags = min(50, len(df) // 4)
    lags = range(1, max_lags)
    autocorrelations = []
    
    for lag in lags:
        corr = np.corrcoef(df['consumo'][:-lag], df['consumo'][lag:])[0, 1]
        autocorrelations.append(corr)
    
    fig_autocorr = go.Figure()
    
    fig_autocorr.add_trace(go.Bar(
        x=list(lags),
        y=autocorrelations,
        name='Autocorrelación'
    ))
    
    # Líneas de significancia
    n = len(df)
    confidence_interval = 1.96 / np.sqrt(n)
    fig_autocorr.add_hline(y=confidence_interval, line_dash="dash", line_color="red")
    fig_autocorr.add_hline(y=-confidence_interval, line_dash="dash", line_color="red")
    
    fig_autocorr.update_layout(
        title="Función de Autocorrelación del Consumo",
        xaxis_title="Lag (períodos)",
        yaxis_title="Correlación",
        height=400
    )
    
    st.plotly_chart(fig_autocorr, use_container_width=True)
    
    # Análisis de ciclos
    st.markdown("#### 🔄 Análisis de Ciclos")
    
    col1, col2, col3 = st.columns(3)
    
    # Detectar periodicidad dominante
    fft = np.fft.fft(df['consumo'])
    freqs = np.fft.fftfreq(len(df))
    
    # Encontrar frecuencia dominante
    dominant_freq_idx = np.argmax(np.abs(fft[1:len(fft)//2])) + 1
    dominant_period = 1 / freqs[dominant_freq_idx] if freqs[dominant_freq_idx] != 0 else np.inf
    
    with col1:
        st.metric("Período Dominante", f"{dominant_period:.1f} unidades de tiempo")
    
    with col2:
        lag_max_corr = lags[np.argmax(autocorrelations)]
        st.metric("Lag de Máxima Correlación", f"{lag_max_corr} períodos")
    
    with col3:
        max_autocorr = max(autocorrelations)
        st.metric("Máxima Autocorrelación", f"{max_autocorr:.3f}")

def show_frequency_analysis(df):
    """Mostrar análisis de frecuencias"""
    
    st.subheader("🎵 Análisis de Frecuencias")
    
    # Análisis espectral
    consumption = df['consumo'].values
    time = df['tiempo'].values
    
    # FFT
    fft = np.fft.fft(consumption)
    freqs = np.fft.fftfreq(len(consumption), d=np.mean(np.diff(time)))
    power_spectrum = np.abs(fft)**2
    
    # Solo frecuencias positivas
    positive_freqs = freqs[:len(freqs)//2]
    positive_power = power_spectrum[:len(power_spectrum)//2]
    
    # Gráfica 16: Espectro de potencia
    st.markdown("#### 📈 Gráfica 16: Análisis Espectral")
    
    fig_spectrum = make_subplots(
        rows=2, cols=1,
        subplot_titles=['Espectro de Potencia Completo', 'Espectro de Potencia (Zoom)']
    )
    
    # Espectro completo
    fig_spectrum.add_trace(
        go.Scatter(x=positive_freqs, y=positive_power, mode='lines', name='Espectro Completo'),
        row=1, col=1
    )
    
    # Zoom en frecuencias bajas
    low_freq_mask = positive_freqs <= np.percentile(positive_freqs, 10)
    fig_spectrum.add_trace(
        go.Scatter(x=positive_freqs[low_freq_mask], y=positive_power[low_freq_mask], 
                  mode='lines', name='Frecuencias Bajas'),
        row=2, col=1
    )
    
    fig_spectrum.update_layout(height=600, title_text="Análisis Espectral del Consumo Energético")
    st.plotly_chart(fig_spectrum, use_container_width=True)
    
    # Gráfica 17: Espectrograma
    st.markdown("#### 📈 Gráfica 17: Espectrograma (Análisis Tiempo-Frecuencia)")
    
    # Calcular espectrograma
    nperseg = min(256, len(consumption) // 8)
    f, t, Sxx = signal.spectrogram(consumption, nperseg=nperseg)
    
    fig_spectrogram = go.Figure(data=go.Heatmap(
        z=10 * np.log10(Sxx),
        x=t,
        y=f,
        colorscale='Viridis',
        hovertemplate='Tiempo: %{x:.2f}<br>Frecuencia: %{y:.4f}<br>Potencia: %{z:.2f} dB<extra></extra>'
    ))
    
    fig_spectrogram.update_layout(
        title="Espectrograma del Consumo Energético",
        xaxis_title="Tiempo",
        yaxis_title="Frecuencia",
        height=500
    )
    
    st.plotly_chart(fig_spectrogram, use_container_width=True)
    
    # Identificar frecuencias dominantes
    st.markdown("#### 🎯 Frecuencias Dominantes")
    
    # Top 5 frecuencias
    top_indices = np.argsort(positive_power)[-5:][::-1]
    
    freq_data = []
    for i, idx in enumerate(top_indices):
        freq = positive_freqs[idx]
        power = positive_power[idx]
        period = 1/freq if freq != 0 else np.inf
        freq_data.append({
            'Ranking': f"#{i+1}",
            'Frecuencia': f"{freq:.6f}",
            'Período': f"{period:.2f}" if period != np.inf else "∞",
            'Potencia': f"{power:.2e}"
        })
    
    freq_df = pd.DataFrame(freq_data)
    st.dataframe(freq_df, hide_index=True, use_container_width=True)

def show_correlation_analysis(df):
    """Mostrar análisis de correlaciones"""
    
    st.subheader("🔗 Análisis de Correlaciones")
    
    # Crear variables adicionales para análisis
    df_corr = df.copy()
    df_corr['consumo_lag1'] = df_corr['consumo'].shift(1)
    df_corr['consumo_lag2'] = df_corr['consumo'].shift(2)
    df_corr['media_movil_5'] = df_corr['consumo'].rolling(5).mean()
    df_corr['media_movil_10'] = df_corr['consumo'].rolling(10).mean()
    df_corr['diferencia'] = df_corr['consumo'].diff()
    df_corr['hora_dia'] = df_corr['tiempo'] % 24
    df_corr['dia_semana'] = (df_corr['tiempo'] / 24).astype(int) % 7
    
    # Eliminar NaN
    df_corr = df_corr.dropna()
    
    # Gráfica 18: Matriz de correlación
    st.markdown("#### 📈 Gráfica 18: Matriz de Correlación")
    
    correlation_matrix = df_corr[['consumo', 'consumo_lag1', 'consumo_lag2', 
                                 'media_movil_5', 'media_movil_10', 'diferencia',
                                 'hora_dia', 'dia_semana']].corr()
    
    fig_corr = go.Figure(data=go.Heatmap(
        z=correlation_matrix.values,
        x=correlation_matrix.columns,
        y=correlation_matrix.columns,
        colorscale='RdBu',
        zmid=0,
        text=correlation_matrix.round(3).values,
        texttemplate="%{text}",
        textfont={"size": 10},
        hovertemplate='%{x} vs %{y}<br>Correlación: %{z:.3f}<extra></extra>'
    ))
    
    fig_corr.update_layout(
        title="Matriz de Correlación de Variables Energéticas",
        height=600
    )
    
    st.plotly_chart(fig_corr, use_container_width=True)
    
    # Gráfica 19: Scatter plots de correlaciones principales
    st.markdown("#### 📈 Gráfica 19: Análisis de Correlaciones Principales")
    
    fig_scatter = make_subplots(
        rows=2, cols=2,
        subplot_titles=['Consumo vs Lag-1', 'Consumo vs Media Móvil', 
                       'Consumo vs Hora del Día', 'Diferencias vs Tiempo']
    )
    
    # Consumo vs Lag-1
    fig_scatter.add_trace(
        go.Scatter(x=df_corr['consumo_lag1'], y=df_corr['consumo'], mode='markers',
                  name='Lag-1', opacity=0.6),
        row=1, col=1
    )
    
    # Consumo vs Media Móvil
    fig_scatter.add_trace(
        go.Scatter(x=df_corr['media_movil_10'], y=df_corr['consumo'], mode='markers',
                  name='Media Móvil', opacity=0.6),
        row=1, col=2
    )
    
    # Consumo vs Hora del día
    fig_scatter.add_trace(
        go.Scatter(x=df_corr['hora_dia'], y=df_corr['consumo'], mode='markers',
                  name='Hora del Día', opacity=0.6),
        row=2, col=1
    )
    
    # Diferencias vs Tiempo
    fig_scatter.add_trace(
        go.Scatter(x=df_corr['tiempo'], y=df_corr['diferencia'], mode='markers',
                  name='Diferencias', opacity=0.6),
        row=2, col=2
    )
    
    fig_scatter.update_layout(height=600, title_text="Análisis de Correlaciones Principales")
    st.plotly_chart(fig_scatter, use_container_width=True)

def show_anomaly_detection(df, nivel_confianza):
    """Mostrar detección de anomalías"""
    
    st.subheader("🚨 Detección de Anomalías")
    
    # Método 1: Z-Score
    z_scores = np.abs(stats.zscore(df['consumo']))
    z_threshold = stats.norm.ppf((nivel_confianza + 100) / 200)  # Convertir % a z-score
    z_anomalies = z_scores > z_threshold
    
    # Método 2: IQR
    Q1 = df['consumo'].quantile(0.25)
    Q3 = df['consumo'].quantile(0.75)
    IQR = Q3 - Q1
    iqr_lower = Q1 - 1.5 * IQR
    iqr_upper = Q3 + 1.5 * IQR
    iqr_anomalies = (df['consumo'] < iqr_lower) | (df['consumo'] > iqr_upper)
    
    # Método 3: Isolation Forest
    from sklearn.ensemble import IsolationForest
    isolation_forest = IsolationForest(contamination=0.1, random_state=42)
    isolation_anomalies = isolation_forest.fit_predict(df[['consumo']].values) == -1
    
    # Gráfica 20: Detección de anomalías
    st.markdown("#### 📈 Gráfica 20: Comparación de Métodos de Detección")
    
    fig_anomalies = make_subplots(
        rows=3, cols=1,
        subplot_titles=['Método Z-Score', 'Método IQR', 'Isolation Forest'],
        shared_xaxis=True
    )
    
    # Z-Score
    fig_anomalies.add_trace(
        go.Scatter(x=df['tiempo'], y=df['consumo'], mode='lines', name='Consumo Normal',
                  line=dict(color='blue')),
        row=1, col=1
    )
    fig_anomalies.add_trace(
        go.Scatter(x=df.loc[z_anomalies, 'tiempo'], y=df.loc[z_anomalies, 'consumo'], 
                  mode='markers', name='Anomalías Z-Score', marker=dict(color='red', size=8)),
        row=1, col=1
    )
    
    # IQR
    fig_anomalies.add_trace(
        go.Scatter(x=df['tiempo'], y=df['consumo'], mode='lines', name='Consumo Normal',
                  line=dict(color='blue'), showlegend=False),
        row=2, col=1
    )
    fig_anomalies.add_trace(
        go.Scatter(x=df.loc[iqr_anomalies, 'tiempo'], y=df.loc[iqr_anomalies, 'consumo'], 
                  mode='markers', name='Anomalías IQR', marker=dict(color='orange', size=8)),
        row=2, col=1
    )
    
    # Isolation Forest
    fig_anomalies.add_trace(
        go.Scatter(x=df['tiempo'], y=df['consumo'], mode='lines', name='Consumo Normal',
                  line=dict(color='blue'), showlegend=False),
        row=3, col=1
    )
    fig_anomalies.add_trace(
        go.Scatter(x=df.loc[isolation_anomalies, 'tiempo'], y=df.loc[isolation_anomalies, 'consumo'], 
                  mode='markers', name='Anomalías Isolation Forest', marker=dict(color='green', size=8)),
        row=3, col=1
    )
    
    fig_anomalies.update_layout(height=800, title_text="Comparación de Métodos de Detección de Anomalías")
    st.plotly_chart(fig_anomalies, use_container_width=True)
    
    # Resumen de anomalías
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Z-Score", f"{np.sum(z_anomalies)} anomalías", 
                 f"{(np.sum(z_anomalies)/len(df)*100):.1f}%")
    
    with col2:
        st.metric("IQR", f"{np.sum(iqr_anomalies)} anomalías", 
                 f"{(np.sum(iqr_anomalies)/len(df)*100):.1f}%")
    
    with col3:
        st.metric("Isolation Forest", f"{np.sum(isolation_anomalies)} anomalías", 
                 f"{(np.sum(isolation_anomalies)/len(df)*100):.1f}%")

def show_predictive_analysis(df, ventana_suavizado):
    """Mostrar análisis predictivo"""
    
    st.subheader("🔮 Análisis Predictivo")
    
    # Preparar datos para predicción
    from sklearn.linear_model import LinearRegression
    from sklearn.preprocessing import PolynomialFeatures
    from sklearn.metrics import mean_squared_error, r2_score
    
    # Crear características temporales
    X = df['tiempo'].values.reshape(-1, 1)
    y = df['consumo'].values
    
    # División de datos
    split_point = int(0.8 * len(df))
    X_train, X_test = X[:split_point], X[split_point:]
    y_train, y_test = y[:split_point], y[split_point:]
    
    # Modelos
    models = {}
    
    # Modelo lineal
    linear_model = LinearRegression()
    linear_model.fit(X_train, y_train)
    models['Lineal'] = linear_model
    
    # Modelo polinomial grado 2
    poly_features = PolynomialFeatures(degree=2)
    X_train_poly = poly_features.fit_transform(X_train)
    X_test_poly = poly_features.transform(X_test)
    
    poly_model = LinearRegression()
    poly_model.fit(X_train_poly, y_train)
    models['Polinomial'] = (poly_model, poly_features)
    
    # Gráfica 21: Modelos predictivos
    st.markdown("#### 📈 Gráfica 21: Modelos Predictivos")
    
    fig_pred = go.Figure()
    
    # Datos originales
    fig_pred.add_trace(go.Scatter(
        x=df['tiempo'], y=df['consumo'],
        mode='lines', name='Datos Originales', line=dict(color='blue')
    ))
    
    # Predicciones lineales
    y_pred_linear = linear_model.predict(X)
    fig_pred.add_trace(go.Scatter(
        x=df['tiempo'], y=y_pred_linear,
        mode='lines', name='Modelo Lineal', line=dict(color='red', dash='dash')
    ))
    
    # Predicciones polinomiales
    X_poly = poly_features.transform(X)
    y_pred_poly = poly_model.predict(X_poly)
    fig_pred.add_trace(go.Scatter(
        x=df['tiempo'], y=y_pred_poly,
        mode='lines', name='Modelo Polinomial', line=dict(color='green', dash='dot')
    ))
    
    # Línea de división train/test
    fig_pred.add_vline(x=df['tiempo'].iloc[split_point], 
                      line_dash="dash", line_color="gray",
                      annotation_text="División Train/Test")
    
    fig_pred.update_layout(
        title="Modelos Predictivos del Consumo Energético",
        xaxis_title="Tiempo",
        yaxis_title="Consumo (kW)",
        height=500
    )
    
    st.plotly_chart(fig_pred, use_container_width=True)
    
    # Métricas de los modelos
    st.markdown("#### 📊 Métricas de Rendimiento")
    
    # Calcular métricas
    y_pred_linear_test = linear_model.predict(X_test)
    y_pred_poly_test = poly_model.predict(X_test_poly)
    
    metrics_data = {
        'Modelo': ['Lineal', 'Polinomial'],
        'RMSE': [
            np.sqrt(mean_squared_error(y_test, y_pred_linear_test)),
            np.sqrt(mean_squared_error(y_test, y_pred_poly_test))
        ],
        'R²': [
            r2_score(y_test, y_pred_linear_test),
            r2_score(y_test, y_pred_poly_test)
        ],
        'MAE': [
            np.mean(np.abs(y_test - y_pred_linear_test)),
            np.mean(np.abs(y_test - y_pred_poly_test))
        ]
    }
    
    metrics_df = pd.DataFrame(metrics_data)
    metrics_df = metrics_df.round(3)
    st.dataframe(metrics_df, hide_index=True, use_container_width=True)
    
    # Proyección futura
    st.markdown("#### 🔮 Proyección Futura")
    
    proyeccion_horas = st.slider("Horas a proyectar", 1, 48, 12)
    
    # Crear tiempo futuro
    tiempo_futuro = np.linspace(df['tiempo'].max(), df['tiempo'].max() + proyeccion_horas, 50)
    X_futuro = tiempo_futuro.reshape(-1, 1)
    
    # Predicciones futuras
    y_futuro_linear = linear_model.predict(X_futuro)
    X_futuro_poly = poly_features.transform(X_futuro)
    y_futuro_poly = poly_model.predict(X_futuro_poly)
    
    # Gráfica 22: Proyección futura
    fig_futuro = go.Figure()
    
    # Datos históricos
    fig_futuro.add_trace(go.Scatter(
        x=df['tiempo'], y=df['consumo'],
        mode='lines', name='Datos Históricos', line=dict(color='blue')
    ))
    
    # Proyección lineal
    fig_futuro.add_trace(go.Scatter(
        x=tiempo_futuro, y=y_futuro_linear,
        mode='lines', name='Proyección Lineal', line=dict(color='red', dash='dash')
    ))
    
    # Proyección polinomial
    fig_futuro.add_trace(go.Scatter(
        x=tiempo_futuro, y=y_futuro_poly,
        mode='lines', name='Proyección Polinomial', line=dict(color='green', dash='dot')
    ))
    
    fig_futuro.update_layout(
        title=f"Proyección del Consumo Energético - Próximas {proyeccion_horas} Horas",
        xaxis_title="Tiempo",
        yaxis_title="Consumo (kW)",
        height=500
    )
    
    st.plotly_chart(fig_futuro, use_container_width=True)

if __name__ == "__main__":
    main()
