"""Temaanalys med Claude API."""

import anthropic
import json
import os
from typing import Optional

from utils.data_model import Response, Theme
from prompts.templates import THEME_ANALYSIS_PROMPT


def analyze_themes(
    responses: list[Response],
    question: str,
    api_key: Optional[str] = None
) -> list[Theme]:
    """Analysera teman i samrådssynpunkter.

    Args:
        responses: Lista med svar att analysera
        question: Frågan som svaren gäller
        api_key: Anthropic API-nyckel

    Returns:
        Lista med identifierade teman
    """
    if api_key is None:
        api_key = os.getenv("ANTHROPIC_API_KEY")

    if not api_key:
        raise ValueError("ANTHROPIC_API_KEY krävs")

    # Filtrera svar för aktuell fråga
    question_responses = [r for r in responses if r.question == question]

    if not question_responses:
        return []

    # Formatera svar för prompten
    responses_text = "\n\n".join([
        f"**{r.actor}**: {r.answer}"
        for r in question_responses
    ])

    prompt = THEME_ANALYSIS_PROMPT.format(
        question=question,
        actor_count=len(question_responses),
        responses=responses_text
    )

    client = anthropic.Anthropic(api_key=api_key)

    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=4096,
        messages=[
            {"role": "user", "content": prompt}
        ]
    )

    # Parsa JSON-svar
    response_text = message.content[0].text

    # Extrahera JSON från svaret
    try:
        # Försök hitta JSON i svaret
        json_start = response_text.find('{')
        json_end = response_text.rfind('}') + 1
        if json_start >= 0 and json_end > json_start:
            json_str = response_text[json_start:json_end]
            data = json.loads(json_str)
        else:
            raise ValueError("Ingen JSON hittades i svaret")

        themes = []
        for theme_data in data.get("themes", []):
            themes.append(Theme(
                name=theme_data.get("name", "Okänt tema"),
                description=theme_data.get("description", ""),
                actor_count=theme_data.get("actor_count", 0),
                example_quotes=theme_data.get("example_quotes", []),
                actors=theme_data.get("actors", [])
            ))

        return themes

    except json.JSONDecodeError as e:
        # Om JSON-parsning misslyckas, returnera ett generiskt tema
        return [Theme(
            name="Analysfel",
            description=f"Kunde inte tolka AI-svaret: {str(e)}",
            actor_count=len(question_responses),
            example_quotes=[],
            actors=[]
        )]


def get_theme_summary(themes: list[Theme]) -> str:
    """Generera en textsammanfattning av identifierade teman."""
    if not themes:
        return "Inga teman identifierade."

    lines = [f"**{len(themes)} teman identifierade:**\n"]

    for i, theme in enumerate(themes, 1):
        lines.append(f"{i}. **{theme.name}** ({theme.actor_count} aktörer)")
        lines.append(f"   {theme.description}")
        if theme.example_quotes:
            lines.append(f"   _\"{theme.example_quotes[0]}\"_")
        lines.append("")

    return "\n".join(lines)
