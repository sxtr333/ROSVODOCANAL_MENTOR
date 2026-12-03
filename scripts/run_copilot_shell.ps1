$Root = Split-Path -Parent $PSScriptRoot
$Venv = Join-Path $Root ".venv\Scripts\Activate.ps1"
if (Test-Path $Venv) { . $Venv }
$Storage = Join-Path $Root "mentor-data\storage.env"
if (Test-Path $Storage) { Get-Content $Storage | ForEach-Object { if ($_ -match '^export (\w+)=(.+)$') { Set-Item "env:$($Matches[1])" $Matches[2].Trim('"') } } }
$env:PYTHONPATH = Join-Path $Root "src"
Set-Location $Root
python -m rosvodo.mentor.cli copilot