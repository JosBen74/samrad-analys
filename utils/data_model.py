"""Datamodeller för samrådssynpunkter."""

from pydantic import BaseModel
from typing import Optional
from enum import Enum


class ActorType(str, Enum):
    """Typ av aktör."""
    MYNDIGHET = "Myndighet"
    KOMMUN = "Kommun"
    REGION = "Region"
    ORGANISATION = "Organisation"
    FORETAG = "Företag"
    PRIVATPERSON = "Privatperson"
    OKAND = "Okänd"


class Response(BaseModel):
    """En enskild synpunkt/svar."""
    actor: str
    actor_type: ActorType = ActorType.OKAND
    question: str
    answer: str
    source_file: str = ""


class Theme(BaseModel):
    """Ett identifierat tema."""
    name: str
    description: str
    actor_count: int
    example_quotes: list[str] = []
    actors: list[str] = []


class ActorSummary(BaseModel):
    """Sammanfattning för en aktörstyp."""
    actor_type: ActorType
    actor_count: int
    common_views: list[str]
    divergent_views: list[str]
    specific_proposals: list[str]


class ResponseDraft(BaseModel):
    """Utkast till svar på synpunkter."""
    theme: str
    summary: str
    how_addressed: str
    out_of_scope: list[str] = []
    requires_review: bool = True
