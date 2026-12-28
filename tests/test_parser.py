"""Erkennung von Filmen und Episoden, Beispiele aus dem README."""
import pytest

from app import parser


@pytest.mark.parametrize("name, staffel, folgen", [
    ("Dark - S01E01 - Geheimnisse.mkv", 1, [1]),
    ("Dark 1x02.mkv", 1, [2]),
    ("Charmed_-_6_Staffel_-_Epi21.avi", 6, [21]),
    ("Staffel 6 - Folge 21.mkv", 6, [21]),
    ("6. Staffel 21. Folge.mkv", 6, [21]),
    ("Season 6 Episode 21.mkv", 6, [21]),
    ("Folge 21-22.mkv", 1, [21, 22]),
    ("S04 (14).mkv", 4, [14]),
])
def test_episoden(name, staffel, folgen):
    assert parser.guess_episode(f"/serien/Serie/{name}", "/serien/Serie", "Serie") == {"season": staffel, "episodes": folgen}


def test_staffel_aus_ordner():
    erg = parser.guess_episode("/serien/Serie/Staffel 04/Ep21.mkv", "/serien/Serie", "Serie")
    assert erg == {"season": 4, "episodes": [21]}


@pytest.mark.parametrize("name, tmdb, imdb", [
    ("Film (2001) [tmdbid-120]", 120, None),
    ("Titanic (1997) tt0120338", None, "tt0120338"),
])
def test_ids_im_namen(name, tmdb, imdb):
    erg = parser.guess_movie(f"/filme/{name}/{name}.mkv", True)
    assert erg.get("tmdb_id") == tmdb
    assert erg.get("imdb_id") == imdb


def test_mehrteiler_gehoeren_zusammen():
    a, b = parser.part_key("Film-cd1"), parser.part_key("Film-cd2")
    assert a[0] == b[0] and (a[1], b[1]) == (1, 2)
