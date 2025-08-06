#!/usr/bin/env python3
"""
Artist Data Collector GUI
A comprehensive tool for collecting artist discography, lyrics, and biographical data
for LLM training purposes with proper timestamps and metadata.
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, filedialog, messagebox
import threading
import json
import os
from datetime import datetime
from data_collector import ArtistDataCollector

class ArtistDataCollectorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Artist Data Collector for LLM Training")
        self.root.geometry("900x700")
        
        # Initialize the data collector
        self.collector = ArtistDataCollector()
        
        # Create the GUI
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the main user interface"""
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Artist input section
        ttk.Label(main_frame, text="Artist Name:", font=("Arial", 12, "bold")).grid(
            row=0, column=0, sticky=tk.W, pady=(0, 5)
        )
        
        self.artist_var = tk.StringVar()
        self.artist_entry = ttk.Entry(main_frame, textvariable=self.artist_var, width=50)
        self.artist_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=(0, 5))
        
        # Options frame
        options_frame = ttk.LabelFrame(main_frame, text="Collection Options", padding="10")
        options_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
        options_frame.columnconfigure(0, weight=1)
        options_frame.columnconfigure(1, weight=1)
        
        # Checkboxes for what to collect
        self.collect_lyrics = tk.BooleanVar(value=True)
        self.collect_bio = tk.BooleanVar(value=True)
        self.include_timestamps = tk.BooleanVar(value=True)
        self.include_album_titles = tk.BooleanVar(value=True)
        
        ttk.Checkbutton(options_frame, text="Collect Lyrics & Discography", 
                       variable=self.collect_lyrics).grid(row=0, column=0, sticky=tk.W)
        ttk.Checkbutton(options_frame, text="Collect Biography Data", 
                       variable=self.collect_bio).grid(row=0, column=1, sticky=tk.W)
        ttk.Checkbutton(options_frame, text="Include Release Timestamps", 
                       variable=self.include_timestamps).grid(row=1, column=0, sticky=tk.W)
        ttk.Checkbutton(options_frame, text="Include Album Titles", 
                       variable=self.include_album_titles).grid(row=1, column=1, sticky=tk.W)
        
        # Output directory selection
        output_frame = ttk.Frame(main_frame)
        output_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
        output_frame.columnconfigure(1, weight=1)
        
        ttk.Label(output_frame, text="Output Directory:").grid(row=0, column=0, sticky=tk.W)
        self.output_dir_var = tk.StringVar(value=os.getcwd())
        ttk.Entry(output_frame, textvariable=self.output_dir_var, state="readonly").grid(
            row=0, column=1, sticky=(tk.W, tk.E), padx=(5, 5)
        )
        ttk.Button(output_frame, text="Browse", command=self.browse_output_dir).grid(
            row=0, column=2
        )
        
        # Control buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=(20, 0))
        
        self.start_button = ttk.Button(button_frame, text="Start Collection", 
                                     command=self.start_collection, style="Accent.TButton")
        self.start_button.pack(side=tk.LEFT, padx=(0, 10))
        
        self.stop_button = ttk.Button(button_frame, text="Stop", 
                                    command=self.stop_collection, state="disabled")
        self.stop_button.pack(side=tk.LEFT)
        
        # Progress section
        progress_frame = ttk.LabelFrame(main_frame, text="Progress", padding="10")
        progress_frame.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(20, 0))
        progress_frame.columnconfigure(0, weight=1)
        progress_frame.rowconfigure(1, weight=1)
        
        # Progress bar
        self.progress_var = tk.StringVar(value="Ready to start...")
        ttk.Label(progress_frame, textvariable=self.progress_var).grid(row=0, column=0, sticky=tk.W)
        
        self.progress_bar = ttk.Progressbar(progress_frame, mode='indeterminate')
        self.progress_bar.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(5, 10))
        
        # Log output
        self.log_text = scrolledtext.ScrolledText(progress_frame, height=15, width=80)
        self.log_text.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights for resizing
        main_frame.rowconfigure(4, weight=1)
        
        # Bind Enter key to start collection
        self.artist_entry.bind('<Return>', lambda e: self.start_collection())
        
        self.collection_thread = None
        self.stop_requested = False
        
    def browse_output_dir(self):
        """Browse for output directory"""
        directory = filedialog.askdirectory(initialdir=self.output_dir_var.get())
        if directory:
            self.output_dir_var.set(directory)
    
    def log_message(self, message):
        """Add a message to the log with timestamp"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        self.log_text.insert(tk.END, log_entry)
        self.log_text.see(tk.END)
        self.root.update_idletasks()
    
    def start_collection(self):
        """Start the data collection process"""
        artist_name = self.artist_var.get().strip()
        if not artist_name:
            messagebox.showerror("Error", "Please enter an artist name")
            return
        
        # Disable start button, enable stop button
        self.start_button.config(state="disabled")
        self.stop_button.config(state="normal")
        self.progress_bar.start()
        
        # Clear log
        self.log_text.delete(1.0, tk.END)
        
        # Reset stop flag
        self.stop_requested = False
        
        # Start collection in a separate thread
        self.collection_thread = threading.Thread(
            target=self.run_collection,
            args=(artist_name,),
            daemon=True
        )
        self.collection_thread.start()
    
    def stop_collection(self):
        """Stop the data collection process"""
        self.stop_requested = True
        self.collector.stop()
        self.log_message("Stop requested...")
        
    def run_collection(self, artist_name):
        """Run the data collection process"""
        try:
            self.progress_var.set(f"Collecting data for {artist_name}...")
            
            # Configure collection options
            options = {
                'collect_lyrics': self.collect_lyrics.get(),
                'collect_bio': self.collect_bio.get(),
                'include_timestamps': self.include_timestamps.get(),
                'include_album_titles': self.include_album_titles.get(),
                'output_dir': self.output_dir_var.get()
            }
            
            # Set callback for progress updates
            self.collector.set_progress_callback(self.log_message)
            
            # Run collection
            result = self.collector.collect_artist_data(artist_name, options)
            
            if not self.stop_requested:
                if result['success']:
                    self.log_message("✅ Collection completed successfully!")
                    self.log_message(f"📁 Files saved to: {options['output_dir']}")
                    if result.get('files_created'):
                        for file_path in result['files_created']:
                            self.log_message(f"   • {os.path.basename(file_path)}")
                else:
                    self.log_message(f"❌ Collection failed: {result.get('error', 'Unknown error')}")
            
        except Exception as e:
            self.log_message(f"❌ Error during collection: {str(e)}")
        
        finally:
            # Re-enable controls
            self.root.after(0, self.collection_finished)
    
    def collection_finished(self):
        """Clean up after collection is finished"""
        self.start_button.config(state="normal")
        self.stop_button.config(state="disabled")
        self.progress_bar.stop()
        self.progress_var.set("Collection finished")

def main():
    """Main application entry point"""
    root = tk.Tk()
    
    # Use default tkinter - no need for themes
    root.style = ttk.Style()
    
    app = ArtistDataCollectorGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
