# Windows Installation Guide — USB Read-Only Locker

> [!WARNING]
> **Disclaimer — AI-Generated & Unreviewed Code**
>
> This application, its installer script, and build workflow are **completely AI-generated** and have **not been personally reviewed** by the author. They are currently only being tested for usability. Please **be responsible** when using this app: review the source code before running it, back up any important data, do not rely on it for critical security needs, and use it at your own risk.

---

## Before You Start (Required on Every PC)

This app is a wrapper around **VeraCrypt**. VeraCrypt is **not** bundled inside the installer or `.exe`.

1. Download **VeraCrypt** for Windows from the official site:  
   https://www.veracrypt.fr/en/Downloads.html
2. Run the VeraCrypt installer and finish setup using the default location (`C:\Program Files\VeraCrypt\`).
   - USB Read-Only Locker automatically checks `PATH`, `C:\Program Files\VeraCrypt\`, and `C:\Program Files (x86)\VeraCrypt\`.

---

## Method 1: Install Using GitHub Actions (No Python Needed)

If this branch is pushed to GitHub, GitHub Actions can build the Windows installer automatically.

1. Open the repository on GitHub and click the **Actions** tab.
2. Select **Build Windows Executable & Installer** from the left sidebar.
3. Click the latest successful run (or click **Run workflow** to start a new build).
4. Scroll down to **Artifacts** and download:
   - **`USBReadOnlyLocker-Setup`** (recommended) — contains `USBReadOnlyLocker-Setup.exe`, which installs to `C:\Program Files\USBReadOnlyLocker\`
   - **`USBReadOnlyLocker-exe`** (portable) — contains `USBReadOnlyLocker.exe`
5. Extract the downloaded `.zip` file.
6. Double-click **`USBReadOnlyLocker-Setup.exe`**.
7. If Windows SmartScreen displays *"Windows protected your PC"*:
   - Click **More info** → **Run anyway** *(only if you built it yourself or trust the source)*.
8. Approve the Administrator (UAC) prompt so it can install into `C:\Program Files\USBReadOnlyLocker`.
9. Follow the wizard prompts:
   - Choose whether to create a **Desktop shortcut**.
   - Click **Install** → **Finish**.

> **Note:** If VeraCrypt is not installed yet, the installer will show a reminder popup. You can still finish installing, then install VeraCrypt before opening the app.

---

## Method 2: Build the `.exe` and Installer Yourself on Windows

### Step 1 — Install Python
1. Download Python 3.12 (or 3.8+) from https://www.python.org/downloads/windows/
2. On the first installer screen, check **Add python.exe to PATH**.
3. Make sure **tcl/tk and IDLE** stays checked (required for `tkinter`).
4. Finish installation.

### Step 2 — Get the Project Files
Clone the `windows-installer` branch (or download and extract the ZIP from GitHub):

```powershell
git clone -b windows-installer https://github.com/aginjithgj/usb_readonly_locker.git
cd usb_readonly_locker
```

### Step 3 — Build `USBReadOnlyLocker.exe` with PyInstaller
Open **PowerShell** inside the `usb_readonly_locker` folder and run:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt pyinstaller
pyinstaller --onefile --windowed --clean --name USBReadOnlyLocker usb_lock_gui_autodetect.py
```

When finished, you will find:

```text
dist\USBReadOnlyLocker.exe
```

### Step 4 — Install into `C:\Program Files`

Choose **either** Option A (quick copy) or Option B (full Windows installer).

#### Option A: Copy Manually to `C:\Program Files`
Open **PowerShell as Administrator** inside the repo folder and run:

```powershell
New-Item -ItemType Directory -Path "C:\Program Files\USBReadOnlyLocker" -Force
Copy-Item "dist\USBReadOnlyLocker.exe" "C:\Program Files\USBReadOnlyLocker\" -Force
```

To add a Desktop shortcut:
1. Open File Explorer and go to `C:\Program Files\USBReadOnlyLocker\`.
2. Right-click `USBReadOnlyLocker.exe`.
3. Select **Show more options** (Windows 11) → **Send to** → **Desktop (create shortcut)**.

#### Option B: Build `USBReadOnlyLocker-Setup.exe` with Inno Setup
1. Install **Inno Setup** (free) from https://jrsoftware.org/isinfo.php
2. Run the compiler from PowerShell inside the repo folder:

   ```powershell
   & "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" "installer\usb_readonly_locker.iss"
   ```
   *(If you installed Inno Setup 7 or a 64-bit edition, use `C:\Program Files\Inno Setup 7\ISCC.exe` or open `installer\usb_readonly_locker.iss` in the Inno Setup Compiler app and press **F9**.)*

3. Run the generated installer:

   ```text
   installer_output\USBReadOnlyLocker-Setup.exe
   ```

This installs the app to `C:\Program Files\USBReadOnlyLocker\`, creates a Start Menu entry (and optional Desktop shortcut), and registers it in Windows **Installed apps**.

---

## Using the App on Windows

1. Insert a USB flash drive.
2. Open **USB Read-Only Locker** from the Start Menu or Desktop shortcut.
3. Confirm the USB drive appears in **Select USB Drive** (or click **Refresh** / **Browse...**).
4. Enter:
   - **Container File Name** (e.g., `secure.vc`)
   - **Container Size (MB)** (whole number, e.g., `100`)
   - **Password** (choose a strong password and store it safely — lost passwords cannot be recovered)
   - **Mount Drive Letter** (unused letter, e.g., `X:`)
5. Click **Create and Mount (Writable)**.
6. Open the mounted drive letter (e.g., `X:\`) in File Explorer and copy your files into it.
7. Close any open files/windows inside the mounted drive, then click **Unmount**.
8. Before sharing the USB drive, click **Mount as Read-Only** to verify read-only access.

---

## Uninstalling

- **If installed with `USBReadOnlyLocker-Setup.exe`:**
  - Open Windows **Settings → Apps → Installed apps**, find **USB Read-Only Locker**, and click **Uninstall**.
- **If copied manually:**
  - Delete `C:\Program Files\USBReadOnlyLocker` (requires Administrator) and remove any shortcut you created.

*(Uninstalling the app does **not** delete your `.vc` container files on your USB drive or uninstall VeraCrypt.)*

---

## Troubleshooting

| Issue | What to Do |
| --- | --- |
| **"VeraCrypt executable not found"** | Install VeraCrypt from https://www.veracrypt.fr/en/Downloads.html and verify `C:\Program Files\VeraCrypt\VeraCrypt.exe` exists. |
| **Antivirus flags `USBReadOnlyLocker.exe`** | Unsigned PyInstaller `--onefile` executables sometimes trigger false positives. You can rebuild with `--onedir` instead of `--onefile`, or run directly from source with `python usb_lock_gui_autodetect.py`. |
| **Windows SmartScreen warning** | Click **More info → Run anyway** only for executables you built yourself or trust. |
| **Drive does not appear in dropdown** | Click **Refresh**, or click **Browse...** and pick your USB drive root (e.g., `E:\`). Optical/CD-ROM drives are intentionally excluded. |
| **Unmount fails ("volume in use")** | Close all File Explorer windows and programs using files on the mounted drive letter, then try **Unmount** again. |
| **Password visibility note on Windows** | Windows VeraCrypt CLI (`VeraCrypt Format.exe` / `VeraCrypt.exe`) does not accept passwords over `stdin`, so passwords are passed via `/password` and `/p` when creating or mounting. |
