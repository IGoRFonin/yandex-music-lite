#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

xcodegen generate
xcodebuild \
  -project YaMusic.xcodeproj \
  -scheme YaMusic \
  -configuration Debug \
  -derivedDataPath build \
  test
