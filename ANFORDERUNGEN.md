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

## Kommentar-Vorgaben (wichtig)
- Die App muss erkennen, wenn bestimmte **Wörter, Emojis, eine Antwort oder eine Auswahl** im Kommentar
  stehen müssen (z. B. „Schreib *Advent* in die Kommentare“), und der Kommentarvorschlag muss diese
  **garantiert** enthalten. Jeder Vorschlag wird automatisch geprüft (`giveaway/comment.py`).
- Kommentare schreibt die App (Wunsch der Nutzerin), kurz und natürlich – **nicht spammig, nicht fake wirkend**.
- Markieren: **feste Liste von 2–3 Personen**.

## Fragebogen-Antworten (07.12.2026)
| Thema | Antwort |
|---|---|
| Teilnahmen heute | ~150 pro Woche, 5–7 h/Woche |
| Größter Schmerz | Überblick behalten, Suchen |
| Bisherige Gewinne | ~20, bei ~200 Teilnehmern |
| Quelle heute | Feed; Teilen an die App ist okay |
| Hashtags | #giveaway, #verlosung, #adventskalender |
| Veranstalter mit wenig Teilnehmern | Banken, lokale Läden, Gastronomie |
| Länder | nur DE |
| Obergrenze Teilnehmer | 3.000 Kommentare |
| Ausschließen | Autozubehör, Tierartikel |
| Wunschpreise | Dyson Airwrap, iPhone, AirPods, Reisen (höher gewichten) |
| Mindest-Restlaufzeit | 1 Stunde |
| Versandkosten/Adresse vorab | kein Ausschlusskriterium |
| Fake-Gewinnspiele / Fake-DMs | markieren bzw. warnen |
| Häufigste Aufgaben | liken, folgen, kommentieren |
| Variante | **A (halbautomatisch)** – Sperre wäre „sehr schlimm“ |
| Story teilen | nein → Gewinnspiele mit Story-Pflicht ausblenden (abschaltbar) |
| Entfolgen-Erinnerung | nein |
| Zweit-Account | nein; Hauptaccount auf Creator umstellen ist okay; App nur lesend |
| Daten speichern | okay |
| Gewinn-Info | per DM und Story → Gewinnerprüfung nach Ende gewünscht |
| Übersicht/Statistik | ja |
| Gerät / Nutzung | iPhone, nebenbei, **Push pro neuem Gewinnspiel** |
| Priorität 1 | Gewinnspiele finden |
| Erfolg nach 1 Monat | ein Wunschgewinn |
| Auf keinen Fall | Leute anschreiben, spammen, fake wirken |

## Bereits umgesetzt (Prototyp)
- Schema: `prize_options`, `participant_chooses_prize`, `winner_announcement`,
  `winner_contact_only_from`, `must_keep_following_until_draw`, `tasks_outside_instagram`
- `giveaway/comment.py`: Pflichtwörter/Emojis/Auswahl/Markierungen prüfen, Vorschlag mit Nachbesserung
- `giveaway/scoring.py`: Gewinnchance, Erwartungswert, Preisempfehlung, Tagesauswahl 30 → 15 / 15 Min.

## Offen
- Kalibrierung: Minuten pro Aufgabe und Faktor Kommentare → Teilnehmer nach den ersten Wochen messen.
- Quelle der Kommentarzahl: Instagram Graph API (Business Discovery) → Creator-Zweitaccount nötig.
- Testdatensatz: 3 von ~50 Posts gelabelt und bestätigt.
