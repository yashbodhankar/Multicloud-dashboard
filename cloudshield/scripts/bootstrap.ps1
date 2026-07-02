Param(
    [switch]$Build
)

Set-Location $PSScriptRoot\..
Copy-Item .env.example .env -ErrorAction SilentlyContinue

if ($Build) {
    docker compose up --build -d
} else {
    docker compose up -d
}

Write-Host "CloudShield services started."
