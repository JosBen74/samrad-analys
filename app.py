"""Huvudapp för Samrådsanalys - AI-stöd för vattenförvaltningssamråd."""

import streamlit as st
from pathlib import Path
import os
from dotenv import load_dotenv

# Ladda miljövariabler
load_dotenv()

# Konfigurera sidan
st.set_page_config(
    page_title="Samrådsanalys",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initiera session state
if 'responses' not in st.session_state:
    st.session_state.responses = []
if 'classifications' not in st.session_state:
    st.session_state.classifications = {}
if 'themes' not in st.session_state:
    st.session_state.themes = {}
if 'uploaded_files' not in st.session_state:
    st.session_state.uploaded_files = []

# Huvudsida
st.title("💧 Samrådsanalys")
st.markdown("### AI-stöd för vattenförvaltningssamråd")

st.markdown("""
Välkommen till Samrådsanalys - ett verktyg för att:

1. **📁 Ladda upp** samrådssynpunkter (Excel, Word, PDF)
2. **📊 Sammanställa** alla synpunkter i en överskådlig tabell
3. **🔍 Analysera teman** - identifiera vanliga synpunkter automatiskt
4. **👥 Aktörsanalys** - gruppera och sammanfatta per aktörstyp
5. **✍️ Svarsförslag** - generera utkast till svar

---

**Kom igång:** Använd menyn till vänster för att navigera mellan sidorna.
""")

# Visa status
st.sidebar.markdown("### Status")

if st.session_state.responses:
    unique_actors = set(r.actor for r in st.session_state.responses)
    unique_questions = set(r.question for r in st.session_state.responses)

    st.sidebar.success(f"""
    ✅ **Data laddad**
    - {len(st.session_state.responses)} synpunkter
    - {len(unique_actors)} aktörer
    - {len(unique_questions)} frågor
    """)
else:
    st.sidebar.info("📁 Ingen data laddad ännu. Gå till 'Ladda upp' för att börja.")

# API-nyckel status
api_key = os.getenv("ANTHROPIC_API_KEY")
if api_key:
    st.sidebar.success("🔑 API-nyckel konfigurerad")
else:
    st.sidebar.warning("⚠️ ANTHROPIC_API_KEY saknas i .env")

# Footer
st.sidebar.markdown("---")
st.sidebar.markdown("""
<small>
Utvecklat för Länsstyrelsen<br>
Vattenförvaltningssamråd 2026-2027
</small>
""", unsafe_allow_html=True)
