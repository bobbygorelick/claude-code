#!/usr/bin/env python3
"""
Basic tests for PDF to Speech Application
Run these tests to verify your installation
"""
import os
import sys
import unittest

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.config import Config, AVAILABLE_VOICES
from src.text_processor import TextProcessor


class TestConfiguration(unittest.TestCase):
    """Test configuration management"""

    def test_voice_config_exists(self):
        """Test that voice configuration is properly defined"""
        self.assertIn("language_code", Config.VOICE_CONFIG)
        self.assertIn("voice_name", Config.VOICE_CONFIG)
        self.assertIn("speaking_rate", Config.VOICE_CONFIG)

    def test_processing_config_exists(self):
        """Test that processing configuration is properly defined"""
        self.assertIn("chunk_size", Config.PROCESSING_CONFIG)
        self.assertIn("output_format", Config.PROCESSING_CONFIG)
        self.assertIn("max_retries", Config.PROCESSING_CONFIG)

    def test_available_voices(self):
        """Test that voice presets are defined"""
        self.assertIsInstance(AVAILABLE_VOICES, dict)
        self.assertGreater(len(AVAILABLE_VOICES), 0)
        self.assertIn("neural2_male", AVAILABLE_VOICES)

    def test_voice_config_override(self):
        """Test voice configuration override"""
        custom_config = Config.get_voice_config(speaking_rate=1.2)
        self.assertEqual(custom_config["speaking_rate"], 1.2)

    def test_processing_config_override(self):
        """Test processing configuration override"""
        custom_config = Config.get_processing_config(chunk_size=3000)
        self.assertEqual(custom_config["chunk_size"], 3000)


class TestTextProcessor(unittest.TestCase):
    """Test text processing functionality"""

    def setUp(self):
        """Set up test processor"""
        self.processor = TextProcessor(use_ai=False)  # Use basic processing for tests

    def test_basic_text_cleaning(self):
        """Test basic text cleaning"""
        messy_text = "This  has   multiple    spaces   and [1] references"
        cleaned = self.processor.clean_text_basic(messy_text)

        # Should have single spaces
        self.assertNotIn("  ", cleaned)
        # Should not have reference markers
        self.assertNotIn("[1]", cleaned)

    def test_text_chunking(self):
        """Test text chunking"""
        text = "This is a sentence. " * 500  # Create long text
        chunks = self.processor.chunk_text(text, chunk_size=1000)

        # Should create multiple chunks
        self.assertGreater(len(chunks), 1)

        # Each chunk should be within size limit (with some tolerance)
        for chunk in chunks:
            self.assertLessEqual(len(chunk), 1200)  # Allow some overhead

    def test_chunking_preserves_content(self):
        """Test that chunking doesn't lose content"""
        text = "Word " * 1000
        chunks = self.processor.chunk_text(text, chunk_size=500)

        # Combine chunks and verify word count
        combined = " ".join(chunks)
        original_words = text.split()
        combined_words = combined.split()

        # Should preserve all words
        self.assertEqual(len(original_words), len(combined_words))

    def test_sentence_splitting(self):
        """Test sentence splitting"""
        text = "First sentence. Second sentence! Third sentence?"
        sentences = self.processor._split_into_sentences(text)

        self.assertEqual(len(sentences), 3)
        self.assertTrue(sentences[0].startswith("First"))
        self.assertTrue(sentences[1].startswith("Second"))
        self.assertTrue(sentences[2].startswith("Third"))

    def test_speech_duration_estimation(self):
        """Test speech duration estimation"""
        # 150 words at 150 WPM = 1 minute = 60 seconds
        text = "word " * 150
        duration = self.processor.estimate_speech_duration(text, words_per_minute=150)

        # Should be approximately 60 seconds
        self.assertGreater(duration, 50)
        self.assertLess(duration, 70)


class TestEnvironment(unittest.TestCase):
    """Test environment setup"""

    def test_google_credentials_env_var(self):
        """Test that Google credentials environment variable is set"""
        creds = os.getenv('GOOGLE_APPLICATION_CREDENTIALS')

        if not creds:
            self.skipTest(
                "GOOGLE_APPLICATION_CREDENTIALS not set. "
                "This is required for TTS functionality."
            )

        # If set, verify file exists
        self.assertTrue(
            os.path.exists(creds),
            f"Credentials file not found: {creds}"
        )

    def test_gemini_api_key(self):
        """Test Gemini API key (optional)"""
        api_key = os.getenv('GEMINI_API_KEY')

        if not api_key:
            print("\nNote: GEMINI_API_KEY not set. AI text cleaning will be disabled.")

    def test_config_validation(self):
        """Test configuration validation"""
        is_valid, errors = Config.validate_config()

        if not is_valid:
            print("\nConfiguration validation errors:")
            for error in errors:
                print(f"  - {error}")


class TestModuleImports(unittest.TestCase):
    """Test that all modules can be imported"""

    def test_import_pdf_extractor(self):
        """Test PDF extractor import"""
        try:
            from src.pdf_extractor import PDFExtractor, extract_text_from_pdf
            self.assertTrue(True)
        except ImportError as e:
            self.fail(f"Failed to import PDF extractor: {e}")

    def test_import_text_processor(self):
        """Test text processor import"""
        try:
            from src.text_processor import TextProcessor, clean_text, chunk_text
            self.assertTrue(True)
        except ImportError as e:
            self.fail(f"Failed to import text processor: {e}")

    def test_import_speech_synthesizer(self):
        """Test speech synthesizer import"""
        try:
            from src.speech_synthesizer import SpeechSynthesizer
            self.assertTrue(True)
        except ImportError as e:
            self.fail(f"Failed to import speech synthesizer: {e}")

    def test_import_config(self):
        """Test config import"""
        try:
            from src.config import Config
            self.assertTrue(True)
        except ImportError as e:
            self.fail(f"Failed to import config: {e}")


def run_tests():
    """Run all tests"""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    # Add test classes
    suite.addTests(loader.loadTestsFromTestCase(TestConfiguration))
    suite.addTests(loader.loadTestsFromTestCase(TestTextProcessor))
    suite.addTests(loader.loadTestsFromTestCase(TestEnvironment))
    suite.addTests(loader.loadTestsFromTestCase(TestModuleImports))

    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    return result.wasSuccessful()


if __name__ == "__main__":
    print("=" * 60)
    print("PDF to Speech - Basic Tests")
    print("=" * 60)
    print()

    success = run_tests()

    print()
    print("=" * 60)
    if success:
        print("All tests passed!")
    else:
        print("Some tests failed. Please check the output above.")
    print("=" * 60)

    sys.exit(0 if success else 1)
