#!/usr/bin/env bash
# Copyright (C) 2026 Motrani Abdelouahab
# SPDX-License-Identifier: LGPL-3.0-or-later
# Bayan Terminal: Ptyxis with an Arabic-friendly VTE, font and colour themes.
# Installs for the current user only. The system VTE is not changed.
#
#   ./install.sh             build and install
#   ./install.sh --default   also make it the default terminal (xdg-terminal-exec)
#   ./install.sh --remove    undo
#   ./install.sh --force     try with another VTE series
set -euo pipefail

VTE_VERSION=0.84.2
VTE_URL=https://gitlab.gnome.org/GNOME/vte.git
root=$(cd "$(dirname "$(readlink -f "$0")")" && pwd)
lib=$HOME/.local/lib/bayan-vte
bin=$HOME/.local/bin/bayan-terminal
desktop=$HOME/.local/share/applications/bayan-terminal.desktop
palettes=$HOME/.local/share/org.gnome.Ptyxis/palettes
list=${XDG_CONFIG_HOME:-$HOME/.config}/xdg-terminals.list
cache=${XDG_CACHE_HOME:-$HOME/.cache}/bayan-terminal

make_default=false force=false
for arg in "$@"; do
    case $arg in
    --default) make_default=true ;;
    --force) force=true ;;
    --remove)
        rm -rf -- "$lib"
        rm -f -- "$bin" "$desktop" "$palettes/Bayan "*.palette
        [[ -f $list ]] && sed -i '/^bayan-terminal\.desktop$/d' "$list"
        echo "Removed. Build cache left in $cache"
        exit 0
        ;;
    *) echo "unknown option: $arg" >&2; exit 2 ;;
    esac
done

missing=()
for tool in git meson ninja pkg-config ptyxis glib-mkenums; do
    command -v "$tool" >/dev/null || missing+=("$tool")
done
if ((${#missing[@]})); then
    echo "Missing tools: ${missing[*]}" >&2
    echo "On Arch: sudo pacman -S --needed git meson ninja pkgconf ptyxis glib2-devel" >&2
    exit 1
fi

# The patched library replaces the system one inside this terminal, so the
# versions should be from the same series.
system=$(pkg-config --modversion vte-2.91-gtk4 2>/dev/null || echo unknown)
if [[ $system != "${VTE_VERSION%.*}".* && $force == false ]]; then
    echo "Your VTE is $system; this patch is for $VTE_VERSION. Use --force to try anyway." >&2
    exit 1
fi

src=$cache/vte-$VTE_VERSION
if [[ ! -d $src/.git ]]; then
    mkdir -p "$cache"
    git clone --depth 1 --branch "$VTE_VERSION" "$VTE_URL" "$src"
fi
# Start from a clean copy of the release, then apply the patch.
git -C "$src" reset --quiet --hard HEAD
git -C "$src" clean --quiet -fd -e _build -e subprojects
git -C "$src" apply "$root/patches/vte-$VTE_VERSION-arabic.patch"
[[ -d $src/_build ]] ||
    meson setup "$src/_build" "$src" -Dgtk3=false -Dgtk4=true -Dgir=false -Dvapi=false -Ddocs=false
ninja -C "$src/_build"
meson test -C "$src/_build" test-bayan test-bidi

mkdir -p "$lib/fonts" "$palettes" "$(dirname "$bin")" "$(dirname "$desktop")"
# Replace by rename, so a running terminal keeps the copy it has open.
install -m755 "$(readlink -f "$src/_build/src/libvte-2.91-gtk4.so.0")" "$lib/.new"
mv -f "$lib/.new" "$lib/libvte-2.91-gtk4.so.0"
install -m644 "$root"/fonts/BayanMono-*.ttf "$root/fonts/OFL.txt" "$lib/fonts/"
install -m644 "$root"/themes/*.palette "$palettes/"

cat >"$lib/fonts.conf" <<XML
<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "urn:fontconfig:fonts.dtd">
<fontconfig>
  <include ignore_missing="yes">/etc/fonts/fonts.conf</include>
  <dir>$lib/fonts</dir>
  <match target="pattern">
    <test name="lang" compare="contains"><string>ar</string></test>
    <edit name="family" mode="prepend" binding="strong"><string>Bayan Mono</string></edit>
  </match>
</fontconfig>
XML

cat >"$bin" <<SH
#!/bin/sh
# Ptyxis with the Arabic-friendly VTE and font.
export FONTCONFIG_FILE="$lib/fonts.conf"
# Omarchy treats org.omarchy.* windows as terminals (copy, paste, window rules).
appid=
command -v omarchy >/dev/null 2>&1 && appid=--gapplication-app-id=org.omarchy.bayan
LD_LIBRARY_PATH="$lib\${LD_LIBRARY_PATH:+:\$LD_LIBRARY_PATH}" exec ptyxis --standalone \$appid "\$@"
SH
chmod +x "$bin"

cat >"$desktop" <<D
[Desktop Entry]
Type=Application
Name=Bayan Terminal
Name[ar]=طرفية بيان
Comment=Terminal with better Arabic
Comment[ar]=طرفية تكتب العربية من اليمين إلى اليسار
Exec=$bin
Icon=utilities-terminal
Categories=System;TerminalEmulator;
X-TerminalArgExec=-e
X-TerminalArgDir=--working-directory=
X-TerminalArgTitle=--title=
X-TerminalArgAppId=--gapplication-app-id=
D

if $make_default; then
    mkdir -p "$(dirname "$list")"
    [[ -f $list && ! -f $list.before-bayan ]] && cp "$list" "$list.before-bayan"
    others=$(grep -v '^bayan-terminal\.desktop$' "$list" 2>/dev/null || true)
    printf 'bayan-terminal.desktop\n%s\n' "$others" >"$list"
    echo "Bayan Terminal is now the default terminal."
fi
echo "Installed. Run: bayan-terminal"
