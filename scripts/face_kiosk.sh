#!/usr/bin/env bash
# M01 - shows the face full-screen on the Pi's own 7-inch display (no keyboard / F11 needed).
# Works from PuTTY too: it finds the desktop session of the logged-in Pi user.
cd "$(dirname "$0")/.." || exit 1
PY=.venv/bin/python; [ -x "$PY" ] || PY=python3
PORT="$("$PY" -c 'from eve3.config import load; print(load()["network"]["port"])')" || exit 1
export XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-/run/user/$(id -u)}"
B="$(command -v chromium || command -v chromium-browser)"
[ -n "$B" ] || { echo "chromium is not installed: bash scripts/setup_pi.sh"; exit 1; }
platform=
for sock in "$XDG_RUNTIME_DIR/${WAYLAND_DISPLAY:-wayland-0}" "$XDG_RUNTIME_DIR"/wayland-[0-9]*; do
  if [ -S "$sock" ]; then
    export WAYLAND_DISPLAY="$(basename "$sock")"
    platform=wayland
    break
  fi
done
if [ -z "${platform:-}" ]; then
  [ -S /tmp/.X11-unix/X0 ] || { echo "Log in to the Pi desktop as this PuTTY user, then run ./eve face again."; exit 1; }
  export DISPLAY=:0
  platform=x11
fi
pkill -u "$USER" -f "user-data-dir=$HOME/.config/eve3-kiosk" 2>/dev/null
args=(--kiosk --noerrdialogs --disable-infobars --no-first-run --disable-session-crashed-bubble
      --disable-features=Translate --password-store=basic "--ozone-platform=$platform"
      "--user-data-dir=$HOME/.config/eve3-kiosk" "http://127.0.0.1:${PORT}/")
if [ "${1:-}" = "--background" ]; then
  setsid nohup "$B" "${args[@]}" </dev/null >/dev/null 2>&1 &
  echo "Requested full screen on the Pi desktop. Look for blinking eyes on the 7-inch display."
else
  exec "$B" "${args[@]}"
fi
