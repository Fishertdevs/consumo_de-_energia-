#  EnergoScan - Análisis Energético Industrial

Aplicación interactiva desarrollada con **Streamlit**, **Plotly** y **Pandas** para analizar el consumo energético en procesos industriales. Permite cargar datos reales o simular escenarios, aplicar métodos numéricos de integración y generar reportes profesionales.

---

##  Características

- **Carga de datos CSV** y generación de datos simulados.
- **Cálculo de consumo total** usando métodos de Trapecio y Simpson.
- **Detección automática de picos** de consumo.
- **Visualizaciones interactivas** con Plotly.
- **Simulación de optimización energética**.
- **Generación de reportes** en PDF y CSV.

---

##  Tecnologías Utilizadas

- [Streamlit](https://streamlit.io/)
- [Pandas](https://pandas.pydata.org/)
- [NumPy](https://numpy.org/)
- [Plotly](https://plotly.com/python/)
- [ReportLab](https://www.reportlab.com/) (para PDF)

---

##  Estructura del Proyecto

```
EnergoScan/
│
├── app.py                # Aplicación principal Streamlit
├── app_simple.py         # Versión simplificada (opcional)
├── pages/                # Subpáginas de la app (teoría, análisis, reportes, etc.)
├── utils/                # Módulos de utilidades y lógica
│   ├── data_processor.py
│   ├── numerical_methods.py
│   ├── visualizations.py
│   └── report_generator.py
└── README.MD
```

---

##  Cómo ejecutar

1. Instala los requisitos:
   ```sh
   pip install streamlit pandas numpy plotly reportlab
   ```

2. Ejecuta la aplicación:
   ```sh
   streamlit run app.py
   ```

---

## Formato de datos esperado

El archivo CSV debe tener al menos las siguientes columnas:

| tiempo | consumo |
|--------|---------|
| 0      | 180.5   |
| 0.5    | 195.2   |
| ...    | ...     |

- **tiempo**: Valores numéricos (horas o minutos)
- **consumo**: Consumo energético (kW)

---

## preview 

![alt text](<../Captura de pantalla 2025-08-24 150104.png>)

---
