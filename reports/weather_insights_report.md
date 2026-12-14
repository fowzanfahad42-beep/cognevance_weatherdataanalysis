# Weather Data Analysis — Insights Report (New York, 2022–2025)

## 1. Executive Summary
This report analyzes **1,461 daily weather records** for **New York, USA** covering **January 1, 2022 to December 31, 2025** (4 full years), collected from the Open-Meteo Historical Weather Archive API. Across the four-year period, the daily mean temperature averaged **12.77 °C** (SD = 9.42 °C), relative humidity averaged **68.70%**, and cumulative rainfall reached **5,080.0 mm** across **614 rainy days** (42.03% of all days).

---

## 2. Data Collection & Cleaning Summary
- **Source:** Open-Meteo Historical Weather Archive (`latitude: 40.7128`, `longitude: -74.0060`, timezone `America/New_York`).
- **Cleaning Pipeline (`src/clean_data.py`):**
  - Validated and parsed all `date` timestamps, sorted chronologically, and checked for duplicate dates (`0` duplicates found).
  - Coerced all 8 numeric weather metrics and applied physical range checks (humidity `0–100%`, non-negative rainfall/wind, pressure `870–1085 hPa`, temperature `-90` to `60 °C`, and `temp_min_c <= temp_max_c`).
  - Configured time-series linear interpolation for continuous variables and `0.0` fallback for rainfall. The raw dataset had `0` missing values and `0` out-of-range records, yielding **1,461 clean records** with engineered `year`, `month`, `month_name`, `season`, `temp_range_c`, and `is_rainy_day` columns.

---

## 3. Temperature Trends
- **Seasonal Cycle:** Temperatures follow a strong continental/coastal seasonal curve, peaking in **July** (**25.74 °C** average mean) and reaching their lowest point in **January** (**0.47 °C** average mean).
- **Extremes:**
  - **Hottest Day:** **40.4 °C** on **2025-06-24**
  - **Coldest Day:** **-17.3 °C** on **2022-01-31**
- **Year-over-Year Comparison:** Annual mean temperatures were **12.49 °C** (2022), **13.00 °C** (2023), **13.05 °C** (2024), and **12.53 °C** (2025), with 2024 being the warmest year on average and 2025 recording the highest single-day peak (40.4 °C).
- **Chart:** See [`outputs/charts/01_temperature_trends.png`](../outputs/charts/01_temperature_trends.png).

---

## 4. Rainfall & Humidity Trends
- **Annual Rainfall:** Total annual rainfall varied noticeably across the four years: **1,317.7 mm** (2022, 150 rainy days), **1,487.3 mm** (2023, 170 rainy days — wettest year), **1,232.5 mm** (2024, 150 rainy days), and **1,042.5 mm** (2025, 144 rainy days — driest year).
- **Single-Day Extreme:** The wettest single day was **2022-10-04** with **183.6 mm** of rainfall.
- **Humidity:** Annual mean relative humidity ranged from **66.08%** (2025) to **71.02%** (2023), tracking closely with annual rainfall volume.
- **Variable Relationships:** Daily rainfall correlates positively with relative humidity (`r = 0.438`) and wind speed (`r = 0.250`), and negatively with surface pressure (`r = -0.246`) and diurnal temperature range (`r = -0.218`, since overcast/rainy days suppress daytime highs).
- **Charts:** See [`outputs/charts/03_rainfall_and_humidity_trends.png`](../outputs/charts/03_rainfall_and_humidity_trends.png) and [`outputs/charts/05_correlation_heatmap.png`](../outputs/charts/05_correlation_heatmap.png).

---

## 5. Monthly & Seasonal Comparison

| Month | Avg Mean Temp (°C) | Avg Monthly Rainfall (mm) | Avg Humidity (%) | Avg Rainy Days |
| :--- | :---: | :---: | :---: | :---: |
| **Jan** | 0.47 | 88.63 | 68.36 | 10.25 |
| **Feb** | 1.84 | 48.68 | 66.80 | 9.25 |
| **Mar** | 6.44 | 144.33 | 65.69 | 14.00 |
| **Apr** | 11.41 | 117.23 | 65.13 | 14.75 |
| **May** | 16.50 | 114.38 | 70.83 | 15.00 |
| **Jun** | 22.06 | 87.23 | 66.52 | 15.25 |
| **Jul** | 25.74 | 121.68 | 69.93 | 18.00 |
| **Aug** | 23.64 | 105.80 | 68.65 | 14.50 |
| **Sep** | 20.05 | 117.95 | 72.21 | 12.00 |
| **Oct** | 14.08 | 137.18 | 70.25 | 10.25 |
| **Nov** | 8.20 | 67.85 | 67.26 | 10.25 |
| **Dec** | 2.18 | 119.10 | 72.44 | 10.00 |

### Key Monthly & Seasonal Takeaways
1. **Wettest vs. Driest Months:** **March** had the highest average monthly rainfall (**144.33 mm**), followed closely by **October** (**137.18 mm**), whereas **February** was the driest month (**48.68 mm**).
2. **Rain Frequency vs. Volume:** **July** averaged the most rainy days (**18.0 days/month**, driven by frequent summer convective showers), whereas **October** averaged only **10.25 rainy days** yet produced **137.18 mm** of rain — indicating heavier, storm-driven rainfall events in autumn.
3. **Humidity:** **December** (**72.44%**) and **September** (**72.21%**) were the most humid months on average, while **April** (**65.13%**) and **March** (**65.69%**) were the least humid.
4. **Seasonal Summary:**
   - **Winter:** 1.49 °C mean temp, 2.84 mm/day rainfall, 32.69% rainy days.
   - **Spring:** 11.45 °C mean temp, 4.09 mm/day rainfall (highest daily average), 47.55% rainy days.
   - **Summer:** 23.83 °C mean temp, 3.42 mm/day rainfall, 51.90% rainy days (highest frequency).
   - **Autumn:** 14.11 °C mean temp, 3.55 mm/day rainfall, 69.91% humidity (highest seasonal humidity).
- **Charts:** See [`outputs/charts/02_monthly_comparison.png`](../outputs/charts/02_monthly_comparison.png) and [`outputs/charts/04_seasonal_distributions.png`](../outputs/charts/04_seasonal_distributions.png).
