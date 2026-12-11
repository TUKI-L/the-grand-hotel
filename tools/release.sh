#!/bin/sh
# Make a new release: sh tools/release.sh 0.2.0 "What changed, one line per item"
# Sets the version, tests, builds the exe, zips it, commits, tags and uploads to GitHub Releases.
set -e
V="$1"; NOTES="$2"
[ -z "$V" ] || [ -z "$NOTES" ] && { echo 'usage: sh tools/release.sh 0.2.0 "notes"'; exit 1; }
G="/c/Users/tukil/AppData/Local/Microsoft/WinGet/Packages/GodotEngine.GodotEngine_Microsoft.Winget.Source_8wekyb3d8bbwe/Godot_v4.7.2-stable_win64_console.exe"
sed -i "s/^config\/version=.*/config\/version=\"$V\"/" project.godot
"$G" --headless --path . res://tests/flow_test.tscn 2>&1 | grep "RESULT: PASS" || { echo "test failed, no release"; exit 1; }
mkdir -p build && rm -f build/TheGrandHotel.exe build/TheGrandHotel.zip
"$G" --headless --path . --export-release "Windows Desktop" build/TheGrandHotel.exe >/dev/null 2>&1
cp tools/Uninstall.bat build/Uninstall.bat
cp WALKTHROUGH.md build/Walkthrough.txt
powershell -NoProfile -Command "Compress-Archive -Force -Path 'build\TheGrandHotel.exe','build\Uninstall.bat','build\Walkthrough.txt' -DestinationPath 'build\TheGrandHotel.zip'"
git add -A && git commit -qm "Release v$V" || true
git tag "v$V" && git push -q && git push -q origin "v$V"
gh release create "v$V" build/TheGrandHotel.zip --title "v$V" --notes "$NOTES"
