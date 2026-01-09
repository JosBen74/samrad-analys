# Samrådsanalys

AI-stöd för vattenförvaltningssamråd - Streamlit-app för Länsstyrelsen.

## Funktioner

- **Ladda upp** - Hantera Excel, Word och PDF-filer med samrådssynpunkter
- **Sammanställning** - Visa och filtrera alla synpunkter
- **Temaanalys** - AI identifierar vanliga teman automatiskt
- **Aktörsanalys** - Gruppera och sammanfatta per aktörstyp
- **Svarsförslag** - Generera AI-assisterade utkast till svar

## Installation

```bash
cd C:\Users\josef\samrad-analys
pip install -r requirements.txt
```

## Konfiguration

Skapa `.env` med din API-nyckel:

```
ANTHROPIC_API_KEY=din-api-nyckel
```

## Körning

```bash
streamlit run app.py
```

Öppna sedan http://localhost:8501 i webbläsaren.

## Projektstruktur

```
samrad-analys/
├── app.py                 # Huvudapp
├── pages/                 # Streamlit-sidor
│   ├── 1_📁_Ladda_upp.py
│   ├── 2_📊_Sammanställning.py
│   ├── 3_🔍_Temaanalys.py
│   ├── 4_👥_Aktörsanalys.py
│   └── 5_✍️_Svarsförslag.py
├── extractors/            # Dokumentextraktorer
├── analysis/              # AI-analysmoduler
├── prompts/               # Promptmallar
└── utils/                 # Hjälpfunktioner
```

## Användning

1. Gå till "Ladda upp" och välj dina filer
2. Granska data i "Sammanställning"
3. Kör "Temaanalys" för att identifiera mönster
4. Använd "Aktörsanalys" för gruppering
5. Generera "Svarsförslag" baserat på teman

## Kvalitetssäkring

Alla AI-genererade texter kräver manuell granskning innan publicering.
