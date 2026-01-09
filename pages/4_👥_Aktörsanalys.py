"""Sida för aktörsanalys och aggregering."""

import streamlit as st
from pathlib import Path
import sys
import os

sys.path.insert(0, str(Path(__file__).parent.parent))

from analysis.aggregator import classify_all_actors, aggregate_by_actor_type, group_by_actor_type
from utils.data_model import ActorType

st.set_page_config(page_title="Aktörsanalys", page_icon="👥", layout="wide")

st.title("👥 Aktörsanalys")

st.markdown("""
Gruppera och analysera synpunkter per aktörstyp.
AI klassificerar automatiskt aktörerna och sammanfattar gemensamma synpunkter.
""")

# Kolla om data finns
if not st.session_state.get('responses'):
    st.warning("⚠️ Ingen data laddad. Gå till '📁 Ladda upp' först.")
    st.stop()

api_key = os.getenv("ANTHROPIC_API_KEY")
responses = st.session_state.responses

# Steg 1: Klassificera aktörer
st.subheader("1. Klassificera aktörer")

if not st.session_state.get('classifications'):
    st.info("Aktörerna har inte klassificerats ännu.")

    if st.button("🏷️ Klassificera aktörer", type="primary"):
        with st.spinner("Klassificerar aktörer..."):
            try:
                classifications = classify_all_actors(responses, api_key)
                st.session_state.classifications = classifications
                st.success("✅ Klassificering klar!")
                st.rerun()
            except Exception as e:
                st.error(f"❌ Fel: {str(e)}")
else:
    classifications = st.session_state.classifications

    # Visa klassificeringar
    col1, col2, col3 = st.columns(3)

    type_counts = {}
    for actor_type in ActorType:
        count = sum(1 for t in classifications.values() if t == actor_type)
        if count > 0:
            type_counts[actor_type] = count

    cols = st.columns(len(type_counts))
    for i, (actor_type, count) in enumerate(type_counts.items()):
        with cols[i]:
            st.metric(actor_type.value, count)

    # Visa detaljer
    with st.expander("📋 Visa alla klassificeringar"):
        for actor, actor_type in sorted(classifications.items()):
            st.write(f"**{actor}**: {actor_type.value}")

    # Möjlighet att korrigera
    st.markdown("---")
    st.subheader("Korrigera klassificeringar")

    actor_to_edit = st.selectbox(
        "Välj aktör att korrigera",
        options=[""] + sorted(classifications.keys()),
        format_func=lambda x: "Välj aktör..." if x == "" else f"{x} ({classifications.get(x, ActorType.OKAND).value})"
    )

    if actor_to_edit:
        new_type = st.selectbox(
            "Ny klassificering",
            options=[t for t in ActorType],
            format_func=lambda x: x.value,
            index=[t for t in ActorType].index(classifications.get(actor_to_edit, ActorType.OKAND))
        )

        if st.button("💾 Spara ändring"):
            st.session_state.classifications[actor_to_edit] = new_type
            st.success(f"✅ {actor_to_edit} ändrad till {new_type.value}")
            st.rerun()

# Steg 2: Aggregera per aktörstyp
st.markdown("---")
st.subheader("2. Aggregera synpunkter")

if st.session_state.get('classifications'):
    classifications = st.session_state.classifications

    # Välj aktörstyp att analysera
    available_types = [t for t in ActorType if any(
        classifications.get(r.actor) == t for r in responses
    )]

    selected_type = st.selectbox(
        "Välj aktörstyp att analysera",
        options=available_types,
        format_func=lambda x: f"{x.value} ({sum(1 for a, t in classifications.items() if t == x)} aktörer)"
    )

    if selected_type:
        type_actors = [a for a, t in classifications.items() if t == selected_type]
        type_responses = [r for r in responses if r.actor in type_actors]

        st.info(f"**{len(type_actors)} aktörer** med **{len(type_responses)} synpunkter**")

        if st.button("📊 Aggregera synpunkter", type="primary"):
            with st.spinner("Analyserar med AI..."):
                try:
                    summary = aggregate_by_actor_type(
                        responses,
                        selected_type,
                        classifications,
                        api_key
                    )

                    st.success("✅ Aggregering klar!")

                    # Visa resultat
                    st.markdown("---")
                    st.subheader(f"Sammanfattning: {selected_type.value}")

                    st.markdown("### Gemensamma synpunkter")
                    for view in summary.common_views:
                        st.markdown(f"- {view}")

                    if summary.divergent_views:
                        st.markdown("### Avvikande synpunkter")
                        for view in summary.divergent_views:
                            st.markdown(f"- {view}")

                    if summary.specific_proposals:
                        st.markdown("### Konkreta förslag")
                        for proposal in summary.specific_proposals:
                            st.markdown(f"- {proposal}")

                except Exception as e:
                    st.error(f"❌ Fel: {str(e)}")
else:
    st.info("👆 Klassificera aktörerna först för att kunna aggregera.")
