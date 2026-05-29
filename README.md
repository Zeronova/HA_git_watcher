# Git Watcher

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://github.com/hacs/integration)

Home Assistant Integration zum Überwachen öffentlicher GitHub-Repositories. Kein API-Key, kein Login nötig.

## Wozu es da ist

Behalte Releases und Aktivität beliebiger öffentlicher GitHub-Repos im Auge – egal ob eigene oder fremde. Ideal um Benachrichtigungen bei neuen Releases zu triggern oder auf dem Dashboard zu sehen, wie aktuell ein Repo ist.

## Installation

### HACS (empfohlen)

1. HACS → Integrationen → Drei Punkte → Benutzerdefinierte Repositorys
2. URL: `https://github.com/Zeronova/HA_git_watcher`
3. Kategorie: Integration
4. HACS → Integrationen → Git Watcher → Herunterladen

### Manuell

1. `custom_components/git_watcher/` in dein Home Assistant `custom_components/`-Verzeichnis kopieren
2. Home Assistant neu starten

## Konfiguration

Einstellungen → Geräte und Dienste → Integration hinzufügen → **Git Watcher**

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
- **Release URL** – Link zum Release auf GitHub (deaktiviert)

## Datenquelle

Die Integration nutzt die öffentliche GitHub REST API (v3). Es wird kein API-Key benötigt. Das unauthentifizierte Rate-Limit liegt bei 60 Requests pro Stunde – ausreichend für ein paar Repos im 60-Minuten-Intervall.

## Unterstützte Version

- **HA 2026.4+** (OptionsFlow.config_entry ist read-only)
