"""Sida för att visa och redigera sammanställd data."""

import streamlit as st
import pandas as pd
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.data_model import Response, ActorType

st.set_page_config(page_title="Sammanställning", page_icon="📊", layout="wide")

st.title("📊 Sammanställning")

# Kolla om data finns
if not st.session_state.get('responses'):
    st.warning("⚠️ Ingen data laddad. Gå till '📁 Ladda upp' först.")
    st.stop()

responses = st.session_state.responses

# Statistik
col1, col2, col3, col4 = st.columns(4)

unique_actors = set(r.actor for r in responses)
unique_questions = set(r.question for r in responses)
unique_sources = set(r.source_file for r in responses if r.source_file)

with col1:
    st.metric("Synpunkter", len(responses))
with col2:
    st.metric("Aktörer", len(unique_actors))
with col3:
    st.metric("Frågor", len(unique_questions))
with col4:
    st.metric("Källfiler", len(unique_sources))

st.markdown("---")

# Filter
col1, col2 = st.columns(2)

with col1:
    selected_actors = st.multiselect(
        "Filtrera aktörer",
        options=sorted(unique_actors),
        default=[],
        help="Lämna tomt för att visa alla"
    )

with col2:
    selected_questions = st.multiselect(
        "Filtrera frågor",
        options=sorted(unique_questions),
        default=[],
        help="Lämna tomt för att visa alla"
    )

# Filtrera data
filtered = responses
if selected_actors:
    filtered = [r for r in filtered if r.actor in selected_actors]
if selected_questions:
    filtered = [r for r in filtered if r.question in selected_questions]

st.info(f"Visar {len(filtered)} av {len(responses)} synpunkter")

# Konvertera till DataFrame för visning
df = pd.DataFrame([
    {
        "Aktör": r.actor,
        "Fråga": r.question[:50] + "..." if len(r.question) > 50 else r.question,
        "Svar": r.answer[:100] + "..." if len(r.answer) > 100 else r.answer,
        "Källa": r.source_file
    }
    for r in filtered
])

# Visa tabell
st.dataframe(
    df,
    use_container_width=True,
    height=400,
    column_config={
        "Aktör": st.column_config.TextColumn("Aktör", width="medium"),
        "Fråga": st.column_config.TextColumn("Fråga", width="large"),
        "Svar": st.column_config.TextColumn("Svar", width="large"),
        "Källa": st.column_config.TextColumn("Källa", width="small"),
    }
)

# Detaljvy
st.markdown("---")
st.subheader("Detaljvy")

selected_actor = st.selectbox(
    "Välj aktör för detaljvy",
    options=[""] + sorted(unique_actors),
    format_func=lambda x: "Välj aktör..." if x == "" else x
)

if selected_actor:
    actor_responses = [r for r in responses if r.actor == selected_actor]

    st.markdown(f"### {selected_actor}")
    st.write(f"**Antal synpunkter:** {len(actor_responses)}")

    for r in actor_responses:
        with st.expander(f"📝 {r.question[:60]}..."):
            st.markdown(f"**Fråga:** {r.question}")
            st.markdown("**Svar:**")
            st.write(r.answer)
            if r.source_file:
                st.caption(f"Källa: {r.source_file}")

# Export
st.markdown("---")
st.subheader("Exportera")

col1, col2 = st.columns(2)

with col1:
    # Export till Excel
    export_df = pd.DataFrame([
        {
            "Aktör": r.actor,
            "Aktörstyp": r.actor_type.value if hasattr(r, 'actor_type') else "Okänd",
            "Fråga": r.question,
            "Svar": r.answer,
            "Källa": r.source_file
        }
        for r in filtered
    ])

    csv = export_df.to_csv(index=False).encode('utf-8')
    st.download_button(
        "📥 Ladda ner som CSV",
        csv,
        "samradssynpunkter.csv",
        "text/csv",
        help="Ladda ner filtrerad data som CSV"
    )

with col2:
    # Pivottabell
    if st.button("📊 Skapa pivottabell"):
        pivot_df = df.pivot_table(
            index='Aktör',
            columns='Fråga',
            values='Svar',
            aggfunc='first'
        )
        st.dataframe(pivot_df, use_container_width=True)
