[Setup]
AppId=GuitarDesk.Windows
AppName=Guitar Desk
AppVersion=1.0
DefaultDirName={localappdata}\Programs\Guitar Desk
DisableDirPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
OutputDir=..\dist
OutputBaseFilename=GuitarDeskSetup
SetupIconFile=..\guitar-desk.ico
UninstallDisplayIcon={app}\GuitarDesk.exe
WizardStyle=modern
ArchiveExtraction=full
DisableProgramGroupPage=yes
[Files]
Source: "manage.py"; Flags: dontcopy
Source: "GuitarDesk.exe"; DestDir: "{app}"; Flags: ignoreversion
[Icons]
Name: "{userprograms}\Guitar Desk"; Filename: "{app}\GuitarDesk.exe"
[Run]
Filename: "{app}\GuitarDesk.exe"; Description: "Open Guitar Desk"; Flags: postinstall nowait skipifsilent
[UninstallDelete]
Type: filesandordirs; Name: "{localappdata}\GuitarDesk\versions"
Type: filesandordirs; Name: "{localappdata}\GuitarDesk\tools"
Type: filesandordirs; Name: "{localappdata}\GuitarDesk\runtime"
Type: files; Name: "{localappdata}\GuitarDesk\current.txt"
[Code]
function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  ToolsDir, UV, Root, Args: String;
  Code, I: Integer;
  Captured: TExecOutput;
begin
  Root := ExpandConstant('{localappdata}\GuitarDesk');
  ToolsDir := Root + '\tools';
  ForceDirectories(ToolsDir);
  UV := ToolsDir + '\uv.exe';
  try
    if not FileExists(UV) then begin
      WizardForm.StatusLabel.Caption := 'Downloading the Python installer...';
      DownloadTemporaryFile('https://github.com/astral-sh/uv/releases/download/0.11.31/uv-x86_64-pc-windows-msvc.zip',
        'uv.zip', '410c2fd3126ff621c9450a21cfc200002c7540dc48d130069a8f619cdb0a811b', nil);
      ExtractArchive(ExpandConstant('{tmp}\uv.zip'), ExpandConstant('{tmp}\uv'), '', False, nil);
      if not CopyFile(ExpandConstant('{tmp}\uv\uv.exe'), UV, False) then RaiseException('Could not install uv.');
    end;
    ExtractTemporaryFile('manage.py');
    WizardForm.StatusLabel.Caption := 'Installing Guitar Desk and its audio components...';
    Args := 'run --no-project --managed-python --python 3.14.6 "' + ExpandConstant('{tmp}\manage.py') + '" "' + UV + '"';
    if not ExecAndCaptureOutput(UV, Args, Root, SW_SHOWNORMAL, ewWaitUntilTerminated, Code, Captured) then
      RaiseException('Windows could not start the Python installer: ' + SysErrorMessage(Code));
    SaveStringToFile(Root + '\setup-output.log', '', False);
    for I := 0 to GetArrayLength(Captured.StdErr) - 1 do
      SaveStringToFile(Root + '\setup-output.log', Captured.StdErr[I] + #13#10, True);
    if Code <> 0 then
      Result := 'Audio component setup failed (exit ' + IntToStr(Code) + '). Details: ' + Root + '\setup-output.log';
  except
    Result := GetExceptionMessage;
  end;
end;
