$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $ProjectRoot

python -m pip install -r requirements.txt pyinstaller
python -m unittest discover -s tests -v
python -m PyInstaller `
  --noconfirm `
  --clean `
  --windowed `
  --onedir `
  --name YichunDesktopPet `
  --icon assets\pet.ico `
  --add-data "assets;assets" `
  app.py

New-Item -ItemType Directory -Force dist\YichunDesktopPet\audio | Out-Null
Copy-Item audio\README.md dist\YichunDesktopPet\audio\README.md
Copy-Item README.md dist\YichunDesktopPet\README.md

Compress-Archive `
  -Path dist\YichunDesktopPet\* `
  -DestinationPath dist\YichunDesktopPet-Windows.zip `
  -CompressionLevel Optimal `
  -Force

Write-Host "Built: dist\YichunDesktopPet-Windows.zip"
