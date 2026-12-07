# Anforderungen (Stand 07.12.2026, aus Rückmeldung der Nutzerin)

## Tagesablauf
- Zeitbudget: **15 Minuten am Abend**, Ziel **15 Gewinnspiele pro Tag**.
- Die App liest **alle** verfügbaren Gewinnspiele aus, reduziert sie auf eine **Shortlist von 30**
  (nach Preiswert und Gewinnchance) und schlägt daraus die Tagesliste (≤ 15, ≤ 15 Min.) vor.

## Infos pro Gewinnspiel (alle gewünscht)
- Preiswert (pro Preis, geschätzt wenn nicht genannt, als Schätzung gekennzeichnet)
- Anzahl Teilnehmer (aus Kommentaren geschätzt, hochgerechnet bis Teilnahmeschluss)
- Gewinnchance
- Datum der Gewinnerbekanntgabe
- Link zum Post
- Kommentarvorschlag
- **To-dos zur Teilnahme** als abhakbare Checkliste

## Preisauswahl
- Bei Wahlmöglichkeit („Du entscheidest, worum du spielst“) schlägt die App den Preis mit dem
  **besten Verhältnis von Gewinnchance zu Wert** (Erwartungswert) vor.

## Bereits umgesetzt (Prototyp)
- Schema: `prize_options`, `participant_chooses_prize`, `winner_announcement`,
  `winner_contact_only_from`, `must_keep_following_until_draw`, `tasks_outside_instagram`
- `giveaway/scoring.py`: Gewinnchance, Erwartungswert, Preisempfehlung, Tagesauswahl 30 → 15 / 15 Min.

## Offen
- Kalibrierung: Minuten pro Aufgabe und Faktor Kommentare → Teilnehmer nach den ersten Wochen messen.
- Quelle der Kommentarzahl: Instagram Graph API (Business Discovery) → Creator-Zweitaccount nötig.
- Testdatensatz: 3 von ~50 Posts gelabelt und bestätigt.
