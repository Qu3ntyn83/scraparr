# Sicherheit

## Schwachstelle melden

Bitte kein öffentliches Issue mit Einzelheiten. Gibt es im Repository unter **Security** den Knopf **Report a vulnerability**,
nutze ihn. Sonst reicht ein Issue ohne Details mit der Bitte um Kontakt.

Unterstützt wird der aktuelle Stand von `main`.

## Betrieb


- Scraparr startet **ohne Anmeldung**. Wer die Adresse erreicht, kann Dateien der Mediathek umbenennen und Metadaten überschreiben.
  `WEB_USER` und `WEB_PASS` setzen oder nur im internen Netz betreiben.
- HTTP Basic überträgt das Passwort nur kodiert. Von außen gehört ein Reverse Proxy mit HTTPS davor.
- Die Webhooks für Radarr und Sonarr laufen am Login vorbei und prüfen ein eigenes Token. Die Webhook-Adresse wie ein Passwort behandeln.
- In der Oberfläche eingetragene API-Schlüssel liegen in der Datenbank unter `data/`, die YouTube-Cookies in `data/cookies.txt`.
  Das Verzeichnis schützen und für die Cookies ein Zweitkonto verwenden.
- Der Container läuft unter der eingestellten `PUID`/`PGID`, nicht als Root. Er braucht Schreibrechte auf der Mediathek.
