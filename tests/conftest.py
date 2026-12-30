"""Tests schreiben nur in einen Temp-Ordner. Muss vor dem Import von app gesetzt sein."""
import os
import sys
import tempfile
from pathlib import Path

_tmp = Path(tempfile.mkdtemp(prefix="scraparr-test-"))
for name in ("data", "filme", "serien"):
    (_tmp / name).mkdir()
os.environ.update(DATA_DIR=str(_tmp / "data"), MOVIE_PATHS=str(_tmp / "filme"), TV_PATHS=str(_tmp / "serien"))
for name in ("WEB_USER", "WEB_PASS"):
    os.environ.pop(name, None)
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
