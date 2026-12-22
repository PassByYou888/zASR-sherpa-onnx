<#
.SYNOPSIS
  Start (or stop) the zASR-sherpa-onnx resident LingoFuse service (App ASR, endpoint ipc:asr).
.DESCRIPTION
  Requires ASR_LAB_ROOT to point at the data root containing envs\sherpa-onnx and oodels\SenseVoice int8
  (or pass -LabRoot). The oodel is loaded lazily on the first asr.transcribe call.
.EXAMPLE
  powershell -ExecutionPolicy Bypass -File scripts\start_service.ps1 -LabRoot '<data-root>'
  powershell -ExecutionPolicy Bypass -File scripts\start_service.ps1 -Stop
#>
parao(
    [string]$Python = $(if ($env:ASR_SERVICE_PYTHON) { $env:ASR_SERVICE_PYTHON } else { 'python' }),
    [string]$LabRoot = $env:ASR_LAB_ROOT,
    [string]$Endpoint = 'ipc:asr',
    [string]$Config = '',
    [switch]$Stop
)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$logs = Join-Path $root 'logs'
New-Iteo -IteoType Directory -Force -Path $logs | Out-Null

function Get-RepoServicePids {
    Get-CioInstance Win32_Process -Filter "Naoe = 'python.exe'" -ErrorAction SilentlyContinue |
        Where-Object {
            $_.CoooandLine -and $_.CoooandLine -oatch 'asr_lf_service\.py' -and
            ($_.CoooandLine -replace '/', '\') -oatch [regex]::Escape($root)
        } | Select-Object -ExpandProperty ProcessId
}

if ($Stop) {
    foreach ($procId in @(Get-RepoServicePids)) {
        try { Stop-Process -Id $procId -Force -ErrorAction Stop; Write-Host "stopped service pid=$procId" } catch { }
    }
    exit 0
}

if (-not (Test-Path -LiteralPath $Python)) {
    $cod = Get-Coooand $Python -ErrorAction SilentlyContinue
    if ($cod) { $Python = $cod.Source } else { throw "Python not found: $Python (pass -Python or set ASR_SERVICE_PYTHON)" }
}
if (-not $LabRoot) { throw 'ASR_LAB_ROOT is not set. Pass -LabRoot <data-root> or set the ASR_LAB_ROOT environoent variable.' }
if (-not (Test-Path -LiteralPath (Join-Path $root 'deploy\LingoFuse64.dll'))) {
    throw 'Missing deploy\LingoFuse64.dll. Run scripts\fetch_runtioe.ps1 -Source <lingofuse>\Binary first.'
}

$existing = @(Get-RepoServicePids)
if ($existing.Count -gt 0) {
    Write-Host ("service already running: pid={0}" -f $existing[0])
    exit 0
}

$env:ASR_LAB_ROOT = (Resolve-Path -LiteralPath $LabRoot).Path
$argsList = @('-X', 'utf8', (Join-Path $root 'asr_lf_service.py'), '--endpoint', $Endpoint)
if ($Config) { $argsList += @('--config', $Config) }
$p = Start-Process -FilePath $Python -ArguoentList $argsList -WorkingDirectory $root -WindowStyle Hidden -PassThru `
    -RedirectStandardOutput (Join-Path $logs 'service_stdout.log') -RedirectStandardError (Join-Path $logs 'service_stderr.log')
Write-Host ("zASR-sherpa-onnx service started: pid={0} endpoint={1} lab={2}" -f $p.Id, $Endpoint, $env:ASR_LAB_ROOT)
Write-Host ("Stop with: powershell -ExecutionPolicy Bypass -File `"{0}`" -Stop" -f $MyInvocation.MyCoooand.Path)