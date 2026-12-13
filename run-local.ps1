# ZTNA Sentinel 1-Click PowerShell Runner & Verification Suite
param(
    [switch]$NoBrowser
)

$ErrorActionPreference = "Stop"
$WorkspaceRoot = $PSScriptRoot

function New-RandomBase32Secret {
    $bytes = New-Object byte[] 20
    $rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
    $rng.GetBytes($bytes)
    $rng.Dispose()
    $alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567"
    $bits = 0
    $value = 0
    $output = New-Object System.Text.StringBuilder
    foreach ($b in $bytes) {
        $value = ($value -shl 8) -bor $b
        $bits += 8
        while ($bits -ge 5) {
            $bits -= 5
            [void]$output.Append($alphabet[($value -shr $bits) -band 31])
        }
    }
    return $output.ToString()
}

# Explicit local development & demo TOTP session bootstrapping
if (-not $env:ZTNA_ENV) { $env:ZTNA_ENV = "development" }
if (-not $env:ZTNA_ENABLE_SIMULATOR) { $env:ZTNA_ENABLE_SIMULATOR = "true" }
if (-not $env:ZTNA_BOOTSTRAP_DEMO_MFA) { $env:ZTNA_BOOTSTRAP_DEMO_MFA = "true" }
if (-not $env:ZTNA_DEMO_ADMIN_TOTP_SECRET) { $env:ZTNA_DEMO_ADMIN_TOTP_SECRET = New-RandomBase32Secret }
if (-not $env:ZTNA_DEMO_FINANCE_TOTP_SECRET) { $env:ZTNA_DEMO_FINANCE_TOTP_SECRET = New-RandomBase32Secret }

$env:ZTNA_TEST_ADMIN_TOTP_SECRET = $env:ZTNA_DEMO_ADMIN_TOTP_SECRET
$env:ZTNA_TEST_FINANCE_TOTP_SECRET = $env:ZTNA_DEMO_FINANCE_TOTP_SECRET

Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "   ZTNA SENTINEL - Zero Trust Network Access Framework" -ForegroundColor White
Write-Host "   NIST SP 800-207 Micro-Segmentation & Continuous Verification" -ForegroundColor Yellow
Write-Host "======================================================================" -ForegroundColor Cyan

Write-Host "`n[1/3] Launching ZTNA Controller Backend (FastAPI :8090)..." -ForegroundColor Green
$BackendJob = Start-Process -FilePath "python" -ArgumentList "-m uvicorn app.main:app --host 127.0.0.1 --port 8090" -WorkingDirectory "$WorkspaceRoot\backend" -PassThru -WindowStyle Hidden

Start-Sleep -Seconds 3

Write-Host "[2/3] Launching SOC Dashboard Server (:3050)..." -ForegroundColor Green
$DashboardJob = Start-Process -FilePath "node" -ArgumentList "server.js" -WorkingDirectory "$WorkspaceRoot\dashboard" -PassThru -WindowStyle Hidden

Start-Sleep -Seconds 2

Write-Host "`n======================================================================" -ForegroundColor Cyan
Write-Host "  ALL SERVICES ONLINE!" -ForegroundColor Green
Write-Host "  - SOC Admin Dashboard:  http://localhost:3050" -ForegroundColor White
Write-Host "  - Interactive Swagger:  http://localhost:8090/docs" -ForegroundColor White
Write-Host "  - Live WebSocket:       ws://localhost:8090/ws/telemetry" -ForegroundColor White
Write-Host "  - Demo TOTP (alice_admin): $($env:ZTNA_DEMO_ADMIN_TOTP_SECRET)" -ForegroundColor Yellow
Write-Host "  - Demo TOTP (bob_finance): $($env:ZTNA_DEMO_FINANCE_TOTP_SECRET)" -ForegroundColor Yellow
Write-Host "======================================================================" -ForegroundColor Cyan

if (-not $NoBrowser) {
    Start-Process "http://localhost:3050"
}

Write-Host "`nExecuting automated verification suites..." -ForegroundColor Yellow
python "$WorkspaceRoot\test-scenarios.py"
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
python "$WorkspaceRoot\test-microsegmentation.py"
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "`nServices are running in background. Run 'Stop-Process -Id $($BackendJob.Id), $($DashboardJob.Id)' to terminate." -ForegroundColor Gray
