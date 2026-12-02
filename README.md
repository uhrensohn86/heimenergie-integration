<p align="center"><img src="custom_components/heimenergie/brand/icon.png" width="112" alt="HeimEnergie"></p>

# HeimEnergie Integration

**Stromverbrauch und Kosten lokal in Home Assistant erfassen.**

![Status](https://img.shields.io/badge/Status-Alpha-orange) ![Lizenz](https://img.shields.io/badge/Lizenz-MIT-blue)

[![Im Marketplace öffnen](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=uhrensohn86&repository=heimenergie-integration&category=integration)

[English](docs/README.en.md) · [Änderungen](CHANGELOG.md) · [Datenschutz](PRIVACY.md) · [Fehler melden](https://github.com/uhrensohn86/heimenergie-integration/issues)

HeimEnergie verbindet vorhandene Messgeräte mit ihren tatsächlichen Verbrauchern und stellt die Daten für das [HeimEnergie Dashboard](https://github.com/uhrensohn86/heimenergie-dashboard) bereit. Ein zentraler Stromzähler ist optional.

## Funktionen

- Geräteauswahl über die Oberfläche statt eigener YAML-Konfiguration.
- Automatische Zuordnung geeigneter Leistungs- und Energiesensoren; fehlende Zeitraum- und Kostensensoren werden bereitgestellt.
- Verbrauch und Kosten für Tag, Woche, Monat und Jahr; Grundpreis separat auf Haushaltsebene.
- Unterscheidung zwischen Messgerät und Verbraucher, z. B. Steckdose und Kühlschrank.
- Lokaler Gerätekatalog für das Dashboard; keine doppelte Gerätepflege.
- Experimentelle Kopplung mit TermuMeter für Haushaltszähler und historische Ablesungen (Entwicklungsstand 0.2.8-alpha).

## Schnellstart

1. In Home Assistant den Marketplace öffnen und die Integration über den Link oben hinzufügen. Alternativ das Repository als benutzerdefinierte **Integration** eintragen (bei älteren Installationen in HACS).
2. Integration installieren, bei Bedarf Home Assistant neu starten.
3. Unter Einstellungen → Geräte & Dienste → Integration hinzufügen nach **HeimEnergie** suchen.
4. Strompreis, Grundpreis und Messgeräte konfigurieren; jedem Messgerät einen Verbraucher zuordnen.
5. Optional das HeimEnergie Dashboard installieren.

<!-- heimenergie:screenshots:begin -->
## Einblicke

<p><img src="docs/images/integration-devices-tariff.webp" width="230" alt="Geräte und Tarif"> <img src="docs/images/termumeter-sync.webp" width="310" alt="TermuMeter-Abgleich"></p>

[Bebilderte Konfiguration und TermuMeter-Anbindung](docs/screenshots.md).
<!-- heimenergie:screenshots:end -->

## Dokumentation

| Thema | Inhalt |
| --- | --- |
| [Einrichtung](docs/setup.md) | Voraussetzungen, Geräte, Tarif, Updates |
| [Messung und Kosten](docs/calculation.md) | Datenquellen, Grundpreis, Grenzen |
| [TermuMeter](docs/termumeter.md) | Optionale Haushaltsbilanz und Ablesungen |
| [Fehlerbehebung](docs/troubleshooting.md) | Fehlende Werte, Diagnose und Support |
| [English guide](docs/README.en.md) | English quick start and limitations |

## Entwicklungsstatus

Die Software befindet sich in Entwicklung. Die Dokumentation berücksichtigt den im Hauptbranch beschriebenen Stand 0.2.8-alpha; installierbare Releases können davon abweichen. Vor Updates ein Backup anlegen. Neue Zähler liefern keine automatisch rückwirkend rekonstruierten Werte. Historische Tarifwechsel werden nicht vollständig abgerechnet. HeimEnergie ersetzt keine geeichte Abrechnung.

## Datenschutz und Lizenz

Die Gerätekonfiguration und Messdaten bleiben lokal in Home Assistant. Die optionale TermuMeter-Kopplung verbindet lokale Anwendungen. Keine echten Geräteprofile, Schlüssel oder privaten Messdaten in Issues veröffentlichen. Siehe [Datenschutz](PRIVACY.md). Lizenz: [MIT](LICENSE).
