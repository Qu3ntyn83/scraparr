# Mitarbeiten

```bash
pip install -r requirements.txt pytest
python -m pytest -q tests
```

Die Tests prüfen die Erkennung von Dateinamen und den Start der Anwendung. Sie brauchen weder Netz noch API-Schlüssel.

- Jede Änderung an der Erkennung (`app/parser.py`) braucht einen Test mit dem Dateinamen, um den es geht.
- Die Oberfläche unter `app/static/` kommt ohne Build-Schritt aus, Texte sind deutsch.
- Quellen ohne API nur im Rahmen ihrer `robots.txt` und höchstens mit einer Anfrage pro Sekunde abfragen.
- In Testdaten, Screenshots und Issues keine API-Schlüssel oder Adressen aus dem eigenen Netz.
- Sichtbare Änderungen im `CHANGELOG.md` eintragen.
