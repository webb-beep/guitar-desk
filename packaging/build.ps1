$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    & "$env:windir\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /target:winexe /out:GuitarDesk.exe /win32icon:..\guitar-desk.ico Launcher.cs
    if ($LASTEXITCODE) { throw 'Launcher compilation failed.' }
    $compiler = @("$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe", "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe") | Where-Object { Test-Path $_ } | Select-Object -First 1
    if (!$compiler) { throw 'Install Inno Setup 6.5 or later to build Guitar Desk Setup.' }
    & $compiler /Qp setup.iss
    if ($LASTEXITCODE) { throw 'Setup compilation failed.' }
} finally { Pop-Location }
