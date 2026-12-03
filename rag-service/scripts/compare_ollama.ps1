param(
    [string[]]$Endpoints = @('http://127.0.0.1:11434', 'http://127.0.0.1:11435'),
    [string[]]$Models = @('qwen3:1.7b', 'qwen3-it3170-cpt:1.7b'),
    [Parameter(Mandatory = $true)]
    [string]$PromptFile,
    [string]$OutputDirectory,
    [ValidateRange(1, 8192)]
    [int]$MaxTokens = 1024,
    [ValidateRange(1024, 40960)]
    [int]$ContextSize = 4096,
    [ValidateRange(1, 1800)]
    [int]$TimeoutSeconds = 300,
    [switch]$Parallel
)

$ErrorActionPreference = 'Stop'
Get-Command curl.exe -CommandType Application -ErrorAction Stop | Out-Null
if ($Endpoints.Count -ne $Models.Count -or $Models.Count -eq 0) {
    throw 'Endpoints and Models must have the same nonzero number of entries (paired by index).'
}
$RegistryPath = Join-Path $PSScriptRoot '..\..\AI\qwen3_17b_versions\registry.json'
$Registry = [System.IO.File]::ReadAllText($RegistryPath) | ConvertFrom-Json
if ($Registry.base_model -ne 'Qwen/Qwen3-1.7B') { throw 'Unexpected comparison lineage.' }
$ArtifactIdentities = @()
for ($Index = 0; $Index -lt $Models.Count; $Index++) {
    $Variant = @($Registry.variants | Where-Object { $_.ollama_tag -eq $Models[$Index] })
    if ($Variant.Count -ne 1) {
        throw "Model '$($Models[$Index])' is not a registered, exported Qwen3-1.7B variant. See $RegistryPath"
    }
    $Tags = (Invoke-RestMethod "$($Endpoints[$Index].TrimEnd('/'))/api/tags" -TimeoutSec 5).models
    $Installed = @($Tags | Where-Object { $_.name -eq $Models[$Index] })
    if ($Installed.Count -ne 1 -or $Installed[0].digest -ne $Variant[0].ollama_digest) {
        throw "Model '$($Models[$Index])' is missing or its digest differs from the registered artifact."
    }
    $ArtifactIdentities += [pscustomobject]@{
        VariantId = $Variant[0].id; Model = $Models[$Index]; Digest = $Installed[0].digest
        Endpoint = $Endpoints[$Index]; InferenceContract = $Variant[0].inference_contract
    }
}
# Read a plain .NET string: Get-Content's provider metadata can otherwise be
# serialized as an object by ConvertTo-Json in Windows PowerShell 5.1.
$Prompt = [System.IO.File]::ReadAllText((Resolve-Path -LiteralPath $PromptFile).Path, [System.Text.Encoding]::UTF8)
if ([string]::IsNullOrWhiteSpace($Prompt)) { throw 'Prompt file is empty.' }
if (-not $OutputDirectory) {
    $OutputDirectory = Join-Path $PSScriptRoot ("..\evaluation\reports\ollama-" + [guid]::NewGuid().ToString('N'))
}
if (Test-Path -LiteralPath $OutputDirectory) { throw 'Output directory already exists; choose a new one.' }
New-Item -ItemType Directory -Path $OutputDirectory -Force | Out-Null

$Generate = {
    param($Endpoint, $Model, $Prompt, $MaxTokens, $ContextSize, $TimeoutSeconds)
    $ErrorActionPreference = 'Stop'
    $Watch = [System.Diagnostics.Stopwatch]::StartNew()
    $Version = $null
    try {
        $Version = (Invoke-RestMethod "$($Endpoint.TrimEnd('/'))/api/version" -TimeoutSec 5).version
        $Body = @{
            model = $Model
            messages = @(@{ role = 'user'; content = $Prompt })
            stream = $false
            think = $false
            format = 'json'
            keep_alive = '5m'
            options = @{ temperature = 0.1; seed = 42; num_predict = $MaxTokens; num_ctx = $ContextSize }
        } | ConvertTo-Json -Depth 8
        $Watch.Restart()
        # curl avoids Windows PowerShell's legacy HTTP stack when sending UTF-8 JSON.
        $RequestFile = [System.IO.Path]::GetTempFileName()
        $ResponseFile = [System.IO.Path]::GetTempFileName()
        try {
            [System.IO.File]::WriteAllText($RequestFile, $Body, [System.Text.UTF8Encoding]::new($false))
            $Status = & curl.exe --silent --show-error --max-time $TimeoutSeconds `
                --output $ResponseFile --write-out '%{http_code}' `
                --header 'Content-Type: application/json' --data-binary "@$RequestFile" `
                "$($Endpoint.TrimEnd('/'))/api/chat"
            $CurlExit = $LASTEXITCODE
            $ResponseText = [System.IO.File]::ReadAllText($ResponseFile)
            if ($CurlExit -ne 0) { throw "curl exited with code $CurlExit" }
            if ([int]$Status -ge 400) { throw "HTTP ${Status}: $ResponseText" }
            $Response = $ResponseText | ConvertFrom-Json -ErrorAction Stop
        } finally {
            Remove-Item -LiteralPath $RequestFile, $ResponseFile -Force
        }
        $Watch.Stop()
        $JsonValid = $false
        try { $null = $Response.message.content | ConvertFrom-Json -ErrorAction Stop; $JsonValid = $true } catch { }
        $Rate = if ($Response.eval_duration -gt 0) {
            [math]::Round($Response.eval_count * 1000000000.0 / $Response.eval_duration, 2)
        } else { $null }
        [pscustomobject]@{
            Endpoint = $Endpoint; Model = $Model; OllamaVersion = $Version; Success = $true
            Seconds = [math]::Round($Watch.Elapsed.TotalSeconds, 3); Tokens = $Response.eval_count
            TokensPerSecond = $Rate; JsonValid = $JsonValid; DoneReason = $Response.done_reason
            LoadSeconds = [math]::Round($Response.load_duration / 1000000000.0, 3)
            Answer = $Response.message.content; Error = $null
        }
    } catch {
        $Watch.Stop()
        [pscustomobject]@{
            Endpoint = $Endpoint; Model = $Model; OllamaVersion = $Version; Success = $false
            Seconds = [math]::Round($Watch.Elapsed.TotalSeconds, 3); Tokens = 0
            TokensPerSecond = $null; JsonValid = $false; DoneReason = $null
            LoadSeconds = $null; Answer = $null; Error = $_.Exception.Message
        }
    }
}
$Jobs = @()
try {
    $Results = @(
        for ($Index = 0; $Index -lt $Models.Count; $Index++) {
            $Arguments = @($Endpoints[$Index], $Models[$Index], $Prompt, $MaxTokens, $ContextSize, $TimeoutSeconds)
            if ($Parallel) { $Jobs += Start-Job -ScriptBlock $Generate -ArgumentList $Arguments }
            else { & $Generate @Arguments }
        }
        if ($Parallel) { $Jobs | Wait-Job | Receive-Job -ErrorAction Stop }
    )
} finally {
    if ($Jobs.Count) { $Jobs | Stop-Job; $Jobs | Remove-Job -Force }
}
$Report = [ordered]@{
    BaseModel = $Registry.base_model; Registry = $RegistryPath
    Artifacts = $ArtifactIdentities; Scope = 'Same-prompt Ollama serving check; not a reproduction of every original pipeline'
    TimestampUtc = [datetime]::UtcNow.ToString('o'); Parallel = [bool]$Parallel; Prompt = $Prompt
    MaxTokens = $MaxTokens; ContextSize = $ContextSize; Seed = 42; Temperature = 0.1
    Results = @($Results | Select-Object Endpoint, Model, OllamaVersion, Success, Seconds, Tokens,
        TokensPerSecond, JsonValid, DoneReason, LoadSeconds, Answer, Error)
}
$Report | ConvertTo-Json -Depth 12 | Set-Content -LiteralPath (Join-Path $OutputDirectory 'results.json') -Encoding UTF8
$Results | Select-Object Endpoint, Model, OllamaVersion, Success, Seconds, TokensPerSecond, JsonValid, DoneReason, Error |
    Export-Csv -LiteralPath (Join-Path $OutputDirectory 'summary.csv') -NoTypeInformation -Encoding UTF8
$Results | Format-Table Model, Success, Seconds, TokensPerSecond, JsonValid, DoneReason -AutoSize
Write-Host "Results: $OutputDirectory"
if (@($Results | Where-Object { -not $_.Success }).Count) { throw 'One or more models failed; see results.json.' }
