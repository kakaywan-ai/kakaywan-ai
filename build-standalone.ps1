$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$buildPython = Join-Path $PSScriptRoot ".build-venv\Scripts\python.exe"
if (-not (Test-Path -LiteralPath $buildPython -PathType Leaf)) {
    & py -3.12 -m venv (Join-Path $PSScriptRoot ".build-venv")
    if ($LASTEXITCODE -ne 0) {
        throw "Could not create the Python 3.12 build environment."
    }
}

$pythonVersion = & $buildPython --version 2>&1
if ($LASTEXITCODE -ne 0) {
    throw "Python 3.12 is required to build the standalone package."
}
Write-Host "Building with $pythonVersion"

$source = Join-Path $PSScriptRoot "data\processed.txt"
if (-not (Test-Path -LiteralPath $source -PathType Leaf)) {
    throw "Missing data\processed.txt. Add the approved local knowledge text before building."
}

& $buildPython -m pip install -r requirements-build.txt
if ($LASTEXITCODE -ne 0) {
    throw "Could not install the standalone build dependency."
}

& $buildPython -m kordi.build_kb
if ($LASTEXITCODE -ne 0) {
    throw "Could not build the local knowledge index."
}

& $buildPython -m PyInstaller --clean --noconfirm packaging\Kordi.spec
if ($LASTEXITCODE -ne 0) {
    throw "Could not build Kordi.exe."
}

$package = Join-Path $PSScriptRoot "dist\Kordi-submission"
New-Item -ItemType Directory -Path $package -Force | Out-Null
Copy-Item -LiteralPath (Join-Path $PSScriptRoot "dist\Kordi.exe") -Destination $package -Force
Copy-Item -LiteralPath (Join-Path $PSScriptRoot "packaging\README.txt") -Destination $package -Force

$projectFiles = @(
    ".gitignore",
    "README.md",
    "CONTRIBUTING.md",
    "TASKS.md",
    "requirements.txt",
    "requirements-build.txt",
    "build-standalone.ps1",
    "launch_kordi.py",
    "Start Kordi.bat"
)
foreach ($relativePath in $projectFiles) {
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot $relativePath) -Destination $package -Force
}

$projectDirectories = @(".github", "docs", "eval", "frontend", "kordi", "packaging", "tests")
foreach ($relativeDirectory in $projectDirectories) {
    $directory = Join-Path $PSScriptRoot $relativeDirectory
    Get-ChildItem -LiteralPath $directory -File -Recurse -Force |
        Where-Object { $_.FullName -notmatch "\\__pycache__\\" } |
        ForEach-Object {
            $relativePath = $_.FullName.Substring($PSScriptRoot.Length + 1)
            $destination = Join-Path $package $relativePath
            $destinationDirectory = Split-Path -Parent $destination
            New-Item -ItemType Directory -Path $destinationDirectory -Force | Out-Null
            Copy-Item -LiteralPath $_.FullName -Destination $destination -Force
        }
}

$dataFiles = @("README.md", "SOURCES.md", "processed.txt")
foreach ($file in $dataFiles) {
    $destinationDirectory = Join-Path $package "data"
    New-Item -ItemType Directory -Path $destinationDirectory -Force | Out-Null
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot "data\$file") -Destination $destinationDirectory -Force
}

$archive = Join-Path $PSScriptRoot "dist\Kordi-Windows.zip"
Compress-Archive -Path (Join-Path $package "*") -DestinationPath $archive -Force
Remove-Item -LiteralPath $package -Recurse -Force
Write-Host "Standalone package created: $archive"
