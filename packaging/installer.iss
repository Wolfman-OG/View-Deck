; Inno Setup script: builds the graphical Windows installer.
; Compile with: ISCC /DAppVersion=0.1.0 packaging\installer.iss
#ifndef AppVersion
  #define AppVersion "0.1.0"
#endif

[Setup]
AppId={{6F0C7E0B-9A53-4C39-9A57-2F5E1C1B7D42}
AppName=Viewdeck
AppVersion={#AppVersion}
AppPublisher=O'niel Cole
LicenseFile=..\LICENSE
DefaultDirName={autopf}\Viewdeck
DefaultGroupName=Viewdeck
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\dist\installers
OutputBaseFilename=Viewdeck-Setup-{#AppVersion}
SetupIconFile=..\assets\viewdeck.ico
UninstallDisplayIcon={app}\Viewdeck.exe
InfoBeforeFile=..\PRIVACY.md
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; Flags: unchecked

[Files]
Source: "..\dist\Viewdeck\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion

[Icons]
Name: "{group}\Viewdeck"; Filename: "{app}\Viewdeck.exe"
Name: "{autodesktop}\Viewdeck"; Filename: "{app}\Viewdeck.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\Viewdeck.exe"; Description: "Start Viewdeck"; Flags: nowait postinstall skipifsilent
