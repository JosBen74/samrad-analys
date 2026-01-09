"""Sida för AI-driven temaanalys."""

import streamlit as st
from pathlib import Path
import sys
import os

sys.path.insert(0, str(Path(__file__).parent.parent))

from analysis.theme_analyzer import analyze_themes, get_theme_summary
from utils.data_model import Theme

st.set_page_config(page_title="Temaanalys", page_icon="🔍", layout="wide")

st.title("🔍 Temaanalys")

st.markdown("""
Använd AI för att identifiera vanliga teman i samrådssynpunkterna.
Välj en fråga nedan och klicka på "Analysera" för att hitta mönster.
""")

# Kolla om data finns
if not st.session_state.get('responses'):
    st.warning("⚠️ Ingen data laddad. Gå till '📁 Ladda upp' först.")
    st.stop()

# Kolla API-nyckel
api_key = os.getenv("ANTHROPIC_API_KEY")
if not api_key:
    st.error("⚠️ ANTHROPIC_API_KEY saknas. Skapa en .env-fil med din API-nyckel.")
    st.stop()

responses = st.session_state.responses
unique_questions = sorted(set(r.question for r in responses))

# Välj fråga
selected_question = st.selectbox(
    "Välj fråga att analysera",
    options=[""] + unique_questions,
    format_func=lambda x: "Välj fråga..." if x == "" else (x[:80] + "..." if len(x) > 80 else x)
)

if selected_question:
    question_responses = [r for r in responses if r.question == selected_question]

    st.info(f"**{len(question_responses)} svar** att analysera för denna fråga")

    # Visa några exempel
    with st.expander("📝 Visa exempel på svar"):
        for r in question_responses[:5]:
            st.markdown(f"**{r.actor}:**")
            st.write(r.answer[:300] + "..." if len(r.answer) > 300 else r.answer)
            st.markdown("---")

    # Analysera-knapp
    if st.button("🚀 Analysera teman", type="primary"):
        with st.spinner("Analyserar synpunkter med AI... (kan ta 30-60 sekunder)"):
            try:
                themes = analyze_themes(
                    responses,
                    selected_question,
                    api_key
                )

                # Spara i session state
                if 'themes' not in st.session_state:
                    st.session_state.themes = {}
                st.session_state.themes[selected_question] = themes

                st.success("✅ Analys klar!")

            except Exception as e:
                st.error(f"❌ Fel vid analys: {str(e)}")

    # Visa resultat om det finns
    if selected_question in st.session_state.get('themes', {}):
        themes = st.session_state.themes[selected_question]

        st.markdown("---")
        st.subheader(f"Identifierade teman ({len(themes)} st)")

        for i, theme in enumerate(themes, 1):
            with st.container():
                col1, col2 = st.columns([3, 1])

                with col1:
                    st.markdown(f"### {i}. {theme.name}")
                    st.write(theme.description)

                with col2:
                    st.metric("Aktörer", theme.actor_count)

                # Exempelcitat
                if theme.example_quotes:
                    st.markdown("**Exempelcitat:**")
                    for quote in theme.example_quotes[:2]:
                        st.markdown(f"> _{quote}_")

                # Aktörer
                if theme.actors:
                    with st.expander("Visa aktörer"):
                        st.write(", ".join(theme.actors))

                st.markdown("---")

        # Export
        st.subheader("Exportera resultat")

        summary = get_theme_summary(themes)
        st.download_button(
            "📥 Ladda ner temasammanfattning",
            summary,
            f"temaanalys_{selected_question[:30]}.md",
            "text/markdown"
        )

# Visa tidigare analyser
st.sidebar.markdown("### Tidigare analyser")

if st.session_state.get('themes'):
    for q in st.session_state.themes.keys():
        theme_count = len(st.session_state.themes[q])
        st.sidebar.write(f"✅ {q[:30]}... ({theme_count} teman)")
else:
    st.sidebar.info("Inga analyser gjorda ännu")
