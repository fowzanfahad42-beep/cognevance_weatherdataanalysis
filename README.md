# Weather Data Analysis (2022–2025)

End-to-end Python data analysis project collecting historical daily weather data for **New York, USA** (2022–2025), cleaning and validating records with **Pandas**, analyzing temperature, rainfall, and humidity trends, generating **Matplotlib/Seaborn** visualizations, and summarizing key insights.

## Project Structure

```text
Weather Data Analysis/
├── data/
│   ├── raw/
│   │   └── weather_raw.csv            # Raw dataset downloaded from Open-Meteo Archive API
│   └── processed/
│       └── weather_cleaned.csv        # Cleaned & enriched dataset (1,461 daily records)
├── outputs/
│   ├── charts/
│   │   ├── 01_temperature_trends.png
│   │   ├── 02_monthly_comparison.png
│   │   ├── 03_rainfall_and_humidity_trends.png
│   │   ├── 04_seasonal_distributions.png
│   │   └── 05_correlation_heatmap.png
│   ├── annual_summary.csv
│   ├── monthly_summary.csv
│   └── summary_stats.json
├── reports/
│   └── weather_insights_report.md     # Short insights report
├── src/
│   ├── fetch_data.py                  # Step 1: Download dataset from Open-Meteo API
│   ├── clean_data.py                  # Step 2–3: Clean, validate, and enrich with Pandas
│   └── analyze_and_plot.py            # Step 4–6: Trend analysis & Matplotlib/Seaborn charts
├── .gitignore
├── requirements.txt
└── README.md
```

## Setup & Usage

1. **Install dependencies:**
   ```bash
   python -m pip install -r requirements.txt
   ```

2. **Download the raw dataset:**
   ```bash
   python src/fetch_data.py
   ```

3. **Clean and preprocess the dataset:**
   ```bash
   python src/clean_data.py
   ```

4. **Run trend analysis and generate charts:**
   ```bash
   python src/analyze_and_plot.py
   ```

## Deliverables
- **Python source code:** [`src/fetch_data.py`](src/fetch_data.py), [`src/clean_data.py`](src/clean_data.py), [`src/analyze_and_plot.py`](src/analyze_and_plot.py)
- **Dataset:** [`data/raw/weather_raw.csv`](data/raw/weather_raw.csv) & [`data/processed/weather_cleaned.csv`](data/processed/weather_cleaned.csv)
- **Visualization charts:** [`outputs/charts/`](outputs/charts/)
- **Project report:** [`reports/weather_insights_report.md`](reports/weather_insights_report.md)
