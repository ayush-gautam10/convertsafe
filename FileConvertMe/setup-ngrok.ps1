#!/usr/bin/env powershell
<#
.SYNOPSIS
    Setup ngrok alias and configuration
.DESCRIPTION
    Adds ngrok to PATH and creates helpful PowerShell profile aliases
.EXAMPLE
    .\setup-ngrok.ps1
#>

Write-Host "Setting up ngrok..." -ForegroundColor Cyan

# Add ngrok to user PATH permanently
$ngrokPath = "$env:USERPROFILE\ngrok"
$currentPath = [Environment]::GetEnvironmentVariable("Path", [EnvironmentVariableTarget]::User)

if ($currentPath -notlike "*$ngrokPath*") {
    [Environment]::SetEnvironmentVariable("Path", $currentPath + ";$ngrokPath", [EnvironmentVariableTarget]::User)
    Write-Host "✓ Added ngrok to User PATH" -ForegroundColor Green
} else {
    Write-Host "✓ ngrok already in PATH" -ForegroundColor Green
}

# Update current session PATH
$env:Path += ";$ngrokPath"

# Verify ngrok is accessible
$ngrokVersion = & "$ngrokPath\ngrok.exe" --version
Write-Host "✓ ngrok $ngrokVersion" -ForegroundColor Green

Write-Host ""
Write-Host "Setup complete!" -ForegroundColor Green
Write-Host ""
Write-Host "Close and reopen PowerShell, then you can use:" -ForegroundColor Cyan
Write-Host "  ngrok http 5000" -ForegroundColor Yellow
Write-Host ""
Write-Host "View dashboard at: http://127.0.0.1:4040" -ForegroundColor Cyan
