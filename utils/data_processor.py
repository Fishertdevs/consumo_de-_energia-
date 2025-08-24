import pandas as pd
import numpy as np
import streamlit as st
from typing import Tuple, Optional

class DataProcessor:
    """
    Clase para procesar y manipular datos de consumo energético
    Maneja la carga de archivos CSV y generación de datos simulados
    """
    
    def __init__(self):
        """Inicializar el procesador de datos"""
        pass
    
    def load_csv_data(self, uploaded_file) -> pd.DataFrame:
        """
        Cargar y validar datos desde un archivo CSV
        
        Args:
            uploaded_file: Archivo CSV subido por el usuario
            
        Returns:
            DataFrame con datos validados y procesados
            
        Raises:
            ValueError: Si el formato del archivo no es válido
        """
        try:
            # Leer archivo CSV
            df = pd.read_csv(uploaded_file)
            
            # Validar columnas requeridas
            required_columns = ['tiempo', 'consumo']
            missing_columns = [col for col in required_columns if col not in df.columns]
            
            if missing_columns:
                raise ValueError(f"Faltan columnas requeridas: {missing_columns}")
            
            # Validar que no haya valores nulos
            if df.isnull().any().any():
                st.warning("⚠️ Se encontraron valores nulos, se eliminarán automáticamente")
                df = df.dropna()
            
            # Validar tipos de datos
            df['tiempo'] = pd.to_numeric(df['tiempo'], errors='coerce')
            df['consumo'] = pd.to_numeric(df['consumo'], errors='coerce')
            
            # Eliminar filas con errores de conversión
            df = df.dropna()
            
            # Validar rango de valores
            if df['consumo'].min() < 0:
                raise ValueError("Los valores de consumo no pueden ser negativos")
            
            if len(df) < 10:
                raise ValueError("El archivo debe contener al menos 10 registros válidos")
            
            # Ordenar por tiempo
            df = df.sort_values('tiempo').reset_index(drop=True)
            
            return df
            
        except Exception as e:
            raise ValueError(f"Error al procesar archivo: {str(e)}")
    
    def generate_simulated_data(self, num_points: int, time_range: float, 
                              base_consumption: float, noise_level: float) -> pd.DataFrame:
        """
        Generar datos simulados de consumo energético con patrones realistas
        
        Args:
            num_points: Número de puntos a generar
            time_range: Rango temporal en horas
            base_consumption: Consumo base en kW
            noise_level: Nivel de ruido como porcentaje
            
        Returns:
            DataFrame con datos simulados
        """
        
        # Generar vector de tiempo uniforme
        tiempo = np.linspace(0, time_range, num_points)
        
        # Patrón base sinusoidal para simular ciclos de trabajo
        patron_diario = np.sin(2 * np.pi * tiempo / 24) * 0.3
        
        # Patrón de alta frecuencia para variaciones rápidas
        patron_rapido = np.sin(2 * np.pi * tiempo * 3) * 0.1
        
        # Picos aleatorios para simular arranques de maquinaria
        picos_aleatorios = np.zeros(num_points)
        num_picos = np.random.randint(3, 8)  # Entre 3 y 8 picos
        
        for _ in range(num_picos):
            posicion_pico = np.random.randint(0, num_points)
            ancho_pico = np.random.randint(5, 20)  # Ancho del pico
            intensidad_pico = np.random.uniform(0.5, 1.2)  # Intensidad del pico
            
            # Crear pico gaussiano
            inicio = max(0, posicion_pico - ancho_pico)
            fin = min(num_points, posicion_pico + ancho_pico)
            
            x = np.arange(inicio, fin)
            pico = intensidad_pico * np.exp(-0.5 * ((x - posicion_pico) / (ancho_pico/3))**2)
            picos_aleatorios[inicio:fin] += pico
        
        # Ruido aleatorio
        ruido = np.random.normal(0, noise_level/100, num_points)
        
        # Combinar todos los componentes
        consumo = base_consumption * (1 + patron_diario + patron_rapido + picos_aleatorios + ruido)
        
        # Asegurar que no hay valores negativos
        consumo = np.maximum(consumo, base_consumption * 0.1)
        
        # Crear DataFrame
        df = pd.DataFrame({
            'tiempo': tiempo,
            'consumo': consumo
        })
        
        return df
    
    def apply_optimization(self, df: pd.DataFrame, peaks_data: pd.DataFrame, 
                          reduction_percentage: float) -> pd.DataFrame:
        """
        Aplicar optimización simulada reduciendo picos de consumo
        
        Args:
            df: DataFrame original con datos de consumo
            peaks_data: DataFrame con información de picos detectados
            reduction_percentage: Porcentaje de reducción a aplicar
            
        Returns:
            DataFrame optimizado con picos reducidos
        """
        
        # Crear copia del DataFrame original
        optimized_df = df.copy()
        
        if len(peaks_data) == 0:
            return optimized_df
        
        # Factor de reducción
        reduction_factor = 1 - (reduction_percentage / 100)
        
        # Aplicar reducción en zona de influencia de cada pico
        for _, peak in peaks_data.iterrows():
            peak_time = peak['tiempo']
            peak_consumption = peak['consumo']
            
            # Encontrar índice del pico en el DataFrame original
            peak_idx = df.loc[df['tiempo'] == peak_time].index[0]
            
            # Definir zona de influencia alrededor del pico (±5% del total de puntos)
            influence_range = max(5, len(df) // 40)
            start_idx = max(0, peak_idx - influence_range)
            end_idx = min(len(df), peak_idx + influence_range + 1)
            
            # Aplicar reducción gradual en la zona de influencia
            for i in range(start_idx, end_idx):
                # Calcular factor de distancia (más cerca del pico = mayor reducción)
                distance = abs(i - peak_idx)
                distance_factor = max(0, 1 - (distance / influence_range))
                
                # Aplicar reducción ponderada por distancia
                current_reduction = reduction_factor + (1 - reduction_factor) * (1 - distance_factor)
                optimized_df.loc[i, 'consumo'] *= current_reduction
        
        return optimized_df
    
    def validate_data_quality(self, df: pd.DataFrame) -> dict:
        """
        Evaluar la calidad de los datos cargados
        
        Args:
            df: DataFrame con datos de consumo
            
        Returns:
            Diccionario con métricas de calidad
        """
        
        quality_metrics = {
            'total_points': len(df),
            'missing_values': df.isnull().sum().sum(),
            'negative_values': (df['consumo'] < 0).sum(),
            'time_gaps': 0,
            'outliers': 0,
            'data_quality_score': 0
        }
        
        # Detectar gaps temporales
        time_diff = np.diff(df['tiempo'])
        median_diff = np.median(time_diff)
        large_gaps = np.sum(time_diff > median_diff * 3)
        quality_metrics['time_gaps'] = large_gaps
        
        # Detectar outliers usando regla IQR
        Q1 = df['consumo'].quantile(0.25)
        Q3 = df['consumo'].quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        outliers = ((df['consumo'] < lower_bound) | (df['consumo'] > upper_bound)).sum()
        quality_metrics['outliers'] = outliers
        
        # Calcular score de calidad (0-100)
        penalties = 0
        penalties += quality_metrics['missing_values'] * 2
        penalties += quality_metrics['negative_values'] * 5
        penalties += quality_metrics['time_gaps'] * 3
        penalties += quality_metrics['outliers'] * 1
        
        max_penalties = len(df) * 0.1  # 10% del total como máximo
        quality_score = max(0, 100 - (penalties / max_penalties) * 100)
        quality_metrics['data_quality_score'] = quality_score
        
        return quality_metrics
    
    def preprocess_for_integration(self, df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """
        Preparar datos para métodos de integración numérica
        
        Args:
            df: DataFrame con datos de consumo
            
        Returns:
            Tupla con arrays de tiempo y consumo preparados
        """
        
        # Asegurar que los datos estén ordenados por tiempo
        df_sorted = df.sort_values('tiempo').reset_index(drop=True)
        
        # Extraer arrays numpy para mejor rendimiento
        time_array = df_sorted['tiempo'].values
        consumption_array = df_sorted['consumo'].values
        
        # Validar que no hay valores infinitos o NaN
        time_array = np.nan_to_num(time_array, nan=0.0, posinf=0.0, neginf=0.0)
        consumption_array = np.nan_to_num(consumption_array, nan=0.0, posinf=0.0, neginf=0.0)
        
        return time_array, consumption_array
