"""Sida för att ladda upp samrådssynpunkter."""

import streamlit as st
import pandas as pd
from pathlib import Path
import os
import sys

# Lägg till projektrot i path
sys.path.insert(0, str(Path(__file__).parent.parent))

from extractors.excel_extractor import extract_samrad_excel, dataframe_to_responses
from extractors.word_extractor import extract_word_from_bytes, parse_structured_response
from extractors.pdf_extractor import extract_pdf_from_bytes, parse_pdf_to_responses
from utils.data_model import Response

st.set_page_config(page_title="Ladda upp", page_icon="📁", layout="wide")

st.title("📁 Ladda upp samrådssynpunkter")

st.markdown("""
Ladda upp filer med samrådssynpunkter. Stödda format:
- **Excel** (.xlsx, .xls) - strukturerade svar i tabellformat
- **Word** (.docx) - fristående yttranden
- **PDF** (.pdf) - scannade eller digitala dokument
""")

# Filuppladdning
uploaded_files = st.file_uploader(
    "Välj filer att ladda upp",
    type=['xlsx', 'xls', 'docx', 'pdf'],
    accept_multiple_files=True,
    help="Du kan välja flera filer samtidigt"
)

if uploaded_files:
    st.markdown("---")
    st.subheader("Uppladdade filer")

    all_responses = []
    progress_bar = st.progress(0)

    for i, file in enumerate(uploaded_files):
        file_ext = Path(file.name).suffix.lower()

        with st.expander(f"📄 {file.name}", expanded=True):
            try:
                if file_ext in ['.xlsx', '.xls']:
                    # Excel-fil
                    st.info("Bearbetar Excel-fil...")
                    df, question_cols, metadata = extract_samrad_excel(file)

                    st.success(f"""
                    ✅ Extraherad!
                    - {metadata['total_rows']} rader
                    - {metadata['question_count']} frågekolumner
                    - Aktörskolumn: {metadata['actor_column']}
                    """)

                    # Visa förhandsvisning
                    st.dataframe(df.head(5), use_container_width=True)

                    # Konvertera till Response-objekt
                    if metadata['actor_column']:
                        responses = dataframe_to_responses(
                            df,
                            metadata['actor_column'],
                            question_cols,
                            file.name
                        )
                        all_responses.extend(responses)
                        st.success(f"📊 {len(responses)} synpunkter extraherade")

                elif file_ext == '.docx':
                    # Word-fil
                    st.info("Bearbetar Word-dokument...")
                    text = extract_word_from_bytes(file.read(), file.name)

                    # Visa förhandsvisning
                    st.text_area("Extraherad text (förhandsvisning)", text[:1000] + "...", height=150)

                    # Parsa till Response-objekt
                    responses = parse_structured_response(text)
                    for r in responses:
                        r.source_file = file.name
                    all_responses.extend(responses)
                    st.success(f"📝 {len(responses)} synpunkter identifierade")

                elif file_ext == '.pdf':
                    # PDF-fil
                    api_key = os.getenv("ANTHROPIC_API_KEY")
                    if not api_key:
                        st.error("⚠️ ANTHROPIC_API_KEY krävs för PDF-extraktion")
                        continue

                    st.info("Bearbetar PDF med AI... (kan ta en stund)")
                    file.seek(0)
                    text = extract_pdf_from_bytes(file, file.name, api_key)

                    # Visa förhandsvisning
                    st.text_area("Extraherad text (förhandsvisning)", text[:1000] + "...", height=150)

                    # Parsa till Response-objekt
                    responses = parse_pdf_to_responses(text, file.name)
                    all_responses.extend(responses)
                    st.success(f"📄 {len(responses)} synpunkter identifierade")

            except Exception as e:
                st.error(f"❌ Fel vid bearbetning: {str(e)}")

        progress_bar.progress((i + 1) / len(uploaded_files))

    # Spara i session state
    if all_responses:
        # Lägg till nya svar till befintliga
        existing = st.session_state.get('responses', [])
        st.session_state.responses = existing + all_responses
        st.session_state.uploaded_files.extend([f.name for f in uploaded_files])

        st.markdown("---")
        st.success(f"""
        ### ✅ Uppladdning klar!

        **Totalt inlästa synpunkter:** {len(st.session_state.responses)}

        Gå till nästa steg: **📊 Sammanställning** →
        """)

# Visa nuvarande status
if st.session_state.responses:
    st.sidebar.markdown("### Laddad data")
    st.sidebar.write(f"📊 {len(st.session_state.responses)} synpunkter")
    st.sidebar.write(f"👥 {len(set(r.actor for r in st.session_state.responses))} aktörer")

    if st.sidebar.button("🗑️ Rensa all data"):
        st.session_state.responses = []
        st.session_state.classifications = {}
        st.session_state.themes = {}
        st.session_state.uploaded_files = []
        st.rerun()
