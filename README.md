# Nachhaltige letzte Meile – Monte-Carlo-Simulationsmodell

Streamlit-Anwendung zum simulationsbasierten Vergleich von drei Zustellkonzepten für einen Liefertag mit 160 Paketen:

1. 100 % Haustürlieferung
2. 100 % Paketstationslieferung
3. 50 % Haustür- und 50 % Paketstationslieferung

## Monte-Carlo-Logik

- Einziger variabler Parameter ist die Quote erfolgloser Erstzustellungen.
- Je Simulationsdurchlauf wird ein ganzzahliger Prozentwert von 35 % bis einschließlich 50 % mit gleicher Wahrscheinlichkeit gezogen (Gleichverteilung).
- Die Anzahl der erfolglosen Erstzustellungen wird direkt aus der gezogenen Quote und der Anzahl der Haustürpakete berechnet. Das Ergebnis wird auf die nächste ganze Zahl aufgerundet (z. B. 160 × 36 % = 57,6, aufgerundet 58).
- Es erfolgt keine zusätzliche Zufallsziehung für die Anzahl der erfolglosen Erstzustellungen.
- Alle übrigen Modellparameter bleiben konstant.
- Die drei Szenarien enthalten jeweils insgesamt 160 Pakete; im Mischkonzept sind es 80 Haustür- und 80 Paketstationspakete.

## Kostenmodell

Die täglichen Fixkosten betragen 8 h × 17,50 €/h Personalkosten + 8 h × 2,25 €/h Bereitschaftskosten des Fahrzeugs = 158,00 €. Hinzu kommen die Diesel-Kraftstoffkosten aus Fahrzeugkilometern × 10 l/100 km × 1,35 €/l. Die 8 Stunden dienen ausschließlich als Kostenbasis und begrenzen die simulierte Tour nicht.

## Fahrzeugkilometer

- Haustürzustellung: 0,93 km je Paket.
- Paketstation: 0,60 km je Paket.
- Je erfolglosem Erstversuch werden zusätzlich 1,86 km (2 × 0,93 km) angesetzt.

## CO₂e-Abgrenzung

Die CO₂e-Vergleichsgrafik verwendet die sendungsbezogenen TTW-Faktoren aus BPEX (2025, S. 31): 565 g je erfolgreicher Haustürsendung, 660 g je Haustürsendung mit zweitem Zustellversuch und 550 g je Paketstationssendung. Der Wert von 660 g wird als gesamter Wert für die betroffene Sendung verwendet, nicht als zusätzlicher Aufschlag auf 565 g. Zusätzliche Empfängerwege werden separat nach Pkw, ÖPNV und Fahrrad/Fußweg berechnet und nicht in die Zustellfahrzeug-Grafik eingerechnet.

Der Diesel-Emissionsfaktor von 2.540 g CO₂e/l (BPEX 2025, S. 26) wird in der Parameterdokumentation geführt, aber nicht zusätzlich auf die BPEX-Sendungswerte aufgeschlagen, um Doppelzählung unterschiedlicher Emissionsansätze zu vermeiden. Kraftstoffverbrauch wird separat als ökologische Kennzahl ausgewiesen.

## Paketstationen und Empfängerwege

Für die Empfängerwege wird der zusätzliche Mehrweg (Hin- und Rückweg) pro Abholung angesetzt. Der Mehrweg beträgt 1,52 km. Die App zeigt für Pkw, ÖPNV und Fahrrad/Fußweg ausschließlich die Emissionen je Empfängerweg sowie die hochgerechneten Emissionen für 160 bzw. 80 Paketstationssendungen. Fahrrad und Fußweg werden aufgrund des identischen Emissionsfaktors von 0 g CO₂e/Personen-km als gemeinsame Alternative dargestellt. Die Verkehrsmittel sind alternative Fälle; eine Aufteilung der Empfänger auf die Verkehrsmittel wird nicht angenommen.

## Frontend und Eingaben

Die Eingabefelder für Paketmenge, Paketstationsanteil im Mischkonzept, Unter- und Obergrenze der Fehlzustellquote sowie die Anzahl der Simulationsdurchläufe sind bearbeitbar. Die vor eingestellten Standardwerte entsprechen der bisherigen Modellgrundlage (160 Pakete, 50 % Mischanteil, 35–50 % Fehlzustellquote und 1.000 Simulationsdurchläufe). Die Verteilungen zeigen nur Haustürlieferung und Mischkonzept; die reine Paketstationsstrategie ist dort ausgeblendet. Der CSV-Export befindet sich am unteren Ende der Hauptseite.

## Installation und Start

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Tests

```bash
pytest -q
```

## Funktionsweise GitHub und Streamlit Community Cloud

Alle Dateien dieses Ordners in das gewünschte GitHub-Repository hochladen. In Streamlit Community Cloud das Repository, den Branch und `app.py` als Hauptdatei auswählen. `requirements.txt` enthält die benötigten Pakete.

## Wichtige Modellgrenzen

Keine Routenoptimierung; keine Fahrgemeinschaften oder ohnehin stattfindende Empfängerwege; keine zusätzliche Personalzeit für Zweitzustellversuche; 8 Stunden werden als pauschale Kostenbasis verwendet. Die Quellennachweise und Seitenangaben sind im Parameter-Tab und in `parameterquellen.csv` dokumentiert.
