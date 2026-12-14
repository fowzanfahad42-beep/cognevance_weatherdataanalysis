"""
Analyze temperature, rainfall, and humidity trends across months, seasons, and years,
and generate publication-quality Matplotlib/Seaborn visualizations.
"""

import json
from pathlib import Path
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

MONTH_ORDER = [
    "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
]
SEASON_ORDER = ["Winter", "Spring", "Summer", "Autumn"]


def configure_style() -> None:
    """Configure consistent Matplotlib/Seaborn styling."""
    sns.set_theme(style="whitegrid", context="notebook", palette="deep")
    plt.rcParams.update(
        {
            "figure.dpi": 150,
            "savefig.dpi": 200,
            "axes.titleweight": "bold",
            "axes.titlesize": 12,
            "axes.labelsize": 10,
        }
    )


def compute_summaries(df: pd.DataFrame, outputs_dir: Path) -> dict:
    """Compute overall, annual, monthly, seasonal, and correlation summaries."""
    outputs_dir.mkdir(parents=True, exist_ok=True)

    # Monthly aggregation (average per calendar month across the 4 years)
    monthly_per_year = (
        df.groupby(["year", "month", "month_name"], as_index=False)
        .agg(
            temp_mean_c=("temp_mean_c", "mean"),
            temp_max_c=("temp_max_c", "max"),
            temp_min_c=("temp_min_c", "min"),
            rainfall_total_mm=("rainfall_mm", "sum"),
            humidity_mean_pct=("humidity_pct", "mean"),
            rainy_days=("is_rainy_day", "sum"),
        )
    )

    monthly_summary = (
        monthly_per_year.groupby(["month", "month_name"], as_index=False)
        .agg(
            avg_temp_mean_c=("temp_mean_c", "mean"),
            avg_temp_max_c=("temp_max_c", "mean"),
            avg_temp_min_c=("temp_min_c", "mean"),
            avg_monthly_rainfall_mm=("rainfall_total_mm", "mean"),
            avg_humidity_pct=("humidity_pct" if "humidity_pct" in monthly_per_year else "humidity_mean_pct", "mean"),
            avg_rainy_days=("rainy_days", "mean"),
        )
        .sort_values("month")
    )
    monthly_summary.to_csv(outputs_dir / "monthly_summary.csv", index=False)

    annual_summary = (
        df.groupby("year", as_index=False)
        .agg(
            avg_temp_mean_c=("temp_mean_c", "mean"),
            max_temp_c=("temp_max_c", "max"),
            min_temp_c=("temp_min_c", "min"),
            total_rainfall_mm=("rainfall_mm", "sum"),
            avg_humidity_pct=("humidity_pct", "mean"),
            rainy_days=("is_rainy_day", "sum"),
        )
    )
    annual_summary.to_csv(outputs_dir / "annual_summary.csv", index=False)

    seasonal_summary = (
        df.groupby("season", as_index=False)
        .agg(
            avg_temp_mean_c=("temp_mean_c", "mean"),
            avg_temp_range_c=("temp_range_c", "mean"),
            avg_daily_rainfall_mm=("rainfall_mm", "mean"),
            avg_humidity_pct=("humidity_pct", "mean"),
            rainy_day_pct=("is_rainy_day", lambda s: s.mean() * 100.0),
        )
    )
    seasonal_summary["season"] = pd.Categorical(
        seasonal_summary["season"], categories=SEASON_ORDER, ordered=True
    )
    seasonal_summary = seasonal_summary.sort_values("season")

    corr_cols = [
        "temp_mean_c",
        "temp_max_c",
        "temp_min_c",
        "temp_range_c",
        "rainfall_mm",
        "humidity_pct",
        "wind_speed_max_kmh",
        "pressure_hpa",
    ]
    corr_matrix = df[corr_cols].corr().round(3)

    hottest_day = df.loc[df["temp_max_c"].idxmax()]
    coldest_day = df.loc[df["temp_min_c"].idxmin()]
    wettest_day = df.loc[df["rainfall_mm"].idxmax()]

    warmest_month = monthly_summary.loc[monthly_summary["avg_temp_mean_c"].idxmax()]
    coldest_month = monthly_summary.loc[monthly_summary["avg_temp_mean_c"].idxmin()]
    wettest_month = monthly_summary.loc[monthly_summary["avg_monthly_rainfall_mm"].idxmax()]
    driest_month = monthly_summary.loc[monthly_summary["avg_monthly_rainfall_mm"].idxmin()]
    most_humid_month = monthly_summary.loc[monthly_summary["avg_humidity_pct"].idxmax()]
    least_humid_month = monthly_summary.loc[monthly_summary["avg_humidity_pct"].idxmin()]

    stats = {
        "total_records": int(len(df)),
        "date_range": {
            "start": str(df["date"].min().date()),
            "end": str(df["date"].max().date()),
        },
        "overall": {
            "mean_temp_c": round(float(df["temp_mean_c"].mean()), 2),
            "std_temp_c": round(float(df["temp_mean_c"].std()), 2),
            "mean_humidity_pct": round(float(df["humidity_pct"].mean()), 2),
            "total_rainfall_mm": round(float(df["rainfall_mm"].sum()), 2),
            "rainy_days_total": int(df["is_rainy_day"].sum()),
            "rainy_days_pct": round(float(df["is_rainy_day"].mean() * 100), 2),
        },
        "extremes": {
            "hottest_day": {
                "date": str(hottest_day["date"].date()),
                "temp_max_c": float(hottest_day["temp_max_c"]),
            },
            "coldest_day": {
                "date": str(coldest_day["date"].date()),
                "temp_min_c": float(coldest_day["temp_min_c"]),
            },
            "wettest_day": {
                "date": str(wettest_day["date"].date()),
                "rainfall_mm": float(wettest_day["rainfall_mm"]),
            },
        },
        "monthly_highlights": {
            "warmest_month": {
                "month": str(warmest_month["month_name"]),
                "avg_temp_mean_c": round(float(warmest_month["avg_temp_mean_c"]), 2),
            },
            "coldest_month": {
                "month": str(coldest_month["month_name"]),
                "avg_temp_mean_c": round(float(coldest_month["avg_temp_mean_c"]), 2),
            },
            "wettest_month": {
                "month": str(wettest_month["month_name"]),
                "avg_monthly_rainfall_mm": round(float(wettest_month["avg_monthly_rainfall_mm"]), 2),
            },
            "driest_month": {
                "month": str(driest_month["month_name"]),
                "avg_monthly_rainfall_mm": round(float(driest_month["avg_monthly_rainfall_mm"]), 2),
            },
            "most_humid_month": {
                "month": str(most_humid_month["month_name"]),
                "avg_humidity_pct": round(float(most_humid_month["avg_humidity_pct"]), 2),
            },
            "least_humid_month": {
                "month": str(least_humid_month["month_name"]),
                "avg_humidity_pct": round(float(least_humid_month["avg_humidity_pct"]), 2),
            },
        },
        "annual": annual_summary.round(2).to_dict(orient="records"),
        "seasonal": seasonal_summary.round(2).to_dict(orient="records"),
        "correlations": corr_matrix.to_dict(),
    }

    with open(outputs_dir / "summary_stats.json", "w", encoding="utf-8") as f:
        json.dump(stats, f, indent=2)

    return {
        "stats": stats,
        "monthly_summary": monthly_summary,
        "monthly_per_year": monthly_per_year,
        "corr_matrix": corr_matrix,
    }


def plot_temperature_trends(df: pd.DataFrame, charts_dir: Path) -> None:
    """Plot daily mean temperature, 30-day rolling average, and min-max range."""
    fig, ax = plt.subplots(figsize=(13, 5.5))
    ax.fill_between(
        df["date"],
        df["temp_min_c"],
        df["temp_max_c"],
        color="#a6cee3",
        alpha=0.35,
        label="Daily Min–Max Range",
    )
    ax.plot(
        df["date"],
        df["temp_mean_c"],
        color="#1f78b4",
        alpha=0.45,
        linewidth=0.8,
        label="Daily Mean Temp",
    )
    rolling_30 = df["temp_mean_c"].rolling(window=30, center=True).mean()
    ax.plot(
        df["date"],
        rolling_30,
        color="#d95f02",
        linewidth=2.2,
        label="30-Day Rolling Mean",
    )
    ax.axhline(0, color="#666666", linestyle="--", linewidth=0.9, alpha=0.7, label="0 °C Freezing Line")
    ax.set_title("New York Daily Temperature Trends (2022–2025)")
    ax.set_xlabel("Date")
    ax.set_ylabel("Temperature (°C)")
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=4))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    ax.legend(loc="upper right", frameon=True)
    fig.tight_layout()
    fig.savefig(charts_dir / "01_temperature_trends.png")
    plt.close(fig)


def plot_monthly_comparison(monthly_summary: pd.DataFrame, charts_dir: Path) -> None:
    """Create a 3-panel comparison of temperature, rainfall, and humidity across months."""
    fig, axes = plt.subplots(3, 1, figsize=(12, 11), sharex=True)

    # Panel 1: Temperature
    sns.lineplot(
        data=monthly_summary,
        x="month_name",
        y="avg_temp_mean_c",
        marker="o",
        linewidth=2.4,
        color="#d95f02",
        ax=axes[0],
        label="Mean Temp (°C)",
    )
    axes[0].fill_between(
        monthly_summary["month_name"],
        monthly_summary["avg_temp_min_c"],
        monthly_summary["avg_temp_max_c"],
        color="#fc8d62",
        alpha=0.22,
        label="Avg Monthly Min–Max Envelope",
    )
    axes[0].set_title("Monthly Weather Comparison — New York (2022–2025 Average)")
    axes[0].set_ylabel("Temperature (°C)")
    axes[0].legend(loc="upper left")

    # Panel 2: Rainfall
    bars = axes[1].bar(
        monthly_summary["month_name"],
        monthly_summary["avg_monthly_rainfall_mm"],
        color="#2b8cbe",
        alpha=0.85,
        label="Avg Monthly Rainfall (mm)",
    )
    axes[1].set_ylabel("Rainfall (mm)")
    for bar in bars:
        height = bar.get_height()
        axes[1].annotate(
            f"{height:.0f}",
            xy=(bar.get_x() + bar.get_width() / 2, height),
            xytext=(0, 3),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=8,
        )
    axes[1].legend(loc="upper left")

    # Panel 3: Humidity
    sns.lineplot(
        data=monthly_summary,
        x="month_name",
        y="avg_humidity_pct",
        marker="s",
        linewidth=2.2,
        color="#2ca25f",
        ax=axes[2],
        label="Mean Relative Humidity (%)",
    )
    axes[2].set_ylabel("Humidity (%)")
    axes[2].set_xlabel("Month")
    axes[2].set_ylim(50, 85)
    axes[2].legend(loc="upper left")

    fig.tight_layout()
    fig.savefig(charts_dir / "02_monthly_comparison.png")
    plt.close(fig)


def plot_rainfall_and_humidity_trends(monthly_per_year: pd.DataFrame, charts_dir: Path) -> None:
    """Plot monthly total rainfall and mean humidity time series (2022–2025)."""
    ts = monthly_per_year.copy()
    ts["year_month"] = pd.to_datetime(
        ts["year"].astype(str) + "-" + ts["month"].astype(str).str.zfill(2) + "-01"
    )
    ts = ts.sort_values("year_month")

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(13, 7.5), sharex=True)

    ax1.bar(
        ts["year_month"],
        ts["rainfall_total_mm"],
        width=22,
        color="#3182bd",
        alpha=0.75,
        label="Monthly Total Rainfall (mm)",
    )
    ax1.plot(
        ts["year_month"],
        ts["rainfall_total_mm"].rolling(3, center=True).mean(),
        color="#08519c",
        linewidth=2.0,
        label="3-Month Rolling Avg",
    )
    ax1.set_title("Monthly Rainfall & Humidity Trends (2022–2025)")
    ax1.set_ylabel("Total Rainfall (mm)")
    ax1.legend(loc="upper right")

    ax2.plot(
        ts["year_month"],
        ts["humidity_mean_pct"],
        marker="o",
        markersize=4,
        color="#2ca25f",
        linewidth=1.8,
        label="Monthly Mean Humidity (%)",
    )
    ax2.axhline(
        ts["humidity_mean_pct"].mean(),
        color="#555555",
        linestyle="--",
        linewidth=1.0,
        label=f"4-Year Mean ({ts['humidity_mean_pct'].mean():.1f}%)",
    )
    ax2.set_ylabel("Relative Humidity (%)")
    ax2.set_xlabel("Month")
    ax2.xaxis.set_major_locator(mdates.MonthLocator(interval=4))
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    ax2.legend(loc="lower right")

    fig.tight_layout()
    fig.savefig(charts_dir / "03_rainfall_and_humidity_trends.png")
    plt.close(fig)


def plot_seasonal_distributions(df: pd.DataFrame, charts_dir: Path) -> None:
    """Plot seasonal distributions of temperature, humidity, and rainy-day rainfall."""
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))

    sns.boxplot(
        data=df,
        x="season",
        y="temp_mean_c",
        order=SEASON_ORDER,
        hue="season",
        palette="coolwarm",
        legend=False,
        ax=axes[0],
    )
    axes[0].set_title("Temperature by Season")
    axes[0].set_xlabel("Season")
    axes[0].set_ylabel("Daily Mean Temp (°C)")

    sns.boxplot(
        data=df,
        x="season",
        y="humidity_pct",
        order=SEASON_ORDER,
        hue="season",
        palette="YlGnBu",
        legend=False,
        ax=axes[1],
    )
    axes[1].set_title("Relative Humidity by Season")
    axes[1].set_xlabel("Season")
    axes[1].set_ylabel("Humidity (%)")

    rainy = df[df["rainfall_mm"] > 0.1]
    sns.boxplot(
        data=rainy,
        x="season",
        y="rainfall_mm",
        order=SEASON_ORDER,
        hue="season",
        palette="Blues",
        legend=False,
        showfliers=False,
        ax=axes[2],
    )
    axes[2].set_title("Rainy-Day Intensity by Season")
    axes[2].set_xlabel("Season")
    axes[2].set_ylabel("Rainfall on Rainy Days (mm)")

    fig.suptitle("Seasonal Weather Distributions (2022–2025)", fontsize=14, fontweight="bold", y=1.02)
    fig.tight_layout()
    fig.savefig(charts_dir / "04_seasonal_distributions.png", bbox_inches="tight")
    plt.close(fig)


def plot_correlation_heatmap(corr_matrix: pd.DataFrame, charts_dir: Path) -> None:
    """Plot Seaborn correlation heatmap of weather metrics."""
    fig, ax = plt.subplots(figsize=(9.5, 7.5))
    sns.heatmap(
        corr_matrix,
        annot=True,
        fmt=".2f",
        cmap="RdBu_r",
        center=0,
        vmin=-1,
        vmax=1,
        square=True,
        linewidths=0.5,
        ax=ax,
    )
    ax.set_title("Correlation Matrix of Weather Variables")
    fig.tight_layout()
    fig.savefig(charts_dir / "05_correlation_heatmap.png")
    plt.close(fig)


def main() -> None:
    project_root = Path(__file__).resolve().parent.parent
    clean_csv = project_root / "data" / "processed" / "weather_cleaned.csv"
    outputs_dir = project_root / "outputs"
    charts_dir = outputs_dir / "charts"
    charts_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(clean_csv, parse_dates=["date"])
    configure_style()
    results = compute_summaries(df, outputs_dir)

    plot_temperature_trends(df, charts_dir)
    plot_monthly_comparison(results["monthly_summary"], charts_dir)
    plot_rainfall_and_humidity_trends(results["monthly_per_year"], charts_dir)
    plot_seasonal_distributions(df, charts_dir)
    plot_correlation_heatmap(results["corr_matrix"], charts_dir)

    print("Analysis complete. Generated charts:")
    for chart in sorted(charts_dir.glob("*.png")):
        print(f"  - {chart.name}")
    print("\nKey Summary:")
    print(json.dumps(results["stats"]["monthly_highlights"], indent=2))


if __name__ == "__main__":
    main()
