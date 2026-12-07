# Gewinnspiel-Assistent

Persönliches Tool, das Instagram-Gewinnspiele findet, auswertet, priorisiert und nachverfolgt.
Die Teilnahme selbst (folgen, liken, kommentieren) erfolgt bewusst **manuell**: Es gibt keinen Bot und kein automatisches Einloggen.

## Stand: Meilenstein 1 – KI-Auswertung + Testdatensatz

- `giveaway/schema.py`: Ergebnisformat (Aufgaben, Frist, Preis, Länder, Ausschlüsse, Unsicherheiten, Konfidenz)
- `giveaway/extract.py`: Caption → JSON über ein LLM, mit erneutem Versuch bei ungültiger Antwort und Plausibilitätsregeln (Frist vor Veröffentlichung, Laufzeit über 60 Tage, fehlende Frist, „folgen“ ohne Account)
- `giveaway/evaluate.py`: misst die Genauigkeit pro Feld gegen handgelabelte Posts und prüft, ob fehlerhafte Auswertungen zur Prüfung markiert wurden
- `data/testset/`: Beispielformat und Anleitung zum Labeln (`LABELING.md`)

## Nutzung

```bash
pip install -r requirements.txt
export GEMINI_API_KEY=...       # Standard-Anbieter (Gratis-Kontingent), optional GEMINI_MODEL
export MISTRAL_API_KEY=...      # optional, für den Vergleich
python -m giveaway.cli --provider gemini  evaluate --testset data/testset/testset.jsonl
python -m giveaway.cli --provider mistral evaluate --testset data/testset/testset.jsonl
python -m giveaway.cli extract --post post.json
python -m pytest
```

Kostenhebel: Vorfilter ohne KI (`prefilter.py`), Cache je Post (`cache.py`), Bilder nur bei Verweis im Text, Kommentarvorschläge nur für die Tagesauswahl.

Das LLM ist austauschbar: Jede Klasse mit `complete_json(system, user) -> str` funktioniert.

## Nächste Meilensteine

2. SQLite-Datenbank + Filter/Tagesbudget (KPI: erwarteter Gewinnwert pro Minute)
3. Scouting: manueller Import + Test der Instagram Graph API (Hashtag-Suche, Business Discovery)
4. Aktionsliste als mobile Web-App
5. Nachverfolgung, Statistik, Betrugswarnung bei Gewinner-Nachrichten
