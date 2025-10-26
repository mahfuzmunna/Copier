import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import tkinter.scrolledtext as scrolledtext
import pyperclip
import os
from pathlib import Path

class TextFileViewer:
    def __init__(self, root):
        self.root = root
        self.root.title("Multi-File Text Viewer")
        self.root.geometry("800x600")

        # Create main frame
        main_frame = ttk.Frame(root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Configure grid weights for resizing
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(1, weight=1)

        # Button frame
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        button_frame.columnconfigure(0, weight=1)
        button_frame.columnconfigure(1, weight=1)
        button_frame.columnconfigure(2, weight=1)

        # File selection button
        self.select_button = ttk.Button(
            button_frame,
            text="Select Files",
            command=self.select_files
        )
        self.select_button.grid(row=0, column=0, sticky=tk.W, padx=(0, 5))

        # Folder selection button
        self.folder_button = ttk.Button(
            button_frame,
            text="Select Folder",
            command=self.select_folder
        )
        self.folder_button.grid(row=0, column=1, sticky=tk.EW, padx=5)

        # Copy to clipboard button
        self.copy_button = ttk.Button(
            button_frame,
            text="Copy All to Clipboard",
            command=self.copy_to_clipboard,
            state="disabled"
        )
        self.copy_button.grid(row=0, column=2, sticky=tk.E, padx=(5, 0))

        # File extensions filter
        filter_frame = ttk.Frame(main_frame)
        filter_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))

        ttk.Label(filter_frame, text="File extensions (comma-separated):").grid(row=0, column=0, sticky=tk.W)

        self.extensions_var = tk.StringVar(value=".txt,.kt,.java,.py,.js,.html,.css,.xml,.json,.md,.cpp,.c,.h,.cs,.php,.rb,.go,.rs,.swift")
        self.extensions_entry = ttk.Entry(filter_frame, textvariable=self.extensions_var, width=50)
        self.extensions_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(5, 0))

        filter_frame.columnconfigure(1, weight=1)

        # Text area with scrollbar
        self.text_area = scrolledtext.ScrolledText(
            main_frame,
            wrap=tk.WORD,
            width=80,
            height=25
        )
        self.text_area.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Status label
        self.status_label = ttk.Label(main_frame, text="No files selected")
        self.status_label.grid(row=3, column=0, columnspan=2, sticky=tk.W, pady=(10, 0))

        # Store file contents
        self.file_contents = ""
        self.all_files = []

    def get_file_extensions(self):
        """Get the list of file extensions from the entry field"""
        extensions_text = self.extensions_var.get().strip()
        if not extensions_text:
            return [".txt"]  # Default to .txt if empty

        extensions = [ext.strip() for ext in extensions_text.split(",")]
        # Ensure extensions start with a dot
        return [ext if ext.startswith('.') else f'.{ext}' for ext in extensions if ext]

    def select_files(self):
        """Open file dialog to select multiple files"""
        file_extensions = self.get_file_extensions()

        # Create file type filters
        file_types = []
        for ext in file_extensions:
            file_types.append((f"{ext[1:].upper()} files", f"*{ext}"))
        file_types.append(("All files", "*.*"))

        file_paths = filedialog.askopenfilenames(
            title="Select files",
            filetypes=file_types
        )

        if file_paths:
            self.load_files(file_paths)

    def select_folder(self):
        """Open folder dialog to select a folder and load all text files recursively"""
        folder_path = filedialog.askdirectory(title="Select folder")

        if folder_path:
            self.load_folder(folder_path)

    def load_folder(self, folder_path):
        """Load all text files from folder and subfolders recursively"""
        file_extensions = self.get_file_extensions()

        try:
            all_files = []
            for ext in file_extensions:
                # Use pathlib to find all files with the given extension recursively
                pattern = f"**/*{ext}" if ext != ".*" else "**/*"
                files = list(Path(folder_path).glob(pattern))
                all_files.extend(files)

            # Remove duplicates and convert to strings
            file_paths = list(set(str(f) for f in all_files))
            file_paths.sort()  # Sort alphabetically

            if file_paths:
                self.load_files(file_paths)
            else:
                messagebox.showinfo("No files found",
                                    f"No files with extensions {', '.join(file_extensions)} found in the selected folder.")
                self.status_label.config(text="No matching files found")

        except Exception as e:
            messagebox.showerror("Error", f"Error scanning folder: {str(e)}")
            self.status_label.config(text="Error scanning folder")

    def is_text_file(self, file_path):
        """Check if file is likely a text file by reading first few bytes"""
        try:
            with open(file_path, 'rb') as file:
                chunk = file.read(1024)
                # Check if file contains null bytes (binary files often do)
                if b'\0' in chunk:
                    return False
                # Try to decode as UTF-8 to check if it's text
                chunk.decode('utf-8', errors='ignore')
                return True
        except:
            return False

    def load_files(self, file_paths):
        """Load and display contents of selected files"""
        self.file_contents = ""
        all_content = ""
        self.all_files = []
        loaded_count = 0
        file_extensions = self.get_file_extensions()

        try:
            for file_path in file_paths:
                # Check file extension
                file_ext = Path(file_path).suffix.lower()
                if file_extensions and file_ext not in file_extensions and ".*" not in file_extensions:
                    continue

                # Additional check for text files
                if not self.is_text_file(file_path):
                    continue

                try:
                    with open(file_path, 'r', encoding='utf-8') as file:
                        content = file.read()
                        # Add file header
                        all_content += f"--- File: {file_path} ---\n"
                        all_content += content
                        all_content += "\n\n" + "="*50 + "\n\n"

                        # Store for clipboard
                        self.file_contents += f"// From: {file_path}\n"
                        self.file_contents += content
                        self.file_contents += "\n\n"

                        self.all_files.append(file_path)
                        loaded_count += 1

                except UnicodeDecodeError:
                    # Try with different encoding
                    try:
                        with open(file_path, 'r', encoding='latin-1') as file:
                            content = file.read()
                            all_content += f"--- File: {file_path} (latin-1 encoding) ---\n"
                            all_content += content
                            all_content += "\n\n" + "="*50 + "\n\n"

                            self.file_contents += f"// From: {file_path}\n"
                            self.file_contents += content
                            self.file_contents += "\n\n"

                            self.all_files.append(file_path)
                            loaded_count += 1
                    except:
                        continue  # Skip file if both encodings fail
                except:
                    continue  # Skip file if there's any error reading it

            # Update text area
            self.text_area.delete(1.0, tk.END)
            if all_content:
                self.text_area.insert(1.0, all_content)
                # Enable copy button
                self.copy_button.config(state="normal")
                # Update status
                self.status_label.config(text=f"Loaded {loaded_count} file(s) out of {len(file_paths)} selected")
            else:
                self.status_label.config(text="No readable text files found")
                self.copy_button.config(state="disabled")

        except Exception as e:
            messagebox.showerror("Error", f"Error reading files: {str(e)}")
            self.status_label.config(text="Error loading files")

    def copy_to_clipboard(self):
        """Copy all text content to clipboard"""
        try:
            if self.file_contents:
                pyperclip.copy(self.file_contents)
                self.status_label.config(text=f"Text from {len(self.all_files)} files copied to clipboard!")
            else:
                messagebox.showwarning("Warning", "No text to copy")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to copy to clipboard: {str(e)}")

def main():
    root = tk.Tk()
    app = TextFileViewer(root)
    root.mainloop()

if __name__ == "__main__":
    main()