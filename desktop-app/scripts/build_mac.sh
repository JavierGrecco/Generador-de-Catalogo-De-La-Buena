#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
PYTHON_BIN="${PYTHON_BIN:-python3}"
APP_VERSION="$("$PYTHON_BIN" -c 'from catalogos_app import __version__; print(__version__)')"
APP_BUNDLE="dist/DeLaBuenaCatalogos.app"
ICON_TEMP_DIR="$(mktemp -d)"
trap 'rm -rf "$ICON_TEMP_DIR"' EXIT
ICONSET_DIR="$ICON_TEMP_DIR/DeLaBuena.iconset"
mkdir -p "$ICONSET_DIR"
for spec in "16 16x16" "32 16x16@2x" "32 32x32" "64 32x32@2x" "128 128x128" "256 128x128@2x" "256 256x256" "512 256x256@2x" "512 512x512" "1024 512x512@2x"; do
  read -r size name <<< "$spec"
  sips -z "$size" "$size" "assets/brand/delabuena-logo.jpg" --setProperty format png --out "$ICONSET_DIR/icon_$name.png" >/dev/null
done
ICON_PATH="$ICON_TEMP_DIR/DeLaBuena.icns"
iconutil -c icns "$ICONSET_DIR" -o "$ICON_PATH"

"$PYTHON_BIN" -m PyInstaller --noconfirm --clean --windowed \
  --icon "$ICON_PATH" \
  --name "DeLaBuenaCatalogos" \
  --osx-bundle-identifier "com.delabuena.catalogos" \
  --add-data "assets:assets" \
  run_app.py

INFO_PLIST="$APP_BUNDLE/Contents/Info.plist"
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

# PlistBuddy cambia un recurso sellado por la firma que creó PyInstaller.
# Volvemos a firmar el bundle completo DESPUÉS de fijar la versión para evitar
# que macOS detecte la aplicación como dañada por una firma inconsistente.
# La firma ad-hoc valida la integridad, pero no reemplaza Developer ID ni notarización.
codesign --force --deep --sign - --timestamp=none "$APP_BUNDLE"
codesign --verify --deep --strict --verbose=2 "$APP_BUNDLE"

SIGNATURE_DETAILS="$(codesign -dv --verbose=2 "$APP_BUNDLE" 2>&1)"
if ! grep -Fq "Identifier=com.delabuena.catalogos" <<< "$SIGNATURE_DETAILS"; then
  echo "La identidad de firma del bundle macOS no coincide con com.delabuena.catalogos." >&2
  exit 1
fi

echo "Aplicación macOS $APP_VERSION firmada ad-hoc y verificada: $APP_BUNDLE"
