#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

if ! command -v xcodegen >/dev/null 2>&1; then
  echo "xcodegen не найден. Установи: brew install xcodegen" >&2
  exit 1
fi

xcodegen generate
xcodebuild \
  -project YaMusic.xcodeproj \
  -scheme YaMusic \
  -configuration Debug \
  -derivedDataPath build \
  -quiet \
  build

APP="build/Build/Products/Debug/YaMusic.app"
echo "Запускаю $APP"
open "$APP"
