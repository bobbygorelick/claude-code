"""
PDF Text Extraction Module
Handles extraction of text from PDF files with support for various formats
"""
import os
from typing import Optional
import PyPDF2
from PyPDF2 import PdfReader


class PDFExtractionError(Exception):
    """Custom exception for PDF extraction errors"""
    pass


class PDFExtractor:
    """Handles text extraction from PDF files"""

    def __init__(self, pdf_path: str):
        """
        Initialize PDFExtractor

        Args:
            pdf_path: Path to the PDF file

        Raises:
            PDFExtractionError: If file doesn't exist or isn't a PDF
        """
        if not os.path.exists(pdf_path):
            raise PDFExtractionError(f"PDF file not found: {pdf_path}")

        if not pdf_path.lower().endswith('.pdf'):
            raise PDFExtractionError(f"File is not a PDF: {pdf_path}")

        self.pdf_path = pdf_path
        self.reader: Optional[PdfReader] = None
        self._load_pdf()

    def _load_pdf(self):
        """Load the PDF file"""
        try:
            self.reader = PdfReader(self.pdf_path)
        except Exception as e:
            raise PDFExtractionError(f"Failed to load PDF: {str(e)}")

    def get_page_count(self) -> int:
        """Get total number of pages in the PDF"""
        if not self.reader:
            return 0
        return len(self.reader.pages)

    def extract_text_from_page(self, page_num: int) -> str:
        """
        Extract text from a specific page

        Args:
            page_num: Page number (0-indexed)

        Returns:
            Extracted text from the page
        """
        if not self.reader:
            raise PDFExtractionError("PDF not loaded")

        if page_num < 0 or page_num >= len(self.reader.pages):
            raise PDFExtractionError(f"Invalid page number: {page_num}")

        try:
            page = self.reader.pages[page_num]
            text = page.extract_text()
            return text if text else ""
        except Exception as e:
            raise PDFExtractionError(f"Failed to extract text from page {page_num}: {str(e)}")

    def extract_all_text(self, progress_callback=None) -> str:
        """
        Extract text from all pages in the PDF

        Args:
            progress_callback: Optional callback function(current_page, total_pages)

        Returns:
            All extracted text combined
        """
        if not self.reader:
            raise PDFExtractionError("PDF not loaded")

        all_text = []
        total_pages = len(self.reader.pages)

        for page_num in range(total_pages):
            try:
                text = self.extract_text_from_page(page_num)
                if text.strip():  # Only add non-empty pages
                    all_text.append(text)

                # Call progress callback if provided
                if progress_callback:
                    progress_callback(page_num + 1, total_pages)

            except Exception as e:
                print(f"Warning: Could not extract text from page {page_num + 1}: {str(e)}")
                continue

        return "\n\n".join(all_text)

    def get_metadata(self) -> dict:
        """
        Extract PDF metadata

        Returns:
            Dictionary containing PDF metadata
        """
        if not self.reader:
            return {}

        metadata = {}
        try:
            if self.reader.metadata:
                metadata = {
                    'title': self.reader.metadata.get('/Title', 'Unknown'),
                    'author': self.reader.metadata.get('/Author', 'Unknown'),
                    'subject': self.reader.metadata.get('/Subject', 'Unknown'),
                    'creator': self.reader.metadata.get('/Creator', 'Unknown'),
                    'producer': self.reader.metadata.get('/Producer', 'Unknown'),
                }
        except Exception as e:
            print(f"Warning: Could not extract metadata: {str(e)}")

        metadata['pages'] = self.get_page_count()
        metadata['file_path'] = self.pdf_path
        metadata['file_size'] = os.path.getsize(self.pdf_path)

        return metadata


def extract_text_from_pdf(pdf_path: str, progress_callback=None) -> str:
    """
    Convenience function to extract text from a PDF file

    Args:
        pdf_path: Path to the PDF file
        progress_callback: Optional callback function(current_page, total_pages)

    Returns:
        Extracted text from the entire PDF

    Raises:
        PDFExtractionError: If extraction fails
    """
    extractor = PDFExtractor(pdf_path)
    return extractor.extract_all_text(progress_callback)


def get_pdf_info(pdf_path: str) -> dict:
    """
    Get information about a PDF file

    Args:
        pdf_path: Path to the PDF file

    Returns:
        Dictionary with PDF information
    """
    extractor = PDFExtractor(pdf_path)
    return extractor.get_metadata()


# Example usage
if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python pdf_extractor.py <path_to_pdf>")
        sys.exit(1)

    pdf_file = sys.argv[1]

    try:
        # Print PDF info
        print("PDF Information:")
        print("-" * 50)
        info = get_pdf_info(pdf_file)
        for key, value in info.items():
            print(f"{key}: {value}")

        print("\n" + "=" * 50)
        print("Extracting text...")
        print("=" * 50 + "\n")

        # Extract text with progress
        def show_progress(current, total):
            percent = (current / total) * 100
            print(f"Progress: {current}/{total} pages ({percent:.1f}%)")

        text = extract_text_from_pdf(pdf_file, show_progress)

        print("\n" + "=" * 50)
        print("Extracted Text Preview (first 500 characters):")
        print("=" * 50)
        print(text[:500])
        print("\n...")
        print(f"\nTotal characters extracted: {len(text)}")

    except PDFExtractionError as e:
        print(f"Error: {str(e)}")
        sys.exit(1)
