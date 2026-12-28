import numpy as np
import pytest
from simulation import run_monte_carlo, strategy_means, recipient_mode_impact, ecological_comparison


def test_three_strategies_and_fixed_package_counts():
    df = run_monte_carlo(runs=200, seed=7)
    assert len(df) == 600
    mixed = df[df["Strategie"].str.startswith("Mischkonzept")].iloc[0]
    assert mixed["Haustürpakete"] == 80
    assert mixed["Paketstationspakete"] == 80


def test_failed_rate_is_integer_uniform_support_within_limits():
    df = run_monte_carlo(runs=5000, seed=9)
    values = df["Gezogene Fehlzustellquote (%)"]
    assert values.between(35, 50).all()
    assert np.all(values == values.astype(int))
    assert set(values.unique()).issubset(set(range(35, 51)))
    assert len(values.unique()) == 16


def test_failed_deliveries_are_ceiling_of_rate_times_home_packages():
    df = run_monte_carlo(runs=500, package_count=160, seed=13)
    home = df[df["Strategie"] == "Haustürlieferung"]
    expected = np.ceil(160 * home["Gezogene Fehlzustellquote (%)"] / 100).astype(int)
    assert np.array_equal(home["Erfolglose Erstzustellungen"].to_numpy(), expected.to_numpy())

    mixed = df[df["Strategie"].str.startswith("Mischkonzept")]
    expected_mixed = np.ceil(80 * mixed["Gezogene Fehlzustellquote (%)"] / 100).astype(int)
    assert np.array_equal(mixed["Erfolglose Erstzustellungen"].to_numpy(), expected_mixed.to_numpy())


def test_station_delivery_has_no_failed_home_deliveries():
    df = run_monte_carlo(runs=100)
    station = df[df["Strategie"] == "Paketstation"]
    assert (station["Erfolglose Erstzustellungen"] == 0).all()


def test_recipient_modes_only_requested_columns():
    table = recipient_mode_impact(1.52)
    assert list(table.columns) == ["Emissionen je Empfängerweg", "Emissionen bei 160 Sendungen", "Emissionen bei 80 Sendungen"]
    assert list(table.index) == ["Pkw", "ÖPNV", "Fahrrad/Fußweg"]
    assert table.loc["Pkw", "Emissionen je Empfängerweg"] == pytest.approx(246.24)
    assert table.loc["Fahrrad/Fußweg", "Emissionen je Empfängerweg"] == 0


def test_cost_formula_and_vehicle_km():
    df = run_monte_carlo(runs=100, seed=2)
    home = df[df["Strategie"] == "Haustürlieferung"]
    expected_km = 160 * 0.93 + home["Erfolglose Erstzustellungen"] * 1.86
    assert np.allclose(home["Fahrzeugkilometer"], expected_km)
    assert np.allclose(home["Logistikkosten (€)"], 158 + home["Fahrzeugkilometer"] * 0.1 * 1.35)


def test_inputs_change_scenario_package_allocation():
    df = run_monte_carlo(runs=10, package_count=200, mix_station_percent=40)
    mixed = df[df["Strategie"].str.startswith("Mischkonzept")].iloc[0]
    assert mixed["Haustürpakete"] == 120
    assert mixed["Paketstationspakete"] == 80


def test_default_simulation_count_and_minimum_are_updated():
    from parameters import SIMULATION_RUNS_DEFAULT, SIMULATION_RUNS_MIN
    from simulation import run_monte_carlo
    assert SIMULATION_RUNS_DEFAULT == 1000
    assert SIMULATION_RUNS_MIN == 1
    assert len(run_monte_carlo()) == 3000


def test_ecological_comparison_has_only_requested_total_columns():
    from simulation import ecological_comparison
    results = run_monte_carlo(runs=20)
    means = strategy_means(results)
    recipients = recipient_mode_impact()
    eco = ecological_comparison(means, recipients)
    expected = ["Strategie", "CO₂e-Emissionen Zustellung (kg)", "Kraftstoffverbrauch (l)",
                "Empfänger CO₂e – Pkw (kg)", "Gesamt CO2e-PKW (kg)",
                "Empfänger CO₂e – ÖPNV (kg)", "Gesamt CO2e-ÖPNV (kg)",
                "Empfänger CO₂e – Fahrrad/Fußweg (kg)", "Gesamt CO2e-Fahrrad/Fußweg (kg)"]
    assert list(eco.columns) == expected
    home = eco[eco["Strategie"] == "Haustürlieferung"].iloc[0]
    recipient_columns = [column for column in eco.columns if column.startswith("Empfänger CO₂e") or column.startswith("Gesamt CO2e-")]
    assert home[recipient_columns].isna().all()
