#!/usr/bin/env bash
# CI: the name macOS itself shows for dist/TwoDegrees.app (Finder, Spotlight, the Dock) is "Two Above", in English
# and in a language the app has no translation for. The file's own name stays TwoDegrees.app; see Resources/Info.plist.
set -euo pipefail
cd "$(dirname "$0")/.."
APP="$PWD/${1:-dist/TwoDegrees.app}"
WORK="$(mktemp -d)"
/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -f "$APP"
cat > "$WORK/name.swift" <<'SWIFT'
import Foundation
print(FileManager.default.displayName(atPath: CommandLine.arguments[1]))
SWIFT
swiftc -o "$WORK/name" "$WORK/name.swift"
for language in en fr; do
  NAME="$("$WORK/name" "$APP" -AppleLanguages "($language)")"
  echo "$language: $NAME"
  # ".app" is there when Finder is set to show all filename extensions.
  [[ "${NAME%.app}" == "Two Above" ]] || { echo "::error::macOS shows the app as \"$NAME\" ($language), not \"Two Above\""; exit 1; }
done
