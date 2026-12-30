# Scraparr

[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-unterst%C3%BCtzen-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/quentyn83)

**Scraparr** ist ein Scraper für Filme und Serien **komplett auf Deutsch** von TMDB
und legt alles so ab, dass **Emby oder Jellyfin** (und Kodi) es lokal einliest.

Projektseite: [Scraparr auf powerscripting.de](https://powerscripting.de/projekte/scraparr.html)

![Filmübersicht mit Postern und Status](docs/screenshots/uebersicht.webp)

<details>
<summary>Weitere Bilder</summary>

![Serie mit Staffeln und Quellen](docs/screenshots/serie.webp)

![Episodenliste](docs/screenshots/episoden.webp)

<img src="docs/screenshots/handy-film.webp" alt="Film auf dem Handy" width="300">

</details>

## Was er macht

| | Filme | Serien |
|---|---|---|
| NFO (Titel, Handlung, Genres, Tagline, Besetzung, Regie, Studio, Filmreihe) | `<film>.nfo` | `tvshow.nfo` + `<episode>.nfo` |
| FSK-Freigabe (DE) | `<mpaa>FSK-12</mpaa>` | ✔ (auch in jeder Episode) |
| Poster (deutsch > textlos > englisch) | `poster.jpg` bzw. `<film>-poster.jpg` | `poster.jpg`, `season01-poster.jpg` |
| Fanart (textlos bevorzugt) | `fanart.jpg` bzw. `<film>-fanart.jpg` | `fanart.jpg` |
| Clearlogo (deutsch bevorzugt) | `clearlogo.png` | `clearlogo.png` |
| Episodenbild | – | `<episode>-thumb.jpg` |
| Deutscher Trailer (YouTube via yt-dlp) | `<film>-trailer.mp4` | `trailers/trailer.mp4` |

## Quellen

| Quelle | Key | Liefert |
|---|---|---|
| **TMDB** | ja (kostenlos) | Grunddaten, deutsche Texte, Besetzung, Poster/Fanart/Logos, Trailer-Auswahl, FSK |
| **TheTVDB** | ja (v4-Key, ggf. PIN) | deutsche Episodentitel, wo TMDB nur „Folge 3“ hat; DVD-/absolute Reihenfolge; Serien-Artwork |
| **fanart.tv** | ja (Projekt-Key, optional persönlicher) | Logos, Clearart, Disc, Banner, Landscape, Staffelposter |
| **OMDb** | ja (Free: 1.000 Abfragen/Tag) | IMDb-Wertung + Stimmen, Rotten Tomatoes, Metacritic |
| **OFDb** | nein | FSK der deutschen Fassungen (Kino > Blu-ray > DVD), deutsche Inhaltsangaben |
| **Wikidata** | nein | FSK und die OFDb-ID zum Film |
| **Trakt** | ja (Client-ID einer kostenlosen API-App) | deutsche Übersetzungen für Filme, Serien und **einzelne Episoden** |
| **fernsehserien.de** | nein | deutsche Episodentitel und -inhalte, wie sie im deutschen TV/Streaming liefen |
| **anime-lists** (Fribb) | nein | Anime-Zuordnung AniDB/AniList/MAL/Kitsu/aniSearch ↔ TMDB/TVDB inkl. Staffel und Episodenversatz |
| **TVmaze** | nein | Folgen, die TMDB/TVDB nicht führen (englisch, Datum, Episodenbild) |
| **Kitsu** | nein | Anime-Episoden über die Kitsu-ID der Anime-Zuordnung (englisch) |
| **Wikipedia (de)** | nein | deutsche Beschreibung für Filme/Serien, wenn es sonst nur englischen Text gibt |

Ohne Key ist eine Quelle einfach inaktiv. Die Detailansicht zeigt pro Titel, woher Inhalt, FSK,
Wertungen und jedes Bild stammen.

**Wie die Daten zusammengeführt werden**

* **Inhalt:** TMDB deutsch → (Film) OFDb-Inhaltsangabe / (Serie) TVDB-Übersetzung → TMDB englisch.
* **Episoden:** TMDB ist Hauptquelle; fehlende deutsche Titel/Texte (oder Platzhalter wie „Folge 3“) werden der
  Reihe nach aus **TVDB → Trakt → fernsehserien.de** ergänzt, erst danach Englisch. Die Detailansicht zeigt pro
  Episode, woher der deutsche Text stammt. Alternativ TVDB als
  Hauptquelle mit Reihenfolge *Ausstrahlung*, *DVD* oder *Absolut* (Anime) – Dateien müssen dann nach dieser
  Nummerierung benannt sein.
* **FSK:** Reihenfolge einstellbar, Standard *OFDb → TMDB → Wikidata*. OFDb liest die Kinofassung, sonst
  Blu-ray/DVD; bei mehreren Freigaben gewinnt die häufigste (bei Gleichstand die höhere).
* **Wertungen:** alle in die NFO (`<ratings>`), Hauptwertung wahlweise IMDb oder TMDB, Rotten Tomatoes
  zusätzlich als `<criticrating>` (Emby zeigt sie als Kritikerwertung).
* **Artwork:** Sprache schlägt Quelle – ein deutsches Poster von fanart.tv gewinnt gegen ein englisches von TMDB.
* **Bilder von Hand wählen:** In der Detailansicht unter *Bilder* Poster, Fanart, Clearlogo, Thumb oder Banner antippen –
  Scraparr zeigt alle Kandidaten von TMDB, fanart.tv und TVDB (deutsch zuerst) oder übernimmt eine eigene Bild-URL.
  Die Wahl wird gesperrt (● am Bild) und beim Neu-Scrapen nicht überschrieben; *Automatisch wählen* hebt das auf.
  Bei gleicher Sprache entscheidet die eingestellte Reihenfolge, dann die Bewertung. Hintergründe bevorzugt textlos.

**Anime:** Die Fribb-Liste wird einmal pro Woche von GitHub geladen (~7 MB, lokal in `data/`), pro Titel gibt es keine
Abfrage. Zwei Fälle:

* *Ganze Serie in einem Ordner* (`Attack on Titan/Staffel 1 …`): Anime wird automatisch über die TMDB-/TVDB-ID erkannt,
  die NFO bekommt zusätzlich AniDB-, AniList-, MAL-, Kitsu- und aniSearch-IDs als `<uniqueid>`.
* *AniDB-Stil – jede Staffel ein eigener Ordner* mit Folgen ab 1: ID in den Ordnernamen schreiben, z. B.
  `Shingeki no Kyojin Season 2 [anidb-10944]` (auch `[anilist-…]`, `[mal-…]`, `[kitsu-…]`, `[anisearch-…]`, `[tvdbid-…]`).
  Dann wird der Ordner TMDB-Staffel 2 (inkl. Episodenversatz bei Teil 2/Cour 2) zugeordnet, Titel/Poster der Staffel
  verwendet, die NFOs behalten aber die Nummern aus den Dateinamen – Emby zeigt den Ordner als eigene Serie
  „Attack on Titan – Staffel 2“.

**Zu fernsehserien.de:** keine API – gelesen werden Suche, Episodenführer und Staffelseiten, `robots.txt` wird zur
Laufzeit geprüft, max. 1 Anfrage/Sekunde, pro Serie und Lauf nur einmal. Die Serie wird nur bei exaktem Titel
(deutsch oder original) und passendem Startjahr (±1) übernommen. Achtung: fernsehserien.de zählt Episoden nach
deutscher Ausstrahlung – weicht die Nummerierung von TMDB ab (selten, z. B. zusammengelegte Doppelfolgen), kann ein Titel
verrutschen. Die Nutzungsbedingungen der Seite solltest du selbst prüfen; abschaltbar in den Einstellungen.

**Zu OFDb:** OFDb hat keine API. Gelesen werden nur Film-, Fassungs- und Inhaltsseiten, die laut
`robots.txt` erlaubt sind (wird zur Laufzeit geprüft), höchstens 1 Anfrage/Sekunde. Die OFDb-Suche ist für
Bots gesperrt und wird nicht benutzt – die Zuordnung Film → OFDb-ID kommt von Wikidata. Filme ohne
Wikidata-Eintrag mit OFDb-ID bekommen deshalb keine OFDb-Daten.

**Zu Wikidata:** Die Abfragen laufen über die normale Wikidata-API (1/Sekunde). Bei einer Drosselung (HTTP 429)
pausiert die Quelle 10 Minuten, statt weiter anzufragen.

## Mehrteilige Filme (2 CDs)

Teile eines Films werden als **ein** Film geführt und gemeinsam gescrapt, z. B.
`Film-cd1.avi`/`Film-cd2.avi`, `Film.1999.German.CD1.XviD.avi`, `Film (Disc 1).mkv` oder Unterordner
`Film (1999)/CD1/…` und `CD2/…`. NFO und Bilder landen als `movie.nfo`, `poster.jpg` … im Filmordner,
der Trailer unter `trailers/`.

Emby und Jellyfin fassen Teile nur zusammen, wenn sie `<Name>-cd1.ext`, `<Name>-cd2.ext` heißen und im eigenen
Filmordner liegen. Passt das nicht, zeigt die Detailansicht die geplanten Namen und den Knopf
**Für Emby zusammenführen**: Die Teile werden umbenannt (Untertitel wandern mit), aus `CD1`/`CD2` in den
Filmordner geholt bzw. aus einem Sammelordner in einen eigenen Ordner verschoben, und der Medienserver liest den
Film neu ein. Das normale *Umbenennen* berücksichtigt Mehrteiler ebenfalls.

## Ordnerstruktur Serien

Serien dürfen direkt in der Bibliothek liegen (`serien/Dark/Staffel 1/…`) oder in Kategorie-/Genre-Ordnern
beliebiger Tiefe (`serien/11 - Drama/Dark/…`). Ein Ordner gilt als Serie, wenn er Staffelordner (Season/Staffel/S01,
Specials), eine `tvshow.nfo`, ein Jahr bzw. eine ID im Namen oder direkt Videodateien ohne weitere Unterordner mit Videos
enthält; sonst wird er als Kategorie behandelt und tiefer durchsucht. Lose Dateien direkt in einer Kategorie werden
übersprungen (Hinweis im Protokoll). Sammelordner wie `!Unsortiert!` unter *Einstellungen → Bibliotheken → ignorieren*
eintragen, sonst werden sie als eine Serie behandelt.

## Sonstiges

* Liegt der Film allein in seinem Ordner, heißen die Bilder `poster.jpg`/`fanart.jpg`/`clearart.png`/`disc.png`,
  sonst `<film>-poster.jpg` usw.
* Vorhandene NFOs (z. B. von tMM) werden beim ersten Scan ausgelesen – die TMDB/IMDb-ID wird übernommen,
  es gibt also keine Fehlzuordnungen beim Umstieg.
* IDs im Namen werden erkannt: `Film (2001) [tmdbid-120]`, `tt0120737`.

## Automatischer Lauf

Alle *n* Minuten: Bibliotheken scannen → **neue** Titel scrapen → (optional) umbenennen → Emby/Jellyfin aktualisieren.

Automatisch übernommen werden nur **eindeutige** Treffer (Titel stimmt exakt, Jahr ±1). Alles andere landet
mit Status **„prüfen“** in der Liste – dort per *Suchen & Zuordnen* (Titel, TMDB-ID oder IMDb-ID) festlegen.
Neue Episoden einer bekannten Serie werden automatisch nachgescrapt.

**TV-Produktionen und Mediathek-Mitschnitte:** Sender, Mediathek-Kennungen und Sendedaten am Namensende
(`… NDR.de`, `… ZDF Mediathek 2023-05-14`, `[ARD]`) werden vor der Suche entfernt, ebenso Teilangaben wie
`Teil 2`, `(2/3)`, `(2-2)`. Findet TMDB nichts, sucht Scraparr weiter: mit römischer Ziffer (`Rocky 2` → `Rocky II`),
ohne Teilnummer (`Die Pilgerin 2` → `Die Pilgerin`) und mit Haupt- bzw. Untertitel einzeln
(`Gigant des Nordens - Der Hamburger Hafen`). Treffer über gekürzte Titel werden nur bei TV-Filmen und
Dokumentationen automatisch übernommen, sonst landen sie zur Prüfung in der Liste. Gibt es den Titel bei TMDB nur
als Serie bzw. Miniserie, steht das als Hinweis am Eintrag.

## Installation (Docker)

```bash
# auf dem Docker-Host
git clone https://github.com/Qu3ntyn83/scraparr.git /opt/scraparr
cd /opt/scraparr
cp docker-compose.example.yml docker-compose.yml
nano docker-compose.yml        # Medienpfade, PUID/PGID, Emby-/Jellyfin-URL anpassen
mkdir -p data
docker compose up -d --build
```

Die eigene `docker-compose.yml` und der Ordner `data/` (Datenbank, Bild-Cache) sind von Git ausgenommen,
Updates überschreiben sie also nicht.

### Update

```bash
cd /opt/scraparr
git pull
docker compose up -d --build
```

**Lückenfüller-Quellen (ohne Key):** Greifen nur, wenn TMDB/TVDB nichts (Deutsches) liefern.
* *fernsehserien.de als Strukturquelle* – Folgen, die TMDB/TVDB gar nicht führen (Dokureihen, deutsche TV-Produktionen),
  bekommen Titel und Inhalt auf Deutsch von dort.
* *TVmaze* – dieselbe Lücke für internationale Serien (englisch, mit Datum und Episodenbild).
* *Kitsu* – Anime-Episoden über die Kitsu-ID der Anime-Zuordnung (englisch); bei AniDB-Stil-Ordnern mit eigener Zählung.
* *Deutsche Wikipedia* – Einleitung des Artikels als Beschreibung für Filme und Serien, wenn es sonst nur englischen Text
  gibt. Der Artikel wird über den Wikidata-Eintrag gefunden, nicht über eine Titelsuche.

Fehlt eine ganze Staffel bei TMDB, bricht der Scrape nicht mehr ab – TVDB und die Lückenfüller übernehmen.

**Vollständigkeit:** Für jede gescrapte Serie vergleicht Scraparr die vorhandenen Dateien mit den bereits ausgestrahlten
Folgen laut TMDB (bzw. TVDB, wenn das die Episoden-Quelle ist). Specials und künftige Folgen zählen nicht. In der Serienliste
steht dann `−n` neben den Episoden, der Filter *Serie unvollständig* zeigt alle Betroffenen, und die Detailansicht listet die
fehlenden Folgen je Staffel. **Fehlende an Sonarr übergeben** überwacht genau diese Folgen in Sonarr und startet die Suche;
kennt Sonarr die Serie noch nicht, wird sie mit dem vorhandenen Ordner angelegt. Bei Kollektionen übergibt **Fehlende an
Radarr übergeben** die fehlenden Filme der Reihe (einzeln über *→ Radarr*). Vor jeder Übergabe fragt ein Dialog nach Qualitätsprofil,
Root-Ordner und „sofort suchen“; die Vorauswahl kommt aus *Einstellungen → Radarr & Sonarr*. Das Profil gilt für neu
angelegte Titel – auf Wunsch auch für solche, die Radarr/Sonarr schon kennt. Die Soll-Listen werden zwischengespeichert (laufende Serien 7 Tage, beendete
60) – nach einem Scan wird nur lokal neu verglichen. Serien mit Anime-Sonderzuordnung (Ordner = einzelne Staffel) werden
nicht geprüft.

**Sprachprüfung:** Nach jedem Scan liest Scraparr die Beschreibung (`<plot>`) vorhandener NFOs von Filmen, Serien und
Episoden und erkennt die Sprache. Ist sie nicht deutsch (z. B. englische NFOs von tinyMediaManager), wird der Eintrag
neu gescrapt – mit allen deutschen Quellen (TMDB, TVDB, fernsehserien.de). Gab es beim letzten Scraparr-Lauf keinen
deutschen Text, wird erst nach 30 Tagen erneut versucht (einstellbar). Geprüft werden nur geänderte NFOs.

**Staffelbeschreibung:** Liegen die Episoden in Staffelordnern, schreibt Scraparr dort eine `season.nfo` (Staffeltitel und Beschreibung von TMDB, deutsch mit englischem Fallback). Abschaltbar unter *Staffelposter laden*.

**Episoden-Erkennung:** Neben `S01E02` und `1x02` werden auch wörtliche Angaben gelesen: `Charmed_-_6_Staffel_-_Epi21`,
`Staffel 6 - Folge 21`, `6. Staffel 21. Folge`, `Season 6 Episode 21`, `Folge 21-22` (Doppelfolge), `Ep21` (Staffel dann aus dem
Staffelordner, sonst 1). Bisher „nicht erkannte“ Episoden werden beim nächsten Scan neu geprüft und – falls jetzt erkannt –
zum Scrapen vorgemerkt. Die Erkennung arbeitet in Schichten, ohne dass Muster einzeln eingetragen werden müssen:
Muster (`S01E02`, `1x02`, Wörter) → guessit → *einzelne Restzahl* (nach Abzug von Jahr, Auflösung, Codec, Audio, Serientitel:
`S04 (14)`, `Serie - 14`, `14`) → *Ordnervergleich* (die Zahl, die von Datei zu Datei hochzählt, ist die Folge). Die Staffel kommt aus
dem Namen oder einem Ordner (`Staffel 04`, `S04`, `4. Staffel`, `Season_4`, `04`), sonst 1. Bei nicht erkannten Dateien zeigt die
Detailansicht die gefundenen Zahlen. Nach dem Scrapen benennt **Umbenennen** sie nach deinem Muster um (Standard: `Serie - S06E21 - Titel`).

**Dateien überspringen:** Trailer, Teaser, Featurettes, Zwischendateien (`.part`, `.temp`) und **Samples** werden nie als Film
oder Episode erfasst – auch nicht, wenn „Sample“ mitten im Namen steht und nur noch Release-Angaben folgen
(`Show.S01E01.Sample.German.BDRip.XviD-GRP.avi`). Ordner namens `Sample`/`Samples`/`Extras` werden ohnehin ignoriert.
Unter Einstellungen → Bibliotheken → „Dateien überspringen“ kannst du weitere Wörter eintragen (kommagetrennt, ganze Wörter,
auch Wortgruppen wie `making of`). Beim nächsten Scan werden bereits erfasste Treffer aus Film- und Episodenliste entfernt.
Die Dateien selbst werden nie angefasst. Titel wie „Sample People (2000)“ bleiben Filme.

**Ausweichsuche (TVDB, AniList, Wikidata):** Findet TMDB einen Titel nicht sicher, fragt Scraparr nacheinander TVDB
(Serien, Dokus), AniList (Anime, auch Romaji/Synonyme) und Wikidata (deutsche Bezeichnungen, z. B. TV-Dokus) und ordnet
über deren IDs den TMDB-Eintrag zu (AniList über die Fribb-Anime-Liste, TVDB über `/find`). Die Daten selbst kommen weiter von
TMDB & Co. Ein Treffer gilt nur als sicher, wenn der Titel exakt übereinstimmt (und das Jahr passt); sonst erscheint er
als Vorschlag in der manuellen Zuordnung. Abschaltbar unter Einstellungen → Ausweichsuche. AniList erlaubt derzeit etwa
30 Anfragen pro Minute, Scraparr drosselt entsprechend. Titel, die es bei TMDB gar nicht gibt, bleiben weiterhin
manuell (Stufe 2, noch nicht umgesetzt).

**Warteschlange:** Startest du eine Aktion (Scrapen, Umbenennen, Verschmelzen, Scan …), während schon ein Lauf aktiv ist,
wird sie eingereiht und automatisch danach ausgeführt – in der Reihenfolge, in der du sie gestartet hast. Die Statusleiste zeigt
„+N in Warteschlange". Dieselbe Aufgabe wird nicht doppelt eingereiht. **✕ Abbrechen** stoppt den laufenden Job und leert die
Warteschlange. Umbenennen berechnet seine Pläne erst beim Ausführen, damit ein davor laufender Scrape berücksichtigt wird.
Webhook-Aufgaben und der automatische Lauf warten wie bisher auf den nächsten freien Moment.

**Von Hand verschmelzen:** Hat die Erkennung zwei Dateien nicht als Teile desselben Films erkannt (z. B. `a.avi` und `b.avi`
in getrennten Ordnern), in der Filmliste beide markieren und **Verschmelzen** klicken. Scraparr zeigt vorher die Reihenfolge
(natürlich nach Dateinamen sortiert) und die neuen Namen. Danach heißen die Teile `<Name>-cd1`, `<Name>-cd2` im Filmordner,
die übrigen Einträge verschwinden, die NFO wird neu geschrieben. Nur für CD1/CD2 – zwei *Fassungen* desselben Films
(z. B. 1080p und 4K) sind etwas anderes. Einträge mit unterschiedlicher TMDB-Zuordnung werden nicht verschmolzen.
Ein Rest-Ordner mit alter NFO/Postern bleibt ggf. zurück und kann gelöscht werden.

**Ordnername als Hilfe:** Taugt der Dateiname nicht als Titel (z. B. `movie.mkv`, `00001.mkv`, nur Zahlen), gilt der Ordnername
zuerst. Findet die Suche mit dem Dateinamen keinen sicheren Treffer, versucht Scraparr es zusätzlich mit dem Ordnernamen
(und umgekehrt). Es zählen nur sichere Treffer – alles andere landet wie bisher in der manuellen Zuordnung.

yt-dlp veraltet schnell: Schlägt der Trailer-Download fehl, einmal `docker compose build --no-cache` ausführen.

**„Sign in to confirm you're not a bot"**: YouTube blockt Server-IPs gelegentlich. Dann Cookies eines angemeldeten
Browsers bereitstellen: mit einer Erweiterung wie „Get cookies.txt LOCALLY" die Cookies von youtube.com im
Netscape-Format exportieren (am besten aus einem privaten Fenster, mit einem Zweitkonto) und als
`./data/cookies.txt` ablegen (oder den Pfad in den Einstellungen eintragen). Scraparr nutzt eine Kopie davon.

Web-UI: `http://<host>:8585`

1. **Einstellungen** → TMDB-API-Key eintragen (Pflicht); TVDB, fanart.tv und OMDb optional, jeweils mit *Testen* prüfen (themoviedb.org → Konto → Einstellungen → API; v3-Key
   oder das lange v4-„Lesezugriffs-Token“ – beides geht) → Speichern → *Verbindung testen*.
2. Medienserver: Emby- oder Jellyfin-URL + API-Key eintragen, testen (der Servertyp wird erkannt).
3. Oben **Scannen**, dann **Alle offenen scrapen** – oder einfach den Auto-Lauf machen lassen.

### Wichtig: Pfade und Rechte

* Der Container schreibt NFOs und Bilder **neben die Videodateien** – die Freigabe muss also
  schreibbar gemountet sein. `PUID`/`PGID` im Compose auf den User setzen, dem die Dateien gehören
  (bei Synology meist UID 1026, GID 100 – mit `id <user>` auf der DiskStation prüfen).
* Am einfachsten: gleiche Mount-Ziele wie im Emby-Container (`/media/filme`, `/media/serien`).
  Nötig ist das aber nicht – Emby liest die NFOs relativ zur Videodatei.
* Optionaler Login für die Web-UI: `WEB_USER` / `WEB_PASS` im Compose setzen.

## Emby einrichten (einmalig je Bibliothek)

Bibliothek bearbeiten:

* **Bevorzugte Sprache für Metadaten:** Deutsch · **Land:** Deutschland
* **Metadaten-Leser:** `Nfo` aktivieren und ganz nach oben
* **Metadaten-Downloader / Bild-Downloader:** TheMovieDb usw. **deaktivieren** (oder ganz nach unten),
  sonst überschreibt Emby die deutschen Daten teilweise wieder
* **Metadaten-Speicher (Saver) `Nfo`:** **aus** – sonst schreibt Emby in unsere NFOs zurück
* *Bildmaterial in Medienordnern speichern*: egal, die Bilder liegen schon dort

Danach einmal *Alle Metadaten ersetzen* auf die Bibliothek, damit Emby die neuen NFOs/Bilder übernimmt.

## Jellyfin statt Emby

Scraparr spricht beide Server über dieselbe Einstellung *Einstellungen → Medienserver*. Der Typ wird automatisch
erkannt (oder fest auf *Emby*/*Jellyfin* gestellt); Abgleich, gezieltes Neu-Einlesen, Kollektionen und Bild-Upload
funktionieren gleich. API-Schlüssel in Jellyfin: *Dashboard → Erweitert → API-Schlüssel → +*.

Jellyfin-Bibliothek (*Dashboard → Bibliotheken → Bibliothek verwalten*):

* **Bevorzugte Sprache:** Deutsch · **Land:** Deutschland
* **Metadaten-Leser:** `Nfo` aktiv und ganz oben
* **Metadaten-Downloader / Bildabrufer:** TheMovieDb, TheTVDB, OMDb usw. **deaktivieren**
* **Metadaten-Speicher `Nfo`:** **aus**
* Unter *Bibliothek → Filme* „Filme automatisch zu Sammlungen hinzufügen“ ausschalten, wenn Scraparr die
  Kollektionen pflegen soll

Danach *Bibliothek scannen → Alle Metadaten ersetzen* (Bilder ersetzen anhaken).

**FSK:** Standardformat ist `FSK-12`. Zeigt Emby die Freigabe nicht korrekt an, in den Einstellungen
auf `DE-{age}` umstellen und die betroffenen Titel neu scrapen.

## Titelmelodien für Serien

Beim Scrapen einer Serie lädt Scraparr die Titelmelodie als `theme.mp3` in den Serienordner (Quelle: Plex,
über die TVDB-ID). Emby spielt sie beim Öffnen der Serie ab, sofern im Emby-Client „Titelmusik abspielen“ an ist.
Vorhandene `theme.*`-Dateien oder ein `theme-music/`-Ordner werden nie überschrieben. Für bereits gescrapte Serien:
Reiter **Serien → ♪ Themes** (ausgewählte oder alle ohne Theme). Nicht jede Serie hat ein Theme bei Plex – vor allem
deutsche Produktionen und Anime fehlen oft. Abschaltbar unter *Einstellungen → Artwork*.

## Kollektionen (Filmreihen)

Reiter **Kollektionen**: alle Filmreihen, zu denen du Filme hast, mit deutschem Namen, Beschreibung und Poster von
TMDB, „2 von 4 vorhanden“ und der Liste der fehlenden Teile (unveröffentlichte Teile werden ignoriert).

* **NFO:** Jeder Film bekommt `<set>` mit deutschem Namen, Beschreibung und TMDB-Collection-ID.
* **Emby:** Ab der eingestellten Mindestanzahl eigener Filme (Standard 2) legt Scraparr die Kollektion in Emby an
  bzw. ergänzt fehlende Filme, setzt deutschen Namen, Beschreibung und TMDB-ID (gesperrt, damit Emby sie nicht
  überschreibt) und lädt Poster und Hintergrund hoch. Bestehende Emby-Kollektionen werden über die TMDB-ID oder den
  Namen wiedergefunden, es entstehen keine Dubletten.
* **Automatisch:** nach jedem Film-Scrape für die betroffenen Reihen und am Ende jedes Auto-Laufs. Ganz neue Filme
  landen beim nächsten Lauf in der Kollektion, sobald Emby sie eingelesen hat.
* **Optional:** Bilder zusätzlich als „Movie Set“-Ordner ablegen (`<Ordner>/<Name>/poster.jpg`, für Kodi/tMM).

Tipp: In Emby unter *Bibliothek → Filme* die eingebaute Option „Filme automatisch zu Sammlungen gruppieren“
ausschalten, sonst legt Emby parallel eigene (englische) Sammlungen an.

## Abgleich mit Emby/Jellyfin, Radarr und Sonarr

Neuer Reiter **Abgleich**. Einrichtung unter *Einstellungen → Medienserver* bzw. *Radarr & Sonarr* (URL + API-Key).

**Pfadzuordnung:** Sehen Emby/Radarr/Sonarr die Dateien unter anderen Pfaden als Scraparr (typisch bei
mehreren Containern), je Dienst eine Zeile `Pfad dort => Pfad hier` eintragen, z. B. `/movies => /media/filme`.
Einträge, die „außerhalb der Bibliotheken“ oder „fehlen hier“ landen, deuten fast immer auf eine fehlende Zuordnung hin.

| Dienst | Was abgeglichen wird | Automatisch | Per Auswahl |
|---|---|---|---|
| **Radarr** | TMDB-ID je Filmdatei | Offene/unklare Titel bekommen Radarrs TMDB-ID und werden gescrapt | Abweichende IDs übernehmen |
| **Sonarr** | TMDB-/TVDB-ID je Serie, Episodennummern | IDs für offene Serien; nicht erkannte Episoden bekommen Sonarrs Nummer; Anime-Serien zählen nach TVDB | Abweichende IDs/Episodennummern übernehmen |
| **Emby** | Anzeige in Emby: Titel, TMDB-ID, Freigabe, Poster, Genres; fehlende Titel | – | Titel in Emby gezielt neu einlesen, fehlende melden, Genres vereinheitlichen |

**Genres vereinheitlichen:** Englische Genres (`Adventure`, `War` …) und TMDB-Sammelgenres für Serien
(`Action & Adventure`, `Sci-Fi & Fantasy`) werden auf eine deutsche Liste abgebildet (`Abenteuer`, `Kriegsfilm`,
`Action` + `Abenteuer` …), siehe `app/genres.py`. Neu gescrapte Titel bekommen sie direkt in die NFO. Der Emby-Abgleich
listet alle Titel, deren Genres in Emby davon abweichen – auch solche außerhalb der Scraparr-Bibliotheken. Per Auswahl
schreibt Scraparr die Genres in Emby (bei eigenen Titeln zusätzlich in die NFO) und **sperrt das Feld Genres**, damit
Emby es beim nächsten Einlesen nicht wieder mischt. Spätere Genre-Änderungen kommen dadurch nur noch über den Abgleich
in Emby an. Genres ohne Zuordnung (`Kids`, `Soap`, `War & Politics` …) bleiben unverändert; aktiv nur bei deutscher
Sprache.

**Emby aktualisieren:** Nach jedem Job werden nur die geänderten Titel in Emby neu eingelesen (Metadaten + Bilder
ersetzen), neue Titel werden Emby gemeldet – kein kompletter Bibliotheksscan mehr. Umschaltbar auf „ganze Bibliothek“.

**Webhooks (empfohlen):** Die Adressen stehen in den Einstellungen (mit Token). In Radarr und Sonarr unter
*Settings → Connect → + → Webhook* eintragen, Ereignisse **On File Import**, **On File Upgrade** und **On Rename**.
Dann gilt:

* *Import:* nur der betroffene Ordner wird eingelesen und sofort mit der ID aus Radarr/Sonarr gescrapt –
  Episodennummern kommen direkt von Sonarr. Mehrere Webhooks innerhalb der Sammelzeit (Standard 30 s) werden
  zusammen verarbeitet, ein Staffelpaket ist also ein Durchgang.
* *Upgrade:* NFO, Bilder, Untertitel und Trailer der alten Datei werden auf die neue umgehängt.
* *Rename:* Begleitdateien werden mit umbenannt, Emby bekommt den neuen Pfad.

**Wichtig – Metadaten in Radarr/Sonarr ausschalten:** *Settings → Metadata → Kodi (XBMC)/Emby (Legacy)* deaktivieren,
sonst überschreiben Radarr/Sonarr beim Import die deutschen NFOs und Bilder wieder. Eine zusätzliche
„Emby“-Verbindung unter *Connect* ist nicht mehr nötig – Scraparr informiert Emby selbst, nachdem die NFOs fertig sind.

## Umbenennen

Optional, mit Vorschau. Muster in den Einstellungen, Standard:

* Ordner/Datei: `{title} ({year})` → `Der Herr der Ringe - Die Gefährten (2001)/Der Herr der Ringe - Die Gefährten (2001).mkv`
* Episoden: `{showtitle} - {eps} - {title}` → `Dark - S01E01 - Geheimnisse.mkv`

NFO, Bilder, Untertitel (`.de.srt`, `.ger.forced.srt` …) und Trailer werden mitverschoben. Konflikte
(Ziel existiert) werden in der Vorschau rot markiert und übersprungen.

## Grenzen

* Disc-Strukturen (`BDMV`, `VIDEO_TS`) werden übersprungen.
* Anime mit absoluter Nummerierung (ohne SxxEyy) wird nicht erkannt.
* YouTube blockt yt-dlp gelegentlich – dann bleibt der Trailer als Link in der NFO (Emby zeigt ihn als
  Online-Trailer). `docker compose build --pull` aktualisiert yt-dlp.

## Dateien

```
app/main.py      Web-API (FastAPI) + Bild-Thumbnails
app/tmdb.py      TMDB-Client: Sprache, Fallback, FSK, Bild-/Trailer-Auswahl
app/scanner.py   Bibliotheken einlesen, vorhandene NFOs übernehmen
app/parser.py    Dateinamen-Erkennung (guessit + eigene Regeln)
app/scraper.py   Matching, NFO/Artwork/Trailer schreiben
app/nfo.py       Kodi/Emby-NFO-Format
app/renamer.py   Umbenennen mit Begleitdateien
app/jobs.py      Hintergrundjobs, Auto-Lauf, Emby-Refresh
app/static/      Webfrontend (ohne Build-Schritt)
data/            SQLite-DB + Thumbnail-Cache (Volume)
tests/           Tests für Erkennung und Start (laufen in GitHub Actions)
```

## Mitarbeiten und Sicherheit

Fehler und Wünsche gern als [Issue](https://github.com/Qu3ntyn83/scraparr/issues), Hinweise zum Entwickeln in [CONTRIBUTING.md](CONTRIBUTING.md),
Änderungen im [CHANGELOG](CHANGELOG.md). Schwachstellen bitte wie in [SECURITY.md](SECURITY.md) beschrieben melden.

## Unterstützen

Wenn dir das Projekt hilft und du mir einen Kaffee ausgeben möchtest, freue ich mich sehr:

<a href="https://buymeacoffee.com/quentyn83"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me a Coffee" height="45"></a>

## Lizenz

MIT – Torsten Weise, siehe [LICENSE](LICENSE). Daten von TMDB, TheTVDB, fanart.tv, OMDb, OFDb, Wikidata, Trakt und
fernsehserien.de unterliegen den Nutzungsbedingungen der jeweiligen Anbieter; für TMDB, TVDB, fanart.tv, OMDb
und Trakt wird ein eigener API-Key benötigt.
