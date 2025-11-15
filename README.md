# PDF Merger & Splitter Tool

A modern, user-friendly desktop application for merging multiple PDF files into one document or splitting a PDF into separate pages or page ranges.

## ✨ Features

### 📄 PDF Merger
- **Select Multiple PDFs**: Choose multiple PDF files to merge
- **Drag & Drop Reordering**: Reorder files by dragging them in the list
- **Custom Output**: Choose output filename and location
- **File Validation**: Automatically validates PDFs before merging
- **Progress Tracking**: Real-time progress bar during merge operation

### ✂️ PDF Splitter
- **Multiple Split Modes**:
  - **Split Every Page**: Automatically split PDF into separate files (one per page)
  - **Split by Range**: Extract a specific page range (e.g., pages 2-7)
  - **Split by Specific Pages**: Extract individual pages or page ranges (e.g., 1,3,5-7,10)
- **Batch Processing**: Process multiple pages at once
- **Custom Output Directory**: Choose where to save split files
- **Progress Tracking**: Real-time progress bar during split operation

### 🛡️ File Validation
- Validates PDF files before processing
- Checks for corrupted or invalid PDFs
- Provides clear error messages
- Prevents processing of invalid files

### ⚙️ Output Options
- Custom filename and location
- Auto-create output folders
- Overwrite protection (optional)
- Organized file naming

### 🎨 Modern UI
- Clean, modern interface
- Intuitive tab-based navigation
- Real-time progress indicators
- User-friendly error messages

## 📋 Requirements

- Python 3.7 or higher
- pypdf library (installed via requirements.txt)

## 🚀 Installation

1. **Clone or download this repository**

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## 💻 Usage

### GUI Application

**Running the GUI**:
```bash
python main.py
```

Or directly:
```bash
python gui.py
```

### Command Line Interface (CLI)

The tool also includes a CLI version for batch processing and automation:

**Merge PDFs**:
```bash
python cli.py merge file1.pdf file2.pdf file3.pdf -o merged.pdf
```

**Split every page**:
```bash
python cli.py split input.pdf --mode every -o output_dir/
```

**Split by page range**:
```bash
python cli.py split input.pdf --mode range --start 1 --end 5 -o output_dir/
```

**Split specific pages**:
```bash
python cli.py split input.pdf --mode pages --pages "1,3,5-7,10" -o output_dir/
```

**With overwrite option**:
```bash
python cli.py merge file1.pdf file2.pdf -o merged.pdf --overwrite
```

For more CLI options:
```bash
python cli.py --help
python cli.py merge --help
python cli.py split --help
```

### Merging PDFs

1. Click on the **"📄 Merge PDFs"** tab
2. Click **"➕ Add PDFs"** to select PDF files
3. (Optional) Drag files in the list to reorder them
4. Specify the output filename and location
5. Choose whether to overwrite existing files
6. Click **"🔄 Merge PDFs"** to start the merge
7. Wait for the progress bar to complete

### Splitting PDFs

1. Click on the **"✂️ Split PDF"** tab
2. Click **"📁 Select PDF"** to choose the PDF file to split
3. Choose a split mode:
   - **Split every page**: Creates separate files for each page
   - **Split by page range**: Extract pages from X to Y
   - **Split by specific pages**: Extract specific pages (supports ranges with `-`)
4. Specify the output directory
5. Click **"✂️ Split PDF"** to start the split
6. Wait for the progress bar to complete

### Split Mode Examples

- **Single pages**: `1,3,5` - Extracts pages 1, 3, and 5
- **Ranges**: `2-7` - Extracts pages 2 through 7
- **Mixed**: `1,3,5-7,10` - Extracts pages 1, 3, 5-7, and 10

## 📁 Project Structure

```
PDF Merger/
├── main.py              # Main entry point (GUI)
├── gui.py               # GUI application (Tkinter)
├── cli.py               # Command line interface
├── pdf_tool.py          # Core PDF processing logic
├── requirements.txt     # Python dependencies
├── .gitignore          # Git ignore file
└── README.md           # This file
```

## 🔧 Technical Details

### Core Modules

- **`pdf_tool.py`**: Contains all PDF processing logic
  - `PDFValidator`: Validates PDF files
  - `PDFMerger`: Handles merging operations
  - `PDFSplitter`: Handles splitting operations

- **`gui.py`**: Modern Tkinter-based GUI
  - Tab-based interface
  - Progress bars
  - File validation feedback
  - Drag & drop reordering (internal)

- **`main.py`**: Application entry point

### Dependencies

- **pypdf**: Modern PDF library (replaces deprecated PyPDF2)
  - Handles PDF reading and writing
  - Provides validation capabilities

## 🎯 Features in Detail

### File Validation
- Checks if files exist
- Verifies PDF format
- Detects corrupted PDFs
- Validates page count
- Provides detailed error messages

### Progress Tracking
- Real-time progress bars
- Page-by-page progress updates
- Clear status messages
- Non-blocking UI (operations run in separate threads)

### Error Handling
- Comprehensive error messages
- File validation before processing
- Overwrite protection
- Graceful failure handling

## 🐛 Troubleshooting

### Common Issues

1. **"PDF is corrupted or invalid"**
   - The PDF file may be damaged
   - Try opening it in a PDF viewer first
   - The file might not be a valid PDF

2. **"Output file already exists"**
   - Enable "Overwrite existing files" option
   - Or choose a different output path

3. **"Invalid page numbers"**
   - Check that page numbers are within the PDF's page count
   - Page numbers start at 1 (not 0)

4. **Application won't start**
   - Make sure Python 3.7+ is installed
   - Install dependencies: `pip install -r requirements.txt`

## 📝 License

This project is open source and available for personal and educational use.

## 🤝 Contributing

Feel free to submit issues, fork the repository, and create pull requests for any improvements.

## 📧 Support

For issues or questions, please check the troubleshooting section or create an issue in the repository.

---

**Enjoy merging and splitting your PDFs!** 🎉

