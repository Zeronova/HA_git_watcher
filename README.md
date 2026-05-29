# GitHub Radar

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://github.com/hacs/integration)

Home Assistant Integration zum Überwachen öffentlicher GitHub-Repositories. Kein API-Key, kein Login nötig.

## Wozu es da ist

Behalte Releases, Commits und Aktivität beliebiger öffentlicher GitHub-Repos im Auge – egal ob eigene oder fremde. Ideal um Benachrichtigungen bei neuen Releases zu triggern oder auf dem Dashboard zu sehen, wie aktuell ein Repo ist.

## Installation

### HACS (empfohlen)

1. HACS → Integrationen → Drei Punkte → Benutzerdefinierte Repositorys
2. URL: `https://github.com/Zeronova/HA_github_radar`
3. Kategorie: Integration
4. HACS → Integrationen → GitHub Radar → Herunterladen

### Manuell

1. `custom_components/github_radar/` in dein Home Assistant `custom_components/`-Verzeichnis kopieren
2. Home Assistant neu starten

## Konfiguration

Einstellungen → Geräte und Dienste → Integration hinzufügen → **GitHub Radar**

Gib ein Repository im Format `Owner/Repo` oder als vollständige URL ein, z.B.:
- `HKUDS/nanobot`
- `https://github.com/HKUDS/nanobot`

Jedes Repository wird als eigenes Gerät angelegt.

## Sensoren (pro Repository)

- **Version** – aktuellster Release-Tag (z.B. `v1.2.3`)
- **Release Datum** – Zeitstempel des Releases
- **Tage seit Release** – Anzahl Tage seit dem letzten Release
- **Commits seit Release** – Anzahl neuer Commits seit dem letzten Release-Tag
- **Sterne** – Anzahl GitHub-Stars (deaktiviert, bei Bedarf einschaltbar)
- **Letzter Commit** – Zeitstempel des letzten Pushs (default enabled)
- **Offene Issues** – Anzahl offener Issues (deaktiviert)

## Datenquelle

Die Integration nutzt die öffentliche GitHub REST API (v3). Es wird kein API-Key benötigt. Das unauthentifizierte Rate-Limit liegt bei 60 Requests pro Stunde – ausreichend für ein paar Repos im 60-Minuten-Intervall.

## Voraussetzungen

- **HA 2026.4+** (OptionsFlow.config_entry ist read-only)
