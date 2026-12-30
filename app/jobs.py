"""Hintergrund-Jobs (immer nur einer gleichzeitig) und automatischer Lauf."""
import threading
import time
from datetime import datetime, timedelta

import json
import os
import shutil

from . import arr, complete, config, language, db, emby, moviesets, renamer, scanner, scraper, tmdb
from .http import SourceError

_lock = threading.Lock()
state = {"running": False, "name": None, "done": 0, "total": 0, "current": "",
         "started": None, "last_auto": None, "next_auto": None, "cancel": False, "pending": 0, "queue": []}


def _progress(msg):
    state["current"] = msg


def _step():
    state["done"] += 1
    if state["cancel"]:
        raise InterruptedError


_qlock = threading.Lock()
_queue = []          # wartende Jobs: (Name, Funktion, Argumente)


def _sync_queue_state():
    state["queue"] = [n for n, _, _ in _queue]


def _run_one(name, fn, args):
    state.update(running=True, name=name, done=0, total=0, current="", cancel=False,
                 started=datetime.now().isoformat(timespec="seconds"))
    changed = False
    emby.take_touched()          # Reste eines früheren Jobs verwerfen
    try:
        changed = fn(*args)
    except InterruptedError:
        db.log("WARN", f"Job abgebrochen: {name}")
    except (tmdb.TMDBError, SourceError) as e:
        db.log("ERROR", f"Job '{name}' gestoppt: {e}")
    except Exception as e:  # noqa – Job darf den Server nie mitreißen
        db.log("ERROR", f"Job '{name}' Fehler: {type(e).__name__}: {e}")
    finally:
        touched = emby.take_touched()
        if changed and touched:
            emby.notify(touched)


def _worker(name, fn, args):
    """Führt den Job aus und danach alle in der Zwischenzeit eingereihten – lückenlos, ohne den Lauf-Status
    zwischendurch auf „bereit“ zu setzen."""
    while True:
        _run_one(name, fn, args)
        with _qlock:
            if _queue:
                name, fn, args = _queue.pop(0)
                _sync_queue_state()
                db.log("INFO", f"Nächster Job aus der Warteschlange: {name}")
                continue
            state.update(running=False, name=None, current="", cancel=False)
            _lock.release()
            return


def start(name, fn, *args):
    """Startet einen Job in einem Thread. False, wenn schon einer läuft."""
    with _qlock:
        if not _lock.acquire(blocking=False):
            return False
    threading.Thread(target=_worker, args=(name, fn, args), daemon=True).start()
    return True


def submit(name, fn, *args):
    """Startet den Job oder reiht ihn ein, wenn gerade einer läuft. -> "started" | "queued" | "duplicate"."""
    with _qlock:
        if _lock.acquire(blocking=False):
            threading.Thread(target=_worker, args=(name, fn, args), daemon=True).start()
            return "started"
        if any(n == name and a == args for n, _, a in _queue):
            return "duplicate"                         # genau dieselbe Aufgabe wartet schon
        _queue.append((name, fn, args))
        _sync_queue_state()
        db.log("INFO", f"Eingereiht (läuft nach „{state['name']}“): {name}")
        return "queued"


def clear_queue():
    with _qlock:
        n = len(_queue)
        _queue.clear()
        _sync_queue_state()
    return n


# ---------------------------------------------------------------- Job-Funktionen

def job_scan(kind="all"):
    if kind in ("all", "movies"):
        _progress("Filme werden gescannt …")
        scanner.scan_movies(_progress)
    if kind in ("all", "tv"):
        _progress("Serien werden gescannt …")
        scanner.scan_shows(_progress)
        try:
            complete.check_all(local_only=True)          # nur lokaler Vergleich, keine Online-Abfragen
        except Exception as e:  # noqa
            db.log("WARN", f"Vollständigkeit: {type(e).__name__}: {e}")
    try:
        language.check_library(_progress)
    except Exception as e:  # noqa – Sprachprüfung darf den Scan nie scheitern lassen
        db.log("WARN", f"Sprachprüfung: {type(e).__name__}: {e}")
    return False


def job_scrape_movies(ids, force=False, auto=False):
    state["total"] = len(ids)
    changed = False
    for mid in ids:
        m = db.one("SELECT guess_title, title FROM movies WHERE id=?", (mid,))
        _progress(f"Film: {(m or {}).get('title') or (m or {}).get('guess_title')}")
        changed |= scraper.scrape_movie(mid, force=force, auto=auto)
        _step()
    if changed:
        _update_sets(ids)
    return changed


def _update_sets(movie_ids):
    """Reihen der gerade gescrapten Filme von TMDB laden und – sofern die Filme schon in Emby sind – dort pflegen."""
    sets = set()
    for mid in movie_ids:
        r = db.one("SELECT meta FROM movies WHERE id=?", (mid,))
        s = ((r or {}).get("meta") or {}).get("set") if isinstance((r or {}).get("meta"), dict) else None
        if s and s.get("tmdb_id"):
            sets.add(int(s["tmdb_id"]))
    if not sets:
        return
    try:
        moviesets.refresh(sets, progress=_progress)
        moviesets.emby_sync(sets, progress=_progress)
    except Exception as e:  # noqa – Kollektionen dürfen den Scrape-Lauf nie scheitern lassen
        db.log("WARN", f"Kollektionen: {e}")


def job_themes(show_ids=None):
    """Titelmelodien für alle (oder ausgewählte) gescrapten Serien nachladen, die noch keine haben."""
    q = "SELECT id, folder, title, tvdb_id FROM shows WHERE status='gescrapt' AND COALESCE(has_theme,0)=0"
    rows = db.query(q)
    if show_ids:
        rows = [r for r in rows if r["id"] in set(show_ids)]
    state["total"] = len(rows)
    got = none = 0
    for r in rows:
        _progress(f"Titelmelodie: {r['title']}")
        res = scraper.download_theme(r["folder"], r["tvdb_id"])
        if res == "ok":
            got += 1
            emby.touch(r["folder"])
        elif res == "keins":
            none += 1
        db.update("shows", r["id"], has_theme=int(scraper.paths.has_theme(r["folder"])))
        _step()
    db.log("INFO", f"Titelmelodien: {got} geladen, {none} Serien ohne verfügbares Theme")
    return got > 0


def job_collections(action, ids=None):
    if action == "refresh":
        _progress("Kollektionen von TMDB laden …")
        moviesets.refresh(ids, force=True, progress=_progress)
    else:
        _progress(f"Kollektionen in {emby.name()} pflegen …")
        moviesets.emby_sync(ids, force_images=bool(ids), progress=_progress)
    return False


def job_scrape_shows(ids, force=False, auto=False):
    state["total"] = len(ids)
    changed = False
    for sid in ids:
        s = db.one("SELECT guess_title, title FROM shows WHERE id=?", (sid,))
        _progress(f"Serie: {(s or {}).get('title') or (s or {}).get('guess_title')}")
        changed |= scraper.scrape_show(sid, force=force, auto=auto, progress=_progress)
        _step()
    return changed


def job_complete(ids=None):
    """Vollständigkeit aller (oder ausgewählter) Serien neu von der Quelle prüfen."""
    n = db.one("SELECT COUNT(*) n FROM shows WHERE status='gescrapt' AND mapping IS NULL")["n"]
    state["total"] = len(ids) if ids else n
    inc = complete.check_all(ids=ids, force=True, progress=_progress, step=_step)
    db.log("INFO", f"Vollständigkeit geprüft: {inc} Serie(n) mit fehlenden Folgen")
    return False


def job_scrape_one(kind, rid, tmdb_id):
    state["total"] = 1
    if kind == "movie":
        r = scraper.scrape_movie(rid, tmdb_id=tmdb_id, force=True)
    else:
        r = scraper.scrape_show(rid, tmdb_id=tmdb_id, force=True, progress=_progress)
    _step()
    return r


def job_stack(movie_ids):
    """Mehrteilige Filme für Emby/Jellyfin zusammenführen: Teile als <Name>-cd1/-cd2 in den Filmordner,
    NFO als movie.nfo neu schreiben, Server informieren."""
    from . import nfo, paths
    state["total"] = len(movie_ids)
    changed = False
    for mid in movie_ids:
        m = db.one("SELECT * FROM movies WHERE id=?", (mid,))
        p = renamer.plan_stack(m) if m else None
        if p:
            p["conflict"] = next((f"Ziel existiert bereits: {os.path.basename(d)}" for s, d in p["parts"]
                                  if os.path.exists(d) and os.path.normcase(s) != os.path.normcase(d)), None)
            done, errors = renamer.apply([p])
            if done:
                m = _finish_stack(mid)
                db.log("INFO", f"Mehrteiler zusammengeführt: {os.path.basename(m['folder'])} ({len(m['part_files'])} Teile)")
                changed = True
        _step()
    return changed


def _finish_stack(mid):
    """Nach dem Zusammenführen: NFO als movie.nfo neu schreiben, Statusflags, Server informieren."""
    from . import nfo, paths
    m = db.one("SELECT * FROM movies WHERE id=?", (mid,))
    if m.get("meta"):
        nfo.write_movie(paths.movie_files(m["path"], bool(m["single_folder"]))["nfo"], m["meta"])
    st = paths.movie_status(m["path"], bool(m["single_folder"]))
    db.update("movies", mid, **{k: int(v) for k, v in st.items()})
    emby.touch(m["path"])
    return m


def job_merge(ids):
    """Mehrere Filmeinträge (z. B. zwei CDs, die als getrennte Filme erkannt wurden) zu einem Film verschmelzen:
    Dateien als <Name>-cd1/-cd2 in den Filmordner, übrige Einträge löschen, NFO neu schreiben."""
    state["total"] = 1
    try:
        main, rest, parts = renamer.merge_prepare(ids)
    except ValueError as e:
        db.log("WARN", f"Verschmelzen abgebrochen: {e}")
        return False
    plan = renamer.plan_stack(main)
    if plan:
        plan["conflict"] = next((f"Ziel existiert bereits: {os.path.basename(d)}" for s, d in plan["parts"]
                                 if os.path.exists(d) and os.path.normcase(s) != os.path.normcase(d)), None)
        done, errors = renamer.apply([plan])
        if not done:
            db.log("WARN", "Verschmelzen fehlgeschlagen – nichts verändert: " + "; ".join(errors))
            return False
        extra = {k: main.get(k) for k in renamer.MERGE_FIELDS}      # ggf. Daten des zugeordneten Eintrags übernehmen
        db.update("movies", main["id"], **extra)
    else:
        db.update("movies", main["id"], part_files=parts, path=parts[0], **{k: main.get(k) for k in renamer.MERGE_FIELDS})
    for r in rest:
        db.execute("DELETE FROM movies WHERE id=?", (r["id"],))
    m = _finish_stack(main["id"])
    db.log("INFO", f"Zu einem Film verschmolzen: {m.get('title') or m.get('guess_title')} ({len(parts)} Teile)")
    _step()
    return True


def job_rename_ids(movie_ids, show_ids):
    """Umbenennen mit Plänen, die erst jetzt berechnet werden (wichtig, wenn der Job warten musste)."""
    plans = renamer.preview(list(movie_ids), list(show_ids))
    return job_rename(plans)


def job_rename(plans):
    state["total"] = len(plans)
    done, errors = renamer.apply(plans)
    state["done"] = len(plans)
    for p in plans:
        if not p.get("conflict"):
            emby.touch(p["new"] if p["type"] == "movie" else scanner.show_folder_of(p["new"]))
    return done > 0


def job_auto():
    """Scan → neue Titel scrapen → (optional) umbenennen → Emby aktualisieren."""
    state["last_auto"] = datetime.now().isoformat(timespec="seconds")
    db.log("INFO", "Automatischer Lauf gestartet")
    job_scan("all")
    changed = False
    if config.get("auto_scrape_new"):
        movies = [r["id"] for r in db.query("SELECT id FROM movies WHERE status='neu'")]
        shows = [r["id"] for r in db.query("SELECT id FROM shows WHERE status='neu'")]
        if movies:
            changed |= job_scrape_movies(movies, auto=True)
        if shows:
            state["done"] = 0
            changed |= job_scrape_shows(shows, auto=True)
        if config.get("auto_rename") and changed:
            plans = renamer.preview(movies, shows)
            if plans:
                renamer.apply(plans)
    try:   # Soll-Listen veralteter Serien nachladen (begrenzt, damit ein Lauf nicht ausufert)
        complete.check_all(limit=40, progress=_progress)
    except Exception as e:  # noqa
        db.log("WARN", f"Vollständigkeit: {type(e).__name__}: {e}")
    try:   # Reihen auffrischen (nur veraltete) und Emby-Kollektionen nachziehen – auch für Filme vom letzten Lauf
        moviesets.refresh(progress=_progress)
        moviesets.emby_sync(progress=_progress)
    except Exception as e:  # noqa
        db.log("WARN", f"Kollektionen: {e}")
    db.log("INFO", "Automatischer Lauf beendet")
    return changed


# ---------------------------------------------------------------- Abgleich Emby / Radarr / Sonarr

def save_report(system, report):
    db.execute("INSERT INTO sync (system, ts, data) VALUES (?,?,?) "
               "ON CONFLICT(system) DO UPDATE SET ts=excluded.ts, data=excluded.data",
               (system, db.now(), json.dumps(report, ensure_ascii=False)))


def job_sync(system):
    _progress(f"Abgleich mit {system.capitalize()} …")
    if system == "emby":
        save_report("emby", emby.sync())
        db.log("INFO", f"{emby.name()}-Abgleich fertig")
        return False
    job_scan("movies" if system == "radarr" else "tv")
    _progress(f"Abgleich mit {system.capitalize()} …")
    report, rescrape = arr.sync_radarr() if system == "radarr" else arr.sync_sonarr()
    save_report(system, report)
    db.log("INFO", f"{system.capitalize()}-Abgleich: {report['summary']}")
    if rescrape:
        state["done"] = 0
        return (job_scrape_movies if system == "radarr" else job_scrape_shows)(rescrape)
    return False


def _genres_to_nfo(kind, rid, names):
    """Vereinheitlichte Genres in die eigenen Daten und die NFO übernehmen. -> True, wenn geschrieben."""
    from . import nfo, paths
    table = "movies" if kind == "movie" else "shows"
    r = db.one(f"SELECT * FROM {table} WHERE id=?", (rid,))
    meta = r.get("meta") if r else None
    if not isinstance(meta, dict) or r["status"] != "gescrapt" or meta.get("genres") == names:
        return False
    meta["genres"] = names
    try:
        if kind == "movie":
            nfo.write_movie(paths.movie_files(r["path"], bool(r["single_folder"]))["nfo"], meta)
        else:
            nfo.write_tvshow(paths.show_files(r["folder"])["nfo"], meta)
    except OSError as e:
        db.log("WARN", f"Genres: NFO für „{meta.get('title')}“ nicht geschrieben ({e})")
        return False
    db.update(table, rid, meta=meta)
    return True


def _apply_genres(issues):
    """Genres vereinheitlichen: erst die eigene NFO, dann im Medienserver setzen und sperren."""
    state["total"] = len(issues)
    written = 0
    for i in issues:
        _progress(f"Genres: {i.get('title') or i.get('emby_title') or ''}")
        if i.get("id"):
            written += _genres_to_nfo(i["kind"], i["id"], i["genres"])
        emby.set_genres(i["emby_id"], i["genres"])
        _step()
    db.log("INFO", f"{emby.name()}-Abgleich: Genres bei {len(issues)} Titeln gesetzt, {written} NFOs angepasst")


def job_sync_apply(system, issues):
    if system == "emby":
        genre_issues = [i for i in issues if i.get("action") == "emby_genres" and i.get("emby_id")]
        if genre_issues:
            _apply_genres(genre_issues)
        emby.apply(issues)
        return False
    ids = arr.apply(system, issues)
    if not ids:
        return False
    return (job_scrape_movies if system == "radarr" else job_scrape_shows)(ids, True)


# ---------------------------------------------------------------- Webhooks (Radarr/Sonarr)

_pending = {"tasks": [], "last": 0.0}
_plock = threading.Lock()


def enqueue(tasks):
    with _plock:
        for t in tasks:
            if t not in _pending["tasks"]:
                _pending["tasks"].append(t)
        _pending["last"] = time.time()
    state["pending"] = len(_pending["tasks"])


def _move_sidecars(old, new):
    """Begleitdateien (NFO, Bilder, Untertitel, Trailer) einer umbenannten/ersetzten Datei mitnehmen."""
    if not old or not new or os.path.normpath(old) == os.path.normpath(new):
        return 0
    new_base = os.path.splitext(new)[0]
    moved = 0
    for f, rest in renamer._sidecars(old):
        target = new_base + rest
        if not os.path.exists(target):
            shutil.move(f, target)
            moved += 1
    emby.moved(old, new)
    for table in ("movies", "episodes"):
        db.execute(f"UPDATE {table} SET path=? WHERE path=?", (new, old))
    db.execute("UPDATE movies SET folder=? WHERE path=?", (os.path.dirname(new), new))
    return moved


def job_pending():
    with _plock:
        tasks, _pending["tasks"] = _pending["tasks"], []
    state["pending"] = 0
    state["total"] = len(tasks)
    changed = False
    shows = {}
    for t in tasks:
        try:
            if t["type"] == "rename":
                n = _move_sidecars(t["old"], t["new"])
                db.log("INFO", f"Webhook: {os.path.basename(t['old'])} → {os.path.basename(t['new'])} "
                               f"({n} Begleitdateien verschoben)")
                emby.touch(t["new"] if scanner._root_of(t["new"], config.paths("movie_paths"))
                           else scanner.show_folder_of(t["new"]))
                changed = True
            elif t["type"] == "movie":
                _progress(f"Webhook: {os.path.basename(t['path'])}")
                row = scanner.scan_movie_path(t["path"])
                if not row:
                    db.log("WARN", f"Webhook: Film nicht gefunden: {t['path']} (Pfadzuordnung prüfen)")
                    continue
                if t.get("imdb_id") and not row.get("imdb_id"):
                    db.update("movies", row["id"], imdb_id=t["imdb_id"])
                changed |= scraper.scrape_movie(row["id"], tmdb_id=t.get("tmdb_id"), renew_art=bool(t.get("renew_art")))
            elif t["type"] == "episode":
                folder = t.get("folder") or scanner.show_folder_of(t["path"])
                sid = scanner.scan_show_folder(folder)
                if not sid:
                    db.log("WARN", f"Webhook: Serienordner nicht gefunden: {folder} (Pfadzuordnung prüfen)")
                    continue
                if t.get("season") is not None and t.get("episodes"):
                    ep = db.one("SELECT id FROM episodes WHERE path=?", (t["path"],))
                    if ep:   # Sonarr kennt die Nummer sicher – Vorrang vor der Dateinamen-Erkennung
                        db.update("episodes", ep["id"], season=t["season"], episodes=t["episodes"],
                                  status="neu", message=None)
                show = db.one("SELECT hints, tmdb_id FROM shows WHERE id=?", (sid,))
                hints = dict(show.get("hints") or {})
                if t.get("tvdb_id"):
                    hints["tvdb_id"] = t["tvdb_id"]
                if t.get("anime"):
                    hints["numbering"] = "tvdb"
                db.update("shows", sid, hints=hints)
                shows[sid] = t.get("tmdb_id") or show.get("tmdb_id")
        except (OSError, SourceError, tmdb.TMDBError) as e:
            db.log("ERROR", f"Webhook-Aufgabe fehlgeschlagen ({t.get('type')}): {e}")
        _step()
    for sid, tmdb_id in shows.items():
        _progress("Webhook: Serie aktualisieren …")
        changed |= scraper.scrape_show(sid, tmdb_id=tmdb_id, progress=_progress)
    return changed


# ---------------------------------------------------------------- Scheduler

def scheduler():
    time.sleep(20)   # Server erst einmal hochfahren lassen
    next_run = datetime.now()
    while True:
        try:
            delay = max(5, config.get("webhook_delay_sec"))
            if _pending["tasks"] and time.time() - _pending["last"] > delay:
                start("Webhook-Verarbeitung", job_pending)
            if config.get("auto_enabled") and config.get("tmdb_api_key"):
                interval = max(5, config.get("auto_interval_min"))
                state["next_auto"] = next_run.isoformat(timespec="seconds")
                if datetime.now() >= next_run:
                    if start("Automatischer Lauf", job_auto):
                        next_run = datetime.now() + timedelta(minutes=interval)
                    else:
                        next_run = datetime.now() + timedelta(minutes=2)   # anderer Job läuft
            else:
                state["next_auto"] = None
                next_run = datetime.now()
        except Exception as e:  # noqa
            db.log("ERROR", f"Scheduler: {e}")
        time.sleep(5)
