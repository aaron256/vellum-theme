#!/usr/bin/env python3
"""Generate terminal theme configs from palette.json and verify contrast ratios."""

from __future__ import annotations

import json
import math
import plistlib
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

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


def build_yazi_flavor_toml(v: dict) -> str:
    a = v["ansi"]
    is_dark = v["appearance"] == "dark"
    bg = v["background"]
    elev = v["bgElevated"]
    sel = v["selection"]
    fg = v["foreground"]
    dim = a["brightBlack"]

    # High-contrast pill ink & subtle chrome tailored per polarity
    pill_fg = bg if is_dark else a["brightWhite"]
    alt_bg = elev if is_dark else sel
    alt_fg_blue = a["blue"] if is_dark else a["brightBlue"]
    alt_fg_cyan = a["cyan"] if is_dark else a["brightCyan"]
    alt_fg_red = a["red"] if is_dark else a["brightRed"]
    border_fg = "#4B4E47" if is_dark else "#B5AEA0"
    sep_fg = "#5E6159" if is_dark else "#9E9789"
    find_fg = a["yellow"] if is_dark else a["brightYellow"]
    progress_bg = elev if is_dark else a["white"]
    spot_cell_bg = sel
    spot_cell_fg = fg

    return f'''# {v["name"]} — Yazi Flavor (Vellum Theme)
# https://github.com/aaron256/vellum-theme

# : Manager {{{{{{

[mgr]
cwd = {{ fg = "{a["cyan"]}", bold = true }}

# Hovered (reversed guarantees WCAG AA+ contrast for every filetype)
hovered         = {{ reversed = true }}
preview_hovered = {{ underline = true }}

# Find
find_keyword  = {{ fg = "{find_fg}", bg = "{elev}", bold = true, italic = true, underline = true }}
find_position = {{ fg = "{a["magenta"]}", bg = "reset", bold = true, italic = true }}

# Marker
marker_copied   = {{ fg = "{a["green"]}", bg = "{a["green"]}" }}
marker_cut      = {{ fg = "{a["red"]}", bg = "{a["red"]}" }}
marker_marked   = {{ fg = "{a["cyan"]}", bg = "{a["cyan"]}" }}
marker_selected = {{ fg = "{a["yellow"]}", bg = "{a["yellow"]}" }}

# Count
count_copied   = {{ fg = "{pill_fg}", bg = "{a["green"]}", bold = true }}
count_cut      = {{ fg = "{pill_fg}", bg = "{a["red"]}", bold = true }}
count_selected = {{ fg = "{pill_fg}", bg = "{a["yellow"]}", bold = true }}

# Border
border_symbol = "│"
border_style  = {{ fg = "{border_fg}" }}

# : }}}}}}


# : Tabs {{{{{{

[tabs]
active   = {{ fg = "{pill_fg}", bg = "{a["blue"]}", bold = true }}
inactive = {{ fg = "{fg}", bg = "{elev}" }}

# : }}}}}}


# : Mode {{{{{{

[mode]
normal_main = {{ fg = "{pill_fg}", bg = "{a["blue"]}", bold = true }}
normal_alt  = {{ fg = "{alt_fg_blue}", bg = "{alt_bg}", bold = true }}

select_main = {{ fg = "{pill_fg}", bg = "{a["cyan"]}", bold = true }}
select_alt  = {{ fg = "{alt_fg_cyan}", bg = "{alt_bg}", bold = true }}

unset_main = {{ fg = "{pill_fg}", bg = "{a["red"]}", bold = true }}
unset_alt  = {{ fg = "{alt_fg_red}", bg = "{elev}", bold = true }}

# : }}}}}}


# : Status bar {{{{{{

[status]
overall = {{ fg = "{fg}", bg = "{bg}" }}

# Permissions
perm_sep   = {{ fg = "{dim}" }}
perm_type  = {{ fg = "{a["blue"]}" }}
perm_read  = {{ fg = "{a["yellow"]}" }}
perm_write = {{ fg = "{a["red"]}" }}
perm_exec  = {{ fg = "{a["green"]}" }}

# Progress
progress_label  = {{ fg = "{fg}", bold = true }}
progress_normal = {{ fg = "{a["green"]}", bg = "{progress_bg}" }}
progress_error  = {{ fg = "{a["red"]}", bg = "{progress_bg}" }}

# : }}}}}}


# : Pick {{{{{{

[pick]
border   = {{ fg = "{a["blue"]}" }}
active   = {{ fg = "{a["magenta"]}", bold = true }}
inactive = {{ fg = "{fg}" }}

# : }}}}}}


# : Input {{{{{{

[input]
border   = {{ fg = "{a["blue"]}" }}
title    = {{ fg = "{fg}", bold = true }}
value    = {{ fg = "{fg}" }}
selected = {{ reversed = true }}

# : }}}}}}


# : Confirm {{{{{{

[confirm]
border  = {{ fg = "{a["blue"]}" }}
title   = {{ fg = "{a["blue"]}", bold = true }}
content = {{ fg = "{fg}" }}
list    = {{ fg = "{fg}" }}
btn_yes = {{ reversed = true, bold = true }}
btn_no  = {{ fg = "{fg}" }}

# : }}}}}}


# : Completion {{{{{{

[cmp]
border   = {{ fg = "{a["blue"]}" }}
active   = {{ fg = "{fg}", bg = "{sel}", bold = true }}
inactive = {{ fg = "{fg}" }}

# : }}}}}}


# : Tasks {{{{{{

[tasks]
border  = {{ fg = "{a["blue"]}" }}
title   = {{ fg = "{fg}", bold = true }}
hovered = {{ fg = "{a["magenta"]}", bold = true }}

# : }}}}}}


# : Which {{{{{{

[which]
cols            = 3
mask            = {{ bg = "{elev}" }}
cand            = {{ fg = "{a["cyan"]}", bold = true }}
rest            = {{ fg = "{dim}" }}
desc            = {{ fg = "{fg}" }}
separator       = "  "
separator_style = {{ fg = "{sep_fg}" }}

# : }}}}}}


# : Help {{{{{{

[help]
on      = {{ fg = "{a["cyan"]}", bold = true }}
run     = {{ fg = "{a["magenta"]}" }}
desc    = {{ fg = "{fg}" }}
hovered = {{ reversed = true, bold = true }}
footer  = {{ fg = "{pill_fg}", bg = "{a["blue"]}" }}

# : }}}}}}


# : Spotter {{{{{{

[spot]
border   = {{ fg = "{a["blue"]}" }}
title    = {{ fg = "{a["blue"]}", bold = true }}
tbl_col  = {{ fg = "{a["cyan"]}", bold = true }}
tbl_cell = {{ fg = "{spot_cell_fg}", bg = "{spot_cell_bg}", bold = true }}

# : }}}}}}


# : Notification {{{{{{

[notify]
title_info  = {{ fg = "{a["green"]}", bold = true }}
title_warn  = {{ fg = "{a["yellow"]}", bold = true }}
title_error = {{ fg = "{a["red"]}", bold = true }}

# : }}}}}}


# : File-specific styles {{{{{{

[filetype]
rules = [
	# Image
	{{ mime = "**/image/*", fg = "{a["cyan"]}" }},
	# Media
	{{ mime = "**/{{audio,video}}/*", fg = "{a["yellow"]}" }},
	# Archive
	{{ mime = "**/application/{{zip,rar,7z*,tar,gzip,xz,zstd,bzip*,lzma,compress,archive,cpio,arj,xar,ms-cab*}}", fg = "{a["magenta"]}" }},
	# Document
	{{ mime = "**/application/{{pdf,doc,rtf}}", fg = "{a["green"]}" }},
	# Virtual file system
	{{ mime = "vfs/{{absent,stale}}", fg = "{dim}" }},
	# Special / broken
	{{ url = "*", is = "orphan", fg = "{a["red"]}" }},
	{{ url = "*", is = "exec", fg = "{a["green"]}" }},
	# Fallback
	{{ url = "*", fg = "{fg}" }},
	{{ url = "*/", fg = "{a["blue"]}" }},
]

# : }}}}}}


# : Icons {{{{{{

[icon]
dirs = [
	{{ name = ".config", text = "", fg = "{a["magenta"]}" }},
	{{ name = ".git", text = "", fg = "{a["cyan"]}" }},
	{{ name = ".github", text = "", fg = "{a["blue"]}" }},
	{{ name = ".npm", text = "", fg = "{a["blue"]}" }},
	{{ name = "Desktop", text = "", fg = "{a["cyan"]}" }},
	{{ name = "Development", text = "", fg = "{a["cyan"]}" }},
	{{ name = "Documents", text = "", fg = "{a["cyan"]}" }},
	{{ name = "Downloads", text = "", fg = "{a["cyan"]}" }},
	{{ name = "Library", text = "", fg = "{a["cyan"]}" }},
	{{ name = "Movies", text = "", fg = "{a["cyan"]}" }},
	{{ name = "Music", text = "", fg = "{a["cyan"]}" }},
	{{ name = "Pictures", text = "", fg = "{a["cyan"]}" }},
	{{ name = "Public", text = "", fg = "{a["cyan"]}" }},
	{{ name = "Videos", text = "", fg = "{a["cyan"]}" }},
]
conds = [
	# Special files
	{{ if = "orphan", text = "", fg = "{a["red"]}" }},
	{{ if = "link", text = "", fg = "{dim}" }},
	{{ if = "block", text = "", fg = "{a["yellow"]}" }},
	{{ if = "char", text = "", fg = "{a["yellow"]}" }},
	{{ if = "fifo", text = "", fg = "{a["yellow"]}" }},
	{{ if = "sock", text = "", fg = "{a["yellow"]}" }},
	{{ if = "sticky", text = "", fg = "{a["magenta"]}" }},
	{{ if = "dummy", text = "", fg = "{a["red"]}" }},

	# Fallback
	{{ if = "dir & hovered", text = "", fg = "{a["blue"]}" }},
	{{ if = "dir", text = "", fg = "{a["blue"]}" }},
	{{ if = "exec", text = "", fg = "{a["green"]}" }},
	{{ if = "!dir", text = "", fg = "{fg}" }},
]

# : }}}}}}
'''


def build_yazi_tmtheme(v: dict) -> str:
    a = v["ansi"]
    is_dark = v["appearance"] == "dark"
    sem_class = "theme.dark.vellum-dark" if is_dark else "theme.light.vellum-light"
    uuid = (
        "4f9c2a60-7f0d-4f6a-a1d8-0a91b2e10001"
        if is_dark
        else "4f9c2a60-7f0d-4f6a-a1d8-0a91b2e10002"
    )
    fg = v["foreground"]
    bg = v["background"]
    elev = v["bgElevated"]
    sel = v["selection"]
    dim = a["brightBlack"]
    type_fg = a["brightYellow"] if is_dark else a["brightYellow"]
    key_fg = a["cyan"]
    op_fg = a["cyan"]
    punct_fg = dim

    rules = [
        ("Text & Source", "text, source, variable.other.readwrite, punctuation.definition.variable", fg, ""),
        ("Comments", "comment, punctuation.definition.comment", dim, "italic"),
        ("Punctuation", "punctuation, punctuation.separator, punctuation.terminator, punctuation.section", punct_fg, ""),
        ("Strings", "string, string.quoted, punctuation.definition.string", a["green"], ""),
        ("String Escapes & Regex", "constant.character.escape, string.regexp", a["magenta"], ""),
        ("Numbers, Booleans & Constants", "constant.numeric, constant.language, variable.other.constant, entity.name.constant, keyword.other.unit", a["yellow"], ""),
        ("Keywords & Storage", "keyword, keyword.control, keyword.operator.word, storage.type, storage.modifier, punctuation.definition.keyword", a["magenta"], ""),
        ("Operators", "keyword.operator, keyword.operator.assignment, keyword.operator.arithmetic, keyword.operator.logical", op_fg, ""),
        ("Functions & Methods", "entity.name.function, meta.function-call, support.function, variable.function", a["blue"], ""),
        ("Types & Classes", "entity.name.type, entity.name.class, entity.name.struct, entity.name.enum, entity.other.inherited-class, support.type, support.class, storage.type.primitive", type_fg, ""),
        ("Properties, Keys & Tags (TOML/JSON/YAML/HTML)", "entity.name.tag, entity.other.attribute-name, support.type.property-name, meta.object-literal.key, meta.mapping.key, variable.other.property, variable.other.member, entity.name.section", key_fg, ""),
        ("Parameters & Builtin Variables", "variable.parameter, variable.language, variable.language.this, variable.language.self", a["red"], "italic"),
        ("Markdown Headings", "markup.heading, entity.name.section.markdown, punctuation.definition.heading", a["blue"], "bold"),
        ("Markdown Bold", "markup.bold", a["yellow"], "bold"),
        ("Markdown Italic", "markup.italic", a["magenta"], "italic"),
        ("Markdown Code", "markup.inline.raw, markup.raw.block, markup.fenced_code", a["green"], ""),
        ("Markdown Links & URLs", "markup.underline.link, string.other.link", a["cyan"], "underline"),
        ("Markdown Lists & Quotes", "punctuation.definition.list, markup.quote", a["yellow"], ""),
        ("Diff Inserted", "markup.inserted, meta.diff.header.to-file", a["green"], ""),
        ("Diff Deleted", "markup.deleted, meta.diff.header.from-file", a["red"], ""),
        ("Diff Changed & Range", "markup.changed, meta.diff.range", a["cyan"], ""),
        ("Invalid & Error", "invalid, invalid.illegal", a["red"], "underline"),
        ("Deprecated", "invalid.deprecated", a["yellow"], "italic"),
    ]

    rule_blocks = []
    for name, scope, color, style in rules:
        style_xml = (
            f"\n          <key>fontStyle</key>\n          <string>{xml_escape(style)}</string>"
            if style
            else ""
        )
        rule_blocks.append(
            f"""      <dict>
        <key>name</key>
        <string>{xml_escape(name)}</string>
        <key>scope</key>
        <string>{xml_escape(scope)}</string>
        <key>settings</key>
        <dict>
          <key>foreground</key>
          <string>{color}</string>{style_xml}
        </dict>
      </dict>"""
        )

    joined_rules = "\n".join(rule_blocks)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
  <dict>
    <key>name</key>
    <string>{xml_escape(v["name"])}</string>
    <key>semanticClass</key>
    <string>{sem_class}</string>
    <key>uuid</key>
    <string>{uuid}</string>
    <key>author</key>
    <string>aaron256</string>
    <key>colorSpaceName</key>
    <string>sRGB</string>
    <key>settings</key>
    <array>
      <dict>
        <key>settings</key>
        <dict>
          <key>background</key>
          <string>{bg}</string>
          <key>foreground</key>
          <string>{fg}</string>
          <key>caret</key>
          <string>{v["cursor"]}</string>
          <key>lineHighlight</key>
          <string>{elev}</string>
          <key>selection</key>
          <string>{sel}</string>
          <key>invisibles</key>
          <string>{dim}</string>
          <key>gutterForeground</key>
          <string>{dim}</string>
          <key>findHighlight</key>
          <string>{sel}</string>
          <key>misspelling</key>
          <string>{a["red"]}</string>
        </dict>
      </dict>
{joined_rules}
    </array>
  </dict>
</plist>
"""


def build_starship(variants: dict) -> str:
    dark = variants["dark"]
    light = variants["light"]

    def palette_block(name: str, v: dict) -> str:
        a = v["ansi"]
        return f"""[palettes.{name}]
fg = '{v["foreground"]}'
muted = '{a["brightBlack"]}'
gold = '{v["cursor"]}'
red = '{a["red"]}'
bright_red = '{a["brightRed"]}'
green = '{a["green"]}'
bright_green = '{a["brightGreen"]}'
yellow = '{a["yellow"]}'
bright_yellow = '{a["brightYellow"]}'
blue = '{a["blue"]}'
bright_blue = '{a["brightBlue"]}'
purple = '{a["magenta"]}'
bright_purple = '{a["brightMagenta"]}'
cyan = '{a["cyan"]}'
bright_cyan = '{a["brightCyan"]}'"""

    body = r'''"$schema" = 'https://starship.rs/config-schema.json'

# Vellum — Clean, background-free Starship prompt theme
# https://github.com/aaron256/vellum-theme
#
# 配色切换 / Palette Selection:
#   vellum_dark  — Vellum Dark 精确色值（默认，所有终端一致生效）
#   vellum_light — Vellum Light 精确色值（浅色纸面背景）
#   vellum_auto  — 映射终端 ANSI 16 色（随终端深浅主题自动切换）
palette = 'vellum_dark'

add_newline = true
continuation_prompt = '[∙](muted) '

format = """
$os\
($username$hostname [in](blue) )\
$directory\
$git_branch\
$git_commit\
$git_state\
$git_status\
$nodejs\
$bun\
$deno\
$python\
$conda\
$rust\
$golang\
$c\
$cpp\
$java\
$kotlin\
$php\
$haskell\
$lua\
$zig\
$dotnet\
$docker_context\
$nix_shell\
$container\
$shlvl\
$jobs\
$cmd_duration\
$status\
$time\
$line_break\
$character"""

# ── 身份与系统（默认仅在 SSH / Root 时显示，保持本机清爽）────────────────────
[os]
disabled = true
style = 'muted'
format = '[$symbol ]($style)'

[os.symbols]
Windows = ''
Macos = '󰀵'
Linux = '󰌽'
Ubuntu = '󰕈'
Debian = '󰣚'
Arch = '󰣇'
Fedora = '󰣛'
Alpine = ''

[username]
show_always = false
style_user = 'gold'
style_root = 'bold bright_red'
format = '[$user]($style)'

[hostname]
ssh_only = true
style = 'muted'
format = '[@$hostname]($style)'

# ── 目录路径（高亮 Git 仓库根目录，弱化上层路径）─────────────────────────────
[directory]
style = 'bold blue'
read_only = ' 󰌾'
read_only_style = 'red'
truncation_length = 3
truncation_symbol = '…/'
truncate_to_repo = false
repo_root_style = 'bold bright_blue'
before_repo_root_style = 'muted'
format = '[$path]($style)[$read_only]($read_only_style)'
repo_root_format = '[$before_root_path]($before_repo_root_style)[$repo_root]($repo_root_style)[$path](blue)[$read_only]($read_only_style)'

# ── Git 信息（分支 + 括号内分色计数状态）────────────────────────────────────
[git_branch]
symbol = ''
style = 'purple'
truncation_length = 28
truncation_symbol = '…'
format = ' [on $symbol $branch(:$remote_branch)]($style)'

[git_commit]
style = 'muted'
tag_disabled = false
tag_symbol = ' 󰓹 '
format = ' [at #$hash$tag]($style)'

[git_state]
style = 'bold gold'
format = ' [$state( $progress_current/$progress_total)]($style)'

[git_status]
format = '([ \[](muted)$conflicted$staged$modified$renamed$deleted$untracked$stashed$ahead_behind[\]](muted))'
conflicted = '[=$count](bold bright_red)'
staged = '[+$count](green)'
modified = '[!$count](yellow)'
renamed = '[»$count](blue)'
deleted = '[✘$count](red)'
untracked = '[?$count](cyan)'
stashed = '[*$count](muted)'
ahead = '[⇡$count](bright_cyan)'
behind = '[⇣$count](gold)'
diverged = '[⇕⇡$ahead_count⇣$behind_count](red)'

# ── 语言与运行环境（仅在对应项目中按需显示）──────────────────────────────────
[nodejs]
symbol = ''
style = 'green'
version_format = '${major}'
format = ' [via $symbol( $version)]($style)'

[bun]
symbol = ''
style = 'gold'
version_format = '${raw}'
format = ' [via $symbol( $version)]($style)'

[deno]
symbol = ''
style = 'cyan'
version_format = '${raw}'
format = ' [via $symbol( $version)]($style)'

[python]
symbol = ''
style = 'yellow'
version_format = '${major}.${minor}'
format = ' [via $symbol( $version)]($style)[( \($virtualenv\))](cyan)'

[conda]
symbol = ''
style = 'cyan'
ignore_base = false
format = ' [via $symbol $environment]($style)'

[rust]
symbol = ''
style = 'gold'
version_format = '${raw}'
format = ' [via $symbol( $version)]($style)'

[golang]
symbol = ''
style = 'cyan'
version_format = '${raw}'
format = ' [via $symbol( $version)]($style)'

[c]
symbol = ''
style = 'blue'
version_format = '${raw}'
format = ' [via $symbol( $version)]($style)'

[cpp]
disabled = false
symbol = ''
style = 'blue'
version_format = '${raw}'
format = ' [via $symbol( $version)]($style)'

[java]
symbol = ''
style = 'red'
version_format = '${raw}'
format = ' [via $symbol( $version)]($style)'

[kotlin]
symbol = ''
style = 'purple'
version_format = '${raw}'
format = ' [via $symbol( $version)]($style)'

[php]
symbol = ''
style = 'purple'
version_format = '${raw}'
format = ' [via $symbol( $version)]($style)'

[haskell]
symbol = ''
style = 'purple'
version_format = '${raw}'
format = ' [via $symbol( $version)]($style)'

[lua]
symbol = ''
style = 'blue'
version_format = '${raw}'
format = ' [via $symbol( $version)]($style)'

[zig]
symbol = ''
style = 'yellow'
version_format = '${raw}'
format = ' [via $symbol( $version)]($style)'

[dotnet]
symbol = ''
style = 'purple'
version_format = '${raw}'
format = ' [via $symbol( $version)]($style)'

[docker_context]
symbol = ''
style = 'blue'
format = ' [via $symbol $context]($style)'

[nix_shell]
symbol = ''
style = 'cyan'
format = ' [via $symbol $state( \($name\))]($style)'

[container]
symbol = '󰏖'
style = 'gold'
format = ' [in $symbol $name]($style)'

# ── 运行反馈与时间 ───────────────────────────────────────────────────────────
[shlvl]
disabled = false
threshold = 2
symbol = '󰆍'
style = 'muted'
format = ' [$symbol $shlvl]($style)'

[jobs]
symbol = '✦'
style = 'blue'
format = ' [$symbol( $number)]($style)'

[cmd_duration]
min_time = 1000
show_milliseconds = false
show_notifications = true
min_time_to_notify = 45000
style = 'gold'
format = ' [took $duration]($style)'

[status]
disabled = false
symbol = '✘'
style = 'bright_red'
format = ' [$symbol $status]($style)'

[time]
disabled = false
time_format = '%T'
style = 'muted'
format = ' [$time]($style)'

# ── 提示符 ───────────────────────────────────────────────────────────────────
[line_break]
disabled = false

[character]
success_symbol = '[❯](bold green)'
error_symbol = '[❯](bold bright_red)'
vimcmd_symbol = '[❮](bold gold)'
vimcmd_replace_one_symbol = '[❮](bold purple)'
vimcmd_replace_symbol = '[❮](bold purple)'
vimcmd_visual_symbol = '[❮](bold cyan)'

# ── Vellum 配色方案（Vellum Dark / Vellum Light / ANSI 自动跟随）──────────────
'''

    auto_block = """[palettes.vellum_auto]
fg = 'white'
muted = 'bright-black'
gold = 'bright-yellow'
red = 'red'
bright_red = 'bright-red'
green = 'green'
bright_green = 'bright-green'
yellow = 'yellow'
bright_yellow = 'bright-yellow'
blue = 'blue'
bright_blue = 'bright-blue'
purple = 'purple'
bright_purple = 'bright-purple'
cyan = 'cyan'
bright_cyan = 'bright-cyan'
"""

    return (
        body
        + palette_block("vellum_dark", dark)
        + "\n\n"
        + palette_block("vellum_light", light)
        + "\n\n"
        + auto_block
    )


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

        yazi_dir = THEMES_DIR / "yazi" / f"{slug}.yazi"
        write_text(yazi_dir / "flavor.toml", build_yazi_flavor_toml(v))
        write_text(yazi_dir / "tmtheme.xml", build_yazi_tmtheme(v))

    write_text(
        THEMES_DIR / "windows-terminal" / "vellum-schemes.json",
        json.dumps(wt_schemes, indent=2) + "\n",
    )
    write_text(
        THEMES_DIR / "starship" / "vellum.toml",
        build_starship(data["variants"]),
    )
    print("\nAll terminal theme files generated successfully.")


if __name__ == "__main__":
    main()
