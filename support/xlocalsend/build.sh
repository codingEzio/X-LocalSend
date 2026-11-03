#!/bin/zsh
set -euo pipefail
root=${0:A:h:h:h}
: ${FLUTTER_ROOT:?Set FLUTTER_ROOT to a Flutter 3.41.9 Git checkout}
[[ $(git -C "$FLUTTER_ROOT" rev-parse HEAD) == 00b0c91f06209d9e4a41f71b7a512d6eb3b9c694 ]] || { print -u2 'Flutter commit mismatch'; exit 1; }
[[ $(uname -s) == Darwin && $(uname -m) == arm64 ]] || { print -u2 'Requires Apple Silicon macOS'; exit 1; }
[[ $(pod --version) == 1.17.0 ]] || { print -u2 'Requires CocoaPods 1.17.0'; exit 1; }
rustup run 1.97.1 rustc --version >/dev/null
export RUSTUP_TOOLCHAIN=1.97.1 CARGO_BUILD_JOBS=2 FLUTTER_SUPPRESS_ANALYTICS=true CI=true
export LOCALSEND_CARGO_TARGET_DIR="${XLOCALSEND_RUST_TARGET:-$root/app/build/xlocalsend-rust}"
cd "$root/app"
"$FLUTTER_ROOT/bin/flutter" pub get --enforce-lockfile
"$FLUTTER_ROOT/bin/flutter" analyze --no-pub lib/util/native/receive_batch.dart lib/provider/network/server/controller/receive_controller.dart ../packages/localsend_isolates/lib/src/task/discovery/discovery.dart
"$FLUTTER_ROOT/bin/flutter" build macos --release --no-pub
bundle="$root/app/build/macos/Build/Products/Release/X-LocalSend.app"
sign_dir="$root/app/build/xlocalsend-signing"
mkdir -p "$sign_dir"
for part in "$bundle/Contents/Library/LoginItems/LaunchAtLoginHelper.app" "$bundle/Contents/PlugIns/ShareExtension.appex" "$bundle"; do
  ent="$sign_dir/${part:t}.plist"
  codesign -d --entitlements :- "$part" > "$ent" 2>/dev/null
  python3 - "$ent" <<'PY'
import plistlib,sys
p=sys.argv[1]
with open(p,'rb') as f: v=plistlib.load(f)
v.pop('com.apple.security.get-task-allow',None)
if v.get('com.apple.security.app-sandbox') is not True: raise SystemExit('missing sandbox entitlement')
with open(p,'wb') as f: plistlib.dump(v,f)
PY
  codesign --force --sign - --timestamp=none --entitlements "$ent" "$part"
done
codesign --verify --deep --strict "$bundle"
print "Built and verified: $bundle"
