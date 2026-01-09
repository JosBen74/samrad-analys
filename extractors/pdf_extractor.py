"""Extraktor för PDF-dokument med Claude Vision API."""

import anthropic
import base64
from pathlib import Path
from typing import Optional
import os

from utils.data_model import Response


def extract_pdf(file_path: Path | str, api_key: Optional[str] = None) -> str:
    """Extrahera text från PDF med Claude Vision API.

    Args:
        file_path: Sökväg till PDF-fil
        api_key: Anthropic API-nyckel (valfritt, annars från env)

    Returns:
        Extraherad text
    """
    if api_key is None:
        api_key = os.getenv("ANTHROPIC_API_KEY")

    if not api_key:
        raise ValueError("ANTHROPIC_API_KEY krävs för PDF-extraktion")

    # Läs PDF och konvertera till base64
    with open(file_path, "rb") as f:
        pdf_data = base64.standard_b64encode(f.read()).decode("utf-8")

    client = anthropic.Anthropic(api_key=api_key)

    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=4096,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "document",
                        "source": {
                            "type": "base64",
                            "media_type": "application/pdf",
                            "data": pdf_data,
                        },
                    },
                    {
                        "type": "text",
                        "text": """Extrahera all text från detta PDF-dokument.

Om dokumentet innehåller ett samrådssvar eller yttrande, strukturera det så här:
1. Aktör/organisation (vem har skrivit dokumentet)
2. För varje fråga som besvaras:
   - Fråga: [frågans text eller nummer]
   - Svar: [svarstext]

Om dokumentet inte har tydlig struktur, extrahera all text i läsordning.

Returnera endast den extraherade texten, inga kommentarer."""
                    }
                ],
            }
        ],
    )

    return message.content[0].text


def extract_pdf_from_bytes(
    file_bytes,
    filename: str = "",
    api_key: Optional[str] = None
) -> str:
    """Extrahera text från PDF i bytes-format.

    Args:
        file_bytes: Bytes eller file-like objekt
        filename: Filnamn för referens
        api_key: Anthropic API-nyckel

    Returns:
        Extraherad text
    """
    if api_key is None:
        api_key = os.getenv("ANTHROPIC_API_KEY")

    if not api_key:
        raise ValueError("ANTHROPIC_API_KEY krävs för PDF-extraktion")

    # Konvertera till bytes om nödvändigt
    if hasattr(file_bytes, 'read'):
        pdf_data = base64.standard_b64encode(file_bytes.read()).decode("utf-8")
    else:
        pdf_data = base64.standard_b64encode(file_bytes).decode("utf-8")

    client = anthropic.Anthropic(api_key=api_key)

    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=4096,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "document",
                        "source": {
                            "type": "base64",
                            "media_type": "application/pdf",
                            "data": pdf_data,
                        },
                    },
                    {
                        "type": "text",
                        "text": f"""Extrahera all text från detta PDF-dokument ({filename}).

Om dokumentet innehåller ett samrådssvar eller yttrande, strukturera det så här:
1. Aktör/organisation (vem har skrivit dokumentet)
2. För varje fråga som besvaras:
   - Fråga: [frågans text eller nummer]
   - Svar: [svarstext]

Om dokumentet inte har tydlig struktur, extrahera all text i läsordning.

Returnera endast den extraherade texten, inga kommentarer."""
                    }
                ],
            }
        ],
    )

    return message.content[0].text


def parse_pdf_to_responses(text: str, source_file: str = "") -> list[Response]:
    """Konvertera extraherad PDF-text till Response-objekt.

    Args:
        text: Extraherad text från PDF
        source_file: Källfil

    Returns:
        Lista med Response-objekt
    """
    from .word_extractor import parse_structured_response

    responses = parse_structured_response(text)

    # Uppdatera source_file
    for r in responses:
        r.source_file = source_file

    return responses
