"""Dokumentextraktorer för olika filformat."""

from .excel_extractor import extract_excel
from .word_extractor import extract_word
from .pdf_extractor import extract_pdf

__all__ = ["extract_excel", "extract_word", "extract_pdf"]
