# select-folder
A Python version of the MATLAB GUI SelectFolder.m

# Select Folder: copy trace files

`select_folder.py` is a small desktop tool that copies `.smt`, `.tif` and `.traces` files out of a folder and all its subfolders into a matching `_traces` folder. It is a Python version of the MATLAB GUI `SelectFolder.m`.

## Features

- Paste a folder path or use **Browse...**
- Choose which file types to copy
- Keeps the subfolder structure
- Shows a progress bar and a log of what was copied or failed
- Leaves the original files unchanged

## Output

The destination is created next to the folder you select. For `E:\movies\exp1`:

```
E:\movies\
├── exp1\                      (original, unchanged)
│   └── day1\
│       ├── a.smt
│       ├── b.tif
│       └── c.traces
└── exp1_traces\               (created by the tool)
    └── day1\
        ├── a.smt
        ├── b.tif
        └── Old_style_traces\
            └── c.traces
```

## Requirements

- Python 3 with `tkinter` (included by default in the python.org Windows installer)
- No `pip install` needed
- Git, only if you want to clone the repository

Check your setup in PowerShell:

```powershell
python --version
python -m tkinter   # a small test window should open
```

If `python` is not recognized, try `py` instead.

## Get the script from GitHub

**Option 1: clone the repository**

```powershell
git clone https://github.com/marshed-ahmed/select-folder.git
cd select-folder
```

To update it later, run `git pull` inside that folder.

**Option 2: download only the script** (public repositories)

```powershell
Invoke-WebRequest -Uri "https://raw.githubusercontent.com/marshed-ahmed/select-folder/main/select_folder.py" -OutFile "select_folder.py"
```

This assumes the file is at the top level of the `main` branch.

## Run

From the folder that contains the script:

```powershell
python .\select_folder.py
```

1. Paste the folder path, or click **Browse...**. Surrounding quotes are fine.
2. Tick the file types to copy (all are ticked at the start).
3. Click **Copy files**.
4. Check the log and the summary message.

## Notes

- Running the tool again **overwrites** files of the same name in the `_traces` folder.
- Only the listed extensions are matched (upper or lower case). `.tiff` is not included.
- A whole drive such as `E:\` cannot be selected. Choose a folder.

To add a file type, add a line to `FILE_TYPES` near the top of the script:

```python
("tiff files (.tiff)", ".tiff", ""),
```

**## Troubleshooting
 
| Problem | What to try |
|---|---|
| `git` is not recognized | See [below](#git-is-not-recognized) |
| `python` is not recognized | Use `py .\select_folder.py`, or install Python and add it to PATH |
| `No module named 'tkinter'` | Re-run the Python installer and enable **tcl/tk and IDLE** |
| `can't open file` | Use `cd` to go to the folder that contains the script |
| Download returns 404 | Check the username, repository, branch and file path. Private repositories also return 404, so clone instead |
 
### `git` is not recognized
 
```
git : The term 'git' is not recognized as the name of a cmdlet, function, script file, or operable program.
```
 
Git is not installed, or PowerShell cannot find it. Install it:
 
```powershell
winget install --id Git.Git -e --source winget
```
 
Close PowerShell, open a new window, then check and clone:
 
```powershell
git --version
git clone https://github.com/marshed-ahmed/select-folder.git
```
 
If `winget` is not recognized, use the installer from https://git-scm.com/download/win. On a work or university computer, you may need to ask IT.
 
To skip Git, use **Code > Download ZIP** on the repository page and extract it, or use the single-file download under [Get the script from GitHub](#get-the-script-from-github).**

| Problem | What to try |
|---|---|
| `python` is not recognized | Use `py .\select_folder.py`, or install Python and add it to PATH |
| `No module named 'tkinter'` | Re-run the Python installer and enable **tcl/tk and IDLE** |
| `can't open file` | Use `cd` to go to the folder that contains the script |
| Download returns 404 | Check the username, repository, branch and file path. Private repositories also return 404, so clone instead |
