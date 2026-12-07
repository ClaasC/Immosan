# Testdatensatz labeln

Ziel: 50 echte Gewinnspiel-Posts (plus ~10 Posts ohne Gewinnspiel) von Hand auswerten.
Damit messen wir, wie zuverlässig die KI-Auswertung ist, bevor wir uns auf sie verlassen.

## Ablauf

1. `testset.example.jsonl` nach `testset.jsonl` kopieren und die Beispiele ersetzen.
   `testset.jsonl` ist in `.gitignore` und landet nicht im Repo.
2. Pro Post eine Zeile: `{"post": {...}, "gold": {...}}`.
   - `post`: `post_id` (aus der URL), `host` (ohne @), `posted_at` (ISO-8601), `caption` (komplett kopieren), optional `url`.
   - `gold`: nur Felder eintragen, die du sicher bestimmen kannst. Fehlende Felder werden nicht bewertet.
3. Auswerten: `python -m giveaway.cli evaluate --testset data/testset/testset.jsonl`

## Gold-Felder

| Feld | Wert |
|---|---|
| `is_giveaway` | `true` / `false` |
| `tasks` | Liste aus `follow`, `like`, `comment`, `tag_friends`, `story_share`, `save`, `answer_question`, `external_link`, `other` |
| `deadline` | ISO-8601 mit Zeitzone; `null`, wenn keine Frist genannt ist |
| `prize_value_eur` | Gesamtwert aller Preise (±10 % zählt als richtig) |
| `number_of_winners` | Zahl oder `null` |
| `countries` | ISO-Codes wie `["DE","AT"]`; `[]`, wenn nicht genannt |
| `terms_external` | `true`, wenn die Bedingungen nur in Link/Bio stehen |

## Bewusst schwierige Fälle aufnehmen

- relative Fristen („bis Sonntag“, „48 Stunden“), Datum ohne Jahr, Datum ohne Uhrzeit
- Bedingungen nur im Bild oder auf späteren Slides
- mehrere Veranstalter (Kooperationen, „folge allen Accounts“)
- „jeder Kommentar ist ein Los“ (Mehrfachteilnahme)
- Werbe-Posts ohne Gewinnspiel, die Wörter wie „gewinnen“ enthalten

## Zielwerte

- `is_giveaway`, `tasks`: ≥ 95 %
- `deadline_day`: ≥ 90 %
- Fehlerhafte Posts werden zu ≥ 90 % zur Prüfung markiert.
