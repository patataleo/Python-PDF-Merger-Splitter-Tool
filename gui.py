"""
PDF Merger and Splitter Tool - Modern GUI Module
Provides a user-friendly interface with drag & drop support.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
from pathlib import Path
from typing import List, Optional
import threading

from pdf_tool import PDFMerger, PDFSplitter, PDFValidator


class ModernTheme:
    """Modern color theme for the application."""
    PRIMARY = "#2563eb"  # Blue
    PRIMARY_HOVER = "#1d4ed8"
    SECONDARY = "#64748b"  # Gray
    SUCCESS = "#10b981"  # Green
    DANGER = "#ef4444"  # Red
    WARNING = "#f59e0b"  # Orange
    BG_LIGHT = "#f8fafc"
    BG_WHITE = "#ffffff"
    TEXT_DARK = "#1e293b"
    TEXT_LIGHT = "#64748b"
    BORDER = "#e2e8f0"


class DragDropListbox(tk.Listbox):
    """Listbox with drag & drop reordering support."""
    
    def __init__(self, master, **kw):
        kw['selectmode'] = tk.SINGLE
        tk.Listbox.__init__(self, master, **kw)
        self.bind('<Button-1>', self.set_current)
        self.bind('<B1-Motion>', self.shift_selection)
        self.curIndex = None
        self.drag_start_y = None
    
    def set_current(self, event):
        self.curIndex = self.nearest(event.y)
        self.drag_start_y = event.y
    
    def shift_selection(self, event):
        if self.curIndex is None:
            return
        
        # Only drag if moved significantly
        if abs(event.y - self.drag_start_y) < 5:
            return
        
        i = self.nearest(event.y)
        if i < self.curIndex:
            x = self.get(i)
            self.delete(i)
            self.insert(i+1, x)
            self.curIndex = i
        elif i > self.curIndex:
            x = self.get(i)
            self.delete(i)
            self.insert(i-1, x)
            self.curIndex = i


class PDFMergerGUI:
    """Main GUI application for PDF Merger/Splitter."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("PDF Merger & Splitter Tool")
        self.root.geometry("900x700")
        self.root.configure(bg=ModernTheme.BG_LIGHT)
        
        # Variables
        self.merge_files = []
        self.split_file = None
        self.overwrite_var = tk.BooleanVar(value=False)
        
        # Setup UI
        self.setup_ui()
        self.setup_drag_drop()
        
        # Center window
        self.center_window()
    
    def center_window(self):
        """Center the window on screen."""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def setup_ui(self):
        """Setup the user interface."""
        # Header
        header_frame = tk.Frame(self.root, bg=ModernTheme.PRIMARY, height=80)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)
        
        title_label = tk.Label(
            header_frame,
            text="PDF Merger & Splitter",
            font=("Segoe UI", 24, "bold"),
            fg="white",
            bg=ModernTheme.PRIMARY
        )
        title_label.pack(pady=20)
        
        # Main container with notebook (tabs)
        main_frame = tk.Frame(self.root, bg=ModernTheme.BG_LIGHT)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Create notebook for tabs
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TNotebook', background=ModernTheme.BG_LIGHT, borderwidth=0)
        style.configure('TNotebook.Tab', padding=[20, 10], font=("Segoe UI", 11, "bold"))
        
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Merge Tab
        self.merge_frame = self.create_merge_tab()
        self.notebook.add(self.merge_frame, text="📄 Merge PDFs")
        
        # Split Tab
        self.split_frame = self.create_split_tab()
        self.notebook.add(self.split_frame, text="✂️ Split PDF")
    
    def create_merge_tab(self):
        """Create the merge PDF tab."""
        frame = tk.Frame(self.notebook, bg=ModernTheme.BG_WHITE)
        
        # Instructions
        instructions = tk.Label(
            frame,
            text="Select multiple PDF files to merge into one document",
            font=("Segoe UI", 10),
            fg=ModernTheme.TEXT_LIGHT,
            bg=ModernTheme.BG_WHITE
        )
        instructions.pack(pady=(20, 10))
        
        # File selection frame
        file_frame = tk.Frame(frame, bg=ModernTheme.BG_WHITE)
        file_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Buttons frame
        btn_frame = tk.Frame(file_frame, bg=ModernTheme.BG_WHITE)
        btn_frame.pack(fill=tk.X, pady=(0, 10))
        
        add_btn = self.create_button(
            btn_frame,
            "➕ Add PDFs",
            ModernTheme.PRIMARY,
            self.add_merge_files
        )
        add_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        remove_btn = self.create_button(
            btn_frame,
            "➖ Remove Selected",
            ModernTheme.DANGER,
            self.remove_merge_file
        )
        remove_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        clear_btn = self.create_button(
            btn_frame,
            "🗑️ Clear All",
            ModernTheme.SECONDARY,
            self.clear_merge_files
        )
        clear_btn.pack(side=tk.LEFT)
        
        # Listbox with scrollbar
        listbox_frame = tk.Frame(file_frame, bg=ModernTheme.BG_WHITE)
        listbox_frame.pack(fill=tk.BOTH, expand=True)
        
        scrollbar = tk.Scrollbar(listbox_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.merge_listbox = DragDropListbox(
            listbox_frame,
            font=("Segoe UI", 10),
            bg=ModernTheme.BG_WHITE,
            fg=ModernTheme.TEXT_DARK,
            selectbackground=ModernTheme.PRIMARY,
            selectforeground="white",
            relief=tk.FLAT,
            borderwidth=1,
            highlightthickness=1,
            highlightbackground=ModernTheme.BORDER,
            yscrollcommand=scrollbar.set
        )
        self.merge_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.merge_listbox.yview)
        
        # Drag & drop hint
        drag_hint = tk.Label(
            listbox_frame,
            text="💡 Tip: Drag files to reorder them",
            font=("Segoe UI", 9),
            fg=ModernTheme.TEXT_LIGHT,
            bg=ModernTheme.BG_WHITE
        )
        drag_hint.pack(pady=(5, 0))
        
        # Output options frame
        output_frame = tk.LabelFrame(
            frame,
            text="Output Options",
            font=("Segoe UI", 11, "bold"),
            fg=ModernTheme.TEXT_DARK,
            bg=ModernTheme.BG_WHITE,
            relief=tk.FLAT,
            borderwidth=1,
            padx=10,
            pady=10
        )
        output_frame.pack(fill=tk.X, padx=20, pady=10)
        
        # Output path
        path_frame = tk.Frame(output_frame, bg=ModernTheme.BG_WHITE)
        path_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(
            path_frame,
            text="Output File:",
            font=("Segoe UI", 10),
            bg=ModernTheme.BG_WHITE,
            fg=ModernTheme.TEXT_DARK
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        self.merge_output_path = tk.StringVar(value="merged_output.pdf")
        output_entry = tk.Entry(
            path_frame,
            textvariable=self.merge_output_path,
            font=("Segoe UI", 10),
            bg=ModernTheme.BG_WHITE,
            fg=ModernTheme.TEXT_DARK,
            relief=tk.FLAT,
            borderwidth=1,
            highlightthickness=1,
            highlightbackground=ModernTheme.BORDER
        )
        output_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        
        browse_btn = self.create_button(
            path_frame,
            "Browse",
            ModernTheme.SECONDARY,
            self.browse_merge_output
        )
        browse_btn.pack(side=tk.RIGHT)
        
        # Overwrite checkbox
        overwrite_check = tk.Checkbutton(
            output_frame,
            text="Overwrite existing files",
            variable=self.overwrite_var,
            font=("Segoe UI", 10),
            bg=ModernTheme.BG_WHITE,
            fg=ModernTheme.TEXT_DARK,
            selectcolor=ModernTheme.BG_WHITE,
            activebackground=ModernTheme.BG_WHITE,
            activeforeground=ModernTheme.TEXT_DARK
        )
        overwrite_check.pack(anchor=tk.W, pady=5)
        
        # Progress bar
        self.merge_progress = ttk.Progressbar(
            frame,
            mode='determinate',
            length=400
        )
        self.merge_progress.pack(pady=10)
        
        self.merge_progress_label = tk.Label(
            frame,
            text="",
            font=("Segoe UI", 9),
            fg=ModernTheme.TEXT_LIGHT,
            bg=ModernTheme.BG_WHITE
        )
        self.merge_progress_label.pack()
        
        # Merge button
        merge_btn = self.create_button(
            frame,
            "🔄 Merge PDFs",
            ModernTheme.SUCCESS,
            self.merge_pdfs_action,
            height=2
        )
        merge_btn.pack(pady=20)
        
        return frame
    
    def create_split_tab(self):
        """Create the split PDF tab."""
        frame = tk.Frame(self.notebook, bg=ModernTheme.BG_WHITE)
        
        # Instructions
        instructions = tk.Label(
            frame,
            text="Select a PDF file and choose how to split it",
            font=("Segoe UI", 10),
            fg=ModernTheme.TEXT_LIGHT,
            bg=ModernTheme.BG_WHITE
        )
        instructions.pack(pady=(20, 10))
        
        # File selection
        file_frame = tk.Frame(frame, bg=ModernTheme.BG_WHITE)
        file_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(
            file_frame,
            text="PDF File:",
            font=("Segoe UI", 10, "bold"),
            bg=ModernTheme.BG_WHITE,
            fg=ModernTheme.TEXT_DARK
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        self.split_file_path = tk.StringVar()
        file_entry = tk.Entry(
            file_frame,
            textvariable=self.split_file_path,
            font=("Segoe UI", 10),
            bg=ModernTheme.BG_WHITE,
            fg=ModernTheme.TEXT_DARK,
            relief=tk.FLAT,
            borderwidth=1,
            highlightthickness=1,
            highlightbackground=ModernTheme.BORDER,
            state='readonly'
        )
        file_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        
        select_btn = self.create_button(
            file_frame,
            "📁 Select PDF",
            ModernTheme.PRIMARY,
            self.select_split_file
        )
        select_btn.pack(side=tk.RIGHT)
        
        # Split options frame
        options_frame = tk.LabelFrame(
            frame,
            text="Split Options",
            font=("Segoe UI", 11, "bold"),
            fg=ModernTheme.TEXT_DARK,
            bg=ModernTheme.BG_WHITE,
            relief=tk.FLAT,
            borderwidth=1,
            padx=10,
            pady=10
        )
        options_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Split mode selection
        self.split_mode = tk.StringVar(value="every")
        
        mode_frame = tk.Frame(options_frame, bg=ModernTheme.BG_WHITE)
        mode_frame.pack(fill=tk.X, pady=5)
        
        tk.Radiobutton(
            mode_frame,
            text="Split every page (separate files)",
            variable=self.split_mode,
            value="every",
            font=("Segoe UI", 10),
            bg=ModernTheme.BG_WHITE,
            fg=ModernTheme.TEXT_DARK,
            selectcolor=ModernTheme.BG_WHITE,
            activebackground=ModernTheme.BG_WHITE,
            activeforeground=ModernTheme.TEXT_DARK,
            command=self.update_split_options
        ).pack(anchor=tk.W)
        
        tk.Radiobutton(
            mode_frame,
            text="Split by page range",
            variable=self.split_mode,
            value="range",
            font=("Segoe UI", 10),
            bg=ModernTheme.BG_WHITE,
            fg=ModernTheme.TEXT_DARK,
            selectcolor=ModernTheme.BG_WHITE,
            activebackground=ModernTheme.BG_WHITE,
            activeforeground=ModernTheme.TEXT_DARK,
            command=self.update_split_options
        ).pack(anchor=tk.W)
        
        tk.Radiobutton(
            mode_frame,
            text="Split by specific pages",
            variable=self.split_mode,
            value="pages",
            font=("Segoe UI", 10),
            bg=ModernTheme.BG_WHITE,
            fg=ModernTheme.TEXT_DARK,
            selectcolor=ModernTheme.BG_WHITE,
            activebackground=ModernTheme.BG_WHITE,
            activeforeground=ModernTheme.TEXT_DARK,
            command=self.update_split_options
        ).pack(anchor=tk.W)
        
        # Options container
        self.split_options_frame = tk.Frame(options_frame, bg=ModernTheme.BG_WHITE)
        self.split_options_frame.pack(fill=tk.X, pady=10)
        
        # Output options
        output_frame = tk.LabelFrame(
            frame,
            text="Output Options",
            font=("Segoe UI", 11, "bold"),
            fg=ModernTheme.TEXT_DARK,
            bg=ModernTheme.BG_WHITE,
            relief=tk.FLAT,
            borderwidth=1,
            padx=10,
            pady=10
        )
        output_frame.pack(fill=tk.X, padx=20, pady=10)
        
        # Output directory
        dir_frame = tk.Frame(output_frame, bg=ModernTheme.BG_WHITE)
        dir_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(
            dir_frame,
            text="Output Directory:",
            font=("Segoe UI", 10),
            bg=ModernTheme.BG_WHITE,
            fg=ModernTheme.TEXT_DARK
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        self.split_output_dir = tk.StringVar()
        dir_entry = tk.Entry(
            dir_frame,
            textvariable=self.split_output_dir,
            font=("Segoe UI", 10),
            bg=ModernTheme.BG_WHITE,
            fg=ModernTheme.TEXT_DARK,
            relief=tk.FLAT,
            borderwidth=1,
            highlightthickness=1,
            highlightbackground=ModernTheme.BORDER
        )
        dir_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        
        browse_dir_btn = self.create_button(
            dir_frame,
            "Browse",
            ModernTheme.SECONDARY,
            self.browse_split_output_dir
        )
        browse_dir_btn.pack(side=tk.RIGHT)
        
        # Progress bar
        self.split_progress = ttk.Progressbar(
            frame,
            mode='determinate',
            length=400
        )
        self.split_progress.pack(pady=10)
        
        self.split_progress_label = tk.Label(
            frame,
            text="",
            font=("Segoe UI", 9),
            fg=ModernTheme.TEXT_LIGHT,
            bg=ModernTheme.BG_WHITE
        )
        self.split_progress_label.pack()
        
        # Split button
        split_btn = self.create_button(
            frame,
            "✂️ Split PDF",
            ModernTheme.SUCCESS,
            self.split_pdf_action,
            height=2
        )
        split_btn.pack(pady=20)
        
        # Initialize split options
        self.update_split_options()
        
        return frame
    
    def update_split_options(self):
        """Update split options based on selected mode."""
        # Clear existing options
        for widget in self.split_options_frame.winfo_children():
            widget.destroy()
        
        mode = self.split_mode.get()
        
        if mode == "every":
            # No additional options needed
            pass
        elif mode == "range":
            # Range inputs
            range_frame = tk.Frame(self.split_options_frame, bg=ModernTheme.BG_WHITE)
            range_frame.pack(fill=tk.X, pady=5)
            
            tk.Label(
                range_frame,
                text="From page:",
                font=("Segoe UI", 10),
                bg=ModernTheme.BG_WHITE,
                fg=ModernTheme.TEXT_DARK
            ).pack(side=tk.LEFT, padx=(0, 10))
            
            self.range_start = tk.StringVar(value="1")
            tk.Entry(
                range_frame,
                textvariable=self.range_start,
                font=("Segoe UI", 10),
                width=10,
                bg=ModernTheme.BG_WHITE,
                fg=ModernTheme.TEXT_DARK,
                relief=tk.FLAT,
                borderwidth=1,
                highlightthickness=1,
                highlightbackground=ModernTheme.BORDER
            ).pack(side=tk.LEFT, padx=(0, 20))
            
            tk.Label(
                range_frame,
                text="To page:",
                font=("Segoe UI", 10),
                bg=ModernTheme.BG_WHITE,
                fg=ModernTheme.TEXT_DARK
            ).pack(side=tk.LEFT, padx=(0, 10))
            
            self.range_end = tk.StringVar(value="1")
            tk.Entry(
                range_frame,
                textvariable=self.range_end,
                font=("Segoe UI", 10),
                width=10,
                bg=ModernTheme.BG_WHITE,
                fg=ModernTheme.TEXT_DARK,
                relief=tk.FLAT,
                borderwidth=1,
                highlightthickness=1,
                highlightbackground=ModernTheme.BORDER
            ).pack(side=tk.LEFT)
            
            # Output filename for range
            filename_frame = tk.Frame(self.split_options_frame, bg=ModernTheme.BG_WHITE)
            filename_frame.pack(fill=tk.X, pady=5)
            
            tk.Label(
                filename_frame,
                text="Output filename:",
                font=("Segoe UI", 10),
                bg=ModernTheme.BG_WHITE,
                fg=ModernTheme.TEXT_DARK
            ).pack(side=tk.LEFT, padx=(0, 10))
            
            self.range_output_name = tk.StringVar(value="split_range.pdf")
            tk.Entry(
                filename_frame,
                textvariable=self.range_output_name,
                font=("Segoe UI", 10),
                bg=ModernTheme.BG_WHITE,
                fg=ModernTheme.TEXT_DARK,
                relief=tk.FLAT,
                borderwidth=1,
                highlightthickness=1,
                highlightbackground=ModernTheme.BORDER
            ).pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        elif mode == "pages":
            # Specific pages input
            pages_frame = tk.Frame(self.split_options_frame, bg=ModernTheme.BG_WHITE)
            pages_frame.pack(fill=tk.X, pady=5)
            
            tk.Label(
                pages_frame,
                text="Page numbers (comma-separated, e.g., 1,3,5-7):",
                font=("Segoe UI", 10),
                bg=ModernTheme.BG_WHITE,
                fg=ModernTheme.TEXT_DARK
            ).pack(anchor=tk.W, pady=(0, 5))
            
            self.pages_input = tk.StringVar(value="1,2,3")
            pages_entry = tk.Entry(
                pages_frame,
                textvariable=self.pages_input,
                font=("Segoe UI", 10),
                bg=ModernTheme.BG_WHITE,
                fg=ModernTheme.TEXT_DARK,
                relief=tk.FLAT,
                borderwidth=1,
                highlightthickness=1,
                highlightbackground=ModernTheme.BORDER
            )
            pages_entry.pack(fill=tk.X)
            
            hint = tk.Label(
                pages_frame,
                text="💡 Example: 1,3,5-7,10 (supports ranges with -)",
                font=("Segoe UI", 8),
                fg=ModernTheme.TEXT_LIGHT,
                bg=ModernTheme.BG_WHITE
            )
            hint.pack(anchor=tk.W, pady=(2, 0))
    
    def create_button(self, parent, text, color, command, height=1):
        """Create a modern styled button."""
        btn = tk.Button(
            parent,
            text=text,
            command=command,
            font=("Segoe UI", 10, "bold"),
            bg=color,
            fg="white",
            activebackground=color,
            activeforeground="white",
            relief=tk.FLAT,
            borderwidth=0,
            padx=20,
            pady=10,
            cursor="hand2",
            height=height
        )
        
        # Hover effect
        def on_enter(e):
            btn.config(bg=self.darken_color(color))
        
        def on_leave(e):
            btn.config(bg=color)
        
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
        
        return btn
    
    def darken_color(self, color):
        """Darken a hex color slightly."""
        # Simple darkening for hover effect
        color_map = {
            ModernTheme.PRIMARY: ModernTheme.PRIMARY_HOVER,
            ModernTheme.SUCCESS: "#059669",
            ModernTheme.DANGER: "#dc2626",
            ModernTheme.SECONDARY: "#475569"
        }
        return color_map.get(color, color)
    
    def setup_drag_drop(self):
        """Setup drag & drop file support."""
        # Note: Full drag & drop from file explorer requires tkinterdnd2 library
        # For now, users can use the "Add PDFs" button
        # Internal drag & drop for reordering is already implemented in DragDropListbox
        pass
    
    def add_merge_files(self):
        """Add PDF files to merge list."""
        files = filedialog.askopenfilenames(
            title="Select PDF files to merge",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        if files:
            self.add_files_to_merge(files)
    
    def add_files_to_merge(self, files):
        """Add files to merge listbox."""
        for file_path in files:
            if file_path not in self.merge_files:
                # Validate file
                is_valid, error = PDFValidator.validate_pdf(file_path)
                if is_valid:
                    self.merge_files.append(file_path)
                    self.merge_listbox.insert(tk.END, os.path.basename(file_path))
                else:
                    messagebox.showerror("Invalid PDF", f"{os.path.basename(file_path)}: {error}")
    
    def remove_merge_file(self):
        """Remove selected file from merge list."""
        selection = self.merge_listbox.curselection()
        if selection:
            index = selection[0]
            self.merge_listbox.delete(index)
            self.merge_files.pop(index)
    
    def clear_merge_files(self):
        """Clear all files from merge list."""
        if messagebox.askyesno("Clear All", "Are you sure you want to clear all files?"):
            self.merge_listbox.delete(0, tk.END)
            self.merge_files.clear()
    
    def browse_merge_output(self):
        """Browse for merge output file."""
        filename = filedialog.asksaveasfilename(
            title="Save merged PDF as",
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        if filename:
            self.merge_output_path.set(filename)
    
    def merge_pdfs_action(self):
        """Execute PDF merging in a separate thread."""
        if not self.merge_files:
            messagebox.showwarning("No Files", "Please add PDF files to merge.")
            return
        
        # Update file order based on listbox
        ordered_files = []
        for i in range(self.merge_listbox.size()):
            filename = self.merge_listbox.get(i)
            # Find corresponding file path
            for file_path in self.merge_files:
                if os.path.basename(file_path) == filename:
                    ordered_files.append(file_path)
                    break
        
        output_path = self.merge_output_path.get()
        if not output_path:
            messagebox.showwarning("No Output", "Please specify an output file path.")
            return
        
        # Run in separate thread to avoid freezing UI
        thread = threading.Thread(
            target=self.merge_pdfs_thread,
            args=(ordered_files, output_path),
            daemon=True
        )
        thread.start()
    
    def merge_pdfs_thread(self, files, output_path):
        """Merge PDFs in a separate thread."""
        def progress_callback(current, total):
            progress = int((current / total) * 100)
            self.root.after(0, lambda: self.merge_progress.config(value=progress))
            self.root.after(0, lambda: self.merge_progress_label.config(
                text=f"Processing: {current}/{total} pages"
            ))
        
        self.root.after(0, lambda: self.merge_progress.config(value=0))
        self.root.after(0, lambda: self.merge_progress_label.config(text="Starting merge..."))
        
        success, error = PDFMerger.merge_pdfs(
            files,
            output_path,
            self.overwrite_var.get(),
            progress_callback
        )
        
        if success:
            self.root.after(0, lambda: self.merge_progress.config(value=100))
            self.root.after(0, lambda: self.merge_progress_label.config(text="Merge completed!"))
            messagebox.showinfo("Success", f"PDFs merged successfully!\nSaved to: {output_path}")
        else:
            self.root.after(0, lambda: self.merge_progress.config(value=0))
            self.root.after(0, lambda: self.merge_progress_label.config(text=""))
            messagebox.showerror("Error", f"Failed to merge PDFs:\n{error}")
    
    def select_split_file(self):
        """Select PDF file to split."""
        filename = filedialog.askopenfilename(
            title="Select PDF file to split",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        if filename:
            is_valid, error = PDFValidator.validate_pdf(filename)
            if is_valid:
                self.split_file = filename
                self.split_file_path.set(os.path.basename(filename))
                
                # Auto-set output directory
                if not self.split_output_dir.get():
                    default_dir = os.path.join(os.path.dirname(filename), "split_output")
                    self.split_output_dir.set(default_dir)
            else:
                messagebox.showerror("Invalid PDF", error)
    
    def browse_split_output_dir(self):
        """Browse for split output directory."""
        directory = filedialog.askdirectory(title="Select output directory")
        if directory:
            self.split_output_dir.set(directory)
    
    def parse_page_input(self, input_str):
        """Parse page input string into list of page numbers."""
        pages = []
        parts = input_str.replace(" ", "").split(",")
        
        for part in parts:
            if "-" in part:
                # Range
                try:
                    start, end = map(int, part.split("-"))
                    pages.extend(range(start, end + 1))
                except ValueError:
                    return None, f"Invalid range: {part}"
            else:
                # Single page
                try:
                    pages.append(int(part))
                except ValueError:
                    return None, f"Invalid page number: {part}"
        
        return sorted(set(pages)), None  # Remove duplicates and sort
    
    def split_pdf_action(self):
        """Execute PDF splitting in a separate thread."""
        if not self.split_file:
            messagebox.showwarning("No File", "Please select a PDF file to split.")
            return
        
        output_dir = self.split_output_dir.get()
        if not output_dir:
            messagebox.showwarning("No Output", "Please specify an output directory.")
            return
        
        mode = self.split_mode.get()
        
        # Run in separate thread
        thread = threading.Thread(
            target=self.split_pdf_thread,
            args=(mode,),
            daemon=True
        )
        thread.start()
    
    def split_pdf_thread(self, mode):
        """Split PDF in a separate thread."""
        output_dir = self.split_output_dir.get()
        
        def progress_callback(current, total):
            progress = int((current / total) * 100)
            self.root.after(0, lambda: self.split_progress.config(value=progress))
            self.root.after(0, lambda: self.split_progress_label.config(
                text=f"Processing: {current}/{total}"
            ))
        
        self.root.after(0, lambda: self.split_progress.config(value=0))
        self.root.after(0, lambda: self.split_progress_label.config(text="Starting split..."))
        
        if mode == "every":
            success, error, output_files = PDFSplitter.split_every_page(
                self.split_file,
                output_dir,
                "page",
                self.overwrite_var.get(),
                progress_callback
            )
            
            if success:
                self.root.after(0, lambda: self.split_progress.config(value=100))
                self.root.after(0, lambda: self.split_progress_label.config(text="Split completed!"))
                messagebox.showinfo(
                    "Success",
                    f"PDF split successfully!\n{len(output_files)} files created in:\n{output_dir}"
                )
            else:
                self.root.after(0, lambda: self.split_progress.config(value=0))
                self.root.after(0, lambda: self.split_progress_label.config(text=""))
                messagebox.showerror("Error", f"Failed to split PDF:\n{error}")
        
        elif mode == "range":
            try:
                start = int(self.range_start.get())
                end = int(self.range_end.get())
            except ValueError:
                messagebox.showerror("Error", "Invalid page range. Please enter numbers.")
                return
            
            output_path = os.path.join(output_dir, self.range_output_name.get())
            
            success, error = PDFSplitter.split_by_range(
                self.split_file,
                start,
                end,
                output_path,
                self.overwrite_var.get(),
                progress_callback
            )
            
            if success:
                self.root.after(0, lambda: self.split_progress.config(value=100))
                self.root.after(0, lambda: self.split_progress_label.config(text="Split completed!"))
                messagebox.showinfo("Success", f"PDF range extracted successfully!\nSaved to: {output_path}")
            else:
                self.root.after(0, lambda: self.split_progress.config(value=0))
                self.root.after(0, lambda: self.split_progress_label.config(text=""))
                messagebox.showerror("Error", f"Failed to split PDF:\n{error}")
        
        elif mode == "pages":
            pages, error = self.parse_page_input(self.pages_input.get())
            if error:
                messagebox.showerror("Error", error)
                return
            
            if not pages:
                messagebox.showwarning("No Pages", "Please specify at least one page number.")
                return
            
            success, error, output_files = PDFSplitter.split_by_pages(
                self.split_file,
                pages,
                output_dir,
                "page",
                self.overwrite_var.get(),
                progress_callback
            )
            
            if success:
                self.root.after(0, lambda: self.split_progress.config(value=100))
                self.root.after(0, lambda: self.split_progress_label.config(text="Split completed!"))
                messagebox.showinfo(
                    "Success",
                    f"PDF pages extracted successfully!\n{len(output_files)} files created in:\n{output_dir}"
                )
            else:
                self.root.after(0, lambda: self.split_progress.config(value=0))
                self.root.after(0, lambda: self.split_progress_label.config(text=""))
                messagebox.showerror("Error", f"Failed to split PDF:\n{error}")


def main():
    """Main entry point for GUI application."""
    root = tk.Tk()
    app = PDFMergerGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()

