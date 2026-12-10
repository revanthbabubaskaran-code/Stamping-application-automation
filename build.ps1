$ErrorActionPreference = "Stop"
$project = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $project

if (-not (Test-Path ".build-deps")) {
    New-Item -ItemType Directory -Path ".build-deps" | Out-Null
}

if (-not (Test-Path ".build-deps\playwright\__init__.py") -or
    -not (Test-Path ".build-deps\pytesseract\__init__.py") -or
    -not (Test-Path ".build-deps\PIL\__init__.py") -or
    -not (Test-Path ".build-deps\pypdfium2\__init__.py")) {
    python -m pip install --target .build-deps -r requirements.txt
    if ($LASTEXITCODE -ne 0) { throw "Installing app and OCR dependencies failed." }
}
$env:PYTHONPATH = (Join-Path $project ".build-deps")
$env:PLAYWRIGHT_BROWSERS_PATH = (Join-Path $project ".pw-browsers")
if (-not (Get-ChildItem -LiteralPath $env:PLAYWRIGHT_BROWSERS_PATH -Directory -Filter "chromium-*" -ErrorAction SilentlyContinue)) {
    python -m playwright install chromium --no-shell
    if ($LASTEXITCODE -ne 0) {
        throw "Playwright Chromium download failed with exit code $LASTEXITCODE"
    }
}
Get-ChildItem -LiteralPath $env:PLAYWRIGHT_BROWSERS_PATH -Directory -Filter "chromium_headless_shell-*" -ErrorAction SilentlyContinue | ForEach-Object {
    $resolved = (Resolve-Path -LiteralPath $_.FullName).Path
    $root = (Resolve-Path -LiteralPath $env:PLAYWRIGHT_BROWSERS_PATH).Path + [IO.Path]::DirectorySeparatorChar
    if (-not $resolved.StartsWith($root, [StringComparison]::OrdinalIgnoreCase)) { throw "Refusing to remove an unexpected browser path: $resolved" }
    Remove-Item -LiteralPath $resolved -Recurse -Force
}
python -m PyInstaller --noconfirm --clean --onefile --windowed --noupx `
    --name TN_Stamping_Assistant_v01.69 `
    --add-data "$env:PLAYWRIGHT_BROWSERS_PATH;.pw-browsers" `
    --collect-all playwright `
    --collect-all pdfplumber `
    --collect-all pdfminer `
    --collect-all pypdfium2 `
    stamping_assistant.py
if ($LASTEXITCODE -ne 0) {
    throw "PyInstaller failed with exit code $LASTEXITCODE"
}

Write-Host "Built: $project\dist\TN_Stamping_Assistant_v01.69.exe"
Copy-Item -LiteralPath (Join-Path $project "Run Stamping Assistant.bat") -Destination (Join-Path $project "dist\Run Stamping Assistant.bat") -Force

# Keep a readable local address-option cache beside the executable without
# replacing snapshots accumulated by the user from live portal sessions.
$comparisonSource = Join-Path $project "address_comparison"
$comparisonDestination = Join-Path $project "dist\address_comparison"
New-Item -ItemType Directory -Path $comparisonDestination -Force | Out-Null
foreach ($name in @("README.md", "location_options.json")) {
    $destinationFile = Join-Path $comparisonDestination $name
    $sourceFile = Join-Path $comparisonSource $name
    if ((Test-Path -LiteralPath $sourceFile) -and -not (Test-Path -LiteralPath $destinationFile)) {
        Copy-Item -LiteralPath $sourceFile -Destination $destinationFile
    }
}

