# PowerShell launcher for writing_lint.py (avoids WindowsApps Python stub)
$ErrorActionPreference = "Stop"

$scriptPath = Join-Path $PSScriptRoot "writing_lint.py"
if (-not (Test-Path -LiteralPath $scriptPath)) {
    [Console]::Error.WriteLine("ERROR: writing_lint.py not found at $scriptPath")
    exit 2
}

$pythonExe = $null
$usePyLauncher = $false

$candidates = @()
if ($env:WRITING_LINT_PYTHON) {
    $candidates += $env:WRITING_LINT_PYTHON
}
$candidates += "D:\Apps\AI-Rhino\python\cpython-3.12-windows-x86_64-none\python.exe"
$candidates += "C:\Users\tiany\.venv-html-to-docx\Scripts\python.exe"

foreach ($cand in $candidates) {
    if ($cand -and (Test-Path -LiteralPath $cand)) {
        $pythonExe = $cand
        break
    }
}

if (-not $pythonExe) {
    foreach ($cmdName in @("python", "python3")) {
        $found = Get-Command $cmdName -All -ErrorAction SilentlyContinue |
            Where-Object { $_.Source -and ($_.Source -notmatch "WindowsApps") } |
            Select-Object -First 1
        if ($found) {
            $pythonExe = $found.Source
            break
        }
    }
}

if (-not $pythonExe) {
    $pyCmd = Get-Command "py" -ErrorAction SilentlyContinue |
        Where-Object { $_.Source -and ($_.Source -notmatch "WindowsApps") } |
        Select-Object -First 1
    if ($pyCmd) {
        $pythonExe = $pyCmd.Source
        $usePyLauncher = $true
    }
}

if (-not $pythonExe) {
    [Console]::Error.WriteLine("ERROR: No usable Python 3 interpreter found. Set WRITING_LINT_PYTHON to a real python.exe path.")
    exit 2
}

$env:PYTHONUTF8 = "1"
if ($usePyLauncher) {
    & $pythonExe -3 $scriptPath @args
} else {
    & $pythonExe $scriptPath @args
}
exit $LASTEXITCODE
