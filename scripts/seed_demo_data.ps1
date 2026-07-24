$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
if (-not $env:MONGODB_URI) {
    $env:MONGODB_URI = "mongodb://localhost:27018"
}
if (-not $env:MONGODB_DB) {
    $env:MONGODB_DB = "cloudshield"
}

Push-Location (Join-Path $repoRoot "backend")
try {
    python -m app.infrastructure.fixtures
}
finally {
    Pop-Location
}
