# Setup Guide - PDF to Natural Speech Application

This guide will walk you through setting up the PDF to Speech application from scratch.

## Step-by-Step Setup

### 1. Install Python

Make sure you have Python 3.8 or higher installed:

```bash
python3 --version
```

If not installed, download from [python.org](https://www.python.org/downloads/)

### 2. Install FFmpeg

FFmpeg is required for audio processing.

#### macOS
```bash
brew install ffmpeg
```

#### Ubuntu/Debian
```bash
sudo apt-get update
sudo apt-get install ffmpeg
```

#### Windows
1. Download FFmpeg from [https://ffmpeg.org/download.html](https://ffmpeg.org/download.html)
2. Extract to a folder (e.g., `C:\ffmpeg`)
3. Add to PATH:
   - Right-click "This PC" → Properties → Advanced system settings
   - Click "Environment Variables"
   - Under "System variables", find "Path" and click "Edit"
   - Click "New" and add `C:\ffmpeg\bin`
   - Click OK on all dialogs

Verify installation:
```bash
ffmpeg -version
```

### 3. Set Up Google Cloud Text-to-Speech

#### Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Sign in with your Google account
3. Click "Select a project" → "New Project"
4. Enter project name (e.g., "pdf-to-speech")
5. Click "Create"

#### Enable Cloud Text-to-Speech API

1. In the Google Cloud Console, select your project
2. Go to "APIs & Services" → "Library"
3. Search for "Cloud Text-to-Speech API"
4. Click on it and press "Enable"
5. Wait for it to be enabled (may take a minute)

#### Create Service Account and Download Credentials

1. Go to "IAM & Admin" → "Service Accounts"
2. Click "Create Service Account"
3. Enter details:
   - Name: `pdf-to-speech-service`
   - Description: "Service account for PDF to Speech application"
4. Click "Create and Continue"
5. Grant role: Select "Cloud Text-to-Speech User"
6. Click "Continue" then "Done"
7. Click on the newly created service account
8. Go to "Keys" tab
9. Click "Add Key" → "Create new key"
10. Select "JSON" and click "Create"
11. Save the downloaded JSON file to a secure location (e.g., `~/credentials/tts-credentials.json`)

⚠️ **Important**: Keep this file secure and never commit it to version control!

#### Set Environment Variable

**macOS/Linux:**
```bash
export GOOGLE_APPLICATION_CREDENTIALS="$HOME/credentials/tts-credentials.json"
```

To make it permanent, add to your shell profile:
```bash
echo 'export GOOGLE_APPLICATION_CREDENTIALS="$HOME/credentials/tts-credentials.json"' >> ~/.bashrc
source ~/.bashrc
```

**Windows (Command Prompt):**
```cmd
setx GOOGLE_APPLICATION_CREDENTIALS "C:\credentials\tts-credentials.json"
```

**Windows (PowerShell):**
```powershell
[System.Environment]::SetEnvironmentVariable('GOOGLE_APPLICATION_CREDENTIALS', 'C:\credentials\tts-credentials.json', 'User')
```

### 4. Set Up Google AI Studio (Optional - for AI Text Cleaning)

If you want to use AI-powered text cleaning:

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy the API key

Set the environment variable:

**macOS/Linux:**
```bash
export GEMINI_API_KEY="your-api-key-here"
```

To make it permanent:
```bash
echo 'export GEMINI_API_KEY="your-api-key-here"' >> ~/.bashrc
source ~/.bashrc
```

**Windows (Command Prompt):**
```cmd
setx GEMINI_API_KEY "your-api-key-here"
```

### 5. Install the Application

#### Clone Repository
```bash
git clone <repository-url>
cd pdf-to-speech
```

#### Create Virtual Environment
```bash
python3 -m venv venv
```

#### Activate Virtual Environment

**macOS/Linux:**
```bash
source venv/bin/activate
```

**Windows:**
```cmd
venv\Scripts\activate
```

#### Install Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 6. Verify Installation

Run the environment check:

```bash
python examples/quick_start.py
```

Select option "0" to just check the environment. You should see:
```
✓ Google Cloud credentials configured
✓ Gemini API key configured (or warning if not set)
✓ FFmpeg is installed
All checks passed! Ready to convert PDFs to speech.
```

### 7. Test with a Sample PDF

Create a simple test:

```bash
# Test basic functionality (replace with your PDF)
python main.py your-document.pdf

# If successful, you should see output.mp3 created
```

## Troubleshooting

### "Command not found: python3"

Try `python` instead of `python3`:
```bash
python --version
```

### "ModuleNotFoundError"

Make sure you activated the virtual environment:
```bash
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate      # Windows
```

Then reinstall:
```bash
pip install -r requirements.txt
```

### "GOOGLE_APPLICATION_CREDENTIALS not set"

Export the variable in your current shell:
```bash
export GOOGLE_APPLICATION_CREDENTIALS="/path/to/credentials.json"
```

Or add it to your shell profile for persistence.

### "Permission denied" error

On macOS/Linux, make scripts executable:
```bash
chmod +x main.py
chmod +x examples/quick_start.py
```

### "FFmpeg not found"

After installing FFmpeg, restart your terminal/command prompt for PATH changes to take effect.

### Google Cloud API errors

1. Verify the API is enabled in Google Cloud Console
2. Check that your service account has the correct role
3. Ensure billing is enabled on your project
4. Verify the credentials file exists and is readable

### Rate limit errors

The application has built-in retry logic. If you still encounter issues:
- Wait a few minutes before retrying
- Use the `--no-ai` flag to reduce API calls
- Process smaller PDFs or split large ones

## Cost Management

### Google Cloud TTS Free Tier

- Standard voices: 1 million characters/month free
- After free tier: $4 per million characters
- WaveNet/Neural2: $16 per million characters

### Tips to Minimize Costs

1. Use standard voices for testing
2. Preview with small PDFs first
3. Set up billing alerts in Google Cloud Console
4. Use `--no-ai` flag to skip Gemini API calls if not needed

## Next Steps

Once setup is complete:

1. Read the [README.md](README.md) for detailed usage instructions
2. Try the examples in `examples/quick_start.py`
3. Customize voice settings in `src/config.py`
4. Start converting your PDFs to speech!

## Getting Help

If you encounter issues:

1. Check this troubleshooting section
2. Review the [README.md](README.md)
3. Check Google Cloud Console for API quota/errors
4. Open an issue on the repository

## Security Checklist

- [ ] Credentials JSON file is stored securely
- [ ] Credentials are NOT committed to version control
- [ ] `.gitignore` includes `*.json` for credential files
- [ ] Environment variables are set correctly
- [ ] Billing alerts are configured in Google Cloud
- [ ] Service account has minimal required permissions

## Additional Resources

- [Google Cloud TTS Documentation](https://cloud.google.com/text-to-speech/docs)
- [Google AI Studio Documentation](https://ai.google.dev/)
- [FFmpeg Documentation](https://ffmpeg.org/documentation.html)
- [Python Virtual Environments](https://docs.python.org/3/tutorial/venv.html)
