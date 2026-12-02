# Messung, Kosten und Datenmodell

[Zur Übersicht](../README.md)

Leistung (W) ist ein Momentanwert, Energie (kWh) eine über einen Zeitraum erfasste Menge. HeimEnergie bevorzugt geeignete kumulative Energiesensoren; andernfalls kann es aus der zeitlichen Leistungskurve Energie ableiten. Vorhandene Zeitraumzähler werden bei eindeutiger Zuordnung wiederverwendet. Mehrdeutige Zuordnungen müssen geprüft werden.

## Stromkosten

Variable Kosten ergeben sich aus Energie × Arbeitspreis bzw. einem eindeutig passenden vorhandenen Kostensensor. Der monatliche Grundpreis wird einmal für den Haushalt gerechnet, nicht pro Verbraucher. Tagesanteile orientieren sich an der Länge des Monats; der Wochenwert summiert sieben Tagesanteile, der Monatswert entspricht einer Monatsgebühr und der Jahreswert zwölf Monatsgebühren. Diese Periodenwerte sind nicht mit einer anteiligen Abrechnung bis zur letzten Zählerablesung gleichzusetzen.

## Katalog

Der lokale Katalog ist die Schnittstelle zum Dashboard. Er enthält die Gerätezuordnungen und Referenzen auf Sensoren. `devices` umfasst Verbraucher und Messgeräte, `fixed` verweist auf Tarif-/Fixkostenwerte. Das Dashboard liest die zugeordneten Entitäten aus HA und verwaltet keine zweite Geräteliste.

## Grenzen

- Neue Zeitraumsensoren beginnen mit der Einrichtung. Alte Daten werden nicht pauschal nachgetragen.
- Bei einer W-Integration können Messlücken zu fehlenden Energiewerten führen. Seltene kWh-Meldungen über eine Periodengrenze sind zeitlich nicht exakt aufteilbar.
- Ein geänderter Arbeitspreis kann für den ganzen laufenden Zeitraum wirken; eine vollständige Tarifhistorie fehlt.
- Die Summe erfasster Geräte ist ohne geeigneten Haushaltszähler keine Gesamtabrechnung.
