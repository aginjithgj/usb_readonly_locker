; Inno Setup script for USB Read-Only Locker
; Builds installer_output\USBReadOnlyLocker-Setup.exe from dist\USBReadOnlyLocker.exe
;
; Usage (after running PyInstaller):
;   "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" installer\usb_readonly_locker.iss
;
; NOTE: This packaging configuration is AI-generated and has not been live-tested on Windows.

#define MyAppName "USB Read-Only Locker"
#define MyAppFolder "USBReadOnlyLocker"
#define MyAppVersion "0.1.0"
#define MyAppExeName "USBReadOnlyLocker.exe"
#define MyAppURL "https://github.com/aginjithgj/usb_readonly_locker"

[Setup]
AppId={{7C3D4A1F-8B2E-4E9D-A512-6F0C9B8E4D21}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher=aginjithgj
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
DefaultDirName={autopf}\{#MyAppFolder}
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
PrivilegesRequired=admin
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\installer_output
OutputBaseFilename=USBReadOnlyLocker-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\{#MyAppExeName}

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "..\dist\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\WINDOWS_INSTALL_GUIDE.md"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent

[Code]
function InitializeSetup(): Boolean;
var
  VeraCrypt64, VeraCrypt32: String;
begin
  Result := True;
  if not WizardSilent() then
  begin
    VeraCrypt64 := ExpandConstant('{commonpf64}\VeraCrypt\VeraCrypt.exe');
    VeraCrypt32 := ExpandConstant('{commonpf32}\VeraCrypt\VeraCrypt.exe');
    if (not FileExists(VeraCrypt64)) and (not FileExists(VeraCrypt32)) then
    begin
      MsgBox(
        'VeraCrypt was not found in Program Files.' + #13#10 + #13#10 +
        'You can continue installing USB Read-Only Locker now, but you must install VeraCrypt before using it:' + #13#10 +
        'https://www.veracrypt.fr/en/Downloads.html' + #13#10 + #13#10 +
        'Reminder: This app is AI-generated and unreviewed. Back up important data and use it responsibly.',
        mbInformation,
        MB_OK
      );
    end;
  end;
end;
