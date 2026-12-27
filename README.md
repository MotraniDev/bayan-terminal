<div align="center">

# Bayan Terminal · طرفية بيان

**Arabic that reads right in your Linux terminal.**

Right-to-left lines, joined letters, and boxes that stay in place.
Made for people who work with AI coding agents and other terminal apps in Arabic.

[العربية](README.ar.md)

<img src="docs/comparison.png" alt="The same Arabic text in Alacritty, standard Ptyxis and Bayan Terminal" width="780">

</div>

## What you get

| | |
|---|---|
| **Direction by content** | A line is right-to-left when at least 30% of its letters are Arabic, even if it starts with `Git` or `Docker`. Paths, URLs and `code` in backticks are not counted. Lines of code stay left-to-right. |
| **Boxes and tables stay intact** | Borders drawn by terminal apps do not move; the text between them is ordered cell by cell. |
| **On by default** | No escape sequences to type. |
| **Bayan Mono** | A terminal font for Arabic: joined letters, vowel marks, as bright as the English beside it. |
| **Seven colour themes** | Chosen for long sessions; every text colour is at least 4.5:1 against its background. |
| **Safe to try** | Installed for your user only. Your system VTE is not changed. One command removes it. |

It is a small patch to [VTE](https://gitlab.gnome.org/GNOME/vte), the engine inside
[Ptyxis](https://gitlab.gnome.org/chergert/ptyxis). Your agents keep running under their own
programs and accounts: the terminal only draws text.

## Install

Requirements: Ptyxis, VTE 0.84.x, and build tools.

```sh
# Arch Linux
sudo pacman -S --needed git meson ninja pkgconf ptyxis glib2-devel

git clone https://github.com/MotraniDev/bayan-terminal.git
cd bayan-terminal
./install.sh              # or: ./install.sh --default
```

The script downloads VTE 0.84.2, applies the patch, builds it, runs the BiDi tests and installs
under `~/.local`. Then open **Bayan Terminal** from your launcher or run `bayan-terminal`.

Remove it with `./install.sh --remove`.

## Themes

Open the menu, then Preferences → Appearance, and pick one of the **Bayan** themes.

<img src="docs/themes.png" alt="The seven Bayan themes" width="900">

## Good to know

- **Turn off other Arabic "fixers".** A wrapper or script that reorders or reshapes Arabic will
  now reorder it a second time and break it. Run your programs directly.
- **Code** stays left-to-right when its Arabic is in quotes or comments. A terminal cannot know
  what is code, so a line with unquoted Arabic names, a string that runs over several lines, or a
  line that begins with `#` is treated as ordinary text.
- **While typing**, the `~/.` at the start of a path inside an Arabic line can be drawn apart from
  the rest. The text itself is correct.
- **Tables** keep their left-to-right column order; the text inside each cell is right.
- A terminal is a fixed grid, so Arabic will not look like a typeset document.
- Tested on Arch Linux (Omarchy, Hyprland) with VTE 0.84.2 and Ptyxis 50.1. So far the only AI
  agent tried in real use is Antigravity CLI. Reports from other systems and agents are welcome.

Optional: [`extras/compact-titlebar.css`](extras/compact-titlebar.css) makes the Ptyxis title bar
shorter. Append it to `~/.config/gtk-4.0/gtk.css`.

## Help

- Found a line that looks wrong? [Open an issue](https://github.com/MotraniDev/bayan-terminal/issues)
  with the text (not only a screenshot) and the program that printed it.
- If Bayan Terminal helps you, a ⭐ helps other Arabic speakers find it.

## Licence and rights

Copyright (C) 2026 Motrani Abdelouahab. Free software under
[LGPL-3.0-or-later](LICENSE); the font is under the [SIL OFL 1.1](fonts/OFL.txt).
Keep the notices, share your changes, and give modified versions their own name.
Details: [COPYRIGHT.md](COPYRIGHT.md).

## Credits

- [VTE](https://gitlab.gnome.org/GNOME/vte) by the GNOME project.
- [Kawkab Mono](https://github.com/aiaf/kawkab-mono) by Abdullah Arif, the base of Bayan Mono.
- Built with help from AI coding agents (Claude Code and Grok).
