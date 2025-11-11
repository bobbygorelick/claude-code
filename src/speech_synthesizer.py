"""
Speech Synthesis Module
Handles text-to-speech conversion using Google Cloud TTS API
"""
import os
import time
from typing import List, Optional, Callable
from pathlib import Path
from src.config import Config


class SpeechSynthesisError(Exception):
    """Custom exception for speech synthesis errors"""
    pass


class SpeechSynthesizer:
    """Handles text-to-speech conversion and audio file management"""

    def __init__(self, voice_config: Optional[dict] = None):
        """
        Initialize SpeechSynthesizer

        Args:
            voice_config: Optional voice configuration override

        Raises:
            SpeechSynthesisError: If TTS client initialization fails
        """
        self.client = None
        self.voice_config = voice_config or Config.VOICE_CONFIG
        self._initialize_tts_client()

    def _initialize_tts_client(self):
        """Initialize Google Cloud TTS client"""
        try:
            from google.cloud import texttospeech

            if not Config.GOOGLE_CLOUD_CREDENTIALS:
                raise SpeechSynthesisError(
                    "GOOGLE_APPLICATION_CREDENTIALS environment variable not set"
                )

            if not os.path.exists(Config.GOOGLE_CLOUD_CREDENTIALS):
                raise SpeechSynthesisError(
                    f"Credentials file not found: {Config.GOOGLE_CLOUD_CREDENTIALS}"
                )

            self.client = texttospeech.TextToSpeechClient()
            self.texttospeech = texttospeech  # Store module reference
            print("Google Cloud TTS client initialized successfully")

        except ImportError:
            raise SpeechSynthesisError(
                "google-cloud-texttospeech not installed. "
                "Run: pip install google-cloud-texttospeech"
            )
        except Exception as e:
            raise SpeechSynthesisError(f"Failed to initialize TTS client: {str(e)}")

    def synthesize_text(
        self,
        text: str,
        output_file: str,
        retry_count: int = 0
    ) -> bool:
        """
        Convert text to speech and save as audio file

        Args:
            text: Text to convert to speech
            output_file: Path to save the audio file
            retry_count: Current retry attempt

        Returns:
            True if successful, False otherwise

        Raises:
            SpeechSynthesisError: If synthesis fails after all retries
        """
        if not self.client:
            raise SpeechSynthesisError("TTS client not initialized")

        max_retries = Config.PROCESSING_CONFIG["max_retries"]
        retry_delay = Config.PROCESSING_CONFIG["retry_delay"]

        try:
            # Prepare synthesis input
            synthesis_input = self.texttospeech.SynthesisInput(text=text)

            # Configure voice parameters
            voice = self.texttospeech.VoiceSelectionParams(
                language_code=self.voice_config["language_code"],
                name=self.voice_config["voice_name"]
            )

            # Configure audio output
            audio_config = self.texttospeech.AudioConfig(
                audio_encoding=self.texttospeech.AudioEncoding.MP3,
                speaking_rate=self.voice_config["speaking_rate"],
                pitch=self.voice_config["pitch"],
                volume_gain_db=self.voice_config["volume_gain_db"],
                sample_rate_hertz=Config.PROCESSING_CONFIG["sample_rate_hertz"]
            )

            # Perform synthesis
            response = self.client.synthesize_speech(
                input=synthesis_input,
                voice=voice,
                audio_config=audio_config
            )

            # Save audio file
            with open(output_file, "wb") as out:
                out.write(response.audio_content)

            return True

        except Exception as e:
            if retry_count < max_retries:
                wait_time = retry_delay * (2 ** retry_count)  # Exponential backoff
                print(f"Synthesis failed, retrying in {wait_time}s... (attempt {retry_count + 1}/{max_retries})")
                time.sleep(wait_time)
                return self.synthesize_text(text, output_file, retry_count + 1)
            else:
                raise SpeechSynthesisError(f"Failed to synthesize speech after {max_retries} retries: {str(e)}")

    def synthesize_chunks(
        self,
        text_chunks: List[str],
        output_dir: str,
        progress_callback: Optional[Callable[[int, int], None]] = None
    ) -> List[str]:
        """
        Convert multiple text chunks to speech files

        Args:
            text_chunks: List of text chunks to convert
            output_dir: Directory to save audio chunks
            progress_callback: Optional callback(current, total)

        Returns:
            List of paths to generated audio files

        Raises:
            SpeechSynthesisError: If synthesis fails
        """
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)

        audio_files = []
        total_chunks = len(text_chunks)

        for i, chunk in enumerate(text_chunks):
            chunk_file = os.path.join(output_dir, f"chunk_{i:04d}.mp3")

            try:
                self.synthesize_text(chunk, chunk_file)
                audio_files.append(chunk_file)

                if progress_callback:
                    progress_callback(i + 1, total_chunks)

            except SpeechSynthesisError as e:
                print(f"Error processing chunk {i + 1}: {str(e)}")
                raise

        return audio_files

    def combine_audio_files(
        self,
        audio_files: List[str],
        output_file: str,
        cleanup: bool = True
    ):
        """
        Combine multiple audio files into one

        Args:
            audio_files: List of audio file paths to combine
            output_file: Path for the combined audio file
            cleanup: Whether to delete chunk files after combining

        Raises:
            SpeechSynthesisError: If combining fails
        """
        try:
            from pydub import AudioSegment

            print(f"Combining {len(audio_files)} audio files...")

            # Load first audio file
            combined = AudioSegment.from_mp3(audio_files[0])

            # Add remaining files
            for audio_file in audio_files[1:]:
                audio = AudioSegment.from_mp3(audio_file)
                combined += audio

            # Export combined audio
            combined.export(output_file, format="mp3")
            print(f"Combined audio saved to: {output_file}")

            # Cleanup chunk files if requested
            if cleanup:
                self.cleanup_chunks(audio_files)

        except ImportError:
            raise SpeechSynthesisError(
                "pydub not installed. Run: pip install pydub\n"
                "Also ensure FFmpeg is installed on your system."
            )
        except Exception as e:
            raise SpeechSynthesisError(f"Failed to combine audio files: {str(e)}")

    def cleanup_chunks(self, audio_files: List[str]):
        """
        Delete temporary audio chunk files

        Args:
            audio_files: List of audio file paths to delete
        """
        for audio_file in audio_files:
            try:
                if os.path.exists(audio_file):
                    os.remove(audio_file)
            except Exception as e:
                print(f"Warning: Could not delete {audio_file}: {str(e)}")

        # Try to remove the chunks directory if empty
        try:
            if audio_files:
                chunk_dir = os.path.dirname(audio_files[0])
                if os.path.exists(chunk_dir) and not os.listdir(chunk_dir):
                    os.rmdir(chunk_dir)
        except Exception:
            pass

    def get_available_voices(self, language_code: Optional[str] = None) -> List[dict]:
        """
        Get list of available voices from Google Cloud TTS

        Args:
            language_code: Optional language filter (e.g., "en-US")

        Returns:
            List of available voices with their properties
        """
        if not self.client:
            raise SpeechSynthesisError("TTS client not initialized")

        try:
            voices = self.client.list_voices()
            available_voices = []

            for voice in voices.voices:
                if language_code and not any(lang.startswith(language_code) for lang in voice.language_codes):
                    continue

                voice_info = {
                    "name": voice.name,
                    "language_codes": voice.language_codes,
                    "gender": self.texttospeech.SsmlVoiceGender(voice.ssml_gender).name,
                    "natural_sample_rate": voice.natural_sample_rate_hertz
                }
                available_voices.append(voice_info)

            return available_voices

        except Exception as e:
            raise SpeechSynthesisError(f"Failed to list voices: {str(e)}")


# Convenience functions
def synthesize_speech(
    text: str,
    output_file: str,
    voice_config: Optional[dict] = None
) -> bool:
    """
    Convert text to speech and save as audio file

    Args:
        text: Text to convert
        output_file: Output audio file path
        voice_config: Optional voice configuration

    Returns:
        True if successful
    """
    synthesizer = SpeechSynthesizer(voice_config)
    return synthesizer.synthesize_text(text, output_file)


def combine_audio_chunks(
    audio_files: List[str],
    output_file: str,
    cleanup: bool = True
):
    """
    Combine multiple audio files into one

    Args:
        audio_files: List of audio files to combine
        output_file: Output file path
        cleanup: Whether to delete chunks after combining
    """
    synthesizer = SpeechSynthesizer()
    synthesizer.combine_audio_files(audio_files, output_file, cleanup)


# Example usage
if __name__ == "__main__":
    import sys

    if len(sys.argv) < 3:
        print("Usage: python speech_synthesizer.py <text> <output_file>")
        print("Example: python speech_synthesizer.py 'Hello world' output.mp3")
        sys.exit(1)

    text_to_speak = sys.argv[1]
    output_path = sys.argv[2]

    try:
        print(f"Converting text to speech...")
        print(f"Text: {text_to_speak[:100]}...")
        print(f"Output: {output_path}")

        success = synthesize_speech(text_to_speak, output_path)

        if success:
            print(f"\nSuccess! Audio saved to: {output_path}")
            file_size = os.path.getsize(output_path)
            print(f"File size: {file_size / 1024:.2f} KB")
        else:
            print("\nFailed to generate audio")
            sys.exit(1)

    except SpeechSynthesisError as e:
        print(f"Error: {str(e)}")
        sys.exit(1)
