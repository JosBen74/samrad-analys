"""Extraktor för Excel-filer med samrådssynpunkter."""

import pandas as pd
from pathlib import Path
from typing import Optional
import streamlit as st

from utils.data_model import Response, ActorType


def extract_excel(
    file_path: Path | str,
    sheet_name: str | int = 0,
    actor_col: str = "Aktör",
    actor_type_col: Optional[str] = None,
    skip_rows: int = 0
) -> tuple[pd.DataFrame, list[str]]:
    """Extrahera data från Excel-fil.

    Args:
        file_path: Sökväg till Excel-fil
        sheet_name: Namn eller index på blad att läsa
        actor_col: Kolumnnamn för aktör
        actor_type_col: Kolumnnamn för aktörstyp (valfritt)
        skip_rows: Antal rader att hoppa över

    Returns:
        tuple: (DataFrame med data, lista med frågekolumner)
    """
    df = pd.read_excel(file_path, sheet_name=sheet_name, skiprows=skip_rows)

    # Rensa kolumnnamn
    df.columns = df.columns.str.strip()

    # Identifiera frågekolumner (allt som inte är aktör/typ/unnamed)
    question_cols = [
        col for col in df.columns
        if not col.lower().startswith('unnamed')
        and col != actor_col
        and col != actor_type_col
    ]

    return df, question_cols


def extract_samrad_excel(uploaded_file) -> tuple[pd.DataFrame, list[str], dict]:
    """Extrahera samrådsdata från uppladdad Excel-fil.

    Hanterar det specifika formatet från vattenförvaltningssamråd.

    Returns:
        tuple: (DataFrame, frågekolumner, metadata)
    """
    # Läs Excel med pandas
    df = pd.read_excel(uploaded_file, sheet_name=0)

    # Analysera strukturen
    # Första raderna kan vara rubriker - hitta var data börjar

    # Hitta aktörskolumn (oftast "Aktör" eller liknande)
    actor_col = None
    for col in df.columns:
        col_str = str(col).lower()
        if 'aktör' in col_str or 'organisation' in col_str or 'svarande' in col_str:
            actor_col = col
            break

    # Om ingen aktörskolumn hittades, anta att det är första kolumnen med namn
    if actor_col is None:
        # Kolla om kolumn 2 (index) har namn som ser ut som organisationer
        for i, col in enumerate(df.columns):
            if not str(col).lower().startswith('unnamed'):
                # Kolla om värdena ser ut som organisationsnamn
                sample_values = df[col].dropna().head(5).tolist()
                if sample_values and all(isinstance(v, str) for v in sample_values):
                    actor_col = col
                    break

    # Identifiera frågekolumner
    question_cols = []
    for col in df.columns:
        col_str = str(col)
        # Frågor börjar ofta med "Fråga", nummer, eller har "?" i sig
        if (col_str.lower().startswith('fråga') or
            col_str.startswith(('1', '2', '3', '4', '5', '6', '7', '8', '9')) or
            'utvecklingsbehov' in col_str.lower() or
            col_str.endswith('?')):
            question_cols.append(col)

    # Om inga frågekolumner hittades, ta alla utom aktör och unnamed
    if not question_cols:
        question_cols = [
            col for col in df.columns
            if not str(col).lower().startswith('unnamed')
            and col != actor_col
        ]

    metadata = {
        'total_rows': len(df),
        'total_columns': len(df.columns),
        'actor_column': actor_col,
        'question_count': len(question_cols),
        'sheet_names': pd.ExcelFile(uploaded_file).sheet_names
    }

    return df, question_cols, metadata


def dataframe_to_responses(
    df: pd.DataFrame,
    actor_col: str,
    question_cols: list[str],
    source_file: str = ""
) -> list[Response]:
    """Konvertera DataFrame till lista av Response-objekt.

    Args:
        df: DataFrame med samrådsdata
        actor_col: Kolumnnamn för aktör
        question_cols: Lista med frågekolumner
        source_file: Källfil

    Returns:
        Lista med Response-objekt
    """
    responses = []

    for _, row in df.iterrows():
        actor = str(row.get(actor_col, "Okänd")).strip()
        if not actor or actor == 'nan':
            continue

        for question in question_cols:
            answer = str(row.get(question, "")).strip()
            if answer and answer != 'nan':
                responses.append(Response(
                    actor=actor,
                    question=str(question),
                    answer=answer,
                    source_file=source_file
                ))

    return responses


def get_responses_by_question(responses: list[Response], question: str) -> list[Response]:
    """Filtrera svar efter fråga."""
    return [r for r in responses if r.question == question]


def get_unique_questions(responses: list[Response]) -> list[str]:
    """Hämta unika frågor."""
    return list(set(r.question for r in responses))


def get_unique_actors(responses: list[Response]) -> list[str]:
    """Hämta unika aktörer."""
    return list(set(r.actor for r in responses))
