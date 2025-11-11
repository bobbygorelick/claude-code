"""
PDF to Natural Speech Application
A Python application for converting PDF documents to natural-sounding audio
"""

__version__ = "1.0.0"
__author__ = "PDF to Speech Team"

from src.pdf_extractor import PDFExtractor, extract_text_from_pdf
from src.text_processor import TextProcessor, clean_text, chunk_text
from src.speech_synthesizer import SpeechSynthesizer, synthesize_speech
from src.config import Config

__all__ = [
    "PDFExtractor",
    "extract_text_from_pdf",
    "TextProcessor",
    "clean_text",
    "chunk_text",
    "SpeechSynthesizer",
    "synthesize_speech",
    "Config",
]
