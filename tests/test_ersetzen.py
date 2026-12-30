"""Ersetzte Filme: Bilder erneuern, Papierkörbe nicht einlesen."""
import os

from app import arr, config, db, jobs, parser, scanner, scraper


def test_papierkorb_wird_uebersprungen():
    for n in ("!Trash!", "#recycle", "$RECYCLE.BIN", "_Papierkorb", "@Recycle", ".Trash-1000"):
        assert parser.skip_dir(n), n
    for n in ("Trash", "Trash [2014]", "White Trash (1998)", "#Alive [2020]"):
        assert not parser.skip_dir(n), n


def test_bilder_werden_beim_ersetzen_erneuert(monkeypatch):
    db.init()
    root = config.paths("movie_paths")[0]
    ordner = os.path.join(root, "Devil [2010]")
    os.makedirs(ordner, exist_ok=True)
    film, poster = os.path.join(ordner, "neu.mkv"), os.path.join(ordner, "poster.jpg")
    open(film, "w").close()
    meta = {"tmdb_id": 5, "title": "Devil", "year": 2010, "sources": {}, "art": {"poster": {"url": "http://x/de.jpg", "source": "tmdb", "lang": "de"}}}
    monkeypatch.setattr(scraper.tmdb, "movie", lambda i: {})
    monkeypatch.setattr(scraper.enrich, "movie", lambda m: {k: v for k, v in meta.items()})
    monkeypatch.setattr(scraper.nfo, "write_movie", lambda *a: None)
    monkeypatch.setattr(scraper.animelists, "for_movie", lambda i: None)
    trailer = []
    monkeypatch.setattr(scraper, "download_trailer", lambda t, d, force=False: trailer.append(force))
    monkeypatch.setattr(scraper, "_actor_images", lambda *a: None)

    def laden(url, dest, force=False):
        if force or not os.path.exists(dest):
            open(dest, "w").write(url)
    monkeypatch.setattr(scraper, "_download", laden)

    def webhook(geloescht):
        _, tasks = arr.parse_webhook("radarr", {"eventType": "Download", "movie": {"tmdbId": 5}, "movieFile": {"path": film},
                                                "deletedFiles": geloescht})
        jobs.enqueue(tasks)
        assert jobs.job_pending()
    open(poster, "w").write("englisch")
    webhook([])                                            # alte Datei vorher von Hand gelöscht: Radarr meldet kein Ersetzen
    assert open(poster).read() == "http://x/de.jpg"
    open(poster, "w").write("englisch")
    webhook([{"path": os.path.join(ordner, "alt.mkv")}])
    assert open(poster).read() == "http://x/de.jpg" and not any(trailer)
    row = db.one("SELECT id FROM movies WHERE path=?", (film,))
    db.update("movies", row["id"], art_lock={"poster": "http://x/meins.jpg"})
    open(poster, "w").write("von Hand")
    webhook([{"path": os.path.join(ordner, "alt.mkv")}])
    assert open(poster).read() == "von Hand"
    assert scanner.scan_movie_path(film)


def test_alte_papierkorb_eintraege_verschwinden():
    db.init()
    root = config.paths("movie_paths")[0]
    ordner = os.path.join(root, "!Trash!", "Film [2010]")
    os.makedirs(ordner, exist_ok=True)
    pfad = os.path.join(ordner, "alt.mkv")
    open(pfad, "w").close()
    db.execute("INSERT INTO movies (path, folder) VALUES (?,?)", (pfad, ordner))
    scanner.scan_movies(lambda *_: None)
    assert not db.one("SELECT id FROM movies WHERE path=?", (pfad,)) and os.path.exists(pfad)


def test_img_abbild_wird_eingelesen():
    db.init()
    ordner = os.path.join(config.paths("movie_paths")[0], "127 Hours [2010]")
    os.makedirs(ordner, exist_ok=True)
    pfad = os.path.join(ordner, "127.Hours.GERMAN.2010.DL.PAL.DVDR-OldsMan.img")
    open(pfad, "w").close()
    row = scanner.scan_movie_path(pfad)
    assert row and row["single_folder"] and row["guess_year"] == 2010 and "127" in row["guess_title"]
