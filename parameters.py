"""Zentrale Modellparameter und Quellendokumentation der Bachelorarbeit."""

PAKETE_PRO_LIEFERTAG = 160
ARBEITSSTUNDEN_PRO_TAG = 8.0
SIMULATION_RUNS_DEFAULT = 1000
SIMULATION_RUNS_MIN = 1
SIMULATION_RUNS_MAX = 100000

FEHLQUOTE_MIN = 0.35
FEHLQUOTE_MAX = 0.50

# Kompatible Konstanten für die Berechnungsfunktionen.
PACKAGES_PER_DAY = PAKETE_PRO_LIEFERTAG
WORKING_HOURS_PER_DAY = ARBEITSSTUNDEN_PRO_TAG
FAILED_RATE_MIN = FEHLQUOTE_MIN
FAILED_RATE_MAX = FEHLQUOTE_MAX

# Alle Quellen- und Parameterangaben stehen in derselben Struktur wie in der CSV.
PARAMETERZEILEN = [
    ["Pakete je Liefertag", "Pakete/Tag", "160", "Bundesverband Paket- und Expresslogistik e. V. (BPEX) & KE-CONSULT Kurte&Esser GbR (2025, S. 15)", ""],
    ["Arbeitszeit", "h/Tag", "8", "Eigene Modellannahme", "Kostenbasis, keine Tourbegrenzung"],
    ["Quote erfolgloser Erstzustellungen", "%", "35–50", "Heinemann (2026, S. 149)", "Einziger variabler Parameter, Gleichverteilung"],
    ["Paketstationsanteil Mischkonzept", "%", "50", "Eigene Modellannahme", ""],
    ["Schließfächer je Paketstation", "Schließfächer", "68", "DHL Paket GmbH (2019, S. 2)", ""],
    ["Pakete je Paketstation und Tag", "Pakete/Station/Tag", "14", "Bundesverband Paket- und Expresslogistik e. V. (BPEX) & KE-CONSULT Kurte&Esser GbR (2026, S. 11–16); Eigene Berechnung", ""],
    ["Werktage NRW", "Tage/Jahr", "302", "Eigene Berechnung auf Basis von 2025", "Werktage (Montag-Samstag) pro Jahr"],
    ["Personalkosten", "€/h", "17,50", "Deutsche Post AG (2026)", "Tariflohn eines Zustellers in Bochum"],
    ["Bereitschaftskosten des Fahrzeugs", "€/h", "2,25", "Brabänder (2020, S. 38)", ""],
    ["Dieselpreis netto", "€/l", "1,35", "European Commission (2026, Excel-Blatt „Prices with taxes“)", ""],
    ["Dieselverbrauch", "l/100 km", "10", "Bundesverband Paket- und Expresslogistik e. V. (BPEX) & KE-CONSULT Kurte&Esser GbR (2025, S. 26)", "Modellannahme innerhalb des Quellenbereichs"],
    ["Fahrzeug-km Haustür", "km/Paket", "0,93", "Hovi & Bø (2024, S. 5)", ""],
    ["Fahrzeug-km Paketstation", "km/Paket", "0,60", "Hovi & Bø (2024, S. 5)", ""],
    ["Zusatz-km Fehlversuch", "km/Fehlversuch", "1,86", "Eigene Modellannahme auf Basis von 2 × 0,93 km (Fahrzeug-km Haustür)", ""],
    ["CO2e Haustür erfolgreich", "g/Paket", "565", "Bundesverband Paket- und Expresslogistik e. V. (BPEX) & KE-CONSULT Kurte&Esser GbR (2025, S. 31)", "TTW-Sendungswert"],
    ["CO2e Paketstation", "g/Paket", "550", "Bundesverband Paket- und Expresslogistik e. V. (BPEX) & KE-CONSULT Kurte&Esser GbR (2025, S. 31)", "TTW-Sendungswert, ohne Empfängerweg"],
    ["CO2e Haustür mit Zweitversuch", "g/Paket", "660", "Bundesverband Paket- und Expresslogistik e. V. (BPEX) & KE-CONSULT Kurte&Esser GbR (2025, S. 31)", "TTW-Gesamtwert je betroffener Sendung, kein zusätzlicher Aufschlag auf 565 g"],
    ["Zusätzlicher Empfängerweg", "km (hin und zurück)", "1,52", "Gotsch et al. (2023, S. 25)", ""],
    ["Pkw-Emissionen", "g CO2e/Personen-km", "162", "Gotsch et al. (2023, S. 15)", "Empfängerweg"],
    ["ÖPNV-Emissionen", "g CO2e/Personen-km", "46", "Gotsch et al. (2023, S. 15)", "Empfängerweg"],
    ["Fahrrad/Fußweg-Emissionen", "g CO2e/Personen-km", "0", "Gutenschwager et al. (2024, S. 11)", "Empfängerweg"],
]
PARAMETER_SPALTEN = ["Parameter", "Einheit", "Verwendeter Wert", "Quelle", "Hinweis"]
PARAMETERS = [dict(zip(PARAMETER_SPALTEN, zeile)) for zeile in PARAMETERZEILEN]

TRANSPORT_MODES = {
    "Pkw": {"emissions_g_per_person_km": 162, "source": "Gotsch et al. (2023, S. 15)"},
    "ÖPNV": {"emissions_g_per_person_km": 46, "source": "Gotsch et al. (2023, S. 15)"},
    "Fahrrad/Fußweg": {"emissions_g_per_person_km": 0, "source": "Gutenschwager et al. (2024, S. 11)"},
}
