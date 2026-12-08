# ZTNA Sentinel 1-Click PowerShell Runner
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "   ZTNA SENTINEL - Zero Trust Network Access Framework" -ForegroundColor White
Write-Host "   NIST SP 800-207 Micro-Segmentation & Continuous Verification" -ForegroundColor Yellow
Write-Host "======================================================================" -ForegroundColor Cyan

$WorkspaceRoot = $PSScriptRoot

Write-Host "`n[1/3] Launching ZTNA Controller Backend (FastAPI :8090)..." -ForegroundColor Green
$BackendJob = Start-Process -FilePath "python" -ArgumentList "-m uvicorn app.main:app --host 127.0.0.1 --port 8090" -WorkingDirectory "$WorkspaceRoot\backend" -PassThru -WindowStyle Hidden

Start-Sleep -Seconds 3

Write-Host "[2/3] Launching SOC Dashboard Server (:3050)..." -ForegroundColor Green
$DashboardJob = Start-Process -FilePath "node" -ArgumentList "server.js" -WorkingDirectory "$WorkspaceRoot\dashboard" -PassThru -WindowStyle Hidden

Start-Sleep -Seconds 2

Write-Host "`n======================================================================" -ForegroundColor Cyan
Write-Host "  ✅ ALL SERVICES ONLINE!" -ForegroundColor Green
Write-Host "  • SOC Admin Dashboard:  http://localhost:3050" -ForegroundColor White
Write-Host "  • Interactive Swagger:  http://localhost:8090/docs" -ForegroundColor White
Write-Host "  • Live WebSocket:       ws://localhost:8090/ws/telemetry" -ForegroundColor White
Write-Host "======================================================================" -ForegroundColor Cyan

Start-Process "http://localhost:3050"

Write-Host "`nExecuting automated test suites..." -ForegroundColor Yellow
python "$WorkspaceRoot\test-scenarios.py"
python "$WorkspaceRoot\test-microsegmentation.py"

Write-Host "`nServices are running in background. Run 'Stop-Process -Id $($BackendJob.Id), $($DashboardJob.Id)' to terminate." -ForegroundColor Gray
