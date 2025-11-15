"""
PDF Merger & Splitter Tool - Main Entry Point
A modern desktop application for merging and splitting PDF files.
"""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from gui import main

if __name__ == "__main__":
    main()

