#utils/file_processor.py
import os
import io
from typing import Union, BinaryIO
import streamlit as st
from pathlib import Path

class FileProcessor:
    """Utility class for processing uploaded files and extracting text content"""
    
    def __init__(self):
        self.supported_formats = {
            'txt': self._process_txt,
            'docx': self._process_docx,
            'pdf': self._process_pdf
        }
    
    def process_file(self, uploaded_file) -> str:
        """
        Process an uploaded file and extract text content
        
        Args:
            uploaded_file: Streamlit UploadedFile object
            
        Returns:
            str: Extracted text content
            
        Raises:
            ValueError: If file format is not supported
            Exception: If file processing fails
        """
        if uploaded_file is None:
            raise ValueError("No file provided")
        
        # Get file extension
        file_extension = self._get_file_extension(uploaded_file.name)
        
        if file_extension not in self.supported_formats:
            raise ValueError(f"Unsupported file format: {file_extension}. Supported formats: {list(self.supported_formats.keys())}")
        
        try:
            # Process file based on its type
            processor = self.supported_formats[file_extension]
            text_content = processor(uploaded_file)
            
            # Validate extracted content
            if not text_content or not text_content.strip():
                raise ValueError("No text content could be extracted from the file")
            
            return text_content.strip()
            
        except Exception as e:
            raise Exception(f"Error processing {file_extension} file: {str(e)}")
    
    def _get_file_extension(self, filename: str) -> str:
        """Extract file extension from filename"""
        return Path(filename).suffix.lower().lstrip('.')
    
    def _process_txt(self, uploaded_file) -> str:
        """Process plain text files"""
        try:
            # Try different encodings
            encodings = ['utf-8', 'utf-16', 'latin-1', 'ascii']
            
            for encoding in encodings:
                try:
                    # Reset file pointer
                    uploaded_file.seek(0)
                    content = uploaded_file.read()
                    
                    if isinstance(content, bytes):
                        text = content.decode(encoding)
                    else:
                        text = str(content)
                    
                    # Validate that we got readable text
                    if text and len(text.strip()) > 0:
                        return text
                        
                except UnicodeDecodeError:
                    continue
            
            raise ValueError("Could not decode text file with any supported encoding")
            
        except Exception as e:
            raise Exception(f"Error reading text file: {str(e)}")
    
    def _process_docx(self, uploaded_file) -> str:
        """Process Microsoft Word documents"""
        try:
            # Import python-docx for Word document processing
            try:
                from docx import Document
            except ImportError:
                raise ImportError("python-docx library not available. Please install it to process Word documents.")
            
            # Reset file pointer
            uploaded_file.seek(0)
            
            # Create Document object from uploaded file
            doc = Document(uploaded_file)
            
            # Extract text from all paragraphs
            text_content = []
            
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text_content.append(paragraph.text.strip())
            
            # Also extract text from tables if any
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        if cell.text.strip():
                            text_content.append(cell.text.strip())
            
            if not text_content:
                raise ValueError("No text content found in Word document")
            
            return '\n'.join(text_content)
            
        except ImportError as e:
            # Fallback: try to read as plain text
            st.warning("Word document processing not available. Attempting to read as plain text.")
            return self._process_txt(uploaded_file)
        except Exception as e:
            raise Exception(f"Error processing Word document: {str(e)}")
    
    def _process_pdf(self, uploaded_file) -> str:
        """Process PDF files"""
        try:
            # Import PyPDF2 for PDF processing
            try:
                import PyPDF2
            except ImportError:
                try:
                    import pypdf as PyPDF2
                except ImportError:
                    raise ImportError("PyPDF2 or pypdf library not available. Please install it to process PDF files.")
            
            # Reset file pointer
            uploaded_file.seek(0)
            
            # Create PDF reader object
            pdf_reader = PyPDF2.PdfReader(uploaded_file)
            
            # Extract text from all pages
            text_content = []
            
            for page_num in range(len(pdf_reader.pages)):
                page = pdf_reader.pages[page_num]
                page_text = page.extract_text()
                
                if page_text and page_text.strip():
                    text_content.append(page_text.strip())
            
            if not text_content:
                raise ValueError("No text content could be extracted from PDF")
            
            # Join all pages with page breaks
            full_text = '\n\n--- Page Break ---\n\n'.join(text_content)
            
            return full_text
            
        except ImportError as e:
            st.warning("PDF processing not available. Please convert your PDF to text format.")
            raise Exception("PDF processing library not available")
        except Exception as e:
            raise Exception(f"Error processing PDF file: {str(e)}")
    
    def validate_file_size(self, uploaded_file, max_size_mb: int = 10) -> bool:
        """
        Validate that uploaded file is within size limits
        
        Args:
            uploaded_file: Streamlit UploadedFile object
            max_size_mb: Maximum file size in megabytes
            
        Returns:
            bool: True if file size is acceptable
        """
        if uploaded_file is None:
            return False
        
        file_size_mb = uploaded_file.size / (1024 * 1024)
        
        if file_size_mb > max_size_mb:
            raise ValueError(f"File size ({file_size_mb:.1f} MB) exceeds maximum allowed size ({max_size_mb} MB)")
        
        return True
    
    def get_file_info(self, uploaded_file) -> dict:
        """
        Get information about the uploaded file
        
        Args:
            uploaded_file: Streamlit UploadedFile object
            
        Returns:
            dict: File information including name, size, type
        """
        if uploaded_file is None:
            return {}
        
        file_size_mb = uploaded_file.size / (1024 * 1024)
        file_extension = self._get_file_extension(uploaded_file.name)
        
        return {
            'name': uploaded_file.name,
            'size_bytes': uploaded_file.size,
            'size_mb': round(file_size_mb, 2),
            'type': uploaded_file.type,
            'extension': file_extension,
            'supported': file_extension in self.supported_formats
        }
    
    def extract_text_preview(self, text: str, max_length: int = 200) -> str:
        """
        Extract a preview of the text content
        
        Args:
            text: Full text content
            max_length: Maximum length of preview
            
        Returns:
            str: Preview text
        """
        if not text:
            return "No content available"
        
        # Clean up the text
        clean_text = ' '.join(text.split())
        
        if len(clean_text) <= max_length:
            return clean_text
        
        # Find a good break point (end of sentence or word)
        preview = clean_text[:max_length]
        
        # Try to break at end of sentence
        last_period = preview.rfind('.')
        last_exclamation = preview.rfind('!')
        last_question = preview.rfind('?')
        
        sentence_end = max(last_period, last_exclamation, last_question)
        
        if sentence_end > max_length * 0.7:  # If sentence end is reasonably close
            return preview[:sentence_end + 1]
        
        # Otherwise break at last word
        last_space = preview.rfind(' ')
        if last_space > max_length * 0.8:
            return preview[:last_space] + "..."
        
        return preview + "..."
    
    def count_words(self, text: str) -> dict:
        """
        Count words and basic statistics of the text
        
        Args:
            text: Text content to analyze
            
        Returns:
            dict: Text statistics
        """
        if not text:
            return {
                'word_count': 0,
                'character_count': 0,
                'line_count': 0,
                'paragraph_count': 0
            }
        
        words = text.split()
        lines = text.split('\n')
        paragraphs = [p for p in text.split('\n\n') if p.strip()]
        
        return {
            'word_count': len(words),
            'character_count': len(text),
            'character_count_no_spaces': len(text.replace(' ', '')),
            'line_count': len(lines),
            'paragraph_count': len(paragraphs)
        }
    
    def detect_language(self, text: str) -> str:
        """
        Simple language detection based on common words
        
        Args:
            text: Text to analyze
            
        Returns:
            str: Detected language (basic detection)
        """
        if not text:
            return "unknown"
        
        # Simple heuristic based on common English words
        english_indicators = ['the', 'and', 'to', 'of', 'a', 'in', 'is', 'it', 'you', 'that', 'he', 'was', 'for', 'on', 'are', 'as', 'with', 'his', 'they', 'i']
        
        text_lower = text.lower()
        english_count = sum(1 for word in english_indicators if f' {word} ' in f' {text_lower} ')
        
        # If we find many English indicators, assume English
        if english_count >= 5:
            return "english"
        
        return "unknown"
