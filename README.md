# USB Read-Only Locker using VeraCrypt

A simple Python GUI tool to create a password-protected, read-only VeraCrypt container on a USB drive.

## Features
- Auto-detects USB drives (Windows only)
- Creates encrypted VeraCrypt containers
- Allows writable mounting for file copying
- Re-mounts as read-only for safe sharing

## Requirements
- [VeraCrypt](https://www.veracrypt.fr/en/Downloads.html) installed and added to system PATH
- Python 3.8+
- Dependencies: `PySimpleGUI`, `psutil`

## Installation
```bash
pip install -r requirements.txt
```

## Usage
```bash
python usb_lock_gui_autodetect.py
```

1. Insert a USB drive
2. Run the tool
3. Select USB, name the container, set password and size
4. Copy files after creation
5. Mount as read-only before sharing

## License
MIT License
