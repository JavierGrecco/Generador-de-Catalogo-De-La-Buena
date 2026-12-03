#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
PYTHON_BIN="${PYTHON_BIN:-python3}"
APP_VERSION="$("$PYTHON_BIN" -c 'from catalogos_app import __version__; print(__version__)')"

"$PYTHON_BIN" -m PyInstaller --noconfirm --clean --windowed \
  --name "DeLaBuenaCatalogos" \
  --osx-bundle-identifier "com.delabuena.catalogos" \
  --add-data "assets:assets" \
  run_app.py

INFO_PLIST="dist/DeLaBuenaCatalogos.app/Contents/Info.plist"
if [[ ! -f "$INFO_PLIST" ]]; then
  echo "No se encontró Info.plist en la aplicación macOS." >&2
  exit 1
fi

set_plist_value() {
  local key="$1"
  local value="$2"
  if /usr/libexec/PlistBuddy -c "Print :$key" "$INFO_PLIST" >/dev/null 2>&1; then
    /usr/libexec/PlistBuddy -c "Set :$key $value" "$INFO_PLIST"
  else
    /usr/libexec/PlistBuddy -c "Add :$key string $value" "$INFO_PLIST"
  fi
}

set_plist_value "CFBundleShortVersionString" "$APP_VERSION"
set_plist_value "CFBundleVersion" "$APP_VERSION"

BUNDLE_VERSION="$(/usr/libexec/PlistBuddy -c "Print :CFBundleShortVersionString" "$INFO_PLIST")"
BUILD_VERSION="$(/usr/libexec/PlistBuddy -c "Print :CFBundleVersion" "$INFO_PLIST")"
if [[ "$BUNDLE_VERSION" != "$APP_VERSION" || "$BUILD_VERSION" != "$APP_VERSION" ]]; then
  echo "Versiones macOS inesperadas: short=$BUNDLE_VERSION build=$BUILD_VERSION expected=$APP_VERSION" >&2
  exit 1
fi
echo "Aplicación macOS preparada con versión $APP_VERSION."
