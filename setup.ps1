# One-time setup on Windows. Run from this folder:  powershell -ExecutionPolicy Bypass -File setup.ps1
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
function Check($what) { if ($LASTEXITCODE -ne 0) { throw "$what failed (exit code $LASTEXITCODE)" } }
if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
    Invoke-RestMethod https://astral.sh/uv/install.ps1 | Invoke-Expression
    $env:Path = "$env:USERPROFILE\.local\bin;$env:Path"
}
# The project's files are UTF-8; Python on Windows assumes otherwise. Saved for your user, so open a new terminal afterwards.
[Environment]::SetEnvironmentVariable("PYTHONUTF8", "1", "User"); $env:PYTHONUTF8 = "1"
if (-not (Test-Path dome_cad\.venv)) { uv venv --python 3.12 dome_cad\.venv; Check "creating the Python environment" }
uv pip install -p dome_cad\.venv\Scripts\python.exe -r dome_cad\requirements.txt; Check "installing packages"
$link = "dome_cad\v2\out\slice_kitF"
if (-not (Test-Path $link)) { New-Item -ItemType Junction -Path $link -Target (Resolve-Path "dome_cad\v2\out\slice_kitF_p1s_asa") | Out-Null }
# Board scripts use ~/dome-a-pcb: link it to dome_a_board when nothing is there (an old clone is left alone)
$pcb = Join-Path $env:USERPROFILE "dome-a-pcb"
if (-not (Test-Path $pcb)) { New-Item -ItemType Junction -Path $pcb -Target (Resolve-Path "dome_a_board") | Out-Null }
dome_cad\.venv\Scripts\python.exe check_setup.py; Check "check_setup.py"
