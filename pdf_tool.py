"""
PDF Merger and Splitter Tool - Core Processing Module
Handles all PDF operations including merging, splitting, and validation.
"""

import os
from pathlib import Path
from typing import List, Tuple, Optional
from pypdf import PdfReader, PdfWriter
from pypdf.errors import PdfReadError


class PDFValidator:
    """Validates PDF files before processing."""
    
    @staticmethod
    def validate_pdf(file_path: str) -> Tuple[bool, Optional[str]]:
        """
        Validate if a file is a valid PDF.
        
        Args:
            file_path: Path to the PDF file
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not os.path.exists(file_path):
            return False, f"File does not exist: {file_path}"
        
        if not file_path.lower().endswith('.pdf'):
            return False, f"File is not a PDF: {file_path}"
        
        try:
            reader = PdfReader(file_path)
            # Try to access pages to check if PDF is corrupted
            num_pages = len(reader.pages)
            if num_pages == 0:
                return False, f"PDF has no pages: {file_path}"
            
            # Try to read first page metadata
            _ = reader.pages[0]
            return True, None
        except PdfReadError as e:
            return False, f"PDF is corrupted or invalid: {str(e)}"
        except Exception as e:
            return False, f"Error reading PDF: {str(e)}"
    
    @staticmethod
    def validate_multiple_pdfs(file_paths: List[str]) -> Tuple[List[str], List[str]]:
        """
        Validate multiple PDF files.
        
        Args:
            file_paths: List of PDF file paths
            
        Returns:
            Tuple of (valid_files, invalid_files_with_errors)
        """
        valid_files = []
        invalid_files = []
        
        for file_path in file_paths:
            is_valid, error = PDFValidator.validate_pdf(file_path)
            if is_valid:
                valid_files.append(file_path)
            else:
                invalid_files.append(f"{file_path}: {error}")
        
        return valid_files, invalid_files


class PDFMerger:
    """Handles merging multiple PDF files into one."""
    
    @staticmethod
    def merge_pdfs(
        input_files: List[str],
        output_path: str,
        overwrite: bool = False,
        progress_callback=None
    ) -> Tuple[bool, Optional[str]]:
        """
        Merge multiple PDF files into one.
        
        Args:
            input_files: List of PDF file paths to merge (in order)
            output_path: Path for the output merged PDF
            overwrite: Whether to overwrite existing file
            progress_callback: Optional callback function(current, total) for progress updates
            
        Returns:
            Tuple of (success, error_message)
        """
        # Validate output path
        output_dir = os.path.dirname(output_path)
        if output_dir and not os.path.exists(output_dir):
            try:
                os.makedirs(output_dir, exist_ok=True)
            except Exception as e:
                return False, f"Cannot create output directory: {str(e)}"
        
        if os.path.exists(output_path) and not overwrite:
            return False, f"Output file already exists: {output_path}"
        
        # Validate all input files
        valid_files, invalid_files = PDFValidator.validate_multiple_pdfs(input_files)
        if invalid_files:
            return False, f"Invalid PDF files:\n" + "\n".join(invalid_files)
        
        if not valid_files:
            return False, "No valid PDF files to merge"
        
        try:
            writer = PdfWriter()
            total_pages = 0
            
            # Count total pages for progress
            for file_path in valid_files:
                reader = PdfReader(file_path)
                total_pages += len(reader.pages)
            
            current_page = 0
            
            # Merge all PDFs
            for idx, file_path in enumerate(valid_files):
                reader = PdfReader(file_path)
                
                for page_num in range(len(reader.pages)):
                    page = reader.pages[page_num]
                    writer.add_page(page)
                    current_page += 1
                    
                    if progress_callback:
                        progress_callback(current_page, total_pages)
                
                # Update progress after each file
                if progress_callback:
                    progress_callback(current_page, total_pages)
            
            # Write merged PDF
            with open(output_path, 'wb') as output_file:
                writer.write(output_file)
            
            return True, None
            
        except Exception as e:
            return False, f"Error merging PDFs: {str(e)}"


class PDFSplitter:
    """Handles splitting PDF files into separate files."""
    
    @staticmethod
    def split_by_pages(
        input_file: str,
        pages: List[int],
        output_dir: str,
        output_prefix: str = "page",
        overwrite: bool = False,
        progress_callback=None
    ) -> Tuple[bool, Optional[str], List[str]]:
        """
        Split PDF by specific page numbers.
        
        Args:
            input_file: Path to input PDF
            pages: List of page numbers (1-indexed) to extract
            output_dir: Directory to save split PDFs
            output_prefix: Prefix for output filenames
            overwrite: Whether to overwrite existing files
            progress_callback: Optional callback function(current, total) for progress updates
            
        Returns:
            Tuple of (success, error_message, list_of_output_files)
        """
        # Validate input file
        is_valid, error = PDFValidator.validate_pdf(input_file)
        if not is_valid:
            return False, error, []
        
        # Create output directory
        try:
            os.makedirs(output_dir, exist_ok=True)
        except Exception as e:
            return False, f"Cannot create output directory: {str(e)}", []
        
        try:
            reader = PdfReader(input_file)
            total_pages = len(reader.pages)
            
            # Validate page numbers
            invalid_pages = [p for p in pages if p < 1 or p > total_pages]
            if invalid_pages:
                return False, f"Invalid page numbers: {invalid_pages} (PDF has {total_pages} pages)", []
            
            output_files = []
            total_operations = len(pages)
            
            for idx, page_num in enumerate(pages):
                writer = PdfWriter()
                # Convert to 0-indexed
                writer.add_page(reader.pages[page_num - 1])
                
                output_filename = f"{output_prefix}_{page_num:04d}.pdf"
                output_path = os.path.join(output_dir, output_filename)
                
                # Check if file exists
                if os.path.exists(output_path) and not overwrite:
                    return False, f"Output file already exists: {output_path}", output_files
                
                with open(output_path, 'wb') as output_file:
                    writer.write(output_file)
                
                output_files.append(output_path)
                
                if progress_callback:
                    progress_callback(idx + 1, total_operations)
            
            return True, None, output_files
            
        except Exception as e:
            return False, f"Error splitting PDF: {str(e)}", []
    
    @staticmethod
    def split_by_range(
        input_file: str,
        start_page: int,
        end_page: int,
        output_path: str,
        overwrite: bool = False,
        progress_callback=None
    ) -> Tuple[bool, Optional[str]]:
        """
        Split PDF by page range.
        
        Args:
            input_file: Path to input PDF
            start_page: Starting page number (1-indexed, inclusive)
            end_page: Ending page number (1-indexed, inclusive)
            output_path: Path for output PDF
            overwrite: Whether to overwrite existing file
            progress_callback: Optional callback function(current, total) for progress updates
            
        Returns:
            Tuple of (success, error_message)
        """
        # Validate input file
        is_valid, error = PDFValidator.validate_pdf(input_file)
        if not is_valid:
            return False, error
        
        # Validate output path
        output_dir = os.path.dirname(output_path)
        if output_dir and not os.path.exists(output_dir):
            try:
                os.makedirs(output_dir, exist_ok=True)
            except Exception as e:
                return False, f"Cannot create output directory: {str(e)}"
        
        if os.path.exists(output_path) and not overwrite:
            return False, f"Output file already exists: {output_path}"
        
        try:
            reader = PdfReader(input_file)
            total_pages = len(reader.pages)
            
            # Validate range
            if start_page < 1 or end_page > total_pages or start_page > end_page:
                return False, f"Invalid page range: {start_page}-{end_page} (PDF has {total_pages} pages)"
            
            writer = PdfWriter()
            page_count = end_page - start_page + 1
            
            for page_num in range(start_page - 1, end_page):  # Convert to 0-indexed
                writer.add_page(reader.pages[page_num])
                
                if progress_callback:
                    current = page_num - start_page + 2
                    progress_callback(current, page_count)
            
            with open(output_path, 'wb') as output_file:
                writer.write(output_file)
            
            return True, None
            
        except Exception as e:
            return False, f"Error splitting PDF: {str(e)}"
    
    @staticmethod
    def split_every_page(
        input_file: str,
        output_dir: str,
        output_prefix: str = "page",
        overwrite: bool = False,
        progress_callback=None
    ) -> Tuple[bool, Optional[str], List[str]]:
        """
        Split PDF into separate files, one per page.
        
        Args:
            input_file: Path to input PDF
            output_dir: Directory to save split PDFs
            output_prefix: Prefix for output filenames
            overwrite: Whether to overwrite existing files
            progress_callback: Optional callback function(current, total) for progress updates
            
        Returns:
            Tuple of (success, error_message, list_of_output_files)
        """
        # Validate input file
        is_valid, error = PDFValidator.validate_pdf(input_file)
        if not is_valid:
            return False, error, []
        
        # Create output directory
        try:
            os.makedirs(output_dir, exist_ok=True)
        except Exception as e:
            return False, f"Cannot create output directory: {str(e)}", []
        
        try:
            reader = PdfReader(input_file)
            total_pages = len(reader.pages)
            output_files = []
            
            for page_num in range(total_pages):
                writer = PdfWriter()
                writer.add_page(reader.pages[page_num])
                
                output_filename = f"{output_prefix}_{page_num + 1:04d}.pdf"
                output_path = os.path.join(output_dir, output_filename)
                
                # Check if file exists
                if os.path.exists(output_path) and not overwrite:
                    return False, f"Output file already exists: {output_path}", output_files
                
                with open(output_path, 'wb') as output_file:
                    writer.write(output_file)
                
                output_files.append(output_path)
                
                if progress_callback:
                    progress_callback(page_num + 1, total_pages)
            
            return True, None, output_files
            
        except Exception as e:
            return False, f"Error splitting PDF: {str(e)}", []

