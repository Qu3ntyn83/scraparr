"""Gezieltes Neu-Einlesen im Medienserver nach einem Job."""
from app import config, db, emby


def test_ersetzter_film_wird_neu_eingelesen(monkeypatch):
    """Nach dem Ersetzen führt der Server den Film unter neuer ID: Die Liste darf nicht vom letzten Mal stammen."""
    db.init()
    config.save({"emby_url": "http://emby", "emby_api_key": "x", "emby_refresh_mode": "item"})
    bestand = [{"Id": "1", "Path": "/filme/Alt/alt.mkv"}]
    neu, gemeldet = [], []
    monkeypatch.setattr(emby, "items", lambda: list(bestand))
    monkeypatch.setattr(emby, "name", lambda: "Emby")
    monkeypatch.setattr(emby, "refresh_item", neu.append)
    monkeypatch.setattr(emby, "media_updated", lambda p, t="Modified": gemeldet.extend(p))
    assert emby.notify(["/filme/Alt/alt.mkv"]) and neu == ["1"]
    bestand[:] = [{"Id": "2", "Path": "/filme/Alt/neu.mkv"}]
    emby.moved("/filme/Alt/alt.mkv", "/filme/Alt/neu.mkv")
    assert emby.notify(["/filme/Alt/neu.mkv", "/filme/Fehlt/x.mkv"])
    assert neu == ["1", "2"] and gemeldet == ["/filme/Fehlt/x.mkv"]
