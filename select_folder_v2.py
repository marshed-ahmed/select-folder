"""Copy .smt / .tif / .traces files from a folder tree into a parallel
"<folder>_traces" tree, next to the original (default) or in another
destination. Python version of SelectFolder.m.

Run with:  python select_folder_v2.py
"""
import os
import queue
import shutil
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, scrolledtext, ttk

# label in the window, file extension, extra subfolder in the destination
FILE_TYPES = [
    ("smt files (.smt)", ".smt", ""),
    ("tiff files (.tif)", ".tif", ""),
    ("PDF files", ".pdf", ""),
    ("traces files (.traces)", ".traces", "Old_style_traces"),
]


# ---------------------------------------------------------------- copying
def clean_path(text):
    """Turn pasted text into a Path, dropping spaces and surrounding quotes."""
    return Path(text.strip().strip("\"'").strip())


def copy_tree(src, jobs, dest=None, log=print, progress=lambda done, total: None):
    """Copy matching files; jobs is a list of (extension, subfolder).

    Returns (destination folder, files copied, files that failed).
    """
    src = Path(src).resolve()
    if not src.is_dir():
        raise ValueError(f"Not a folder: {src}")
    if not src.name:
        raise ValueError("Please choose a folder, not a whole drive.")
    parent = Path(dest).resolve() if dest else src.parent
    dst_root = parent / (src.name + "_traces")
    if src in dst_root.parents:
        raise ValueError("The destination can't be inside the source folder.")

    # Each entry is (folder path, names of the files directly inside it)
    folders = [(Path(root), files) for root, _, files in os.walk(src)]
    copied = failed = 0

    for i, (folder, files) in enumerate(folders, start=1):
        for ext, subfolder in jobs if files else []:
            matches = [f for f in files if f.lower().endswith(ext)]
            if not matches:
                log(f"No {ext} files in {folder}")
                continue

            dst = dst_root / folder.relative_to(src) / subfolder
            done_here = 0
            for name in matches:
                try:
                    dst.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(folder / name, dst / name)
                    done_here += 1
                except OSError as err:
                    failed += 1
                    log(f"FAILED {folder / name}: {err}")
            copied += done_here
            log(f"Copied {done_here} {ext} file(s) from {folder}")
        progress(i, len(folders))

    return dst_root, copied, failed


# ----------------------------------------------------------------- window
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Select Folder")
        self.minsize(620, 420)
        self.columnconfigure(0, weight=1)
        self.rowconfigure(6, weight=1)
        self.messages = queue.Queue()  # worker thread -> window

        ttk.Label(self, text="Paste the folder path:").grid(
            row=0, column=0, columnspan=2, sticky="w", padx=10, pady=(10, 2))
        self.path = tk.StringVar()
        entry = ttk.Entry(self, textvariable=self.path)
        entry.grid(row=1, column=0, sticky="ew", padx=(10, 5))
        entry.bind("<Return>", lambda event: self.start())
        entry.focus()
        ttk.Button(self, text="Browse...", command=self.browse).grid(
            row=1, column=1, padx=(0, 10))

        options = ttk.Frame(self)
        options.grid(row=2, column=0, columnspan=2, sticky="ew", padx=10, pady=8)
        self.checks = []
        for label, ext, subfolder in FILE_TYPES:
            var = tk.BooleanVar(value=True)
            ttk.Checkbutton(options, text=label, variable=var).pack(
                side="left", padx=(0, 15))
            self.checks.append((var, ext, subfolder))
        self.run_button = ttk.Button(options, text="Copy files", command=self.start)
        self.run_button.pack(side="right")

        self.use_dest = tk.BooleanVar(value=False)  # unticked = default
        ttk.Checkbutton(self, text="Copy to another destination",
                        variable=self.use_dest, command=self.toggle_dest).grid(
            row=3, column=0, sticky="w", padx=10)
        self.dest = tk.StringVar()
        self.dest_box = ttk.Combobox(self, textvariable=self.dest, state="disabled")
        self.dest_box.grid(row=4, column=0, sticky="ew", padx=(10, 5), pady=(2, 8))
        self.dest_button = ttk.Button(self, text="Browse...",
                                      command=self.browse_dest, state="disabled")
        self.dest_button.grid(row=4, column=1, padx=(0, 10), pady=(2, 8))

        self.bar = ttk.Progressbar(self)
        self.bar.grid(row=5, column=0, columnspan=2, sticky="ew", padx=10)
        self.output = scrolledtext.ScrolledText(self, height=14, state="disabled")
        self.output.grid(row=6, column=0, columnspan=2, sticky="nsew", padx=10, pady=10)

    def browse(self):
        folder = filedialog.askdirectory(title="Choose a folder")
        if folder:  # empty if cancelled
            self.path.set(folder)

    def toggle_dest(self):
        state = ["!disabled"] if self.use_dest.get() else ["disabled"]
        self.dest_box.state(state)
        self.dest_button.state(state)

    def browse_dest(self):
        folder = filedialog.askdirectory(title="Choose the destination")
        if folder:
            self.dest.set(folder)

    def write(self, text):
        self.output.configure(state="normal")
        self.output.insert("end", text + "\n")
        self.output.see("end")
        self.output.configure(state="disabled")

    def start(self):
        if self.run_button.instate(["disabled"]):
            return  # already running
        if not self.path.get().strip():
            messagebox.showerror("No folder", "Please paste or choose a folder.")
            return
        src = clean_path(self.path.get())
        jobs = [(ext, sub) for var, ext, sub in self.checks if var.get()]
        if not src.is_dir():
            messagebox.showerror("Folder not found", f"This folder does not exist:\n{src}")
            return
        if not jobs:
            messagebox.showerror("Nothing selected", "Tick at least one file type.")
            return

        dest = None
        if self.use_dest.get():
            text = self.dest.get().strip()
            if not text or not clean_path(text).is_dir():
                messagebox.showerror("Destination",
                                     "Choose an existing destination folder.")
                return
            dest = clean_path(text)
            # remember it in the dropdown, newest first
            old = [p for p in self.dest_box["values"] if p != str(dest)]
            self.dest_box["values"] = [str(dest), *old]

        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.configure(state="disabled")
        self.bar["value"] = 0
        self.run_button.state(["disabled"])
        # Copy in a second thread so the window doesn't freeze
        threading.Thread(target=self.work, args=(src, jobs, dest), daemon=True).start()
        self.after(100, self.check_messages)

    def work(self, src, jobs, dest):
        """Runs in the second thread: only talks to the window via the queue."""
        try:
            result = copy_tree(
                src, jobs, dest=dest,
                log=lambda text: self.messages.put(("log", text)),
                progress=lambda done, total: self.messages.put(
                    ("progress", 100 * done / total)))
            self.messages.put(("done", result))
        except Exception as err:
            self.messages.put(("error", str(err)))

    def check_messages(self):
        for _ in range(200):  # limit per pass keeps the window responsive
            try:
                kind, value = self.messages.get_nowait()
            except queue.Empty:
                break
            if kind == "log":
                self.write(value)
            elif kind == "progress":
                self.bar["value"] = value
            else:
                self.run_button.state(["!disabled"])
                if kind == "error":
                    messagebox.showerror("Error", value)
                    return
                dst, copied, failed = value
                summary = f"Copied {copied} file(s)."
                if copied:
                    summary += f"\nSaved in: {dst}"
                if failed:
                    summary += f"\n{failed} file(s) failed - see the log."
                self.write("\n" + summary)
                show = messagebox.showwarning if failed else messagebox.showinfo
                show("Done", summary)
                return
        self.after(100, self.check_messages)


if __name__ == "__main__":
    App().mainloop()
