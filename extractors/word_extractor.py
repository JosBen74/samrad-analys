"""Extraktor för Word-dokument med samrådssynpunkter."""

from pathlib import Path
from docx import Document
from typing import Optional
import re

from utils.data_model import Response


def extract_word(file_path: Path | str) -> str:
    """Extrahera text från Word-dokument.

    Args:
        file_path: Sökväg till Word-fil

    Returns:
        Extraherad text
    """
    doc = Document(file_path)
    paragraphs = []

    for para in doc.paragraphs:
        text = para.text.strip()
        if text:
            paragraphs.append(text)

    # Extrahera även text från tabeller
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                text = cell.text.strip()
                if text and text not in paragraphs:
                    paragraphs.append(text)

    return "\n\n".join(paragraphs)


def extract_word_from_bytes(file_bytes, filename: str = "") -> str:
    """Extrahera text från Word-dokument i bytes-format.

    Args:
        file_bytes: Bytes eller BytesIO-objekt
        filename: Filnamn för referens

    Returns:
        Extraherad text
    """
    from io import BytesIO

    if not isinstance(file_bytes, BytesIO):
        file_bytes = BytesIO(file_bytes)

    doc = Document(file_bytes)
    paragraphs = []

    for para in doc.paragraphs:
        text = para.text.strip()
        if text:
            paragraphs.append(text)

    # Extrahera även text från tabeller
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                text = cell.text.strip()
                if text and text not in paragraphs:
                    paragraphs.append(text)

    return "\n\n".join(paragraphs)


def parse_structured_response(text: str, actor_name: Optional[str] = None) -> list[Response]:
    """Försök tolka strukturerat samrådssvar.

    Letar efter mönster som:
    - "Fråga 1: ..."
    - "Svar: ..."
    - Numrerade punkter

    Args:
        text: Extraherad text
        actor_name: Aktörens namn (om känt)

    Returns:
        Lista med Response-objekt
    """
    responses = []

    # Försök identifiera aktörsnamn från dokumentet
    if not actor_name:
        # Ofta står organisationsnamnet först
        lines = text.split('\n')
        for line in lines[:5]:
            line = line.strip()
            if line and len(line) < 100 and not line.lower().startswith(('samråd', 'yttrande', 'svar')):
                actor_name = line
                break

    if not actor_name:
        actor_name = "Okänd aktör"

    # Leta efter fråga-svar-mönster
    question_pattern = r'(?:Fråga\s*(\d+)[:\.]?\s*(.+?)(?=Fråga\s*\d+|Svar\s*\d+|$))'
    answer_pattern = r'(?:Svar\s*(?:\d+)?[:\.]?\s*(.+?)(?=Fråga\s*\d+|Svar\s*\d+|$))'

    # Enklare approach: dela upp på rubriker
    sections = re.split(r'\n(?=\d+\.\s|\d+\)\s|Fråga\s*\d+|[A-Z][a-z]+\s*\d+)', text)

    current_question = None
    for section in sections:
        section = section.strip()
        if not section:
            continue

        # Kolla om detta är en fråga
        if re.match(r'^(?:\d+[\.\)]\s*|Fråga\s*\d+)', section):
            # Extrahera frågetext
            lines = section.split('\n', 1)
            current_question = lines[0].strip()
            if len(lines) > 1:
                answer = lines[1].strip()
                if answer:
                    responses.append(Response(
                        actor=actor_name,
                        question=current_question,
                        answer=answer,
                        source_file=""
                    ))
        elif current_question:
            # Detta är ett svar på föregående fråga
            responses.append(Response(
                actor=actor_name,
                question=current_question,
                answer=section,
                source_file=""
            ))
            current_question = None

    # Om inga strukturerade svar hittades, skapa ett generellt svar
    if not responses:
        responses.append(Response(
            actor=actor_name,
            question="Allmänna synpunkter",
            answer=text[:5000] if len(text) > 5000 else text,
            source_file=""
        ))

    return responses
