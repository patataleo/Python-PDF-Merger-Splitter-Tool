"""
PDF Merger & Splitter Tool - Command Line Interface
A CLI version for batch processing and automation.
"""

import argparse
import sys
from pathlib import Path
from pdf_tool import PDFMerger, PDFSplitter, PDFValidator


def merge_pdfs_cli(input_files, output_file, overwrite=False):
    """Merge PDFs via CLI."""
    print(f"Merging {len(input_files)} PDF file(s)...")
    
    def progress_callback(current, total):
        progress = int((current / total) * 100)
        print(f"\rProgress: {progress}% ({current}/{total} pages)", end="", flush=True)
    
    success, error = PDFMerger.merge_pdfs(
        input_files,
        output_file,
        overwrite,
        progress_callback
    )
    
    print()  # New line after progress
    
    if success:
        print(f"✓ Successfully merged PDFs to: {output_file}")
        return 0
    else:
        print(f"✗ Error: {error}", file=sys.stderr)
        return 1


def split_pdf_cli(input_file, output_dir, mode, pages=None, start=None, end=None, overwrite=False):
    """Split PDF via CLI."""
    print(f"Splitting PDF: {input_file}")
    
    def progress_callback(current, total):
        progress = int((current / total) * 100)
        print(f"\rProgress: {progress}% ({current}/{total})", end="", flush=True)
    
    if mode == "every":
        success, error, output_files = PDFSplitter.split_every_page(
            input_file,
            output_dir,
            "page",
            overwrite,
            progress_callback
        )
        print()  # New line after progress
        
        if success:
            print(f"✓ Successfully split PDF into {len(output_files)} file(s)")
            print(f"  Output directory: {output_dir}")
            return 0
        else:
            print(f"✗ Error: {error}", file=sys.stderr)
            return 1
    
    elif mode == "range":
        if start is None or end is None:
            print("✗ Error: --start and --end are required for range mode", file=sys.stderr)
            return 1
        
        output_file = Path(output_dir) / "split_range.pdf"
        success, error = PDFSplitter.split_by_range(
            input_file,
            start,
            end,
            str(output_file),
            overwrite,
            progress_callback
        )
        print()  # New line after progress
        
        if success:
            print(f"✓ Successfully extracted pages {start}-{end}")
            print(f"  Output file: {output_file}")
            return 0
        else:
            print(f"✗ Error: {error}", file=sys.stderr)
            return 1
    
    elif mode == "pages":
        if not pages:
            print("✗ Error: --pages is required for pages mode", file=sys.stderr)
            return 1
        
        success, error, output_files = PDFSplitter.split_by_pages(
            input_file,
            pages,
            output_dir,
            "page",
            overwrite,
            progress_callback
        )
        print()  # New line after progress
        
        if success:
            print(f"✓ Successfully extracted {len(output_files)} page(s)")
            print(f"  Output directory: {output_dir}")
            return 0
        else:
            print(f"✗ Error: {error}", file=sys.stderr)
            return 1


def parse_page_input(input_str):
    """Parse page input string into list of page numbers."""
    pages = []
    parts = input_str.replace(" ", "").split(",")
    
    for part in parts:
        if "-" in part:
            try:
                start, end = map(int, part.split("-"))
                pages.extend(range(start, end + 1))
            except ValueError:
                return None, f"Invalid range: {part}"
        else:
            try:
                pages.append(int(part))
            except ValueError:
                return None, f"Invalid page number: {part}"
    
    return sorted(set(pages)), None


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="PDF Merger & Splitter Tool - Command Line Interface",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Merge PDFs
  python cli.py merge file1.pdf file2.pdf file3.pdf -o merged.pdf
  
  # Split every page
  python cli.py split input.pdf --mode every -o output_dir/
  
  # Split by range
  python cli.py split input.pdf --mode range --start 1 --end 5 -o output_dir/
  
  # Split specific pages
  python cli.py split input.pdf --mode pages --pages "1,3,5-7" -o output_dir/
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Command to execute')
    
    # Merge command
    merge_parser = subparsers.add_parser('merge', help='Merge multiple PDF files')
    merge_parser.add_argument('files', nargs='+', help='PDF files to merge')
    merge_parser.add_argument('-o', '--output', required=True, help='Output PDF file')
    merge_parser.add_argument('--overwrite', action='store_true', help='Overwrite existing files')
    
    # Split command
    split_parser = subparsers.add_parser('split', help='Split a PDF file')
    split_parser.add_argument('file', help='PDF file to split')
    split_parser.add_argument('-o', '--output', required=True, help='Output directory')
    split_parser.add_argument(
        '--mode',
        choices=['every', 'range', 'pages'],
        required=True,
        help='Split mode: every (all pages), range (page range), pages (specific pages)'
    )
    split_parser.add_argument('--start', type=int, help='Start page (for range mode)')
    split_parser.add_argument('--end', type=int, help='End page (for range mode)')
    split_parser.add_argument('--pages', help='Page numbers (for pages mode, e.g., "1,3,5-7")')
    split_parser.add_argument('--overwrite', action='store_true', help='Overwrite existing files')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    if args.command == 'merge':
        return merge_pdfs_cli(args.files, args.output, args.overwrite)
    
    elif args.command == 'split':
        # Validate input file
        is_valid, error = PDFValidator.validate_pdf(args.file)
        if not is_valid:
            print(f"✗ Error: {error}", file=sys.stderr)
            return 1
        
        if args.mode == 'pages':
            pages, error = parse_page_input(args.pages)
            if error:
                print(f"✗ Error: {error}", file=sys.stderr)
                return 1
            return split_pdf_cli(
                args.file,
                args.output,
                args.mode,
                pages=pages,
                overwrite=args.overwrite
            )
        else:
            return split_pdf_cli(
                args.file,
                args.output,
                args.mode,
                start=args.start,
                end=args.end,
                overwrite=args.overwrite
            )
    
    return 0


if __name__ == "__main__":
    sys.exit(main())

