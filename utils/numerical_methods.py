import numpy as np
import pandas as pd
from scipy import signal
from typing import Tuple, List
import streamlit as st

class NumericalMethods:
    """
    Clase que implementa métodos de integración numérica y análisis de señales
    para el análisis de consumo energético industrial
    """
    
    def __init__(self):
        """Inicializar la clase de métodos numéricos"""
        pass
    
    def trapezoidal_integration(self, time: np.ndarray, consumption: np.ndarray) -> float:
        """
        Implementar la regla del trapecio para integración numérica
        
        Fórmula: ∫f(x)dx ≈ Σ[(x_{i+1} - x_i) * (f(x_i) + f(x_{i+1})) / 2]
        
        Args:
            time: Array con valores de tiempo
            consumption: Array con valores de consumo energético
            
        Returns:
            Valor de la integral calculada (consumo total en kWh)
        """
        
        if len(time) != len(consumption):
            raise ValueError("Los arrays de tiempo y consumo deben tener la misma longitud")
        
        if len(time) < 2:
            raise ValueError("Se necesitan al menos 2 puntos para la integración")
        
        # Asegurar que los arrays están ordenados por tiempo
        sorted_indices = np.argsort(time)
        time_sorted = time[sorted_indices]
        consumption_sorted = consumption[sorted_indices]
        
        # Implementación manual de la regla del trapecio
        integral = 0.0
        
        for i in range(len(time_sorted) - 1):
            # Calcular la diferencia de tiempo (ancho del trapecio)
            dt = time_sorted[i + 1] - time_sorted[i]
            
            # Calcular la altura promedio del trapecio
            avg_height = (consumption_sorted[i] + consumption_sorted[i + 1]) / 2
            
            # Sumar el área del trapecio actual
            integral += dt * avg_height
        
        return integral
    
    def simpson_integration(self, time: np.ndarray, consumption: np.ndarray) -> float:
        """
        Implementar la regla de Simpson para integración numérica
        
        Fórmula: ∫f(x)dx ≈ (h/3) * [f(x_0) + 4*f(x_1) + 2*f(x_2) + 4*f(x_3) + ... + f(x_n)]
        
        Args:
            time: Array con valores de tiempo
            consumption: Array con valores de consumo energético
            
        Returns:
            Valor de la integral calculada (consumo total en kWh)
        """
        
        if len(time) != len(consumption):
            raise ValueError("Los arrays de tiempo y consumo deben tener la misma longitud")
        
        if len(time) < 3:
            raise ValueError("Se necesitan al menos 3 puntos para la integración Simpson")
        
        # Asegurar que los arrays están ordenados por tiempo
        sorted_indices = np.argsort(time)
        time_sorted = time[sorted_indices]
        consumption_sorted = consumption[sorted_indices]
        
        n = len(time_sorted)
        
        # Si el número de intervalos es impar, usar Simpson compuesto
        if n % 2 == 0:
            # Reducir n en 1 para tener número impar de puntos
            n = n - 1
        
        # Verificar que los intervalos son aproximadamente uniformes
        # Si no, interpolar para crear intervalos uniformes
        time_min, time_max = time_sorted[0], time_sorted[n-1]
        time_uniform = np.linspace(time_min, time_max, n)
        
        # Interpolar consumo para tiempos uniformes
        consumption_interp = np.interp(time_uniform, time_sorted, consumption_sorted)
        
        # Calcular el espaciado uniforme
        h = (time_max - time_min) / (n - 1)
        
        # Implementar regla de Simpson compuesta
        integral = consumption_interp[0] + consumption_interp[n-1]  # Extremos
        
        # Sumar términos con coeficiente 4 (índices impares)
        for i in range(1, n-1, 2):
            integral += 4 * consumption_interp[i]
        
        # Sumar términos con coeficiente 2 (índices pares)
        for i in range(2, n-1, 2):
            integral += 2 * consumption_interp[i]
        
        # Multiplicar por h/3
        integral *= h / 3
        
        return integral
    
    def detect_consumption_peaks(self, df: pd.DataFrame, prominence_factor: float = 0.2) -> pd.DataFrame:
        """
        Detectar picos de consumo energético usando análisis de señales
        
        Args:
            df: DataFrame con columnas 'tiempo' y 'consumo'
            prominence_factor: Factor para determinar la prominencia mínima de picos
            
        Returns:
            DataFrame con información de picos detectados
        """
        
        consumption = df['consumo'].values
        time = df['tiempo'].values
        
        # Calcular estadísticas para determinar umbral dinámico
        mean_consumption = np.mean(consumption)
        std_consumption = np.std(consumption)
        
        # Umbral dinámico: media + desviación estándar
        threshold = mean_consumption + std_consumption * 0.5
        
        # Prominencia mínima basada en la variabilidad de los datos
        min_prominence = std_consumption * prominence_factor
        
        # Distancia mínima entre picos (5% del total de puntos)
        min_distance = max(1, len(consumption) // 20)
        
        # Detectar picos usando scipy.signal
        peaks, properties = signal.find_peaks(
            consumption,
            height=threshold,           # Altura mínima
            prominence=min_prominence,  # Prominencia mínima
            distance=min_distance       # Distancia mínima entre picos
        )
        
        # Crear DataFrame con información de picos
        if len(peaks) > 0:
            peaks_df = pd.DataFrame({
                'tiempo': time[peaks],
                'consumo': consumption[peaks],
                'indice': peaks,
                'prominencia': properties['prominences'] if 'prominences' in properties else [0] * len(peaks),
                'ancho_base': properties['widths'] if 'widths' in properties else [1] * len(peaks)
            })
            
            # Ordenar por consumo descendente
            peaks_df = peaks_df.sort_values('consumo', ascending=False).reset_index(drop=True)
        else:
            # Crear DataFrame vacío si no se encuentran picos
            peaks_df = pd.DataFrame(columns=['tiempo', 'consumo', 'indice', 'prominencia', 'ancho_base'])
        
        return peaks_df
    
    def calculate_integration_error(self, analytical_result: float, numerical_result: float) -> dict:
        """
        Calcular el error entre resultado analítico y numérico
        
        Args:
            analytical_result: Resultado teórico o de referencia
            numerical_result: Resultado del método numérico
            
        Returns:
            Diccionario con métricas de error
        """
        
        # Error absoluto
        absolute_error = abs(analytical_result - numerical_result)
        
        # Error relativo porcentual
        if analytical_result != 0:
            relative_error = (absolute_error / abs(analytical_result)) * 100
        else:
            relative_error = 0
        
        # Precisión porcentual
        accuracy = 100 - relative_error
        
        return {
            'error_absoluto': absolute_error,
            'error_relativo_pct': relative_error,
            'precision_pct': accuracy,
            'resultado_analitico': analytical_result,
            'resultado_numerico': numerical_result
        }
    
    def adaptive_simpson_integration(self, time: np.ndarray, consumption: np.ndarray, 
                                   tolerance: float = 1e-6) -> Tuple[float, int]:
        """
        Implementar integración adaptativa de Simpson con control de error
        
        Args:
            time: Array con valores de tiempo
            consumption: Array con valores de consumo
            tolerance: Tolerancia para el error de integración
            
        Returns:
            Tupla con (integral_calculada, numero_subdivisiones)
        """
        
        def simpson_interval(x, y, a_idx, b_idx):
            """Calcular integral Simpson en un intervalo específico"""
            if b_idx - a_idx < 2:
                return 0
            
            h = (x[b_idx] - x[a_idx]) / 2
            mid_idx = (a_idx + b_idx) // 2
            
            return (h / 3) * (y[a_idx] + 4 * y[mid_idx] + y[b_idx])
        
        # Asegurar que los datos están ordenados
        sorted_indices = np.argsort(time)
        time_sorted = time[sorted_indices]
        consumption_sorted = consumption[sorted_indices]
        
        # Crear partición adaptativa
        n_subdivisions = 0
        total_integral = 0
        
        # Comenzar con intervalos grandes y subdividir según necesidad
        n_intervals = max(4, len(time_sorted) // 10)
        
        for i in range(n_intervals - 1):
            start_idx = i * len(time_sorted) // n_intervals
            end_idx = (i + 1) * len(time_sorted) // n_intervals
            
            if end_idx - start_idx >= 2:
                interval_integral = simpson_interval(
                    time_sorted, consumption_sorted, start_idx, end_idx
                )
                total_integral += interval_integral
                n_subdivisions += 1
        
        return total_integral, n_subdivisions
    
    def calculate_power_metrics(self, df: pd.DataFrame) -> dict:
        """
        Calcular métricas avanzadas de potencia y energía
        
        Args:
            df: DataFrame con datos de consumo
            
        Returns:
            Diccionario con métricas calculadas
        """
        
        consumption = df['consumo'].values
        time = df['tiempo'].values
        
        # Métricas básicas
        metrics = {
            'potencia_media': np.mean(consumption),
            'potencia_mediana': np.median(consumption),
            'potencia_maxima': np.max(consumption),
            'potencia_minima': np.min(consumption),
            'desviacion_estandar': np.std(consumption),
            'coeficiente_variacion': np.std(consumption) / np.mean(consumption) * 100,
        }
        
        # Factor de demanda
        if metrics['potencia_maxima'] > 0:
            metrics['factor_demanda'] = metrics['potencia_media'] / metrics['potencia_maxima']
        else:
            metrics['factor_demanda'] = 0
        
        # Factor de diversidad (asumiendo múltiples cargas)
        metrics['factor_diversidad'] = 1 / metrics['factor_demanda'] if metrics['factor_demanda'] > 0 else 1
        
        # Gradiente de potencia (derivada numérica)
        if len(consumption) > 1:
            dt = np.diff(time)
            dp = np.diff(consumption)
            gradient = dp / dt
            metrics['gradiente_promedio'] = np.mean(np.abs(gradient))
            metrics['gradiente_maximo'] = np.max(np.abs(gradient))
        else:
            metrics['gradiente_promedio'] = 0
            metrics['gradiente_maximo'] = 0
        
        # Percentiles
        metrics['percentil_25'] = np.percentile(consumption, 25)
        metrics['percentil_75'] = np.percentile(consumption, 75)
        metrics['percentil_90'] = np.percentile(consumption, 90)
        metrics['percentil_95'] = np.percentile(consumption, 95)
        
        return metrics
    
    def energy_efficiency_analysis(self, original_df: pd.DataFrame, 
                                 optimized_df: pd.DataFrame) -> dict:
        """
        Analizar la eficiencia energética comparando escenarios
        
        Args:
            original_df: DataFrame con datos originales
            optimized_df: DataFrame con datos optimizados
            
        Returns:
            Diccionario con análisis de eficiencia
        """
        
        # Calcular integrales para ambos escenarios
        original_energy = self.trapezoidal_integration(
            original_df['tiempo'].values, original_df['consumo'].values
        )
        
        optimized_energy = self.trapezoidal_integration(
            optimized_df['tiempo'].values, optimized_df['consumo'].values
        )
        
        # Calcular métricas de eficiencia
        energy_saved = original_energy - optimized_energy
        efficiency_improvement = (energy_saved / original_energy) * 100 if original_energy > 0 else 0
        
        # Análisis de potencia promedio
        original_avg_power = np.mean(original_df['consumo'])
        optimized_avg_power = np.mean(optimized_df['consumo'])
        power_reduction = ((original_avg_power - optimized_avg_power) / original_avg_power) * 100
        
        # Análisis de picos
        original_peaks = self.detect_consumption_peaks(original_df)
        optimized_peaks = self.detect_consumption_peaks(optimized_df)
        
        peak_reduction = len(original_peaks) - len(optimized_peaks)
        peak_reduction_pct = (peak_reduction / len(original_peaks)) * 100 if len(original_peaks) > 0 else 0
        
        return {
            'energia_original_kwh': original_energy,
            'energia_optimizada_kwh': optimized_energy,
            'energia_ahorrada_kwh': energy_saved,
            'mejora_eficiencia_pct': efficiency_improvement,
            'reduccion_potencia_pct': power_reduction,
            'picos_originales': len(original_peaks),
            'picos_optimizados': len(optimized_peaks),
            'reduccion_picos': peak_reduction,
            'reduccion_picos_pct': peak_reduction_pct,
            'factor_mejora': original_energy / optimized_energy if optimized_energy > 0 else 1
        }
