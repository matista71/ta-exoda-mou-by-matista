; Inno Setup Script - auto-generated
[Setup]
AppName=Τα Οικονομικά μου
AppVersion=1.0
DefaultDirName={pf}\Τα Οικονομικά μου
DefaultGroupName=Τα Οικονομικά μου
OutputBaseFilename=ΤαΟικονομικά_Installer
Compression=lzma
SolidCompression=yes
ArchitecturesInstallIn64BitMode=x64
PrivilegesRequired=admin
WizardStyle=modern
SetupIconFile=icon.ico
LicenseFile=README.txt

[Files]
Source: "finance_app.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "icon.ico"; DestDir: "{app}"; Flags: ignoreversion
Source: "README.txt"; DestDir: "{app}"; Flags: ignoreversion isreadme

[Icons]
Name: "{group}\Τα Οικονομικά μου"; Filename: "{app}\finance_app.exe"; IconFilename: "{app}\icon.ico"
Name: "{commondesktop}\Τα Οικονομικά μου"; Filename: "{app}\finance_app.exe"; IconFilename: "{app}\icon.ico"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Δημιουργία συντόμευσης στην Επιφάνεια Εργασίας"; GroupDescription: "Επιλογές επιφάνειας εργασίας:"; Flags: unchecked

[Run]
Filename: "{app}\finance_app.exe"; Description: "Άνοιγμα της εφαρμογής μετά την εγκατάσταση"; Flags: nowait postinstall skipifsilent
