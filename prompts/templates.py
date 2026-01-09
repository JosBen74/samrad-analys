"""Promptmallar för AI-analys av samrådssynpunkter."""

THEME_ANALYSIS_PROMPT = """Analysera följande samrådssynpunkter och identifiera de viktigaste temana.

FRÅGA: {question}

SYNPUNKTER (från {actor_count} aktörer):
{responses}

---

Returnera en JSON-lista med identifierade teman enligt detta format:
{{
    "themes": [
        {{
            "name": "Temanamn",
            "description": "Kort beskrivning av temat",
            "actor_count": <antal aktörer som nämner detta>,
            "example_quotes": ["Citat 1", "Citat 2"],
            "actors": ["Aktör 1", "Aktör 2"]
        }}
    ]
}}

Identifiera 3-7 teman. Fokusera på:
1. Gemensamma synpunkter som många delar
2. Konkreta förslag och önskemål
3. Kritik eller invändningar
4. Innovativa eller unika perspektiv

Använd ENDAST citat som faktiskt finns i synpunkterna."""


ACTOR_AGGREGATION_PROMPT = """Sammanfatta synpunkterna från {actor_type} ({actor_count} aktörer).

SYNPUNKTER:
{responses}

---

Returnera en JSON-struktur enligt detta format:
{{
    "common_views": [
        "Gemensam synpunkt 1",
        "Gemensam synpunkt 2"
    ],
    "divergent_views": [
        "Avvikande synpunkt (Aktör X)"
    ],
    "specific_proposals": [
        "Konkret förslag 1",
        "Konkret förslag 2"
    ]
}}

Fokusera på:
1. Vad de flesta är överens om
2. Var det finns oenighet
3. Konkreta åtgärdsförslag"""


RESPONSE_DRAFT_PROMPT = """Baserat på dessa aggregerade synpunkter, föreslå ett svar från Vattenmyndigheten.

TEMA: {theme}
ANTAL AKTÖRER: {actor_count}

SAMMANFATTNING AV SYNPUNKTER:
{summary}

---

Skriv ett professionellt svar som:
1. Bekräftar att synpunkterna har mottagits och beaktats
2. Sammanfattar huvuddragen i synpunkterna
3. Beskriver hur synpunkterna kommer att hanteras
4. Identifierar eventuella frågor som ligger utanför Vattenmyndighetens mandat

Returnera JSON:
{{
    "summary": "Sammanfattning av svaret (2-3 meningar)",
    "how_addressed": "Hur synpunkterna beaktas i förvaltningsplanen",
    "out_of_scope": [
        "Fråga utanför mandat (hänvisa till rätt instans)"
    ]
}}

VIKTIGT:
- Frågor om lagändringar ligger utanför mandatet (hänvisa till Riksdagen/Regeringen)
- Frågor om föreskrifter kan ligga hos andra myndigheter (HaV, Naturvårdsverket etc.)
- Markera tydligt vad som kräver expertgranskning"""


CLASSIFY_ACTOR_PROMPT = """Klassificera följande aktör:

AKTÖR: {actor_name}

Välj EN av följande kategorier:
- Myndighet (statlig myndighet, verk, inspektion)
- Kommun (kommun, kommunalt bolag)
- Region (region, landsting)
- Organisation (branschorganisation, intresseorganisation, förening)
- Företag (privat företag)
- Privatperson (enskild person)
- Okänd (går ej att avgöra)

Returnera endast kategorin, inget annat."""
