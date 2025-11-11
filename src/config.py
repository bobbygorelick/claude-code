"""
Configuration management for PDF to Speech Application
"""
import os
from typing import Dict, Any


class Config:
    """Central configuration for the PDF to Speech application"""

    # API Configuration
    GOOGLE_CLOUD_CREDENTIALS = os.getenv('GOOGLE_APPLICATION_CREDENTIALS', '')
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')

    # Voice Configuration
    VOICE_CONFIG = {
        "language_code": "en-US",
        "voice_name": "en-US-Neural2-J",  # Natural male voice
        # Alternative natural voices:
        # "en-US-Neural2-C" (female, very natural)
        # "en-US-Wavenet-D" (male)
        # "en-US-Wavenet-F" (female)
        "speaking_rate": 0.9,  # Slightly slower for naturalness
        "pitch": 0,  # Default pitch
        "volume_gain_db": 0  # Default volume
    }

    # Processing Configuration
    PROCESSING_CONFIG = {
        "use_ai_cleanup": True,  # Use Gemini for text cleaning
        "chunk_size": 4500,  # Characters per TTS request (Cloud TTS limit is ~5000)
        "output_format": "MP3",
        "sample_rate_hertz": 24000,  # High quality audio
        "max_retries": 3,  # Number of retries for API calls
        "retry_delay": 2,  # Initial delay in seconds for exponential backoff
        "parallel_chunks": 3,  # Number of chunks to process in parallel
    }

    # Text Cleaning Configuration
    CLEANUP_PROMPT_TEMPLATE = """
Clean this PDF-extracted text for text-to-speech conversion:

Instructions:
1. Remove headers, footers, and page numbers
2. Fix broken sentences across page breaks
3. Remove reference markers like [1], [2], (Fig. 1), etc.
4. Expand common abbreviations to their full form
5. Add appropriate punctuation for natural speech flow
6. Remove hyphenation at line breaks
7. Keep the main content intact and accurate
8. Preserve paragraph structure
9. Remove excessive whitespace

Text to clean:
{raw_text}

Return ONLY the cleaned text, ready for speech synthesis. Do not add any commentary or explanations.
"""

    # File paths
    TEMP_DIR = "temp_audio_chunks"
    OUTPUT_DIR = "output"

    @classmethod
    def get_voice_config(cls, **overrides) -> Dict[str, Any]:
        """Get voice configuration with optional overrides"""
        config = cls.VOICE_CONFIG.copy()
        config.update(overrides)
        return config

    @classmethod
    def get_processing_config(cls, **overrides) -> Dict[str, Any]:
        """Get processing configuration with optional overrides"""
        config = cls.PROCESSING_CONFIG.copy()
        config.update(overrides)
        return config

    @classmethod
    def validate_config(cls) -> tuple[bool, list[str]]:
        """
        Validate configuration settings
        Returns: (is_valid, list_of_errors)
        """
        errors = []

        # Check if using AI cleanup
        if cls.PROCESSING_CONFIG["use_ai_cleanup"]:
            if not cls.GEMINI_API_KEY:
                errors.append(
                    "GEMINI_API_KEY environment variable not set. "
                    "Either set it or disable AI cleanup in config."
                )

        # Check Google Cloud credentials
        if not cls.GOOGLE_CLOUD_CREDENTIALS:
            errors.append(
                "GOOGLE_APPLICATION_CREDENTIALS environment variable not set. "
                "This is required for Google Cloud Text-to-Speech API."
            )
        elif not os.path.exists(cls.GOOGLE_CLOUD_CREDENTIALS):
            errors.append(
                f"Credentials file not found at: {cls.GOOGLE_CLOUD_CREDENTIALS}"
            )

        return (len(errors) == 0, errors)

    @classmethod
    def set_voice(cls, voice_name: str):
        """Set the voice to use for speech synthesis"""
        cls.VOICE_CONFIG["voice_name"] = voice_name

    @classmethod
    def set_ai_cleanup(cls, enabled: bool):
        """Enable or disable AI-powered text cleanup"""
        cls.PROCESSING_CONFIG["use_ai_cleanup"] = enabled


# Available voice options
AVAILABLE_VOICES = {
    "neural2_male": "en-US-Neural2-J",
    "neural2_female": "en-US-Neural2-C",
    "wavenet_male": "en-US-Wavenet-D",
    "wavenet_female": "en-US-Wavenet-F",
    "standard_male": "en-US-Standard-B",
    "standard_female": "en-US-Standard-C",
}


def get_voice_by_name(name: str) -> str:
    """Get voice ID by friendly name"""
    return AVAILABLE_VOICES.get(name, AVAILABLE_VOICES["neural2_male"])
