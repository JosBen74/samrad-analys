"""Aggregering av synpunkter per aktörstyp."""

import anthropic
import json
import os
from typing import Optional
from collections import defaultdict

from utils.data_model import Response, ActorType, ActorSummary
from prompts.templates import ACTOR_AGGREGATION_PROMPT, CLASSIFY_ACTOR_PROMPT


def classify_actor(actor_name: str, api_key: Optional[str] = None) -> ActorType:
    """Klassificera aktör med AI.

    Args:
        actor_name: Aktörens namn
        api_key: Anthropic API-nyckel

    Returns:
        ActorType
    """
    if api_key is None:
        api_key = os.getenv("ANTHROPIC_API_KEY")

    # Enkel heuristik först
    actor_lower = actor_name.lower()

    if any(x in actor_lower for x in ['kommun', 'stad', 'köping']):
        return ActorType.KOMMUN
    if any(x in actor_lower for x in ['region', 'landsting']):
        return ActorType.REGION
    if any(x in actor_lower for x in ['myndighet', 'verk', 'inspektion', 'styrelse', 'nämnd',
                                        'naturvårdsverket', 'havs- och', 'sgU', 'smhi',
                                        'länsstyrelsen', 'försvarsmakten', 'msbj']):
        return ActorType.MYNDIGHET
    if any(x in actor_lower for x in ['förening', 'förbund', 'organisation', 'samfund', 'råd']):
        return ActorType.ORGANISATION
    if any(x in actor_lower for x in ['ab', 'aktiebolag', 'hb', 'kb', 'ek för']):
        return ActorType.FORETAG

    # Om osäker, använd AI
    if api_key:
        try:
            client = anthropic.Anthropic(api_key=api_key)
            message = client.messages.create(
                model="claude-haiku-4-20250514",
                max_tokens=50,
                messages=[
                    {"role": "user", "content": CLASSIFY_ACTOR_PROMPT.format(actor_name=actor_name)}
                ]
            )
            result = message.content[0].text.strip()

            type_map = {
                'myndighet': ActorType.MYNDIGHET,
                'kommun': ActorType.KOMMUN,
                'region': ActorType.REGION,
                'organisation': ActorType.ORGANISATION,
                'företag': ActorType.FORETAG,
                'privatperson': ActorType.PRIVATPERSON,
            }

            for key, value in type_map.items():
                if key in result.lower():
                    return value

        except Exception:
            pass

    return ActorType.OKAND


def classify_all_actors(responses: list[Response], api_key: Optional[str] = None) -> dict[str, ActorType]:
    """Klassificera alla aktörer.

    Returns:
        Dict med aktör -> aktörstyp
    """
    actors = set(r.actor for r in responses)
    classifications = {}

    for actor in actors:
        classifications[actor] = classify_actor(actor, api_key)

    return classifications


def group_by_actor_type(
    responses: list[Response],
    classifications: dict[str, ActorType]
) -> dict[ActorType, list[Response]]:
    """Gruppera svar efter aktörstyp."""
    groups = defaultdict(list)

    for response in responses:
        actor_type = classifications.get(response.actor, ActorType.OKAND)
        groups[actor_type].append(response)

    return dict(groups)


def aggregate_by_actor_type(
    responses: list[Response],
    actor_type: ActorType,
    classifications: dict[str, ActorType],
    api_key: Optional[str] = None
) -> ActorSummary:
    """Aggregera synpunkter för en aktörstyp.

    Args:
        responses: Alla svar
        actor_type: Aktörstyp att aggregera
        classifications: Klassificeringar
        api_key: API-nyckel

    Returns:
        ActorSummary
    """
    if api_key is None:
        api_key = os.getenv("ANTHROPIC_API_KEY")

    # Filtrera svar för denna aktörstyp
    type_responses = [
        r for r in responses
        if classifications.get(r.actor, ActorType.OKAND) == actor_type
    ]

    if not type_responses:
        return ActorSummary(
            actor_type=actor_type,
            actor_count=0,
            common_views=[],
            divergent_views=[],
            specific_proposals=[]
        )

    # Unika aktörer
    actors = set(r.actor for r in type_responses)

    # Formatera svar för prompten
    responses_text = "\n\n".join([
        f"**{r.actor}** (om {r.question}):\n{r.answer}"
        for r in type_responses[:50]  # Begränsa för att undvika för stora prompts
    ])

    prompt = ACTOR_AGGREGATION_PROMPT.format(
        actor_type=actor_type.value,
        actor_count=len(actors),
        responses=responses_text
    )

    client = anthropic.Anthropic(api_key=api_key)

    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2048,
        messages=[
            {"role": "user", "content": prompt}
        ]
    )

    # Parsa JSON-svar
    response_text = message.content[0].text

    try:
        json_start = response_text.find('{')
        json_end = response_text.rfind('}') + 1
        if json_start >= 0 and json_end > json_start:
            json_str = response_text[json_start:json_end]
            data = json.loads(json_str)
        else:
            raise ValueError("Ingen JSON hittades")

        return ActorSummary(
            actor_type=actor_type,
            actor_count=len(actors),
            common_views=data.get("common_views", []),
            divergent_views=data.get("divergent_views", []),
            specific_proposals=data.get("specific_proposals", [])
        )

    except (json.JSONDecodeError, ValueError):
        return ActorSummary(
            actor_type=actor_type,
            actor_count=len(actors),
            common_views=["Kunde inte analysera synpunkterna"],
            divergent_views=[],
            specific_proposals=[]
        )
