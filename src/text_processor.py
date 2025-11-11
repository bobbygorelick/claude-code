"""
Text Processing Module
Handles text cleanup and chunking for speech synthesis
"""
import re
from typing import List, Optional
from src.config import Config


class TextProcessingError(Exception):
    """Custom exception for text processing errors"""
    pass


class TextProcessor:
    """Handles text cleaning and preparation for speech synthesis"""

    def __init__(self, use_ai: bool = True):
        """
        Initialize TextProcessor

        Args:
            use_ai: Whether to use Gemini AI for text cleaning
        """
        self.use_ai = use_ai
        self.gemini_model = None

        if self.use_ai:
            self._initialize_gemini()

    def _initialize_gemini(self):
        """Initialize Gemini AI model"""
        try:
            import google.generativeai as genai

            if not Config.GEMINI_API_KEY:
                print("Warning: GEMINI_API_KEY not set. Falling back to basic text cleaning.")
                self.use_ai = False
                return

            genai.configure(api_key=Config.GEMINI_API_KEY)
            self.gemini_model = genai.GenerativeModel('gemini-pro')
            print("Gemini AI initialized successfully")

        except ImportError:
            print("Warning: google-generativeai not installed. Falling back to basic text cleaning.")
            self.use_ai = False
        except Exception as e:
            print(f"Warning: Failed to initialize Gemini AI: {str(e)}")
            print("Falling back to basic text cleaning.")
            self.use_ai = False

    def clean_text_with_ai(self, text: str) -> str:
        """
        Clean text using Gemini AI

        Args:
            text: Raw text to clean

        Returns:
            Cleaned text ready for speech synthesis

        Raises:
            TextProcessingError: If AI cleaning fails
        """
        if not self.use_ai or not self.gemini_model:
            return self.clean_text_basic(text)

        try:
            # For very long text, process in chunks
            max_chunk_size = 30000  # Characters per AI request
            if len(text) > max_chunk_size:
                print(f"Text too long ({len(text)} chars). Processing in chunks...")
                chunks = self._split_for_ai_processing(text, max_chunk_size)
                cleaned_chunks = []

                for i, chunk in enumerate(chunks):
                    print(f"Cleaning chunk {i + 1}/{len(chunks)}...")
                    cleaned = self._clean_chunk_with_ai(chunk)
                    cleaned_chunks.append(cleaned)

                return "\n\n".join(cleaned_chunks)
            else:
                return self._clean_chunk_with_ai(text)

        except Exception as e:
            print(f"AI cleaning failed: {str(e)}. Falling back to basic cleaning.")
            return self.clean_text_basic(text)

    def _clean_chunk_with_ai(self, text: str) -> str:
        """Clean a single chunk of text with AI"""
        prompt = Config.CLEANUP_PROMPT_TEMPLATE.format(raw_text=text)
        response = self.gemini_model.generate_content(prompt)
        return response.text.strip()

    def _split_for_ai_processing(self, text: str, max_size: int) -> List[str]:
        """Split text into chunks for AI processing"""
        # Split by paragraphs first
        paragraphs = text.split('\n\n')
        chunks = []
        current_chunk = []
        current_size = 0

        for para in paragraphs:
            para_size = len(para)

            if current_size + para_size > max_size and current_chunk:
                # Save current chunk and start new one
                chunks.append('\n\n'.join(current_chunk))
                current_chunk = [para]
                current_size = para_size
            else:
                current_chunk.append(para)
                current_size += para_size

        if current_chunk:
            chunks.append('\n\n'.join(current_chunk))

        return chunks

    def clean_text_basic(self, text: str) -> str:
        """
        Clean text using basic string processing

        Args:
            text: Raw text to clean

        Returns:
            Cleaned text
        """
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)

        # Remove common PDF artifacts
        text = re.sub(r'\n+', '\n', text)  # Multiple newlines to single
        text = re.sub(r'- \n', '', text)   # Remove hyphenation at line breaks

        # Remove page numbers (common patterns)
        text = re.sub(r'\n\d+\n', '\n', text)
        text = re.sub(r'\nPage \d+\n', '\n', text, flags=re.IGNORECASE)

        # Remove reference markers
        text = re.sub(r'\[\d+\]', '', text)
        text = re.sub(r'\(\d+\)', '', text)

        # Remove figure/table references
        text = re.sub(r'\(Fig\.\s*\d+\)', '', text, flags=re.IGNORECASE)
        text = re.sub(r'\(Table\s*\d+\)', '', text, flags=re.IGNORECASE)

        # Fix common punctuation issues
        text = re.sub(r'\s+([.,!?;:])', r'\1', text)  # Remove space before punctuation
        text = re.sub(r'([.,!?;:])\s*([.,!?;:])', r'\1', text)  # Remove duplicate punctuation

        # Normalize spaces
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()

        # Ensure proper sentence spacing
        text = re.sub(r'([.!?])\s+', r'\1 ', text)

        return text

    def chunk_text(self, text: str, chunk_size: Optional[int] = None) -> List[str]:
        """
        Split text into chunks suitable for TTS API

        Args:
            text: Text to chunk
            chunk_size: Maximum characters per chunk (default from config)

        Returns:
            List of text chunks
        """
        if chunk_size is None:
            chunk_size = Config.PROCESSING_CONFIG["chunk_size"]

        # Split by paragraphs first
        paragraphs = text.split('\n\n')
        chunks = []
        current_chunk = []
        current_size = 0

        for para in paragraphs:
            para_size = len(para)

            # If single paragraph is too large, split by sentences
            if para_size > chunk_size:
                # Save current chunk if any
                if current_chunk:
                    chunks.append('\n\n'.join(current_chunk))
                    current_chunk = []
                    current_size = 0

                # Split large paragraph by sentences
                sentences = self._split_into_sentences(para)
                for sentence in sentences:
                    if current_size + len(sentence) > chunk_size and current_chunk:
                        chunks.append(' '.join(current_chunk))
                        current_chunk = [sentence]
                        current_size = len(sentence)
                    else:
                        current_chunk.append(sentence)
                        current_size += len(sentence)

                if current_chunk:
                    chunks.append(' '.join(current_chunk))
                    current_chunk = []
                    current_size = 0

            elif current_size + para_size > chunk_size:
                # Save current chunk and start new one
                if current_chunk:
                    chunks.append('\n\n'.join(current_chunk))
                current_chunk = [para]
                current_size = para_size
            else:
                current_chunk.append(para)
                current_size += para_size + 2  # +2 for \n\n

        # Add remaining text
        if current_chunk:
            chunks.append('\n\n'.join(current_chunk))

        return chunks

    def _split_into_sentences(self, text: str) -> List[str]:
        """Split text into sentences"""
        # Simple sentence splitting
        # This handles most common cases
        sentences = re.split(r'(?<=[.!?])\s+', text)
        return [s.strip() for s in sentences if s.strip()]

    def estimate_speech_duration(self, text: str, words_per_minute: int = 150) -> float:
        """
        Estimate how long it will take to speak the text

        Args:
            text: Text to estimate
            words_per_minute: Average speaking rate

        Returns:
            Estimated duration in seconds
        """
        word_count = len(text.split())
        minutes = word_count / words_per_minute
        return minutes * 60

    def process_text(self, text: str) -> str:
        """
        Main text processing pipeline

        Args:
            text: Raw text from PDF

        Returns:
            Cleaned text ready for TTS
        """
        if self.use_ai:
            return self.clean_text_with_ai(text)
        else:
            return self.clean_text_basic(text)


# Convenience functions
def clean_text(text: str, use_ai: bool = True) -> str:
    """
    Clean text for speech synthesis

    Args:
        text: Raw text to clean
        use_ai: Whether to use AI cleaning

    Returns:
        Cleaned text
    """
    processor = TextProcessor(use_ai=use_ai)
    return processor.process_text(text)


def chunk_text(text: str, chunk_size: Optional[int] = None) -> List[str]:
    """
    Split text into chunks for TTS

    Args:
        text: Text to chunk
        chunk_size: Maximum characters per chunk

    Returns:
        List of text chunks
    """
    processor = TextProcessor(use_ai=False)
    return processor.chunk_text(text, chunk_size)


# Example usage
if __name__ == "__main__":
    sample_text = """
    This is a sample text with [1] reference markers and
    Fig. 1 references that should be removed. It also has
    multiple     spaces    and formatting issues.

    Page 123

    This is another paragraph that continues the text.
    """

    print("Original text:")
    print("-" * 50)
    print(sample_text)

    print("\n\nCleaned text (basic):")
    print("-" * 50)
    processor = TextProcessor(use_ai=False)
    cleaned = processor.clean_text_basic(sample_text)
    print(cleaned)

    print("\n\nChunked text:")
    print("-" * 50)
    chunks = processor.chunk_text(cleaned, chunk_size=100)
    for i, chunk in enumerate(chunks):
        print(f"\nChunk {i + 1}:")
        print(chunk)
