#!/usr/bin/env python3
"""Generate terminal theme configs from palette.json and verify contrast ratios."""

from __future__ import annotations

import json
import math
import plistlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PALETTE_PATH = ROOT / "palette.json"
THEMES_DIR = ROOT / "themes"

ANSI_ORDER = [
    "black",
    "red",
    "green",
    "yellow",
    "blue",
    "magenta",
    "cyan",
    "white",
    "brightBlack",
    "brightRed",
    "brightGreen",
    "brightYellow",
    "brightBlue",
    "brightMagenta",
    "brightCyan",
    "brightWhite",
]


def hex_to_rgb_int(hx: str) -> tuple[int, int, int]:
    hx = hx.lstrip("#")
    return int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16)


def hex_to_rgb_float(hx: str) -> tuple[float, float, float]:
    r, g, b = hex_to_rgb_int(hx)
    return r / 255.0, g / 255.0, b / 255.0


def _lin(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def relative_luminance(hx: str) -> float:
    r, g, b = (_lin(v) for v in hex_to_rgb_float(hx))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def wcag_contrast(c1: str, c2: str) -> float:
    l1, l2 = relative_luminance(c1), relative_luminance(c2)
    return (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)


def apca_contrast(text_hex: str, bg_hex: str) -> float:
    def y_apca(hx: str) -> float:
        r, g, b = hex_to_rgb_float(hx)
        return 0.2126729 * (r**2.4) + 0.7151522 * (g**2.4) + 0.0721750 * (b**2.4)

    yt, yb = y_apca(text_hex), y_apca(bg_hex)
    if yt < 0.022:
        yt += (0.022 - yt) ** 1.414
    if yb < 0.022:
        yb += (0.022 - yb) ** 1.414
    if abs(yb - yt) < 0.0005:
        return 0.0
    if yb > yt:
        sapc = (yb**0.56 - yt**0.57) * 1.14
        return 0.0 if sapc < 0.1 else (sapc - 0.027) * 100.0
    sapc = (yb**0.65 - yt**0.62) * 1.14
    return 0.0 if sapc > -0.1 else (sapc + 0.027) * 100.0


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")


def build_windows_terminal(v: dict) -> dict:
    a = v["ansi"]
    return {
        "name": v["name"],
        "background": v["background"],
        "foreground": v["foreground"],
        "cursorColor": v["cursor"],
        "selectionBackground": v["selection"],
        "black": a["black"],
        "red": a["red"],
        "green": a["green"],
        "yellow": a["yellow"],
        "blue": a["blue"],
        "purple": a["magenta"],
        "cyan": a["cyan"],
        "white": a["white"],
        "brightBlack": a["brightBlack"],
        "brightRed": a["brightRed"],
        "brightGreen": a["brightGreen"],
        "brightYellow": a["brightYellow"],
        "brightBlue": a["brightBlue"],
        "brightPurple": a["brightMagenta"],
        "brightCyan": a["brightCyan"],
        "brightWhite": a["brightWhite"],
    }


def build_vscode(v: dict) -> dict:
    a = v["ansi"]
    return {
        "workbench.colorCustomizations": {
            "terminal.background": v["background"],
            "terminal.foreground": v["foreground"],
            "terminalCursor.foreground": v["cursor"],
            "terminalCursor.background": v["cursorText"],
            "terminal.selectionBackground": v["selection"],
            "terminal.ansiBlack": a["black"],
            "terminal.ansiRed": a["red"],
            "terminal.ansiGreen": a["green"],
            "terminal.ansiYellow": a["yellow"],
            "terminal.ansiBlue": a["blue"],
            "terminal.ansiMagenta": a["magenta"],
            "terminal.ansiCyan": a["cyan"],
            "terminal.ansiWhite": a["white"],
            "terminal.ansiBrightBlack": a["brightBlack"],
            "terminal.ansiBrightRed": a["brightRed"],
            "terminal.ansiBrightGreen": a["brightGreen"],
            "terminal.ansiBrightYellow": a["brightYellow"],
            "terminal.ansiBrightBlue": a["brightBlue"],
            "terminal.ansiBrightMagenta": a["brightMagenta"],
            "terminal.ansiBrightCyan": a["brightCyan"],
            "terminal.ansiBrightWhite": a["brightWhite"],
        }
    }


def build_ghostty(v: dict) -> str:
    a = v["ansi"]
    lines = [
        f"# {v['name']} — Vellum Terminal Color Scheme",
        "# https://github.com/aaron256/vellum-theme",
        "",
        f"background = {v['background']}",
        f"foreground = {v['foreground']}",
        f"cursor-color = {v['cursor']}",
        f"cursor-text = {v['cursorText']}",
        f"selection-background = {v['selection']}",
        f"selection-foreground = {v['selectionForeground']}",
        "",
    ]
    for idx, key in enumerate(ANSI_ORDER):
        lines.append(f"palette = {idx}={a[key]}")
    return "\n".join(lines) + "\n"


def build_alacritty(v: dict) -> str:
    a = v["ansi"]
    return f"""# {v['name']} — Vellum Terminal Color Scheme
# https://github.com/aaron256/vellum-theme

[colors.primary]
background = "{v['background']}"
foreground = "{v['foreground']}"

[colors.cursor]
text = "{v['cursorText']}"
cursor = "{v['cursor']}"

[colors.selection]
text = "{v['selectionForeground']}"
background = "{v['selection']}"

[colors.normal]
black = "{a['black']}"
red = "{a['red']}"
green = "{a['green']}"
yellow = "{a['yellow']}"
blue = "{a['blue']}"
magenta = "{a['magenta']}"
cyan = "{a['cyan']}"
white = "{a['white']}"

[colors.bright]
black = "{a['brightBlack']}"
red = "{a['brightRed']}"
green = "{a['brightGreen']}"
yellow = "{a['brightYellow']}"
blue = "{a['brightBlue']}"
magenta = "{a['brightMagenta']}"
cyan = "{a['brightCyan']}"
white = "{a['brightWhite']}"
"""


def build_kitty(v: dict) -> str:
    a = v["ansi"]
    lines = [
        f"# {v['name']} — Vellum Terminal Color Scheme",
        "# https://github.com/aaron256/vellum-theme",
        "",
        f"foreground              {v['foreground']}",
        f"background              {v['background']}",
        f"selection_foreground    {v['selectionForeground']}",
        f"selection_background    {v['selection']}",
        f"cursor                  {v['cursor']}",
        f"cursor_text_color       {v['cursorText']}",
        f"url_color               {v['link']}",
        "",
        f"active_tab_foreground   {v['foreground']}",
        f"active_tab_background   {v['bgElevated']}",
        f"inactive_tab_foreground {a['brightBlack']}",
        f"inactive_tab_background {v['background']}",
        f"tab_bar_background      {v['background']}",
        "",
    ]
    for idx, key in enumerate(ANSI_ORDER):
        lines.append(f"color{idx:<2d}                 {a[key]}")
    return "\n".join(lines) + "\n"


def build_wezterm(v: dict, meta: dict) -> str:
    a = v["ansi"]
    normal = ",\n  ".join(f'"{a[k]}"' for k in ANSI_ORDER[:8])
    bright = ",\n  ".join(f'"{a[k]}"' for k in ANSI_ORDER[8:])
    return f"""# {v['name']} — Vellum Terminal Color Scheme
# https://github.com/aaron256/vellum-theme

[colors]
foreground = "{v['foreground']}"
background = "{v['background']}"
cursor_bg = "{v['cursor']}"
cursor_border = "{v['cursor']}"
cursor_fg = "{v['cursorText']}"
selection_bg = "{v['selection']}"
selection_fg = "{v['selectionForeground']}"
split = "{v['border']}"
ansi = [
  {normal},
]
brights = [
  {bright},
]

[colors.tab_bar]
background = "{v['background']}"

[colors.tab_bar.active_tab]
bg_color = "{v['bgElevated']}"
fg_color = "{v['foreground']}"

[colors.tab_bar.inactive_tab]
bg_color = "{v['background']}"
fg_color = "{a['brightBlack']}"

[metadata]
name = "{v['name']}"
author = "{meta['author']}"
origin_url = "{meta['homepage']}"
"""


def build_iterm2_bytes(v: dict) -> bytes:
    a = v["ansi"]

    def color_entry(hx: str) -> dict:
        r, g, b = hex_to_rgb_float(hx)
        return {
            "Alpha Component": 1.0,
            "Blue Component": b,
            "Color Space": "sRGB",
            "Green Component": g,
            "Red Component": r,
        }

    plist: dict[str, dict] = {}
    for idx, key in enumerate(ANSI_ORDER):
        plist[f"Ansi {idx} Color"] = color_entry(a[key])
    plist["Background Color"] = color_entry(v["background"])
    plist["Foreground Color"] = color_entry(v["foreground"])
    plist["Bold Color"] = color_entry(v["foreground"])
    plist["Cursor Color"] = color_entry(v["cursor"])
    plist["Cursor Text Color"] = color_entry(v["cursorText"])
    plist["Selection Color"] = color_entry(v["selection"])
    plist["Selected Text Color"] = color_entry(v["selectionForeground"])
    plist["Link Color"] = color_entry(v["link"])
    return plistlib.dumps(plist, fmt=plistlib.FMT_XML, sort_keys=True)


def build_warp(v: dict) -> str:
    a = v["ansi"]
    details = "darker" if v["appearance"] == "dark" else "lighter"
    return f"""# {v['name']} — Vellum Terminal Color Scheme
# https://github.com/aaron256/vellum-theme
name: {v['name']}
accent: "{v['accent']}"
cursor: "{v['cursor']}"
background: "{v['background']}"
foreground: "{v['foreground']}"
details: {details}
terminal_colors:
  normal:
    black: "{a['black']}"
    red: "{a['red']}"
    green: "{a['green']}"
    yellow: "{a['yellow']}"
    blue: "{a['blue']}"
    magenta: "{a['magenta']}"
    cyan: "{a['cyan']}"
    white: "{a['white']}"
  bright:
    black: "{a['brightBlack']}"
    red: "{a['brightRed']}"
    green: "{a['brightGreen']}"
    yellow: "{a['brightYellow']}"
    blue: "{a['brightBlue']}"
    magenta: "{a['brightMagenta']}"
    cyan: "{a['brightCyan']}"
    white: "{a['brightWhite']}"
"""


def build_foot(v: dict) -> str:
    a = v["ansi"]
    strip = lambda hx: hx.lstrip("#").lower()
    lines = [
        f"# {v['name']} — Vellum Terminal Color Scheme",
        "# https://github.com/aaron256/vellum-theme",
        "",
        "[colors]",
        f"foreground={strip(v['foreground'])}",
        f"background={strip(v['background'])}",
        f"selection-foreground={strip(v['selectionForeground'])}",
        f"selection-background={strip(v['selection'])}",
        f"urls={strip(v['link'])}",
        "",
    ]
    for i, k in enumerate(ANSI_ORDER[:8]):
        lines.append(f"regular{i}={strip(a[k])}")
    lines.append("")
    for i, k in enumerate(ANSI_ORDER[8:]):
        lines.append(f"bright{i}={strip(a[k])}")
    return "\n".join(lines) + "\n"


def build_konsole(v: dict) -> str:
    a = v["ansi"]
    fmt = lambda hx: ",".join(str(x) for x in hex_to_rgb_int(hx))
    sections = [
        f"[General]\nDescription={v['name']}\nOpacity=1\nWallpaper=",
        f"[Background]\nColor={fmt(v['background'])}",
        f"[BackgroundIntense]\nColor={fmt(v['bgElevated'])}",
        f"[Foreground]\nColor={fmt(v['foreground'])}",
        f"[ForegroundIntense]\nColor={fmt(v['foreground'])}",
    ]
    for i in range(8):
        normal_hex = a[ANSI_ORDER[i]]
        bright_hex = a[ANSI_ORDER[i + 8]]
        sections.append(f"[Color{i}]\nColor={fmt(normal_hex)}")
        sections.append(f"[Color{i}Intense]\nColor={fmt(bright_hex)}")
    return "\n\n".join(sections) + "\n"


def verify_palette(data: dict) -> None:
    print("=== Contrast Verification (WCAG 2.1 & APCA Lc) ===")
    for variant_key, v in data["variants"].items():
        bg = v["background"]
        fg = v["foreground"]
        a = v["ansi"]
        fg_wcag = wcag_contrast(fg, bg)
        fg_apca = apca_contrast(fg, bg)
        print(f"\n[{v['name']}] BG={bg} FG={fg} -> WCAG {fg_wcag:.2f}:1 | APCA Lc {fg_apca:+.1f}")
        assert 10.0 <= fg_wcag <= 14.5, f"{v['name']} foreground contrast outside eye-comfort band"

        checked_keys = [
            "red", "green", "yellow", "blue", "magenta", "cyan",
            "brightBlack", "brightRed", "brightGreen", "brightYellow",
            "brightBlue", "brightMagenta", "brightCyan",
        ]
        for k in checked_keys:
            ratio = wcag_contrast(a[k], bg)
            lc = apca_contrast(a[k], bg)
            print(f"  {k:14s} {a[k]}  WCAG={ratio:5.2f}:1  APCA={lc:+6.1f}")
            assert ratio >= 4.9, f"{v['name']} {k} failed WCAG AA+ floor ({ratio:.2f})"


def main() -> None:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    verify_palette(data)

    wt_schemes = []
    for variant_key, v in data["variants"].items():
        slug = v["slug"]
        pascal = "Vellum-Dark" if variant_key == "dark" else "Vellum-Light"
        konsole_name = "VellumDark" if variant_key == "dark" else "VellumLight"

        wt = build_windows_terminal(v)
        wt_schemes.append(wt)
        write_text(
            THEMES_DIR / "windows-terminal" / f"{slug}.json",
            json.dumps(wt, indent=2) + "\n",
        )
        write_text(
            THEMES_DIR / "vscode" / f"{slug}.json",
            json.dumps(build_vscode(v), indent=2) + "\n",
        )
        write_text(THEMES_DIR / "ghostty" / slug, build_ghostty(v))
        write_text(THEMES_DIR / "alacritty" / f"{slug}.toml", build_alacritty(v))
        write_text(THEMES_DIR / "kitty" / f"{slug}.conf", build_kitty(v))
        write_text(THEMES_DIR / "wezterm" / f"{slug}.toml", build_wezterm(v, data))

        iterm_path = THEMES_DIR / "iterm2" / f"{pascal}.itermcolors"
        iterm_path.parent.mkdir(parents=True, exist_ok=True)
        iterm_path.write_bytes(build_iterm2_bytes(v))

        write_text(
            THEMES_DIR / "warp" / f"{slug.replace('-', '_')}.yaml",
            build_warp(v),
        )
        write_text(THEMES_DIR / "foot" / f"{slug}.ini", build_foot(v))
        write_text(
            THEMES_DIR / "konsole" / f"{konsole_name}.colorscheme",
            build_konsole(v),
        )

    write_text(
        THEMES_DIR / "windows-terminal" / "vellum-schemes.json",
        json.dumps(wt_schemes, indent=2) + "\n",
    )
    print("\nAll terminal theme files generated successfully.")


if __name__ == "__main__":
    main()
