"""
Download historical daily weather data from the Open-Meteo Archive API
and save it as a raw CSV file in data/raw/weather_raw.csv.
"""

from pathlib import Path
import requests
import pandas as pd

API_URL = "https://archive-api.open-meteo.com/v1/archive"

# New York City coordinates (4 full years: 2022-2025)
PARAMS = {
    "latitude": 40.7128,
    "longitude": -74.0060,
    "start_date": "2022-01-01",
    "end_date": "2025-12-31",
    "daily": [
        "temperature_2m_max",
        "temperature_2m_min",
        "temperature_2m_mean",
        "precipitation_sum",
        "rain_sum",
        "relative_humidity_2m_mean",
        "wind_speed_10m_max",
        "surface_pressure_mean",
    ],
    "timezone": "America/New_York",
}


def fetch_weather_data(output_path: Path) -> pd.DataFrame:
    """Fetch daily weather records from Open-Meteo and save to CSV."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    response = requests.get(API_URL, params=PARAMS, timeout=30)
    response.raise_for_status()
    payload = response.json()

    daily = payload["daily"]
    df = pd.DataFrame(daily)
    df = df.rename(
        columns={
            "time": "date",
            "temperature_2m_max": "temp_max_c",
            "temperature_2m_min": "temp_min_c",
            "temperature_2m_mean": "temp_mean_c",
            "precipitation_sum": "precipitation_mm",
            "rain_sum": "rainfall_mm",
            "relative_humidity_2m_mean": "humidity_pct",
            "wind_speed_10m_max": "wind_speed_max_kmh",
            "surface_pressure_mean": "pressure_hpa",
        }
    )
    df["location"] = "New York, USA"
    df.to_csv(output_path, index=False)
    return df


if __name__ == "__main__":
    raw_path = Path(__file__).resolve().parent.parent / "data" / "raw" / "weather_raw.csv"
    df_raw = fetch_weather_data(raw_path)
    print(f"Saved {len(df_raw)} records to {raw_path}")
    print(df_raw.head())
    print("\nMissing values per column:")
    print(df_raw.isna().sum())
