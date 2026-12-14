#!/bin/bash
# Requires librsvg, ImageMagick and macOS iconutil. Run from repository root.
set -eu
cd packaging/apple/art
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir "$tmp/hbpilot.iconset"
for n in 16 20 29 32 40 58 60 64 76 80 87 120 128 152 167 180 256 512 640 1024 1280 1920; do
  rsvg-convert -w "$n" hbpilot.svg | magick - -alpha off "PNG24:$tmp/$n.png"
  case "$n" in
    16|32|64|128|256|512) ;;
    *) cp "$tmp/$n.png" "hbpilot-$n.png" ;;
  esac
done
for n in 16 32 128 256 512; do
  cp "$tmp/$n.png" "$tmp/hbpilot.iconset/icon_${n}x$n.png"
  cp "$tmp/$((2*n)).png" "$tmp/hbpilot.iconset/icon_${n}x${n}@2x.png"
done
iconutil -c icns "$tmp/hbpilot.iconset" -o hbpilot.icns
