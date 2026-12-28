#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
arch="$(uname -m)"
mkdir -p release
python -m PyInstaller --clean --noconfirm --onedir --console --name AgenticLightRuntime --collect-submodules serial native_runtime.py
python -m PyInstaller --clean --noconfirm --onedir --windowed --name "Agentic Light" --osx-bundle-identifier com.agenticlight.v1 --collect-submodules serial app.py
app="dist/Agentic Light.app"
mkdir -p "$app/Contents/Resources"
ditto dist/AgenticLightRuntime "$app/Contents/Resources/Runtime"
cp Agentic_Light_V1_Installation_Guide.pdf "$app/Contents/Resources/"
# Ad-hoc only: integrity on Apple Silicon; NOT Developer ID signing or notarization.
codesign --force --deep --sign - "$app"
codesign --verify --deep --strict "$app"
# Smoke-test the installed-style runtime before packaging.
"$app/Contents/Resources/Runtime/AgenticLightRuntime" status
mkdir -p build/dmg-stage
ditto "$app" "build/dmg-stage/Agentic Light.app"
cp Agentic_Light_V1_Installation_Guide.pdf build/dmg-stage/
printf 'Open Agentic Light.app. Approve installing it into your personal Applications folder. No firmware upload or administrator access. See the included guide and README. Developer ID signature and notarization are not supplied.\n' > build/dmg-stage/READ-ME.txt
hdiutil create -volname "Agentic Light V1" -srcfolder build/dmg-stage -ov -format UDZO "release/Agentic-Light-V1-macOS-${arch}.dmg"
hdiutil verify "release/Agentic-Light-V1-macOS-${arch}.dmg"
