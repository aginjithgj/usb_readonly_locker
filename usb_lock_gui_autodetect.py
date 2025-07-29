
import PySimpleGUI as sg
import subprocess
import os
import psutil

def run_veracrypt_command(args):
    result = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if result.returncode != 0:
        sg.popup_error("Error", result.stderr)
    else:
        sg.popup("Success", result.stdout)

def get_removable_drives():
    drives = []
    partitions = psutil.disk_partitions()
    for p in partitions:
        if 'removable' in p.opts or 'cdrom' in p.opts:
            drives.append(p.device)
    return drives

def create_container(container_path, size_mb, password):
    args = [
        "veracrypt",
        "--text",
        "--create", container_path,
        "--size", f"{size_mb}M",
        "--password", password,
        "--encryption", "AES",
        "--hash", "SHA-512",
        "--filesystem", "FAT",
        "--volume-type", "normal",
        "--pim", "0",
        "--keyfiles", "",
        "--random-source", "/dev/random",
        "--quiet"
    ]
    run_veracrypt_command(args)

def mount_container(container_path, mount_letter, password, read_only=False):
    args = [
        "veracrypt",
        "--text",
        "--mount", container_path,
        mount_letter,
        "--password", password,
        "--pim", "0",
        "--keyfiles", "",
    ]
    if read_only:
        args.append("--mount-options=ro")
    run_veracrypt_command(args)

def dismount_container(mount_letter):
    args = ["veracrypt", "--text", "--dismount", mount_letter]
    run_veracrypt_command(args)

removable_drives = get_removable_drives()
layout = [
    [sg.Text("Select USB Drive:"), sg.Combo(removable_drives, key="usb_path")],
    [sg.Text("Container File Name (e.g., secure.vc):"), sg.InputText(key="container_name")],
    [sg.Text("Container Size (MB):"), sg.InputText(key="container_size")],
    [sg.Text("Password:"), sg.InputText(password_char="*", key="password")],
    [sg.Text("Mount Drive Letter (e.g., X:):"), sg.InputText(key="mount_letter")],
    [sg.Button("Create and Mount (Writable)"), sg.Button("Mount as Read-Only"), sg.Button("Dismount"), sg.Button("Exit")]
]

window = sg.Window("USB VeraCrypt Lock Tool", layout)

while True:
    event, values = window.read()
    if event == sg.WINDOW_CLOSED or event == "Exit":
        break
    if event == "Create and Mount (Writable)":
        path = os.path.join(values["usb_path"], values["container_name"])
        create_container(path, values["container_size"], values["password"])
        mount_container(path, values["mount_letter"], values["password"], read_only=False)
        sg.popup("Container mounted writable. Copy your files and click Dismount when done.")
    if event == "Mount as Read-Only":
        path = os.path.join(values["usb_path"], values["container_name"])
        mount_container(path, values["mount_letter"], values["password"], read_only=True)
    if event == "Dismount":
        dismount_container(values["mount_letter"])

window.close()
