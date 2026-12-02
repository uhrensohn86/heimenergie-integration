# Einrichtung und Aktualisierung

[Zur Übersicht](../README.md)

<!-- heimenergie:screenshots:begin -->
## Bebilderte Einrichtung

[Geräteauswahl und Tarifeinstellungen](screenshots.md#geräte-und-tarif).
<!-- heimenergie:screenshots:end -->

## Voraussetzungen

Home Assistant mit Marketplace bzw. HACS, mindestens ein geeigneter Leistungssensor oder ein entsprechend ausgestattetes Messgerät. Ein kumulativer kWh-Sensor verbessert die Messgrundlage. Prüfe die Anforderungen der jeweils angebotenen Release-Version; für das Community-Dashboard gilt zusätzlich Home Assistant 2026.5 oder neuer.

## Einrichtung

1. Installiere die Integration als Kategorie Integration. Bei manueller Installation gehört der Inhalt nach `custom_components/heimenergie/` im HA-Konfigurationsordner. Starte HA nach Bedarf neu.
2. Öffne Einstellungen → Geräte & Dienste → Integration hinzufügen → HeimEnergie.
3. Wähle einen festen Arbeitspreis in €/kWh oder eine vorhandene Preisentität und hinterlege den monatlichen Grundpreis.
4. Wähle Messgeräte bzw. bei fehlendem Geräteeintrag den Leistungssensor. Ordne dann den tatsächlichen Verbraucher zu: ein vorhandenes HA-Gerät oder einen frei benannten logischen Verbraucher.
5. Kontrolliere den Katalogsensor (normalerweise `sensor.heimenergie_katalog`) und vergleiche die zugeordneten Werte mit den Quellsensoren.

## Bestehende Geräte ändern

Über den Konfigurationsdialog lassen sich weitere Messgeräte hinzufügen. Für einen echten Verbraucherwechsel die vorhandene Zuordnung ausdrücklich bearbeiten und die Option für eine neue Messung aktivieren. Bei einer reinen Umbenennung diese Option nicht setzen. So wird die bisherige Messidentität nicht unbeabsichtigt gewechselt.

## Updates

Vorher Backup erstellen, im Marketplace das gewünschte Release auswählen und gegebenenfalls Vorabversionen einschalten. Nach einem Integrationsupdate Home Assistant neu starten. Anschließend den Katalog und einige Zeitraumsensoren prüfen. Bestehende Einträge nicht vorsorglich entfernen: das kann lokale Zählerdaten löschen. Versionsspezifische Hinweise stehen in den [Release Notes](https://github.com/uhrensohn86/heimenergie-integration/releases) und im [Changelog](../CHANGELOG.md).
