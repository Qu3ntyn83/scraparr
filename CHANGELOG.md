# Änderungen

## 1.7.3 – 30.12.2026

- Behoben: Bilder werden bei jedem Import aus Radarr erneuert, auch wenn die alte Datei vorher von Hand gelöscht wurde; von Hand gewählte bleiben

## 1.7.2 – 30.12.2026

- DVD-Abbilder mit der Endung `.img` werden wie `.iso` als Film eingelesen

## 1.7.1 – 30.12.2026

- Behoben: Beim Ersetzen eines Films blieb ein altes (englisches) Poster im Ordner liegen; Bilder werden dabei jetzt erneuert, von Hand gewählte bleiben
- Papierkorb-Ordner wie `!Trash!`, `#recycle` und `$RECYCLE.BIN` werden nicht mehr als Filme oder Serien eingelesen

## 1.7.0 – 26.12.2026

- Genres in Emby vereinheitlichen: deutsche Zuordnung, Prüfung und Korrektur im Abgleich

## 1.6.2 – 30.12.2026

- Behoben: Ersetzte Filme wurden Emby/Jellyfin oft nur gemeldet statt neu eingelesen, das Poster blieb dann englisch

## 1.6.1 – 29.12.2026

- Pillow 13.0.0 statt 12.3.0, schließt bekannte Sicherheitslücken in der Bildverarbeitung
- Tests für die Dateinamen-Erkennung und den Start, automatische Prüfung bei jedem Push

## 1.6.0 – 14.11.2026

- Lückenfüller-Quellen: TVmaze, Kitsu, deutsche Wikipedia und fernsehserien.de als Strukturquelle
- Vollständigkeit von Serien, fehlende Folgen an Sonarr und fehlende Filme an Radarr übergeben
- Qualitätsprofil, Root-Ordner und Suche im Dialog wählbar

## 1.5.0 – 12.10. bis 14.11.2026

- Mehrteilige Filme (CD1/CD2) als ein Film, auch von Hand verschmelzbar
- Warteschlange für Aktionen während eines Laufs
- Ausweichsuche über TVDB, AniList und Wikidata
- Episodenerkennung in Schichten, wörtliche Angaben wie „6. Staffel 21. Folge“
- Sprachprüfung vorhandener NFOs, `season.nfo` mit Staffelbeschreibung
- Samples überspringen, eigene Wörter einstellbar
- Trailer: Cookie-Datei für YouTube, Pause nach einer Sperre
- Sicherheit: `/api/hook/info` nur mit Login, Webhook ohne Token abgelehnt

## 1.4.1 und 1.4.2 – 12.10.2026

- Bessere Erkennung von TV-Produktionen und Mediathek-Mitschnitten

## 1.4.0 – 12.10.2026

- Jellyfin als Medienserver neben Emby

## 1.3.0 – 12.10.2026

- Erste Veröffentlichung
