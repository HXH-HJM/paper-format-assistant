$ErrorActionPreference = "Continue"
$NODE_DIR = "C:\Users\EDY\.workbuddy\binaries\node\versions\22.12.0.installing.10212.__extract_temp__\node-v22.12.0-win-x64"
$env:PATH = "$NODE_DIR;$env:PATH"
$env:VITE_API_URL = "/api"
Set-Location "C:\Users\EDY\WorkBuddy\Claw\paper-format\frontend"
Write-Host "Starting Vite build..."
& "$NODE_DIR\npm.cmd" run build
