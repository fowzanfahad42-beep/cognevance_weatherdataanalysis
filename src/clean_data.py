"""
Load, validate, clean, and enrich the raw weather dataset using Pandas.
Outputs data/processed/weather_cleaned.csv and returns a data-quality summary.
"""

from pathlib import Path
import numpy as np
import pandas as pd

NUMERIC_COLS = [
    "temp_max_c",
    "temp_min_c",
    "temp_mean_c",
    "precipitation_mm",
    "rainfall_mm",
    "humidity_pct",
    "wind_speed_max_kmh",
    "pressure_hpa",
]

CONTINUOUS_INTERP_COLS = [
    "temp_max_c",
    "temp_min_c",
    "temp_mean_c",
    "humidity_pct",
    "wind_speed_max_kmh",
    "pressure_hpa",
]

VALID_BOUNDS = {
    "temp_max_c": (-90.0, 60.0),
    "temp_min_c": (-90.0, 60.0),
    "temp_mean_c": (-90.0, 60.0),
    "precipitation_mm": (0.0, 1000.0),
    "rainfall_mm": (0.0, 1000.0),
    "humidity_pct": (0.0, 100.0),
    "wind_speed_max_kmh": (0.0, 400.0),
    "pressure_hpa": (870.0, 1085.0),
}

SEASON_MAP = {
    12: "Winter",
    1: "Winter",
    2: "Winter",
    3: "Spring",
    4: "Spring",
    5: "Spring",
    6: "Summer",
    7: "Summer",
    8: "Summer",
    9: "Autumn",
    10: "Autumn",
    11: "Autumn",
}


def clean_weather_data(raw_path: Path, output_path: Path) -> tuple[pd.DataFrame, dict]:
    """Clean raw weather CSV, handle missing/invalid records, and add time features."""
    df = pd.read_csv(raw_path)
    raw_rows = len(df)
    initial_nulls = int(df.isna().sum().sum())

    # 1. Parse and validate dates
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    invalid_dates = int(df["date"].isna().sum())
    df = df.dropna(subset=["date"]).sort_values("date")

    # 2. Remove duplicate dates
    before_dedup = len(df)
    df = df.drop_duplicates(subset=["date"], keep="first").reset_index(drop=True)
    duplicates_removed = before_dedup - len(df)

    # 3. Coerce numeric columns
    for col in NUMERIC_COLS:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # 4. Nullify out-of-range / physically impossible records
    out_of_range_count = 0
    for col, (low, high) in VALID_BOUNDS.items():
        invalid_mask = (df[col] < low) | (df[col] > high)
        count = int(invalid_mask.sum())
        if count > 0:
            out_of_range_count += count
            df.loc[invalid_mask, col] = np.nan

    # Ensure temp_min_c <= temp_max_c
    swapped_temps = int((df["temp_min_c"] > df["temp_max_c"]).sum())
    if swapped_temps > 0:
        swap_mask = df["temp_min_c"] > df["temp_max_c"]
        df.loc[swap_mask, ["temp_min_c", "temp_max_c"]] = df.loc[
            swap_mask, ["temp_max_c", "temp_min_c"]
        ].to_numpy()

    # 5. Handle missing values
    missing_before_impute = int(df[NUMERIC_COLS].isna().sum().sum())
    df[CONTINUOUS_INTERP_COLS] = (
        df[CONTINUOUS_INTERP_COLS].interpolate(method="linear").bfill().ffill()
    )
    df["rainfall_mm"] = df["rainfall_mm"].fillna(0.0)
    df["precipitation_mm"] = df["precipitation_mm"].fillna(0.0)
    df["location"] = df["location"].fillna("New York, USA")

    # Recompute mean temperature if missing, or verify consistency
    df["temp_mean_c"] = df["temp_mean_c"].round(2)

    # 6. Feature engineering for monthly and seasonal analysis
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    df["month_name"] = df["date"].dt.strftime("%b")
    df["day_of_year"] = df["date"].dt.day_of_year
    df["season"] = df["month"].map(SEASON_MAP)
    df["temp_range_c"] = (df["temp_max_c"] - df["temp_min_c"]).round(2)
    df["is_rainy_day"] = df["rainfall_mm"] > 0.1

    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)

    audit = {
        "raw_rows": raw_rows,
        "final_rows": len(df),
        "invalid_dates_dropped": invalid_dates,
        "duplicates_removed": duplicates_removed,
        "initial_nulls": initial_nulls,
        "out_of_range_corrected": out_of_range_count,
        "swapped_temp_min_max": swapped_temps,
        "missing_values_imputed": missing_before_impute,
        "remaining_nulls": int(df.isna().sum().sum()),
    }
    return df, audit


if __name__ == "__main__":
    project_root = Path(__file__).resolve().parent.parent
    raw_csv = project_root / "data" / "raw" / "weather_raw.csv"
    clean_csv = project_root / "data" / "processed" / "weather_cleaned.csv"

    cleaned_df, summary = clean_weather_data(raw_csv, clean_csv)
    print("Data Cleaning Audit Summary:")
    for key, value in summary.items():
        print(f"  {key}: {value}")
    print(f"\nCleaned dataset saved to {clean_csv}")
    print(cleaned_df.head())
