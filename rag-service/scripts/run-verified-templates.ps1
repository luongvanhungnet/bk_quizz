param(
    [ValidateRange(1,300)][int]$Count = 30,
    [ValidateRange(0,300)][int]$CompareBase = 0,
    [int]$Seed = 42,
    [switch]$QwenStyle,
    [string]$OutputDirectory,
    [string]$Endpoint = 'http://127.0.0.1:11436'
)
$ErrorActionPreference='Stop'
$repoRoot=(Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
if (-not $OutputDirectory) { $OutputDirectory=Join-Path $repoRoot ('tmp\verified-templates-'+(Get-Date -Format 'yyyyMMdd-HHmmss')) }
$arguments=@('-X','utf8',(Join-Path $PSScriptRoot 'run_verified_templates.py'),'--output',$OutputDirectory,'--count',"$Count",'--seed',"$Seed",'--compare-base',"$CompareBase",'--endpoint',$Endpoint)
if ($QwenStyle) { $arguments+='--qwen-style' }
& python @arguments
if ($LASTEXITCODE -ne 0) { throw "Verified templates exited with code $LASTEXITCODE" }
Write-Host "Preview: $(Join-Path $OutputDirectory 'preview.html')"
