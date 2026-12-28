"""Streamlit-Oberfläche für den Vergleich der Zustellkonzepte."""
import pandas as pd
import plotly.express as px
import streamlit as st

from parameters import (
    FAILED_RATE_MAX, FAILED_RATE_MIN, PACKAGES_PER_DAY, PARAMETERS,
    SIMULATION_RUNS_DEFAULT, SIMULATION_RUNS_MAX, SIMULATION_RUNS_MIN,
    TRANSPORT_MODES,
)
from simulation import (
    distribution_summary, ecological_comparison, recipient_mode_impact,
    run_monte_carlo, strategy_means,
)

ROT = "#b53636"
ROT_HELL = "#FFB3B3"

def tabelle_zentriert(daten, *, index_anzeigen=False, formatierung=None):
    """Formatiert Tabellen mit mittiger Ausrichtung und roter Kopfzeile."""
    stil = daten.style.set_properties(**{"text-align": "center"}).set_table_styles([
        {"selector": "th", "props": [("text-align", "center"), ("background-color", ROT), ("color", "white")]},
        {"selector": "td", "props": [("text-align", "center")]},
        {"selector": "th.row_heading", "props": [("background-color", ROT), ("color", "white")]},
    ])
    if formatierung:
        stil = stil.format(formatierung)
    st.dataframe(stil, use_container_width=True, hide_index=not index_anzeigen)


st.set_page_config(page_title="Nachhaltige letzte Meile", page_icon="📦", layout="wide")
st.title("Nachhaltige letzte Meile – Simulationsmodell")
st.caption("Monte-Carlo-Vergleich von Haustürlieferung, Paketstation und Mischkonzept")

linke_spalte, rechte_spalte = st.columns([0.95, 1.75], gap="large")
with linke_spalte:
    st.subheader("Aktuelle Einstellungen")
    st.markdown("**Simulationsparameter**")
    with st.container(border=True):
        kopf_links, kopf_rechts = st.columns([1.2, 1])
        kopf_links.markdown("**Simulationsparameter**")
        kopf_rechts.markdown("**Eingabe**")

        def parameterzeile(bezeichnung, schluessel, *, wert, minimum=None, maximum=None, schritt=None, hilfe=None):
            text_spalte, eingabe_spalte = st.columns([1.2, 1])
            text_spalte.write(bezeichnung)
            optionen = {"label": bezeichnung, "value": wert, "key": schluessel, "label_visibility": "collapsed"}
            if minimum is not None:
                optionen["min_value"] = minimum
            if maximum is not None:
                optionen["max_value"] = maximum
            if schritt is not None:
                optionen["step"] = schritt
            if hilfe is not None:
                optionen["help"] = hilfe
            return eingabe_spalte.number_input(**optionen)

        paketmenge = parameterzeile("Pakete je Liefertag", "paketmenge", wert=PACKAGES_PER_DAY,
                                    minimum=1, maximum=10000, schritt=1)
        mischanteil = parameterzeile("Paketstationsanteil im Mischkonzept (%)", "mischanteil", wert=50,
                                     minimum=0, maximum=100, schritt=1)
        fehlquote_min = parameterzeile("Fehlzustellquote – Untergrenze (%)", "fehlquote_min",
                                       wert=int(FAILED_RATE_MIN * 100), minimum=0, maximum=100, schritt=1)
        fehlquote_max = parameterzeile("Fehlzustellquote – Obergrenze (%)", "fehlquote_max",
                                       wert=int(FAILED_RATE_MAX * 100), minimum=0, maximum=100, schritt=1)
        durchlaeufe = parameterzeile("Simulationsdurchläufe", "durchlaeufe", wert=SIMULATION_RUNS_DEFAULT,
                                     minimum=SIMULATION_RUNS_MIN, maximum=SIMULATION_RUNS_MAX, schritt=1)
        simulation_starten = st.button("Simulation starten", type="primary", use_container_width=True)
    st.caption("Nur die erfolglose Erstzustellquote wird stochastisch variiert. Sie wird als ganzzahliger Prozentwert gleichverteilt innerhalb der festgelegten Grenzen gezogen. Die 8-Stunden-Arbeitszeit dient ausschließlich als Kostenbasis.")

if fehlquote_min > fehlquote_max:
    st.error("Die Untergrenze der Fehlzustellquote darf nicht größer als die Obergrenze sein.")
    st.stop()

einstellungen = {
    "durchlaeufe": int(durchlaeufe), "pakete": int(paketmenge), "mischanteil": int(mischanteil),
    "fehlquote_min": int(fehlquote_min), "fehlquote_max": int(fehlquote_max),
}
if "simulationsergebnisse" not in st.session_state or simulation_starten or st.session_state.get("letzte_einstellungen") != einstellungen:
    with st.spinner("Monte-Carlo-Simulation wird ausgeführt …"):
        st.session_state.simulationsergebnisse = run_monte_carlo(
            runs=einstellungen["durchlaeufe"], package_count=einstellungen["pakete"],
            mix_station_percent=einstellungen["mischanteil"],
            failed_rate_min_percent=einstellungen["fehlquote_min"],
            failed_rate_max_percent=einstellungen["fehlquote_max"],
        )
        st.session_state.letzte_einstellungen = einstellungen.copy()

ergebnisse = st.session_state.simulationsergebnisse
einstellungen = st.session_state.letzte_einstellungen
mittelwerte = strategy_means(ergebnisse)
empfaengertabelle = recipient_mode_impact(package_count=einstellungen["pakete"])
oekotabelle = ecological_comparison(mittelwerte, empfaengertabelle)

with rechte_spalte:
    st.subheader("Ergebnisse im Überblick")
    reiter = st.tabs(["Strategievergleich", "Verteilungen", "Parameter und Annahmen"])
    with reiter[0]:
        st.markdown("**Ökonomische Vergleichskriterien – Mittelwerte je Liefertag**")
        wirtschaft = mittelwerte[["Strategie", "Logistikkosten (€)", "Fahrzeugkilometer", "Erfolglose Erstzustellungen"]]
        tabelle_zentriert(wirtschaft, formatierung={
            "Logistikkosten (€)": "{:,.2f}", "Fahrzeugkilometer": "{:,.1f}",
            "Erfolglose Erstzustellungen": "{:,.1f}",
        })

        st.markdown("**Ökologische Vergleichskriterien – Mittelwerte je Liefertag**")
        oeko_spalten = ["Strategie", "CO₂e-Emissionen Zustellung (kg)", "Gesamt CO2e-PKW (kg)",
                        "Gesamt CO2e-ÖPNV (kg)", "Gesamt CO2e-Fahrrad/Fußweg (kg)", "Kraftstoffverbrauch (l)"]
        tabelle_zentriert(oekotabelle[oeko_spalten], formatierung={spalte: "{:,.2f}" for spalte in oeko_spalten if spalte != "Strategie"})
        st.caption("Die Gesamtwerte werden für Pkw, ÖPNV und Fahrrad/Fußweg als alternative Fälle ausgewiesen. Eine Verkehrsmittelverteilung wird nicht unterstellt.")

        st.markdown("**Empfängerwege und Auswirkungen der Verkehrsmittel auf Paketstationen**")
        tabelle_zentriert(empfaengertabelle, index_anzeigen=True, formatierung={spalte: "{:,.2f}" for spalte in empfaengertabelle.columns})

        st.markdown("**Logistikkosten der drei Lieferkonzepte**")
        fig_kosten = px.bar(mittelwerte, x="Strategie", y="Logistikkosten (€)", text_auto=".2f", color_discrete_sequence=[ROT])    
        st.plotly_chart(fig_kosten, use_container_width=True)
        st.markdown("**Fahrzeugkilometer der drei Lieferkonzepte**")
        fig_km = px.bar(mittelwerte, x="Strategie", y="Fahrzeugkilometer", text_auto=".1f", color_discrete_sequence=[ROT])
        st.plotly_chart(fig_km, use_container_width=True)
        st.markdown("**CO₂e-Emissionen der drei Lieferkonzepte (ohne zusätzliche Empfängerwege)**")
        fig_co2 = px.bar(mittelwerte, x="Strategie", y="Fahrzeugemissionen (kg CO₂e)", text_auto=".2f", color_discrete_sequence=[ROT])
        st.plotly_chart(fig_co2, use_container_width=True)
        st.caption("Die CO₂e-Grafik zeigt ausschließlich die sendungsbezogenen Zustellfahrzeug-Emissionen. Zusätzliche Empfängerwege sind nicht Bestandteil dieser Grafik.")
        st.markdown("**Kraftstoffverbrauch der drei Lieferkonzepte**")
        fig_kraftstoff = px.bar(mittelwerte, x="Strategie", y="Kraftstoffverbrauch (l)", text_auto=".2f", color_discrete_sequence=[ROT])
        st.plotly_chart(fig_kraftstoff, use_container_width=True)
    
    with reiter[1]:
        st.markdown("**Verteilungen über die Monte-Carlo-Durchläufe**")
        verteilungsdaten = ergebnisse[ergebnisse["Strategie"] != "Paketstation"]
        kennzahl = st.selectbox("Kennzahl", ["Logistikkosten (€)", "Fahrzeugkilometer", "Kraftstoffverbrauch (l)",
                                              "Erfolglose Erstzustellungen", "Fahrzeugemissionen (kg CO₂e)"])
        farben = {name: farbe for name, farbe in zip(verteilungsdaten["Strategie"].drop_duplicates(), [ROT, ROT_HELL])}
        fig_verteilung = px.histogram(verteilungsdaten, x=kennzahl, color="Strategie", barmode="overlay",
                                      opacity=0.7, nbins=35, color_discrete_map=farben)
        st.plotly_chart(fig_verteilung, use_container_width=True)
        verteilungsuebersicht = distribution_summary(verteilungsdaten)
        st.markdown("**Verteilungsübersicht**")
        tabelle_zentriert(verteilungsuebersicht[verteilungsuebersicht["Kennzahl"] == kennzahl], formatierung={
            "Mittelwert": "{:,.2f}", "Median": "{:,.2f}", "5. Perzentil": "{:,.2f}",
            "95. Perzentil": "{:,.2f}", "Standardabweichung": "{:,.2f}",
        })

    with reiter[2]:
        st.markdown("**Parameter, Quellen und Modellannahmen**")
        tabelle_zentriert(pd.DataFrame(PARAMETERS))
        st.markdown("**Berechnungslogik und Abgrenzungen**")
        st.markdown(
            "- Logistikkosten = 8 h × 17,50 €/h Personalkosten + 8 h × 2,25 €/h Fahrzeugbereitstellung + Kraftstoffkosten.\n"
            "- Kraftstoffverbrauch = Fahrzeugkilometer × 10 l/100 km; Kraftstoffkosten = Liter × 1,35 €/l.\n"
            "- Fahrzeugkilometer = 0,93 km je Haustürpaket + 0,60 km je Paketstationspaket + 1,86 km je erfolglosem Erstversuch.\n"
            "- CO₂e-Zustellemissionen basieren auf den sendungsbezogenen BPEX-Werten; Empfängerwege werden separat ausgewiesen.\n"
            "- Ein Liefertag mit einem Transporter; 8 Stunden sind Kostenbasis und keine zeitliche Begrenzung der Tour."
        )

st.divider()
st.download_button("Simulationsergebnisse als CSV herunterladen",
                    data=ergebnisse.to_csv(index=False).encode("utf-8-sig"),
                    file_name="simulationsergebnisse_monte_carlo.csv", mime="text/csv")
st.caption("Modellgrenzen: keine Routenoptimierung; keine Wegeketten, Fahrgemeinschaften oder ohnehin stattfindenden Empfängerwege. TTW bezeichnet die Emissionen innerhalb der Fahrzeugnutzungsphase und umfasst nicht die vorgelagerte Energiebereitstellung (Well-to-Tank).")
