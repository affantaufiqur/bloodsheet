#!/bin/sh
# Builds build/Bloodsheet.app. With --install, also copies it to /Applications.
set -eu
cd "$(dirname "$0")"
PATH="$HOME/.blood/bin:$PATH"
app=build/Bloodsheet.app

mkdir -p "$app/Contents/MacOS" "$app/Contents/Resources"
blood build bloodsheet.main --release -o "$app/Contents/MacOS/Bloodsheet"
cp Info.plist "$app/Contents/Info.plist"
cp assets/Bloodsheet.icns "$app/Contents/Resources/Bloodsheet.icns"
codesign --force --sign "${SIGN_ID:--}" "$app"
echo "Built $app"

if [ "${1:-}" = "--install" ]; then
    installed=/Applications/Bloodsheet.app
    # Servers for agents (`Bloodsheet mcp`) may go on: they keep the old program until they end.
    if pgrep -fq "^$installed/Contents/MacOS/Bloodsheet$"; then
        echo "Quit Bloodsheet first, then run this again." >&2
        exit 1
    fi
    rm -rf "$installed"
    ditto "$app" "$installed"
    echo "Installed $installed"
fi
