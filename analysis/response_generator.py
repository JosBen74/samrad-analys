"""Generering av svarsförslag på samrådssynpunkter."""

import anthropic
import json
import os
from typing import Optional

from utils.data_model import Theme, ResponseDraft
from prompts.templates import RESPONSE_DRAFT_PROMPT


def generate_response(
    theme: Theme,
    summary: str,
    api_key: Optional[str] = None
) -> ResponseDraft:
    """Generera svarsförslag för ett tema.

    Args:
        theme: Temat att besvara
        summary: Sammanfattning av synpunkterna
        api_key: Anthropic API-nyckel

    Returns:
        ResponseDraft
    """
    if api_key is None:
        api_key = os.getenv("ANTHROPIC_API_KEY")

    if not api_key:
        raise ValueError("ANTHROPIC_API_KEY krävs")

    prompt = RESPONSE_DRAFT_PROMPT.format(
        theme=theme.name,
        actor_count=theme.actor_count,
        summary=summary
    )

    client = anthropic.Anthropic(api_key=api_key)

    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2048,
        messages=[
            {"role": "user", "content": prompt}
        ]
    )

    response_text = message.content[0].text

    try:
        json_start = response_text.find('{')
        json_end = response_text.rfind('}') + 1
        if json_start >= 0 and json_end > json_start:
            json_str = response_text[json_start:json_end]
            data = json.loads(json_str)
        else:
            raise ValueError("Ingen JSON hittades")

        return ResponseDraft(
            theme=theme.name,
            summary=data.get("summary", ""),
            how_addressed=data.get("how_addressed", ""),
            out_of_scope=data.get("out_of_scope", []),
            requires_review=True
        )

    except (json.JSONDecodeError, ValueError):
        return ResponseDraft(
            theme=theme.name,
            summary="Kunde inte generera svarsförslag",
            how_addressed="",
            out_of_scope=[],
            requires_review=True
        )


def format_response_for_export(draft: ResponseDraft) -> str:
    """Formatera svarsförslag för export till Word."""
    lines = [
        f"## Svar på tema: {draft.theme}",
        "",
        "### Sammanfattning",
        draft.summary,
        "",
        "### Hur synpunkterna beaktas",
        draft.how_addressed,
    ]

    if draft.out_of_scope:
        lines.extend([
            "",
            "### Frågor utanför mandatet",
            "Följande frågor ligger utanför Vattenmyndighetens mandat:",
        ])
        for item in draft.out_of_scope:
            lines.append(f"- {item}")

    if draft.requires_review:
        lines.extend([
            "",
            "---",
            "*Detta är ett AI-genererat utkast som kräver expertgranskning innan publicering.*"
        ])

    return "\n".join(lines)


def generate_full_response_document(
    themes: list[Theme],
    summaries: dict[str, str],
    api_key: Optional[str] = None
) -> str:
    """Generera komplett svarsdokument för alla teman.

    Args:
        themes: Lista med teman
        summaries: Dict med tema-namn -> sammanfattning
        api_key: API-nyckel

    Returns:
        Formaterad text för export
    """
    sections = [
        "# Svar på samrådssynpunkter",
        "",
        "## Inledning",
        "",
        "Vattenmyndigheten har tagit emot synpunkter från ett stort antal aktörer.",
        "Nedan redovisas hur synpunkterna har beaktats.",
        "",
        "---",
        ""
    ]

    for theme in themes:
        summary = summaries.get(theme.name, theme.description)
        try:
            draft = generate_response(theme, summary, api_key)
            sections.append(format_response_for_export(draft))
            sections.append("")
            sections.append("---")
            sections.append("")
        except Exception as e:
            sections.append(f"## {theme.name}")
            sections.append(f"*Fel vid generering: {str(e)}*")
            sections.append("")

    return "\n".join(sections)
