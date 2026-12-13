# ZTNA Sentinel PowerShell Runner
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

function Get-TotpCode([string]$Base32Secret) {
    $alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567"
    $clean = ($Base32Secret.ToUpperInvariant() -replace "=", "" -replace "\s", "")
    $bits = 0
    $value = 0
    $keyBytes = New-Object System.Collections.Generic.List[byte]
    foreach ($ch in $clean.ToCharArray()) {
        $idx = $alphabet.IndexOf($ch)
        if ($idx -lt 0) { continue }
        $value = ($value -shl 5) -bor $idx
        $bits += 5
        if ($bits -ge 8) {
            $bits -= 8
            $keyBytes.Add([byte](($value -shr $bits) -band 255))
        }
    }
    $step = [int64][Math]::Floor([DateTimeOffset]::UtcNow.ToUnixTimeSeconds() / 30)
    $msg = [BitConverter]::GetBytes($step)
    if ([BitConverter]::IsLittleEndian) {
        [Array]::Reverse($msg)
    }
    $hmac = New-Object System.Security.Cryptography.HMACSHA1 -ArgumentList (,($keyBytes.ToArray()))
    $hash = $hmac.ComputeHash($msg)
    $hmac.Dispose()
    $offset = $hash[$hash.Length - 1] -band 15
    $binary = (($hash[$offset] -band 127) -shl 24) -bor
              (($hash[$offset + 1] -band 255) -shl 16) -bor
              (($hash[$offset + 2] -band 255) -shl 8) -bor
              ($hash[$offset + 3] -band 255)
    return ($binary % 1000000).ToString("D6")
}

# Explicit local development & demo TOTP session bootstrapping (never hardcode static codes)
if (-not $env:ZTNA_ENV) { $env:ZTNA_ENV = "development" }
if (-not $env:ZTNA_ENABLE_SIMULATOR) { $env:ZTNA_ENABLE_SIMULATOR = "true" }
if (-not $env:ZTNA_BOOTSTRAP_DEMO_MFA) { $env:ZTNA_BOOTSTRAP_DEMO_MFA = "true" }
if (-not $env:ZTNA_DEMO_ADMIN_TOTP_SECRET) { $env:ZTNA_DEMO_ADMIN_TOTP_SECRET = New-RandomBase32Secret }
if (-not $env:ZTNA_DEMO_FINANCE_TOTP_SECRET) { $env:ZTNA_DEMO_FINANCE_TOTP_SECRET = New-RandomBase32Secret }

Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "   ZTNA SENTINEL - Zero Trust Network Access Framework" -ForegroundColor White
Write-Host "======================================================================" -ForegroundColor Cyan

Write-Host "`n[1/2] Launching ZTNA Controller Backend (FastAPI :8090)..." -ForegroundColor Green
$BackendJob = Start-Process -FilePath "python" -ArgumentList "-m uvicorn app.main:app --host 127.0.0.1 --port 8090" -WorkingDirectory "$WorkspaceRoot\backend" -PassThru -WindowStyle Hidden

Start-Sleep -Seconds 3

Write-Host "[2/2] Launching SOC Dashboard Server (:3050)..." -ForegroundColor Green
$DashboardJob = Start-Process -FilePath "node" -ArgumentList "server.js" -WorkingDirectory "$WorkspaceRoot\dashboard" -PassThru -WindowStyle Hidden

Start-Sleep -Seconds 2

$AdminTotp = Get-TotpCode $env:ZTNA_DEMO_ADMIN_TOTP_SECRET
$FinanceTotp = Get-TotpCode $env:ZTNA_DEMO_FINANCE_TOTP_SECRET

Write-Host "`n======================================================================" -ForegroundColor Cyan
Write-Host "  ALL SERVICES ONLINE!" -ForegroundColor Green
Write-Host "  - SOC Admin Dashboard:  http://localhost:3050" -ForegroundColor White
Write-Host "  - Interactive Swagger:  http://localhost:8090/docs" -ForegroundColor White
Write-Host "  - Live WebSocket:       ws://localhost:8090/ws/telemetry" -ForegroundColor White
Write-Host "  - Demo TOTP (alice_admin): secret=$($env:ZTNA_DEMO_ADMIN_TOTP_SECRET) code=$AdminTotp" -ForegroundColor Yellow
Write-Host "  - Demo TOTP (bob_finance): secret=$($env:ZTNA_DEMO_FINANCE_TOTP_SECRET) code=$FinanceTotp" -ForegroundColor Yellow
Write-Host "======================================================================" -ForegroundColor Cyan

if (-not $NoBrowser) {
    Start-Process "http://localhost:3050"
}

Write-Host "`nServices are running in background. Run 'Stop-Process -Id $($BackendJob.Id), $($DashboardJob.Id)' to terminate." -ForegroundColor Gray
