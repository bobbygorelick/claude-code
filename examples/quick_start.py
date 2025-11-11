#!/usr/bin/env python3
"""
Quick Start Example for PDF to Speech Application

This example demonstrates basic usage of the PDF to Speech converter.
Make sure to set up your Google Cloud credentials before running this script.
"""
import os
import sys

# Add parent directory to path to import from src
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from main import PDFToSpeechConverter


def example_basic_conversion():
    """Example 1: Basic PDF to speech conversion"""
    print("=" * 60)
    print("Example 1: Basic Conversion")
    print("=" * 60)

    pdf_path = "sample.pdf"  # Replace with your PDF path
    output_path = "output_basic.mp3"

    # Create converter with default settings
    converter = PDFToSpeechConverter(use_ai_cleanup=True)

    # Convert PDF to speech
    success = converter.convert(pdf_path, output_path)

    if success:
        print(f"\nSuccess! Audio saved to: {output_path}")
    else:
        print("\nConversion failed!")


def example_without_ai():
    """Example 2: Convert without AI text cleaning"""
    print("\n" + "=" * 60)
    print("Example 2: Conversion Without AI Cleaning")
    print("=" * 60)

    pdf_path = "sample.pdf"  # Replace with your PDF path
    output_path = "output_no_ai.mp3"

    # Create converter without AI cleanup (faster, but less clean)
    converter = PDFToSpeechConverter(use_ai_cleanup=False)

    success = converter.convert(pdf_path, output_path)

    if success:
        print(f"\nSuccess! Audio saved to: {output_path}")


def example_custom_voice():
    """Example 3: Use a different voice"""
    print("\n" + "=" * 60)
    print("Example 3: Custom Voice Selection")
    print("=" * 60)

    pdf_path = "sample.pdf"  # Replace with your PDF path
    output_path = "output_female_voice.mp3"

    # Use a female Neural2 voice
    converter = PDFToSpeechConverter(
        use_ai_cleanup=True,
        voice_name="en-US-Neural2-C"
    )

    success = converter.convert(pdf_path, output_path)

    if success:
        print(f"\nSuccess! Audio saved to: {output_path}")


def example_module_usage():
    """Example 4: Using individual modules"""
    print("\n" + "=" * 60)
    print("Example 4: Using Individual Modules")
    print("=" * 60)

    from src.pdf_extractor import extract_text_from_pdf
    from src.text_processor import clean_text, chunk_text
    from src.speech_synthesizer import synthesize_speech

    pdf_path = "sample.pdf"  # Replace with your PDF path

    # Step 1: Extract text
    print("1. Extracting text...")
    text = extract_text_from_pdf(pdf_path)
    print(f"   Extracted {len(text)} characters")

    # Step 2: Clean text
    print("2. Cleaning text...")
    cleaned = clean_text(text, use_ai=False)  # Use basic cleaning for this example
    print(f"   Cleaned text: {len(cleaned)} characters")

    # Step 3: Take first 500 characters for demo
    sample_text = cleaned[:500]

    # Step 4: Generate speech
    print("3. Generating speech...")
    output_path = "output_module_demo.mp3"
    synthesize_speech(sample_text, output_path)
    print(f"   Audio saved to: {output_path}")


def example_batch_processing():
    """Example 5: Batch process multiple PDFs"""
    print("\n" + "=" * 60)
    print("Example 5: Batch Processing Multiple PDFs")
    print("=" * 60)

    # List of PDFs to process
    pdfs = [
        "document1.pdf",
        "document2.pdf",
        "document3.pdf",
    ]

    # Create converter once
    converter = PDFToSpeechConverter(use_ai_cleanup=True)

    # Process each PDF
    for i, pdf_path in enumerate(pdfs, 1):
        print(f"\n\nProcessing {i}/{len(pdfs)}: {pdf_path}")
        print("-" * 60)

        # Skip if file doesn't exist
        if not os.path.exists(pdf_path):
            print(f"Skipping {pdf_path} (file not found)")
            continue

        output_path = pdf_path.replace(".pdf", "_audio.mp3")

        try:
            success = converter.convert(pdf_path, output_path)
            if success:
                print(f"✓ Success: {output_path}")
            else:
                print(f"✗ Failed: {pdf_path}")
        except Exception as e:
            print(f"✗ Error processing {pdf_path}: {str(e)}")


def check_environment():
    """Check if environment is properly configured"""
    print("=" * 60)
    print("Environment Check")
    print("=" * 60)

    issues = []

    # Check Google Cloud credentials
    if not os.getenv('GOOGLE_APPLICATION_CREDENTIALS'):
        issues.append("GOOGLE_APPLICATION_CREDENTIALS not set")
    else:
        cred_path = os.getenv('GOOGLE_APPLICATION_CREDENTIALS')
        if not os.path.exists(cred_path):
            issues.append(f"Credentials file not found: {cred_path}")
        else:
            print("✓ Google Cloud credentials configured")

    # Check Gemini API key (optional)
    if not os.getenv('GEMINI_API_KEY'):
        print("⚠ GEMINI_API_KEY not set (AI cleaning will be disabled)")
    else:
        print("✓ Gemini API key configured")

    # Check FFmpeg
    import subprocess
    try:
        subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True)
        print("✓ FFmpeg is installed")
    except (subprocess.CalledProcessError, FileNotFoundError):
        issues.append("FFmpeg not installed")

    print()

    if issues:
        print("Issues found:")
        for issue in issues:
            print(f"  ✗ {issue}")
        print("\nPlease fix these issues before running the examples.")
        return False
    else:
        print("All checks passed! Ready to convert PDFs to speech.")
        return True


def main():
    """Main function to run examples"""
    print("\n" + "=" * 60)
    print("PDF to Speech - Quick Start Examples")
    print("=" * 60 + "\n")

    # Check environment first
    if not check_environment():
        print("\nSet up your environment and try again.")
        return

    print("\n" + "=" * 60)
    print("Choose an example to run:")
    print("=" * 60)
    print("1. Basic conversion (with AI cleaning)")
    print("2. Conversion without AI cleaning")
    print("3. Custom voice selection")
    print("4. Using individual modules")
    print("5. Batch processing multiple PDFs")
    print("0. Exit")
    print()

    choice = input("Enter your choice (0-5): ").strip()

    if choice == "1":
        example_basic_conversion()
    elif choice == "2":
        example_without_ai()
    elif choice == "3":
        example_custom_voice()
    elif choice == "4":
        example_module_usage()
    elif choice == "5":
        example_batch_processing()
    elif choice == "0":
        print("Goodbye!")
    else:
        print("Invalid choice!")


if __name__ == "__main__":
    main()
