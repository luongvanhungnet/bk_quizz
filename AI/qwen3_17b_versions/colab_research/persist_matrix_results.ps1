param(
    [Parameter(Mandatory)][string]$ResultDirectory,
    [Parameter(Mandatory)][guid]$OwnerId,
    [Parameter(Mandatory)][string]$ExpectedEmail,
    [string]$ReviewFile,
    [string]$ValidationFile
)
$ErrorActionPreference = 'Stop'
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..\..')).Path
. (Join-Path $repoRoot 'backend\load-local-env.ps1') *> $null
$env:PGPASSWORD = $env:DATABASE_PASSWORD
$owner = $OwnerId.ToString()
$mail = $ExpectedEmail.Replace("'", "''")
$ownerFound = & psql -X -At -v ON_ERROR_STOP=1 -h localhost -U $env:DATABASE_USERNAME -d bkquiz -c "SELECT count(*) FROM users WHERE id='$owner' AND email='$mail' AND deleted_at IS NULL;"
if ($LASTEXITCODE -ne 0 -or "$ownerFound".Trim() -ne '1') { throw 'Target account does not match the requested email.' }
$registry = Get-Content -Raw -Encoding UTF8 (Join-Path $repoRoot 'AI\qwen3_17b_versions\registry.json') | ConvertFrom-Json
$allowed = @($registry.variants | ForEach-Object id)
$sql = [Text.StringBuilder]::new()
[void]$sql.AppendLine('BEGIN;')
$count = 0
foreach ($file in Get-ChildItem -LiteralPath $ResultDirectory -Filter '*.json') {
    $text = [IO.File]::ReadAllText($file.FullName, [Text.Encoding]::UTF8)
    $envelope = $text | ConvertFrom-Json
    $result = $envelope.result
    if (-not $result) { continue }
    if ($result.base_model -ne 'Qwen/Qwen3-1.7B' -or $result.variant -notin $allowed -or
        $result.source_owner_id -ne $owner -or $result.cognitive_level -notin @('L1','L2','L3','L4','L5') -or
        -not $result.benchmark_id -or $result.raw -isnot [string]) { throw "Invalid benchmark evidence: $($file.Name)" }
    $hash = (Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
    $id = [guid]::NewGuid().ToString()
    $jsonSql = $text.Replace("'", "''")
    $variant = $result.variant.Replace("'", "''")
    [void]$sql.AppendLine("INSERT INTO ai_comparison_runs(id,owner_id,variant,evidence,evidence_sha256) VALUES ('$id','$owner','$variant','$jsonSql'::jsonb,'$hash') ON CONFLICT(owner_id,evidence_sha256) DO NOTHING;")
    $count++
}
if (-not $count) { throw 'No measured benchmark results found.' }
if ($ReviewFile) {
    $reviews = Get-Content -Raw -Encoding UTF8 -LiteralPath $ReviewFile | ConvertFrom-Json
    foreach ($entry in $reviews.PSObject.Properties) {
        if ($entry.Name -notmatch '^[A-Za-z0-9_-]+$') { throw 'Invalid review request ID' }
        $reviewJson = ($entry.Value | ConvertTo-Json -Depth 20 -Compress).Replace("'", "''")
        $requestId = $entry.Name
        [void]$sql.AppendLine("UPDATE ai_comparison_runs SET evidence=jsonb_set(evidence,'{review}','$reviewJson'::jsonb) WHERE owner_id='$owner' AND evidence->'result'->>'request_id'='$requestId';")
    }
}
if ($ValidationFile) {
    $validations = Get-Content -Raw -Encoding UTF8 -LiteralPath $ValidationFile | ConvertFrom-Json
    foreach ($entry in $validations.PSObject.Properties) {
        if ($entry.Name -notmatch '^[A-Za-z0-9_-]+$') { throw 'Invalid validation request ID' }
        $validationJson = ($entry.Value | ConvertTo-Json -Depth 20 -Compress).Replace("'", "''")
        $requestId = $entry.Name
        [void]$sql.AppendLine("UPDATE ai_comparison_runs SET evidence=jsonb_set(evidence,'{validation}','$validationJson'::jsonb) WHERE owner_id='$owner' AND evidence->'result'->>'request_id'='$requestId';")
    }
}
[void]$sql.AppendLine('COMMIT;')
$sqlPath = Join-Path (Resolve-Path -LiteralPath $ResultDirectory).Path 'persist-measured-results.sql'
[IO.File]::WriteAllText($sqlPath, $sql.ToString(), [Text.UTF8Encoding]::new($false))
& psql -X -q -v ON_ERROR_STOP=1 -h localhost -U $env:DATABASE_USERNAME -d bkquiz -f $sqlPath
if ($LASTEXITCODE -ne 0) { throw 'Persist failed; transaction rolled back.' }
Write-Output "Persisted/deduplicated $count measured results for the requested account."
