#!/usr/bin/env python3
"""
PDF to Natural Speech Application
Main entry point for converting PDF documents to natural-sounding audio
"""
import os
import sys
import argparse
import time
from pathlib import Path
from typing import Optional

from src.config import Config, get_voice_by_name, AVAILABLE_VOICES
from src.pdf_extractor import PDFExtractor, PDFExtractionError
from src.text_processor import TextProcessor, TextProcessingError
from src.speech_synthesizer import SpeechSynthesizer, SpeechSynthesisError


class PDFToSpeechConverter:
    """Main converter class that orchestrates the entire pipeline"""

    def __init__(self, use_ai_cleanup: bool = True, voice_name: Optional[str] = None):
        """
        Initialize the converter

        Args:
            use_ai_cleanup: Whether to use AI for text cleaning
            voice_name: Optional voice name override
        """
        self.use_ai_cleanup = use_ai_cleanup

        # Override voice if specified
        if voice_name:
            Config.set_voice(voice_name)

        self.text_processor = TextProcessor(use_ai=use_ai_cleanup)
        self.synthesizer = None  # Initialize lazily

    def convert(
        self,
        pdf_path: str,
        output_path: str = "output.mp3",
        temp_dir: str = "temp_audio_chunks"
    ) -> bool:
        """
        Convert PDF to speech audio file

        Args:
            pdf_path: Path to the PDF file
            output_path: Path for the output audio file
            temp_dir: Directory for temporary audio chunks

        Returns:
            True if successful, False otherwise
        """
        try:
            start_time = time.time()

            # Validate configuration
            self._validate_config()

            # Step 1: Extract text from PDF
            print("\n" + "=" * 60)
            print("STEP 1: Extracting text from PDF")
            print("=" * 60)
            raw_text = self._extract_text(pdf_path)

            if not raw_text.strip():
                print("Error: No text extracted from PDF")
                return False

            print(f"Extracted {len(raw_text)} characters")

            # Step 2: Clean and process text
            print("\n" + "=" * 60)
            print("STEP 2: Processing and cleaning text")
            print("=" * 60)
            cleaned_text = self._process_text(raw_text)
            print(f"Processed text: {len(cleaned_text)} characters")

            # Estimate duration
            duration = self.text_processor.estimate_speech_duration(cleaned_text)
            print(f"Estimated audio duration: {duration / 60:.1f} minutes")

            # Step 3: Chunk text for TTS
            print("\n" + "=" * 60)
            print("STEP 3: Splitting text into chunks")
            print("=" * 60)
            chunks = self._chunk_text(cleaned_text)
            print(f"Created {len(chunks)} chunks for processing")

            # Step 4: Generate speech for each chunk
            print("\n" + "=" * 60)
            print("STEP 4: Converting text to speech")
            print("=" * 60)
            audio_files = self._synthesize_chunks(chunks, temp_dir)

            # Step 5: Combine audio chunks
            print("\n" + "=" * 60)
            print("STEP 5: Combining audio files")
            print("=" * 60)
            self._combine_audio(audio_files, output_path)

            # Success!
            elapsed_time = time.time() - start_time
            self._print_success(output_path, elapsed_time)

            return True

        except (PDFExtractionError, TextProcessingError, SpeechSynthesisError) as e:
            print(f"\nError: {str(e)}")
            return False
        except KeyboardInterrupt:
            print("\n\nProcess interrupted by user")
            return False
        except Exception as e:
            print(f"\nUnexpected error: {str(e)}")
            import traceback
            traceback.print_exc()
            return False

    def _validate_config(self):
        """Validate configuration before processing"""
        is_valid, errors = Config.validate_config()

        if not is_valid:
            print("Configuration errors:")
            for error in errors:
                print(f"  - {error}")
            raise SpeechSynthesisError("Invalid configuration. Please fix the errors above.")

    def _extract_text(self, pdf_path: str) -> str:
        """Extract text from PDF with progress reporting"""
        extractor = PDFExtractor(pdf_path)

        # Print PDF info
        info = extractor.get_metadata()
        print(f"PDF: {info.get('title', 'Unknown')}")
        print(f"Pages: {info.get('pages', 0)}")
        print(f"Size: {info.get('file_size', 0) / 1024:.2f} KB")
        print()

        def progress_callback(current, total):
            percent = (current / total) * 100
            print(f"Progress: [{current}/{total}] {percent:.1f}%", end='\r')

        text = extractor.extract_all_text(progress_callback)
        print()  # New line after progress
        return text

    def _process_text(self, text: str) -> str:
        """Process and clean text"""
        if self.use_ai_cleanup:
            print("Using Gemini AI for intelligent text cleaning...")
        else:
            print("Using basic text cleaning...")

        return self.text_processor.process_text(text)

    def _chunk_text(self, text: str) -> list:
        """Split text into chunks"""
        chunk_size = Config.PROCESSING_CONFIG["chunk_size"]
        print(f"Chunk size: {chunk_size} characters")
        return self.text_processor.chunk_text(text, chunk_size)

    def _synthesize_chunks(self, chunks: list, temp_dir: str) -> list:
        """Synthesize speech for all chunks"""
        # Initialize synthesizer
        if not self.synthesizer:
            self.synthesizer = SpeechSynthesizer()

        print(f"Voice: {Config.VOICE_CONFIG['voice_name']}")
        print(f"Speaking rate: {Config.VOICE_CONFIG['speaking_rate']}")
        print()

        def progress_callback(current, total):
            percent = (current / total) * 100
            print(f"Processing: [{current}/{total}] {percent:.1f}%", end='\r')

        audio_files = self.synthesizer.synthesize_chunks(
            chunks,
            temp_dir,
            progress_callback
        )
        print()  # New line after progress
        return audio_files

    def _combine_audio(self, audio_files: list, output_path: str):
        """Combine audio chunks into final file"""
        if not self.synthesizer:
            self.synthesizer = SpeechSynthesizer()

        self.synthesizer.combine_audio_files(
            audio_files,
            output_path,
            cleanup=True
        )

    def _print_success(self, output_path: str, elapsed_time: float):
        """Print success message with statistics"""
        file_size = os.path.getsize(output_path)

        print("\n" + "=" * 60)
        print("SUCCESS!")
        print("=" * 60)
        print(f"Audio file: {output_path}")
        print(f"File size: {file_size / (1024 * 1024):.2f} MB")
        print(f"Processing time: {elapsed_time / 60:.1f} minutes")
        print("=" * 60)


def list_available_voices():
    """List all available voices"""
    print("\nAvailable voice presets:")
    print("-" * 60)
    for name, voice_id in AVAILABLE_VOICES.items():
        print(f"  {name:20} -> {voice_id}")
    print("\nUse --voice <name> to select a voice preset")
    print("Example: --voice neural2_female")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Convert PDF documents to natural-sounding speech",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic usage
  python main.py input.pdf

  # Specify output file
  python main.py input.pdf --output audiobook.mp3

  # Use different voice
  python main.py input.pdf --voice neural2_female

  # Disable AI text cleaning
  python main.py input.pdf --no-ai

  # List available voices
  python main.py --list-voices
        """
    )

    parser.add_argument(
        "pdf_file",
        nargs='?',
        help="Path to the PDF file to convert"
    )

    parser.add_argument(
        "-o", "--output",
        default="output.mp3",
        help="Output audio file path (default: output.mp3)"
    )

    parser.add_argument(
        "--voice",
        choices=list(AVAILABLE_VOICES.keys()),
        help="Voice preset to use for speech synthesis"
    )

    parser.add_argument(
        "--no-ai",
        action="store_true",
        help="Disable AI-powered text cleaning (use basic cleaning)"
    )

    parser.add_argument(
        "--temp-dir",
        default="temp_audio_chunks",
        help="Directory for temporary audio chunks (default: temp_audio_chunks)"
    )

    parser.add_argument(
        "--list-voices",
        action="store_true",
        help="List available voice presets and exit"
    )

    args = parser.parse_args()

    # Handle list voices
    if args.list_voices:
        list_available_voices()
        return 0

    # Validate input
    if not args.pdf_file:
        parser.print_help()
        return 1

    if not os.path.exists(args.pdf_file):
        print(f"Error: PDF file not found: {args.pdf_file}")
        return 1

    # Get voice name if specified
    voice_name = None
    if args.voice:
        voice_name = get_voice_by_name(args.voice)

    # Create converter and process
    converter = PDFToSpeechConverter(
        use_ai_cleanup=not args.no_ai,
        voice_name=voice_name
    )

    success = converter.convert(
        pdf_path=args.pdf_file,
        output_path=args.output,
        temp_dir=args.temp_dir
    )

    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
