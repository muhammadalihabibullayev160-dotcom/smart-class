[Setup]
AppId=SmartClassPro
AppName=SmartClass Pro
AppVersion=0.7
DefaultDirName={localappdata}\Programs\SmartClass Pro
DefaultGroupName=SmartClass Pro
PrivilegesRequired=lowest
OutputDir=..\dist
OutputBaseFilename=SmartClass-Pro-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
DisableProgramGroupPage=yes
UsePreviousTasks=no

[Tasks]
Name: "admin"; Description: "Admin - O'qituvchi (sinf boshqaruvi)"; GroupDescription: "O'rnatish rejimini tanlang:"; Flags: exclusive
Name: "user"; Description: "User - O'quvchi (sinfga qo'shilish)"; GroupDescription: "O'rnatish rejimini tanlang:"; Flags: exclusive unchecked

[Files]
Source: "..\dist\SmartClass-Pro.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\SmartClass Pro"; Filename: "{app}\SmartClass-Pro.exe"; Parameters: "--role admin"; Tasks: admin
Name: "{group}\SmartClass Pro"; Filename: "{app}\SmartClass-Pro.exe"; Parameters: "--role user"; Tasks: user
Name: "{userdesktop}\SmartClass Pro"; Filename: "{app}\SmartClass-Pro.exe"; Parameters: "--role admin"; Tasks: admin
Name: "{userdesktop}\SmartClass Pro"; Filename: "{app}\SmartClass-Pro.exe"; Parameters: "--role user"; Tasks: user

[Run]
Filename: "{app}\SmartClass-Pro.exe"; Parameters: "--role admin"; Description: "SmartClass Pro - Admin"; Flags: nowait postinstall skipifsilent; Tasks: admin
Filename: "{app}\SmartClass-Pro.exe"; Parameters: "--role user"; Description: "SmartClass Pro - User"; Flags: nowait postinstall skipifsilent; Tasks: user
