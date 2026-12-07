"""Strukturiertes Ergebnis der KI-Auswertung eines Gewinnspiel-Posts."""
from __future__ import annotations

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class TaskType(str, Enum):
    FOLLOW = "follow"            # Veranstalter/weiteren Accounts folgen
    LIKE = "like"                # Post liken
    COMMENT = "comment"          # Kommentar schreiben (ggf. mit Vorgabe)
    TAG_FRIENDS = "tag_friends"  # Freunde markieren
    STORY_SHARE = "story_share"  # Post in der Story teilen
    SAVE = "save"                # Post speichern
    ANSWER_QUESTION = "answer_question"
    EXTERNAL_LINK = "external_link"  # Formular / Link in Bio
    OTHER = "other"


class CommentRequirement(BaseModel):
    """Vorgaben für den Kommentar, z. B. 'Schreibe Advent in die Kommentare'."""
    required_words: list[str] = Field(default_factory=list, description="Wörter/Phrasen, die wörtlich im Kommentar stehen müssen")
    required_emojis: list[str] = Field(default_factory=list)
    question: str | None = Field(None, description="Frage, die im Kommentar beantwortet werden soll")
    choose_from: list[str] = Field(default_factory=list, description="Optionen, von denen eine genannt werden muss (z. B. Wunschgewinn)")
    tag_count: int | None = Field(None, description="Anzahl @Markierungen im Kommentar")
    min_words: int | None = None


class Task(BaseModel):
    type: TaskType
    detail: str | None = Field(None, description="z. B. Kommentarvorgabe, zu folgende Accounts")
    accounts: list[str] = Field(default_factory=list, description="@Handles, denen gefolgt werden muss")
    count: int | None = Field(None, description="Anzahl zu markierender Freunde")
    comment: CommentRequirement | None = Field(None, description="nur bei type=comment")


class PrizeOption(BaseModel):
    """Ein Preis bzw. eine Wahlmöglichkeit ("Du entscheidest, worum du spielst")."""
    name: str
    winners: int | None = Field(None, description="Anzahl Gewinner für diesen Preis")
    value_eur: float | None = Field(None, description="geschätzter Wert pro Gewinner")
    value_estimated: bool = Field(True, description="Wert geschätzt (nicht im Post genannt)")


class Extraction(BaseModel):
    is_giveaway: bool
    tasks: list[Task] = Field(default_factory=list)
    deadline: datetime | None = Field(None, description="Ende der Teilnahme, ISO-8601 mit Zeitzone")
    deadline_raw: str | None = Field(None, description="Fristangabe wörtlich aus dem Post")
    prize: str | None = None
    prize_options: list[PrizeOption] = Field(default_factory=list)
    participant_chooses_prize: bool = Field(False, description="Teilnehmer wählt im Kommentar einen der Preise")
    winner_announcement: datetime | None = Field(None, description="Datum der Gewinnerbekanntgabe, falls genannt")
    winner_contact_only_from: list[str] = Field(default_factory=list, description="@Handles, von denen Gewinner-DMs kommen")
    must_keep_following_until_draw: bool | None = None
    tasks_outside_instagram: list[str] = Field(default_factory=list, description="z. B. 'Facebook folgen', Formular")
    prize_value_eur: float | None = None
    number_of_winners: int | None = None
    countries: list[str] = Field(default_factory=list, description="erlaubte Länder (ISO-2), leer = unbekannt")
    min_age: int | None = None
    exclusions: list[str] = Field(default_factory=list)
    multiple_entries_allowed: bool | None = None
    terms_external: bool = Field(False, description="Bedingungen nur extern (Link in Bio/Webseite)")
    unclear: list[str] = Field(default_factory=list, description="Felder/Punkte, die die KI nicht sicher bestimmen konnte")
    confidence: float = Field(..., ge=0, le=1)
    warnings: list[str] = Field(default_factory=list, description="von den Plausibilitätsregeln ergänzt")

    @property
    def needs_review(self) -> bool:
        return bool(self.unclear or self.warnings or self.confidence < 0.7 or self.terms_external)


class Post(BaseModel):
    post_id: str
    host: str
    posted_at: datetime
    caption: str
    url: str | None = None
