"""Genres vereinheitlichen: englische Namen und TMDB-Sammelgenres auf eine feste deutsche Liste abbilden.

TMDB liefert Film-Genres in der eingestellten Sprache, Serien-Genres aber teils als Sammelbegriff
("Action & Adventure"). Der Medienserver holt für Titel ohne NFO zusätzlich englische Genres aus eigenen Quellen.
Ohne Abbildung stehen dann "Abenteuer" und "Adventure" nebeneinander. Unbekannte Genres bleiben unverändert.
"""
from . import config

# Schlüssel klein geschrieben; Wert = ein oder mehrere Ziel-Genres
_MAP = {
    "action": ["Action"],
    "adventure": ["Abenteuer"],
    "animation": ["Animation"],
    "comedy": ["Komödie"],
    "crime": ["Krimi"],
    "documentary": ["Dokumentarfilm"],
    "drama": ["Drama"],
    "family": ["Familie"],
    "fantasy": ["Fantasy"],
    "history": ["Historie"],
    "horror": ["Horror"],
    "music": ["Musik"],
    "mystery": ["Mystery"],
    "romance": ["Liebesfilm"],
    "science fiction": ["Science Fiction"],
    "science-fiction": ["Science Fiction"],
    "sci-fi": ["Science Fiction"],
    "scifi": ["Science Fiction"],
    "tv movie": ["TV-Film"],
    "thriller": ["Thriller"],
    "war": ["Kriegsfilm"],
    "western": ["Western"],
    # TMDB-Sammelgenres für Serien
    "action & adventure": ["Action", "Abenteuer"],
    "sci-fi & fantasy": ["Science Fiction", "Fantasy"],
}


def active():
    """Nur bei deutscher Zielsprache – sonst würde ein englisches Setup eingedeutscht."""
    return (config.get("language") or "").lower().startswith("de")


def normalize(genres):
    """Liste von Genres -> vereinheitlichte Liste ohne Dubletten, Reihenfolge bleibt erhalten."""
    out, seen = [], set()
    for g in genres or []:
        g = (g or "").strip()
        if not g:
            continue
        for t in (_MAP.get(g.lower(), [g]) if active() else [g]):
            if t.lower() not in seen:
                seen.add(t.lower())
                out.append(t)
    return out
