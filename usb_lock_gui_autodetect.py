# ==============================================================================
# WARNING / DISCLAIMER:
# This code is TOTALLY AI-GENERATED and has NOT been reviewed by the author.
# It is currently only being tested for usability.
# Please be responsible when using this app: review the code before running it,
# back up important data, and use it at your own risk.
# ==============================================================================
"""Cross-platform Tkinter GUI for creating and mounting VeraCrypt containers on USB drives."""

import os
import re
import shutil
import subprocess
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from typing import List, Optional, Tuple

import psutil

EXCLUDED_FS_TYPES = {"iso9660", "udf", "squashfs", "tmpfs", "devtmpfs"}
EXCLUDED_OPTS = {"cdrom"}


def _platform_name(platform: Optional[str] = None) -> str:
    return sys.platform if platform is None else platform


def is_windows(platform: Optional[str] = None) -> bool:
    return _platform_name(platform) == "win32"


def is_macos(platform: Optional[str] = None) -> bool:
    return _platform_name(platform) == "darwin"


def find_veracrypt_executable(for_create: bool = False, platform: Optional[str] = None) -> str:
    """Return the platform-appropriate VeraCrypt executable path or default binary name."""
    plat = _platform_name(platform)

    if is_windows(plat):
        candidates = (
            ["VeraCrypt Format.exe"]
            if for_create
            else ["VeraCrypt.exe", "veracrypt"]
        )
        for name in candidates:
            resolved = shutil.which(name)
            if resolved:
                return resolved

        exe_filename = "VeraCrypt Format.exe" if for_create else "VeraCrypt.exe"
        for env_var in ("ProgramFiles", "ProgramFiles(x86)"):
            base_dir = os.environ.get(env_var)
            if base_dir:
                candidate = Path(base_dir) / "VeraCrypt" / exe_filename
                if candidate.is_file():
                    return str(candidate)

        return exe_filename

    resolved = shutil.which("veracrypt")
    if resolved:
        return resolved

    if is_macos(plat):
        macos_app_bin = Path("/Applications/VeraCrypt.app/Contents/MacOS/VeraCrypt")
        if macos_app_bin.is_file():
            return str(macos_app_bin)

    return "veracrypt"


def _linux_device_is_removable(device: str) -> bool:
    """Check /sys/block/<disk>/removable for a Linux block device path."""
    if not device.startswith("/dev/"):
        return False

    name = Path(device).name
    # Handle nvme0n1p1 / mmcblk0p1 / sdX1 partition suffixes.
    disk_name = re.sub(r"p?\d+$", "", name) if re.match(r"^(nvme\d+n\d+|mmcblk\d+)p\d+$", name) else re.sub(r"\d+$", "", name)
    if not disk_name:
        return False

    removable_flag = Path("/sys/block") / disk_name / "removable"
    try:
        return removable_flag.read_text(encoding="utf-8").strip() == "1"
    except OSError:
        return False


def get_removable_drives(platform: Optional[str] = None) -> List[str]:
    """Detect mounted removable USB drives across Windows, Linux, and macOS."""
    plat = _platform_name(platform)
    drives: List[str] = []
    seen = set()

    for part in psutil.disk_partitions(all=False):
        opts = {opt.strip().lower() for opt in part.opts.split(",") if opt.strip()}
        fstype = (part.fstype or "").lower()
        if (opts & EXCLUDED_OPTS) or (fstype in EXCLUDED_FS_TYPES):
            continue

        mountpoint = part.mountpoint
        if not mountpoint:
            continue

        include = False
        if is_windows(plat):
            include = "removable" in opts
        elif is_macos(plat):
            include = mountpoint.startswith("/Volumes/") and mountpoint != "/"
        else:
            include = (
                "removable" in opts
                or _linux_device_is_removable(part.device)
                or mountpoint.startswith(("/media/", "/run/media/", "/mnt/"))
            )

        if include and mountpoint not in seen:
            seen.add(mountpoint)
            drives.append(mountpoint)

    return drives


def normalize_mount_target(
    mount_target: str,
    platform: Optional[str] = None,
    required: bool = True,
) -> str:
    """Validate and normalize a drive letter (Windows) or mount directory (Linux/macOS)."""
    value = mount_target.strip()
    plat = _platform_name(platform)

    if is_windows(plat):
        cleaned = value.rstrip("\\/").rstrip(":")
        if not cleaned:
            if required:
                raise ValueError("Please enter a Windows mount drive letter (e.g., X:).")
            return ""
        if len(cleaned) != 1 or not cleaned.isascii() or not cleaned.isalpha():
            raise ValueError("Mount drive letter must be a single letter A-Z (e.g., X:).")
        return cleaned.upper()

    if required and not value:
        raise ValueError("Please enter a mount directory or container path to unmount.")
    return value


def build_create_command(
    container_path: str,
    size_mb: int,
    password: str,
    executable: Optional[str] = None,
    platform: Optional[str] = None,
) -> Tuple[List[str], Optional[str]]:
    """Build platform-specific VeraCrypt container creation command.

    Returns (argv, stdin_text). On Linux/macOS, the password is passed via stdin
    so it does not appear in process listings. On Windows, VeraCrypt Format.exe
    does not support stdin passwords, so /password is used.
    """
    plat = _platform_name(platform)
    exe = executable or find_veracrypt_executable(for_create=True, platform=plat)

    if is_windows(plat):
        args = [
            exe,
            "/create",
            container_path,
            "/size",
            f"{size_mb}M",
            "/password",
            password,
            "/encryption",
            "AES",
            "/hash",
            "sha512",
            "/filesystem",
            "FAT",
            "/silent",
        ]
        return args, None

    args = [
        exe,
        "--text",
        "--non-interactive",
        "--stdin",
        "--create",
        container_path,
        f"--size={size_mb}M",
        "--encryption=AES",
        "--hash=SHA-512",
        "--filesystem=FAT",
        "--volume-type=normal",
        "--pim=0",
        "--keyfiles=",
        "--random-source=/dev/urandom",
    ]
    return args, f"{password}\n"


def build_mount_command(
    container_path: str,
    mount_target: str,
    password: str,
    read_only: bool = False,
    executable: Optional[str] = None,
    platform: Optional[str] = None,
) -> Tuple[List[str], Optional[str]]:
    """Build platform-specific VeraCrypt mount command."""
    plat = _platform_name(platform)
    exe = executable or find_veracrypt_executable(for_create=False, platform=plat)

    if is_windows(plat):
        letter = normalize_mount_target(mount_target, platform=plat, required=True)
        args = [
            exe,
            "/v",
            container_path,
            "/l",
            letter,
            "/p",
            password,
            "/q",
            "/s",
        ]
        if read_only:
            args.extend(["/m", "ro"])
        return args, None

    target = normalize_mount_target(mount_target, platform=plat, required=False)
    args = [
        exe,
        "--text",
        "--non-interactive",
        "--stdin",
        "--pim=0",
        "--keyfiles=",
        "--protect-hidden=no",
    ]
    if read_only:
        args.append("--mount-options=ro")
    args.append(container_path)
    if target:
        args.append(target)
    return args, f"{password}\n"


def build_unmount_command(
    mount_target: str,
    executable: Optional[str] = None,
    platform: Optional[str] = None,
) -> Tuple[List[str], Optional[str]]:
    """Build platform-specific VeraCrypt unmount command."""
    plat = _platform_name(platform)
    exe = executable or find_veracrypt_executable(for_create=False, platform=plat)

    if is_windows(plat):
        letter = normalize_mount_target(mount_target, platform=plat, required=True)
        return [exe, "/u", letter, "/q", "/s"], None

    target = normalize_mount_target(mount_target, platform=plat, required=True)
    return [exe, "--text", "--non-interactive", "--unmount", target], None


def run_veracrypt_command(
    args: List[str],
    stdin_text: Optional[str] = None,
) -> Tuple[bool, str]:
    """Execute a VeraCrypt CLI command and return (success, message)."""
    try:
        result = subprocess.run(
            args,
            input=stdin_text,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
    except FileNotFoundError:
        return (
            False,
            f"VeraCrypt executable not found: {args[0]}\n"
            "Please install VeraCrypt and ensure it is on your system PATH.",
        )
    except OSError as exc:
        return False, f"Failed to run VeraCrypt: {exc}"

    stdout = (result.stdout or "").strip()
    stderr = (result.stderr or "").strip()
    if result.returncode != 0:
        detail = stderr or stdout or f"VeraCrypt exited with code {result.returncode}."
        return False, detail

    return True, stdout or "Operation completed successfully."


class UsbLockerApp:
    """Tkinter desktop UI for USB VeraCrypt container creation and read-only locking."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("USB VeraCrypt Lock Tool")
        self.root.resizable(False, False)

        self.usb_var = tk.StringVar()
        self.container_name_var = tk.StringVar(value="secure.vc")
        self.container_size_var = tk.StringVar(value="100")
        self.password_var = tk.StringVar()
        self.mount_target_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Ready.")
        self._busy = False
        self._action_buttons: List[ttk.Button] = []

        self._build_ui()
        self.refresh_drives()

    def _build_ui(self) -> None:
        frame = ttk.Frame(self.root, padding=14)
        frame.grid(row=0, column=0, sticky="nsew")

        # USB Drive selector
        ttk.Label(frame, text="Select USB Drive:").grid(row=0, column=0, sticky="w", pady=4)
        self.drive_combo = ttk.Combobox(frame, textvariable=self.usb_var, width=36)
        self.drive_combo.grid(row=0, column=1, sticky="ew", padx=(8, 4), pady=4)
        drive_btn_box = ttk.Frame(frame)
        drive_btn_box.grid(row=0, column=2, sticky="e", pady=4)
        self._add_action_button(drive_btn_box, "Refresh", self.refresh_drives).pack(side="left", padx=(0, 4))
        self._add_action_button(drive_btn_box, "Browse...", self.browse_usb_dir).pack(side="left")

        # Container filename
        ttk.Label(frame, text="Container File Name (e.g., secure.vc):").grid(row=1, column=0, sticky="w", pady=4)
        ttk.Entry(frame, textvariable=self.container_name_var, width=38).grid(
            row=1, column=1, columnspan=2, sticky="ew", padx=(8, 0), pady=4
        )

        # Container size
        ttk.Label(frame, text="Container Size (MB):").grid(row=2, column=0, sticky="w", pady=4)
        ttk.Entry(frame, textvariable=self.container_size_var, width=38).grid(
            row=2, column=1, columnspan=2, sticky="ew", padx=(8, 0), pady=4
        )

        # Password
        ttk.Label(frame, text="Password:").grid(row=3, column=0, sticky="w", pady=4)
        ttk.Entry(frame, textvariable=self.password_var, show="*", width=38).grid(
            row=3, column=1, columnspan=2, sticky="ew", padx=(8, 0), pady=4
        )

        # Mount target
        mount_label = (
            "Mount Drive Letter (e.g., X:):"
            if is_windows()
            else "Mount Directory (optional, e.g., /media/veracrypt1):"
        )
        ttk.Label(frame, text=mount_label).grid(row=4, column=0, sticky="w", pady=4)
        if is_windows():
            ttk.Entry(frame, textvariable=self.mount_target_var, width=38).grid(
                row=4, column=1, columnspan=2, sticky="ew", padx=(8, 0), pady=4
            )
        else:
            ttk.Entry(frame, textvariable=self.mount_target_var, width=36).grid(
                row=4, column=1, sticky="ew", padx=(8, 4), pady=4
            )
            self._add_action_button(frame, "Browse...", self.browse_mount_dir).grid(row=4, column=2, sticky="e", pady=4)

        # Action buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=5, column=0, columnspan=3, pady=(14, 8))
        self._add_action_button(btn_frame, "Create and Mount (Writable)", self.on_create_and_mount).pack(
            side="left", padx=4
        )
        self._add_action_button(btn_frame, "Mount as Read-Only", self.on_mount_readonly).pack(side="left", padx=4)
        self._add_action_button(btn_frame, "Unmount", self.on_unmount).pack(side="left", padx=4)
        ttk.Button(btn_frame, text="Exit", command=self.root.destroy).pack(side="left", padx=4)

        # Status bar
        status_label = ttk.Label(frame, textvariable=self.status_var, foreground="#555555")
        status_label.grid(row=6, column=0, columnspan=3, sticky="w", pady=(6, 0))

    def _add_action_button(self, parent: ttk.Widget, text: str, command) -> ttk.Button:
        btn = ttk.Button(parent, text=text, command=command)
        self._action_buttons.append(btn)
        return btn

    def _set_busy(self, busy: bool, status: str) -> None:
        self._busy = busy
        state = "disabled" if busy else "normal"
        for btn in self._action_buttons:
            btn.configure(state=state)
        self.status_var.set(status)

    def _run_in_background(self, status_text: str, worker, on_done) -> None:
        if self._busy:
            return
        self._set_busy(True, status_text)

        def target() -> None:
            result = worker()
            self.root.after(0, lambda: self._finish_background(result, on_done))

        threading.Thread(target=target, daemon=True).start()

    def _finish_background(self, result, on_done) -> None:
        self._set_busy(False, "Ready.")
        on_done(result)

    def refresh_drives(self) -> None:
        drives = get_removable_drives()
        self.drive_combo["values"] = drives
        if drives and self.usb_var.get() not in drives:
            self.usb_var.set(drives[0])
        if drives:
            self.status_var.set(f"Detected {len(drives)} removable drive(s).")
        else:
            self.status_var.set("No removable drives detected. You can click Browse... to select a folder.")

    def browse_usb_dir(self) -> None:
        selected = filedialog.askdirectory(title="Select USB Drive Folder")
        if selected:
            self.usb_var.set(selected)

    def browse_mount_dir(self) -> None:
        selected = filedialog.askdirectory(title="Select Mount Directory")
        if selected:
            self.mount_target_var.set(selected)

    def _get_container_path(self) -> Optional[str]:
        usb_dir = self.usb_var.get().strip()
        name = self.container_name_var.get().strip()
        if not usb_dir:
            messagebox.showerror("Input Error", "Please select a USB drive folder.")
            return None
        if not os.path.isdir(usb_dir):
            messagebox.showerror("Input Error", f"Selected USB path does not exist:\n{usb_dir}")
            return None
        if not name:
            messagebox.showerror("Input Error", "Please enter a container file name (e.g., secure.vc).")
            return None
        return os.path.join(usb_dir, name)

    def _get_password(self) -> Optional[str]:
        password = self.password_var.get()
        if not password:
            messagebox.showerror("Input Error", "Please enter a password.")
            return None
        return password

    def _get_size_mb(self) -> Optional[int]:
        raw = self.container_size_var.get().strip()
        try:
            size_mb = int(raw)
        except ValueError:
            messagebox.showerror("Input Error", "Container size must be a whole number of MB.")
            return None
        if size_mb <= 0:
            messagebox.showerror("Input Error", "Container size must be greater than 0 MB.")
            return None
        return size_mb

    def _validate_mount_target(self, required: bool) -> Optional[str]:
        try:
            return normalize_mount_target(self.mount_target_var.get(), required=required)
        except ValueError as exc:
            messagebox.showerror("Input Error", str(exc))
            return None

    def on_create_and_mount(self) -> None:
        container_path = self._get_container_path()
        if container_path is None:
            return
        if os.path.exists(container_path):
            messagebox.showerror(
                "Container Exists",
                f"A file already exists at:\n{container_path}\n\nChoose a different name to avoid overwriting it.",
            )
            return
        size_mb = self._get_size_mb()
        if size_mb is None:
            return
        password = self._get_password()
        if password is None:
            return
        mount_target = self._validate_mount_target(required=is_windows())
        if mount_target is None:
            return

        create_args, create_stdin = build_create_command(container_path, size_mb, password)
        mount_args, mount_stdin = build_mount_command(
            container_path,
            mount_target,
            password,
            read_only=False,
        )

        def worker() -> Tuple[bool, str]:
            ok, msg = run_veracrypt_command(create_args, stdin_text=create_stdin)
            if not ok:
                return False, f"Failed to create container:\n{msg}"
            ok, msg = run_veracrypt_command(mount_args, stdin_text=mount_stdin)
            if not ok:
                return False, f"Container was created, but failed to mount:\n{msg}"
            return True, "Container created and mounted writable. Copy your files and click Unmount when done."

        def on_done(result: Tuple[bool, str]) -> None:
            ok, msg = result
            if ok:
                messagebox.showinfo("Success", msg)
            else:
                messagebox.showerror("Error", msg)

        self._run_in_background("Creating and mounting container...", worker, on_done)

    def on_mount_readonly(self) -> None:
        container_path = self._get_container_path()
        if container_path is None:
            return
        if not os.path.isfile(container_path):
            messagebox.showerror("Not Found", f"Container file not found:\n{container_path}")
            return
        password = self._get_password()
        if password is None:
            return
        mount_target = self._validate_mount_target(required=is_windows())
        if mount_target is None:
            return

        mount_args, mount_stdin = build_mount_command(
            container_path,
            mount_target,
            password,
            read_only=True,
        )

        def on_done(result: Tuple[bool, str]) -> None:
            ok, msg = result
            if ok:
                messagebox.showinfo("Success", f"Container mounted as read-only.\n\n{msg}")
            else:
                messagebox.showerror("Error", msg)

        self._run_in_background(
            "Mounting container as read-only...",
            lambda: run_veracrypt_command(mount_args, stdin_text=mount_stdin),
            on_done,
        )

    def on_unmount(self) -> None:
        target = self.mount_target_var.get().strip()
        if not target and not is_windows():
            container_path = self._get_container_path()
            if container_path is None:
                return
            target = container_path
        else:
            validated = self._validate_mount_target(required=True)
            if validated is None:
                return
            target = validated

        unmount_args, unmount_stdin = build_unmount_command(target)

        def on_done(result: Tuple[bool, str]) -> None:
            ok, msg = result
            if ok:
                messagebox.showinfo("Success", f"Container unmounted.\n\n{msg}")
            else:
                messagebox.showerror("Error", msg)

        self._run_in_background(
            "Unmounting container...",
            lambda: run_veracrypt_command(unmount_args, stdin_text=unmount_stdin),
            on_done,
        )


def main() -> None:
    root = tk.Tk()
    UsbLockerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
