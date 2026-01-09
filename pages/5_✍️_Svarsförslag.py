"""Sida för att generera svarsförslag."""

import streamlit as st
from pathlib import Path
import sys
import os

sys.path.insert(0, str(Path(__file__).parent.parent))

from analysis.response_generator import generate_response, format_response_for_export
from utils.data_model import Theme, ResponseDraft

st.set_page_config(page_title="Svarsförslag", page_icon="✍️", layout="wide")

st.title("✍️ Svarsförslag")

st.markdown("""
Generera AI-assisterade utkast till svar på aggregerade synpunkter.

⚠️ **Viktigt:** Alla svarsförslag kräver expertgranskning innan publicering.
""")

# Kolla om teman finns
if not st.session_state.get('themes'):
    st.warning("⚠️ Inga teman analyserade. Gå till '🔍 Temaanalys' först.")
    st.stop()

api_key = os.getenv("ANTHROPIC_API_KEY")
if not api_key:
    st.error("⚠️ ANTHROPIC_API_KEY saknas.")
    st.stop()

# Välj fråga och tema
all_themes = []
for question, themes in st.session_state.themes.items():
    for theme in themes:
        all_themes.append((question, theme))

if not all_themes:
    st.warning("Inga teman att besvara.")
    st.stop()

st.subheader("Välj tema att besvara")

theme_options = [f"{t.name} ({t.actor_count} aktörer)" for _, t in all_themes]
selected_idx = st.selectbox(
    "Tema",
    options=range(len(theme_options)),
    format_func=lambda i: theme_options[i]
)

if selected_idx is not None:
    question, theme = all_themes[selected_idx]

    st.markdown(f"**Fråga:** {question[:100]}...")
    st.markdown(f"**Tema:** {theme.name}")
    st.markdown(f"**Beskrivning:** {theme.description}")

    if theme.example_quotes:
        st.markdown("**Exempelcitat:**")
        for quote in theme.example_quotes[:2]:
            st.markdown(f"> _{quote}_")

    st.markdown("---")

    # Anpassa sammanfattning
    summary = st.text_area(
        "Sammanfattning att basera svaret på",
        value=theme.description + "\n\n" + "\n".join(f"- {q}" for q in theme.example_quotes[:3]),
        height=150,
        help="Redigera för att anpassa sammanfattningen innan AI genererar svar"
    )

    # Generera svar
    if st.button("✍️ Generera svarsförslag", type="primary"):
        with st.spinner("Genererar svarsförslag med AI..."):
            try:
                draft = generate_response(theme, summary, api_key)

                # Visa resultat
                st.markdown("---")
                st.subheader("Svarsförslag")

                st.warning("⚠️ **Utkast - kräver expertgranskning**")

                st.markdown("### Sammanfattning")
                st.write(draft.summary)

                st.markdown("### Hur synpunkterna beaktas")
                st.write(draft.how_addressed)

                if draft.out_of_scope:
                    st.markdown("### ⚠️ Utanför mandatet")
                    st.error("Följande frågor ligger utanför Vattenmyndighetens mandat:")
                    for item in draft.out_of_scope:
                        st.markdown(f"- {item}")

                # Export
                st.markdown("---")
                st.subheader("Exportera")

                formatted = format_response_for_export(draft)

                col1, col2 = st.columns(2)

                with col1:
                    st.download_button(
                        "📥 Ladda ner som Markdown",
                        formatted,
                        f"svarsforslag_{theme.name[:20]}.md",
                        "text/markdown"
                    )

                with col2:
                    if st.button("📋 Kopiera till urklipp"):
                        st.code(formatted, language="markdown")
                        st.info("Markera och kopiera texten ovan")

            except Exception as e:
                st.error(f"❌ Fel: {str(e)}")

# Tips
st.sidebar.markdown("### Tips")
st.sidebar.info("""
**Arbetsflöde:**
1. Gör temaanalys först
2. Välj tema att besvara
3. Justera sammanfattningen vid behov
4. Generera svarsförslag
5. Granska och redigera
6. Exportera till Word
""")

st.sidebar.markdown("### Kvalitetssäkring")
st.sidebar.warning("""
**Kontrollera alltid:**
- Att citat är korrekta
- Att mandat-frågor är rätt identifierade
- Att språket följer klarspråkskrav
- Att vattenförvaltningstermerna är korrekta
""")
