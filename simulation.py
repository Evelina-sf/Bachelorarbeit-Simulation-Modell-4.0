"""Monte-Carlo-Modell für drei Zustellkonzepte der letzten Meile."""
from __future__ import annotations

import numpy as np
import pandas as pd

from parameters import (
    FAILED_RATE_MAX, FAILED_RATE_MIN, PACKAGES_PER_DAY,
    TRANSPORT_MODES, WORKING_HOURS_PER_DAY,
)


def run_monte_carlo(
    runs: int = 1000,
    package_count: int = PACKAGES_PER_DAY,
    mix_station_percent: int = 50,
    failed_rate_min_percent: int = 35,
    failed_rate_max_percent: int = 50,
    additional_recipient_distance_km: float = 1.52,
    seed: int = 42,
) -> pd.DataFrame:
    """Simuliert Liefertage; Fehlzustellquote wird ganzzahlig gleichverteilt gezogen."""
    if not isinstance(runs, int) or runs < 1:
        raise ValueError("Die Anzahl der Simulationsdurchläufe muss mindestens 1 sein.")
    if not isinstance(package_count, int) or package_count < 1:
        raise ValueError("Die Paketmenge muss eine positive ganze Zahl sein.")
    if not 0 <= mix_station_percent <= 100:
        raise ValueError("Der Paketstationsanteil muss zwischen 0 und 100 % liegen.")
    if not (0 <= failed_rate_min_percent <= failed_rate_max_percent <= 100):
        raise ValueError("Die Grenzen der Fehlzustellquote müssen zwischen 0 und 100 % liegen.")
    if additional_recipient_distance_km < 0:
        raise ValueError("Der zusätzliche Empfängerweg darf nicht negativ sein.")

    rng = np.random.default_rng(seed)
    # Gleichverteilung diskreter ganzzahliger Prozentwerte, Obergrenze inklusive.
    failed_rate_percent = rng.integers(failed_rate_min_percent, failed_rate_max_percent + 1, size=runs)
    p_failed = failed_rate_percent / 100.0

    personnel_cost = 17.50 * WORKING_HOURS_PER_DAY
    vehicle_readiness_cost = 2.25 * WORKING_HOURS_PER_DAY
    fixed_daily_cost = personnel_cost + vehicle_readiness_cost
    diesel_price = 1.35
    fuel_l_per_km = 10.0 / 100.0

    mix_station_n = round(package_count * mix_station_percent / 100)
    mix_home_n = package_count - mix_station_n
    scenarios = {
        "Haustürlieferung": (package_count, 0),
        "Paketstation": (0, package_count),
        f"Mischkonzept ({100-mix_station_percent}/{mix_station_percent})": (mix_home_n, mix_station_n),
    }

    records: list[pd.DataFrame] = []
    for scenario, (home_n, station_n) in scenarios.items():
        # Die Fehlzustellungen werden direkt aus der gezogenen Quote berechnet.
        # Es gibt keine zusätzliche Zufallsziehung für die konkrete Paketanzahl.
        failed = np.ceil(home_n * p_failed).astype(int) if home_n else np.zeros(runs, dtype=int)
        vehicle_km = (home_n - failed) * 0.93 + failed * 1.86 + station_n * 0.60
        fuel_litres = vehicle_km * fuel_l_per_km
        fuel_cost = fuel_litres * diesel_price
        logistics_cost = fixed_daily_cost + fuel_cost
        home_successful = home_n - failed
        vehicle_emissions_g = home_successful * 565 + failed * 660 + station_n * 550

        records.append(pd.DataFrame({
            "Durchlauf": np.arange(runs),
            "Strategie": scenario,
            "Gezogene Fehlzustellquote (%)": failed_rate_percent,
            "Erfolglose Erstzustellungen": failed,
            "Haustürpakete": home_n,
            "Paketstationspakete": station_n,
            "Fahrzeugkilometer": vehicle_km,
            "Kraftstoffverbrauch (l)": fuel_litres,
            "Kraftstoffkosten (€)": fuel_cost,
            "Personalkosten (€)": personnel_cost,
            "Fahrzeugbereitstellungskosten (€)": vehicle_readiness_cost,
            "Logistikkosten (€)": logistics_cost,
            "Fahrzeugemissionen (kg CO₂e)": vehicle_emissions_g / 1000,
            "Empfängerweg (km)": station_n * additional_recipient_distance_km,
        }))
    return pd.concat(records, ignore_index=True)


def strategy_means(results: pd.DataFrame) -> pd.DataFrame:
    cols = ["Logistikkosten (€)", "Fahrzeugkilometer", "Kraftstoffverbrauch (l)",
            "Erfolglose Erstzustellungen", "Fahrzeugemissionen (kg CO₂e)",
            "Haustürpakete", "Paketstationspakete"]
    return results.groupby("Strategie", sort=False)[cols].mean().reset_index()


def distribution_summary(results: pd.DataFrame) -> pd.DataFrame:
    metrics = ["Logistikkosten (€)", "Fahrzeugkilometer", "Kraftstoffverbrauch (l)",
               "Erfolglose Erstzustellungen", "Fahrzeugemissionen (kg CO₂e)"]
    rows = []
    for scenario, frame in results.groupby("Strategie", sort=False):
        for metric in metrics:
            values = frame[metric]
            rows.append({"Strategie": scenario, "Kennzahl": metric, "Mittelwert": values.mean(),
                         "Median": values.median(), "5. Perzentil": values.quantile(0.05),
                         "95. Perzentil": values.quantile(0.95),
                         "Standardabweichung": values.std(ddof=1) if len(values) > 1 else 0.0})
    return pd.DataFrame(rows)


def recipient_mode_impact(additional_distance_km: float = 1.52, package_count: int = PACKAGES_PER_DAY) -> pd.DataFrame:
    """Empfängerwege je Verkehrsmittel; Verkehrsmittel sind Alternativen, keine Verteilung."""
    rows = []
    for mode, data in TRANSPORT_MODES.items():
        g_per_trip = data["emissions_g_per_person_km"] * additional_distance_km
        rows.append({
            "Verkehrsmittel": mode,
            "Emissionen je Empfängerweg (g)": g_per_trip,
            f"Emissionen bei {package_count} Sendungen (kg)": g_per_trip * package_count / 1000,
            f"Emissionen bei {package_count // 2} Sendungen (kg)": g_per_trip * (package_count // 2) / 1000,
        })
    return pd.DataFrame(rows).set_index("Verkehrsmittel")


def ecological_comparison(means: pd.DataFrame, recipient_table: pd.DataFrame) -> pd.DataFrame:
    """Stellt Empfänger- und Gesamtemissionen als alternative Verkehrsmittelfälle dar."""
    out = means[["Strategie", "Fahrzeugemissionen (kg CO₂e)", "Kraftstoffverbrauch (l)"]].copy()
    out = out.rename(columns={"Fahrzeugemissionen (kg CO₂e)": "CO₂e-Emissionen Zustellung (kg)",
                              "Kraftstoffverbrauch (l)": "Kraftstoffverbrauch (l)"})
    mode_cols = ["Pkw", "ÖPNV", "Fahrrad/Fußweg"]
    for mode in mode_cols:
        recipient_values = []
        for strategy in out["Strategie"]:
            row = means.loc[means["Strategie"] == strategy].iloc[0]
            count = int(row["Paketstationspakete"])
            # recipient_table hat 160- und 80-Sendungs-Spalten; deren Werte werden passend gewählt.
            per_trip_g = float(recipient_table.loc[mode, "Emissionen je Empfängerweg (g)"])
            # Bei reiner Haustürlieferung gibt es keine Empfängerwege zur Paketstation.
            recipient_values.append(per_trip_g * count / 1000.0 if count > 0 else np.nan)
        out[f"Empfänger CO₂e – {mode} (kg)"] = recipient_values
        gesamt_spalte = {
            "Pkw": "Gesamt CO2e-PKW (kg)",
            "ÖPNV": "Gesamt CO2e-ÖPNV (kg)",
            "Fahrrad/Fußweg": "Gesamt CO2e-Fahrrad/Fußweg (kg)",
        }[mode]
        out[gesamt_spalte] = out["CO₂e-Emissionen Zustellung (kg)"] + out[f"Empfänger CO₂e – {mode} (kg)"]
    return out
