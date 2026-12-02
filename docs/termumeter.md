# Optionale TermuMeter-Kopplung (Alpha)

[Zur Übersicht](../README.md)

TermuMeter ergänzt die Einzelgeräteerfassung um Ablesungen des Haushaltsstromzählers. Für die Kopplung wird eine kompatible Version beider Anwendungen benötigt. Die Historienübernahme ist für den Entwicklungsstand 0.2.8-alpha dokumentiert.

1. In HeimEnergie unter Konfigurieren → TermuMeter verbinden den Kopplungsschlüssel aus der Smartphone-Anwendung eingeben.
2. In TermuMeter den Abgleich auslösen. Je nach TermuMeter-Version stehen manueller Abgleich und konfigurierbare automatische Synchronisation zur Verfügung.
3. Prüfen, ob Register 1.8.0, Ablesezeitpunkte und verfügbare Monatsvorwerte korrekt übernommen wurden.
4. Im Dashboard die Haushaltsbilanz öffnen und den Zeitraum sowie die Abdeckung kontrollieren.

Die Haushaltsbilanz vergleicht den gemessenen Haushaltsverbrauch mit Einzelgeräten im selben Zeitraum. Zeitliche Lücken oder interpolierte Stände müssen als solche behandelt werden. Ein fehlender oder negativer Differenzwert darf nicht durch frei erfundene Verbrauchswerte ersetzt werden. Die Kopplung ist optional; HeimEnergie funktioniert weiterhin ohne sie.

<!-- heimenergie:screenshots:begin -->
## Screenshots zur Kopplung

[TermuMeter verbinden](screenshots.md#termumeter-verbinden) · [Synchronisation](screenshots.md#termumeter--synchronisation).
<!-- heimenergie:screenshots:end -->

Schlüssel, Adressen und echte Ablesedaten nicht öffentlich teilen. Der genaue Umfang des Imports hängt von den installierten Alpha-Versionen und den tatsächlich verfügbaren Ablesungen ab.

## Historische Ablesungen und Monatsvorwerte

Seit v0.2.8-alpha gilt:

- Geprüfte historische Ablesungen werden mit ihrem ursprünglichen Zeitstempel gespeichert.
- Beim ersten manuellen Abgleich werden vorhandene Auslesungen des gekoppelten Haushaltszählers übernommen.
- Wiederholte Übertragungen sind möglich.
- Monatsvorwerte werden dauerhaft nach Stichtag gespeichert.
- Aus vorhandenen Ablesedifferenzen bestimmbare frühere Zählerstände werden ebenfalls berücksichtigt.
- Direkte Auslesungen haben gegenüber berechneten Zählerständen zum selben Zeitpunkt Vorrang.
- Der gekoppelte Haushaltszähler stellt Register 1.8.0 und das letzte Ableseintervall bereit.
