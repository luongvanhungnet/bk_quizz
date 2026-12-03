param(
    [ValidateRange(1024, 65535)]
    [int]$Port = 11434,
    [string]$ModelsPath = $env:OLLAMA_MODELS,
    [string]$OllamaPath = 'ollama.exe'
)

$ErrorActionPreference = 'Stop'
$Endpoint = "http://127.0.0.1:$Port"
if (Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue) {
    try {
        $Version = Invoke-RestMethod "$Endpoint/api/version" -TimeoutSec 3
        if (-not $Version.version) { throw 'Not an Ollama server.' }
        Write-Host "Ollama $($Version.version) already running at $Endpoint; reuse this endpoint."
        return
    } catch {
        throw "Port $Port is occupied. Choose another port."
    }
}
$Executable = (Get-Command $OllamaPath -CommandType Application -ErrorAction Stop).Source
if (-not $ModelsPath) { $ModelsPath = Join-Path $env:USERPROFILE '.ollama\models' }
if (-not (Test-Path -LiteralPath $ModelsPath -PathType Container)) {
    throw "Model directory does not exist: $ModelsPath"
}
$Overrides = @{
    OLLAMA_HOST = "127.0.0.1:$Port"
    OLLAMA_MODELS = (Resolve-Path -LiteralPath $ModelsPath).Path
    OLLAMA_NUM_PARALLEL = '1'
    OLLAMA_MAX_LOADED_MODELS = '1'
}
$Previous = @{}
try {
    foreach ($Name in $Overrides.Keys) {
        $Previous[$Name] = [Environment]::GetEnvironmentVariable($Name, 'Process')
        [Environment]::SetEnvironmentVariable($Name, $Overrides[$Name], 'Process')
    }
    Write-Host "Ollama endpoint: $Endpoint | models: $ModelsPath | stop: Ctrl+C"
    & $Executable serve
    if ($LASTEXITCODE -ne 0) { throw "Ollama exited with code $LASTEXITCODE" }
} finally {
    foreach ($Name in $Previous.Keys) {
        [Environment]::SetEnvironmentVariable($Name, $Previous[$Name], 'Process')
    }
}
