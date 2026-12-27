#!/usr/bin/env python3
# Copyright (C) 2026 Motrani Abdelouahab
# SPDX-License-Identifier: LGPL-3.0-or-later
"""Write the Bayan colour themes for Ptyxis and check their contrast."""
from pathlib import Path

# name: background, foreground, cursor, colors 0-15
THEMES = {
    "Bayan 1 Sahara": ("#211c17", "#e4d7c0", "#e0a85c",
        "#3a322a #e0796b #a9b665 #e0a85c #7fa6c4 #c792a8 #89b4a0 #cbbfa9 "
        "#958977 #ec9184 #bdc97c #efbd75 #98bcd8 #d9a9be #a2cab7 #f0e5d0"),
    "Bayan 2 Olive": ("#232a2e", "#d3c6aa", "#a7c080",
        "#3d484d #e98a8c #a7c080 #dbbc7f #7fbbb3 #d699b6 #83c092 #c5c9b8 "
        "#919e95 #f29b9d #bad394 #eacd92 #94cfc7 #e6adc8 #98d4a7 #e4dcc6"),
    "Bayan 3 Deep Sea": ("#17202b", "#cdd8e6", "#6cb6ff",
        "#2c3a4a #f08a8a #8fcf9a #e6c384 #74b0f0 #c3a0e8 #6fc9cf #b9c6d6 "
        "#8496ab #ffa3a3 #a7e3b1 #f5d59c #93c5ff #d6b8f5 #8cdde2 #e8eef6"),
    "Bayan 4 Rose Dusk": ("#221f2e", "#ded9ee", "#ebbcba",
        "#393552 #eb8aa4 #9ccfb0 #f0c887 #8fb4e8 #c4a7e7 #9ccfd8 #d0cbe0 "
        "#948fac #f5a3b9 #b4e0c5 #fbd9a0 #abc9f5 #d8c0f2 #b5e0e8 #efebfa"),
    "Bayan 5 Graphite": ("#242628", "#d2d4cf", "#8fd3c1",
        "#3a3d40 #e8968d #9fc98f #d9bd7a #8cb4e4 #c6a3da #83c5bb #c4c6c1 "
        "#959a9e #f4a9a1 #b4dba5 #ebd093 #a5c8f2 #d8b9e8 #9ad9ce #e9ebe6"),
    "Bayan 6 Paper": ("#f5eede", "#3c352a", "#a4551f",
        "#3c352a #a8342c #46702a #855600 #2a5c8f #87427a #1e6b66 #6b6256 "
        "#70675a #8e2a23 #375a20 #6b4500 #214a74 #6e3463 #175652 #2a251d"),
    "Bayan 7 Mist": ("#edf0f2", "#2b3442", "#2f6fb0",
        "#2b3442 #a93238 #2f6b45 #82560a #275f9e #75469a #146873 #5a6472 "
        "#616b79 #8c282e #255738 #694508 #1f4d81 #603980 #0f545d #1b222d"),
}


def luminance(color):
    channels = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast(a, b):
    high, low = sorted((luminance(a), luminance(b)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def main():
    here = Path(__file__).parent
    failed = False
    for name, (background, foreground, cursor, colors) in THEMES.items():
        colors = colors.split()
        assert len(colors) == 16, name
        light = luminance(background) > 0.5
        # Color 0 is "black": on a dark theme it is a surface colour, not text.
        text = [c for i, c in enumerate(colors) if light or i != 0]
        main_ratio = contrast(foreground, background)
        low = min(contrast(c, background) for c in text)
        print(f"{name:20} text {main_ratio:4.1f}  lowest colour {low:4.1f}")
        failed |= main_ratio < 7 or low < 4.5
        lines = ["[Palette]", f"Name={name}", f"Background={background}",
                 f"Foreground={foreground}", f"Cursor={cursor}"]
        lines += [f"Color{i}={c}" for i, c in enumerate(colors)]
        (here / f"{name}.palette").write_text("\n".join(lines) + "\n")
    raise SystemExit("some colours are too faint" if failed else 0)


if __name__ == "__main__":
    main()
