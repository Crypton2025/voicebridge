$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
function Check-Exit { if ($LASTEXITCODE -ne 0) { throw 'Setup failed. See the preceding error.' } }
py -3.12 -m venv .venv; Check-Exit
$python = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
& $python -m pip install --index-url https://download.pytorch.org/whl/cpu torch==2.8.0; Check-Exit
& $python -m pip install transformers==4.57.3 sentencepiece==0.2.3 sacremoses==0.2.0; Check-Exit
& $python setup_models.py; Check-Exit
Write-Host 'Setup complete. Run .\start.ps1'
