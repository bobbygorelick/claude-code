# PDF to Natural Speech Application

Convert PDF documents to natural-sounding audio using Google's AI services. This application extracts text from PDFs, cleans it using AI (optional), and converts it to high-quality speech using Google Cloud Text-to-Speech.

## Features

- **PDF Text Extraction**: Extract text from any PDF document, including multi-page files
- **AI-Powered Text Cleaning**: Use Google's Gemini AI to intelligently clean and format text for natural speech
- **Natural Voice Synthesis**: Convert text to speech using Google Cloud's Neural2 and WaveNet voices
- **Smart Text Chunking**: Automatically split large documents into API-safe chunks
- **Audio Combining**: Merge all audio chunks into a single MP3 file
- **Progress Tracking**: Real-time progress updates during processing
- **Error Handling**: Robust error handling with automatic retries

## Prerequisites

### 1. System Requirements

- Python 3.8 or higher
- FFmpeg (for audio processing)

### 2. Install FFmpeg

**macOS:**
```bash
brew install ffmpeg
```

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install ffmpeg
```

**Windows:**
Download from [https://ffmpeg.org/download.html](https://ffmpeg.org/download.html) and add to PATH

### 3. Google Cloud Setup

#### Google Cloud Text-to-Speech (Required)

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Enable the **Cloud Text-to-Speech API**
4. Create a service account:
   - Go to IAM & Admin > Service Accounts
   - Click "Create Service Account"
   - Grant "Cloud Text-to-Speech User" role
   - Create and download JSON key file
5. Set environment variable:
   ```bash
   export GOOGLE_APPLICATION_CREDENTIALS="/path/to/your-credentials.json"
   ```

#### Google AI Studio / Gemini API (Optional - for AI text cleaning)

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create an API key
3. Set environment variable:
   ```bash
   export GEMINI_API_KEY="your-api-key-here"
   ```

## Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd pdf-to-speech
```

### 2. Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file or export variables:

```bash
# Required: Google Cloud TTS credentials
export GOOGLE_APPLICATION_CREDENTIALS="/path/to/your-cloud-credentials.json"

# Optional: Gemini API for AI text cleaning
export GEMINI_API_KEY="your-gemini-api-key"
```

## Usage

### Basic Usage

Convert a PDF to speech with default settings:

```bash
python main.py document.pdf
```

This will create `output.mp3` in the current directory.

### Specify Output File

```bash
python main.py document.pdf --output audiobook.mp3
```

### Choose a Different Voice

List available voice presets:

```bash
python main.py --list-voices
```

Use a specific voice:

```bash
python main.py document.pdf --voice neural2_female
```

Available voice presets:
- `neural2_male` - High-quality male voice (default)
- `neural2_female` - High-quality female voice
- `wavenet_male` - Natural male voice
- `wavenet_female` - Natural female voice
- `standard_male` - Standard male voice
- `standard_female` - Standard female voice

### Disable AI Text Cleaning

If you want to skip AI-powered text cleaning:

```bash
python main.py document.pdf --no-ai
```

### Complete Example

```bash
python main.py my-book.pdf \
  --output my-audiobook.mp3 \
  --voice neural2_female \
  --temp-dir ./temp_chunks
```

## Project Structure

```
pdf-to-speech/
├── main.py                    # Main entry point
├── requirements.txt           # Python dependencies
├── README.md                  # This file
├── src/
│   ├── __init__.py           # Package initialization
│   ├── config.py             # Configuration management
│   ├── pdf_extractor.py      # PDF text extraction
│   ├── text_processor.py     # Text cleaning and chunking
│   └── speech_synthesizer.py # TTS and audio combining
├── examples/
│   └── quick_start.py        # Example usage script
└── tests/
    └── test_basic.py         # Basic tests
```

## Configuration

You can customize the application by modifying `src/config.py`:

### Voice Settings

```python
VOICE_CONFIG = {
    "language_code": "en-US",
    "voice_name": "en-US-Neural2-J",
    "speaking_rate": 0.9,  # 0.25 to 4.0
    "pitch": 0,            # -20.0 to 20.0
    "volume_gain_db": 0    # -96.0 to 16.0
}
```

### Processing Settings

```python
PROCESSING_CONFIG = {
    "use_ai_cleanup": True,
    "chunk_size": 4500,        # Characters per TTS request
    "output_format": "MP3",
    "sample_rate_hertz": 24000,
    "max_retries": 3,
    "retry_delay": 2,
}
```

## Module Usage

You can also use the modules programmatically:

```python
from src.pdf_extractor import extract_text_from_pdf
from src.text_processor import clean_text, chunk_text
from src.speech_synthesizer import synthesize_speech

# Extract text
text = extract_text_from_pdf("document.pdf")

# Clean text (with AI)
cleaned = clean_text(text, use_ai=True)

# Split into chunks
chunks = chunk_text(cleaned, chunk_size=4500)

# Generate speech for first chunk
synthesize_speech(chunks[0], "output.mp3")
```

## Cost Estimates

### Google Cloud Text-to-Speech

- **Free Tier**: 1 million characters/month (Standard voices)
- **WaveNet**: $16 per 1 million characters
- **Neural2**: $16 per 1 million characters
- **Standard**: $4 per 1 million characters

**Example**: A 200-page book (≈500,000 characters) costs approximately:
- Standard voices: $2
- WaveNet/Neural2 voices: $8

### Google AI Studio (Gemini)

- **Free Tier**: 60 requests per minute
- Sufficient for text cleaning tasks

## Troubleshooting

### "GOOGLE_APPLICATION_CREDENTIALS not set"

Make sure you've exported the environment variable:

```bash
export GOOGLE_APPLICATION_CREDENTIALS="/path/to/credentials.json"
```

### "FFmpeg not found"

Install FFmpeg for your operating system (see Prerequisites section).

### "Failed to initialize Gemini AI"

Either set the `GEMINI_API_KEY` environment variable or use `--no-ai` flag to disable AI cleaning.

### Audio quality issues

Try adjusting voice settings in `src/config.py`:
- Reduce `speaking_rate` for clearer speech
- Use Neural2 or WaveNet voices for better quality
- Increase `sample_rate_hertz` to 24000 or 48000

### Rate limit errors

The application automatically retries with exponential backoff. If issues persist:
- Reduce `parallel_chunks` in config
- Increase `retry_delay` in config

## Advanced Features

### Custom Voice Selection

To use a specific Google Cloud voice not in the presets:

```python
from src.config import Config

Config.set_voice("en-GB-Neural2-B")  # British male voice
```

### Batch Processing

Process multiple PDFs:

```python
from main import PDFToSpeechConverter

converter = PDFToSpeechConverter()
pdfs = ["doc1.pdf", "doc2.pdf", "doc3.pdf"]

for pdf in pdfs:
    output = pdf.replace(".pdf", ".mp3")
    converter.convert(pdf, output)
```

### List All Available Voices

```python
from src.speech_synthesizer import SpeechSynthesizer

synthesizer = SpeechSynthesizer()
voices = synthesizer.get_available_voices(language_code="en-US")

for voice in voices:
    print(f"{voice['name']} - {voice['gender']}")
```

## Testing

Run basic tests:

```bash
python -m pytest tests/
```

Test individual modules:

```bash
# Test PDF extraction
python src/pdf_extractor.py sample.pdf

# Test text processing
python src/text_processor.py

# Test speech synthesis
python src/speech_synthesizer.py "Hello world" test.mp3
```

## Performance Tips

1. **Use Standard voices** for large documents to reduce cost
2. **Disable AI cleaning** (`--no-ai`) if processing time is critical
3. **Adjust chunk size** in config to balance API calls and processing time
4. **Pre-clean PDFs** to remove unnecessary pages (covers, indexes, etc.)

## Security Notes

- **Never commit** API keys or credential files to version control
- Store credentials in environment variables or secure vaults
- Use `.gitignore` to exclude sensitive files
- Rotate API keys periodically

## License

This project is provided as-is for educational and personal use.

## Support

For issues, questions, or contributions, please open an issue on the repository.

## Acknowledgments

- Google Cloud Text-to-Speech API for natural voice synthesis
- Google Generative AI (Gemini) for intelligent text processing
- PyPDF2 for PDF text extraction
- pydub and FFmpeg for audio processing
