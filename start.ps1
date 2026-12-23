$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$env:HF_HUB_OFFLINE = '1'
$env:TRANSFORMERS_OFFLINE = '1'
& .\.venv\Scripts\python.exe app.py
