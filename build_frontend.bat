@echo off
set NODE_DIR=C:\Users\EDY\.workbuddy\binaries\node\versions\22.12.0.installing.10212.__extract_temp__\node-v22.12.0-win-x64
set PATH=%NODE_DIR%;%PATH%
cd /d C:\Users\EDY\WorkBuddy\Claw\paper-format\frontend
call npm run build
