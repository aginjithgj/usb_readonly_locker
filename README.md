# USB Read-Only Locker using VeraCrypt

> [!WARNING]
> **Disclaimer — AI-Generated & Unreviewed Code**
>
> This code is **completely AI-generated** and I have **not personally reviewed it**. I am currently just testing usability. Please **be responsible** when using this app: review the code yourself before running it, back up any important data, do not rely on it for critical security needs, and use it at your own risk.

A simple Python GUI tool to create a password-protected, read-only VeraCrypt container on a USB drive.

## Features
- Cross-platform support (Windows, Linux, macOS)
- Auto-detects removable USB drives (with manual folder browse and refresh)
- Creates encrypted VeraCrypt containers using OS-specific CLI syntax (`VeraCrypt Format.exe` / `VeraCrypt.exe` on Windows, `veracrypt --text` on Linux/macOS)
- Allows writable mounting for file copying
- Re-mounts as read-only for safe sharing
- Passes passwords via `--stdin` on Linux/macOS so they are not exposed in process arguments

## Requirements
- [VeraCrypt](https://www.veracrypt.fr/en/Downloads.html) installed (on `PATH`, or in standard install locations on Windows/macOS)
- Python 3.8+ with standard-library `tkinter` (on Debian/Ubuntu, install `python3-tk` if missing)
- Dependency: `psutil`

## Installation
```bash
pip install -r requirements.txt
```

## Usage
```bash
python usb_lock_gui_autodetect.py
```

For Windows `.exe` packaging and installing into `C:\Program Files`, see the **[Windows Installation Guide](WINDOWS_INSTALL_GUIDE.md)**.

1. Insert a USB drive (or click **Browse...** to choose its folder)
2. Run the tool
3. Select the USB drive, set the container name, size (MB), and password
4. Choose a mount target:
   - **Windows**: a free drive letter (e.g., `X:`)
   - **Linux/macOS**: optional mount directory (leave blank to use VeraCrypt's default mount directory; when unmounting with a blank directory, the selected container path is used)
5. Click **Create and Mount (Writable)**, copy your files, then click **Unmount**
6. Click **Mount as Read-Only** before sharing

> **Note:** On Linux/macOS, mounting and unmounting VeraCrypt volumes typically requires elevated privileges (e.g., `sudo`). On Windows, `VeraCrypt Format.exe` and `VeraCrypt.exe` do not accept passwords over stdin, so passwords are passed via `/password` and `/p`.

## License
MIT License
