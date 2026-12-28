#define AppName "Agentic Light V1"
[Setup]
AppId={{A3F28DAF-917D-4D65-B16D-5B0D177588D3}
AppName={#AppName}
AppVersion=1.0.0
DefaultDirName={localappdata}\Programs\Agentic Light V1
DefaultGroupName={#AppName}
DisableDirPage=yes
UsePreviousAppDir=no
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
Compression=lzma2
SolidCompression=yes
OutputDir=..\..\release
OutputBaseFilename=Agentic-Light-V1-Windows-x64-Setup
UninstallDisplayIcon={app}\AgenticLight.exe
CloseApplications=no
RestartApplications=no
WizardStyle=modern
[Files]
Source: "..\..\dist\AgenticLight\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\..\dist\AgenticLightRuntime\*"; DestDir: "{app}\Runtime"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\..\Agentic_Light_V1_Installation_Guide.pdf"; DestDir: "{app}"; Flags: ignoreversion
[Icons]
Name: "{group}\Agentic Light V1"; Filename: "{app}\AgenticLight.exe"; WorkingDir: "{app}"
Name: "{group}\Installation Guide"; Filename: "{app}\Agentic_Light_V1_Installation_Guide.pdf"
[Run]
Filename: "{app}\AgenticLight.exe"; Description: "Open Agentic Light setup panel"; Flags: nowait postinstall skipifsilent
[Code]
function HasConfiguration(): Boolean;
begin
  Result := FileExists(ExpandConstant('{localappdata}\Agentic Light V1\data\manifest.json')) or FileExists(ExpandConstant('{localappdata}\Agentic Light V1\data\config.json'));
end;
function InitializeSetup(): Boolean;
begin
  Result := not HasConfiguration();
  if not Result then MsgBox('Existing native setup detected. Open Agentic Light, choose Remove hooks, close the app, then run setup again.', mbError, MB_OK);
end;
function InitializeUninstall(): Boolean;
begin
  Result := not HasConfiguration();
  if not Result then MsgBox('Open Agentic Light, choose Remove hooks, close the app, then retry uninstall. This protects agent settings.', mbError, MB_OK);
end;
