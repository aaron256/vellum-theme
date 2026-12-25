#!/usr/bin/env python3
"""Render a high-DPI side-by-side preview PNG for Vellum Dark & Vellum Light."""

from __future__ import annotations

import json
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
PALETTE_PATH = ROOT / "palette.json"
OUT_PATH = ROOT / "assets" / "preview.png"


def _font_candidates(filename: str, fallbacks: list[Path]) -> list[Path]:
    candidates: list[Path] = []
    env_dir = os.environ.get("VELLUM_FONT_DIR")
    if env_dir:
        candidates.append(Path(env_dir) / filename)

    home = Path.home()
    candidates.extend([
        home / "AppData" / "Local" / "Microsoft" / "Windows" / "Fonts" / filename,
        home / "Library" / "Fonts" / filename,
        home / ".local" / "share" / "fonts" / filename,
        Path("/Library/Fonts") / filename,
    ])
    candidates.extend(fallbacks)
    return candidates


FONT_CANDIDATES_REG = _font_candidates(
    "VellumMonoNF-Regular.ttf",
    [
        Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts" / "CascadiaMono.ttf",
        Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts" / "consola.ttf",
        Path("/System/Library/Fonts/Menlo.ttc"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"),
    ],
)

FONT_CANDIDATES_BOLD = _font_candidates(
    "VellumMonoNF-Bold.ttf",
    [
        Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts" / "CascadiaMono.ttf",
        Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts" / "consolab.ttf",
        Path("/System/Library/Fonts/Menlo.ttc"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"),
    ],
)

ANSI_ORDER = [
    "black", "red", "green", "yellow", "blue", "magenta", "cyan", "white",
    "brightBlack", "brightRed", "brightGreen", "brightYellow",
    "brightBlue", "brightMagenta", "brightCyan", "brightWhite",
]


def load_font(candidates: list[Path], size: int) -> ImageFont.FreeTypeFont:
    for p in candidates:
        if p.exists():
            return ImageFont.truetype(str(p), size=size)
    return ImageFont.load_default()


def hex_rgb(hx: str) -> tuple[int, int, int]:
    hx = hx.lstrip("#")
    return int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16)


def draw_segments(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    segments: list[dict],
    font_reg: ImageFont.FreeTypeFont,
    font_bold: ImageFont.FreeTypeFont,
) -> int:
    cx = x
    for seg in segments:
        text = seg["text"]
        font = font_bold if seg.get("bold") else font_reg
        color = hex_rgb(seg["fg"])
        bbox = draw.textbbox((0, 0), text, font=font)
        tw = bbox[2] - bbox[0]
        if seg.get("pill"):
            pad_x, pad_y = 7, 2
            bg = hex_rgb(seg["bg"])
            draw.rounded_rectangle(
                [cx, y + 1, cx + tw + pad_x * 2, y + 25],
                radius=5,
                fill=bg,
            )
            draw.text((cx + pad_x, y + 2), text, font=font, fill=color)
            cx += tw + pad_x * 2
        elif seg.get("bg"):
            pad_x = 5
            bg = hex_rgb(seg["bg"])
            draw.rounded_rectangle(
                [cx, y + 1, cx + tw + pad_x * 2, y + 25],
                radius=4,
                fill=bg,
            )
            draw.text((cx + pad_x, y + 2), text, font=font, fill=color)
            cx += tw + pad_x * 2
        else:
            draw.text((cx, y + 2), text, font=font, fill=color)
            cx += tw
    return cx


def draw_terminal_card(
    img: Image.Image,
    draw: ImageDraw.ImageDraw,
    x0: int,
    y0: int,
    w: int,
    h: int,
    v: dict,
    fonts: dict,
) -> None:
    a = v["ansi"]
    is_dark = v["appearance"] == "dark"
    bg = hex_rgb(v["background"])
    elev = hex_rgb(v["bgElevated"])
    border = hex_rgb(v["border"])
    fg = v["foreground"]
    dim = a["brightBlack"]
    pill_fg = v["background"] if is_dark else a["brightWhite"]

    # Soft drop shadow
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow)
    sdraw.rounded_rectangle(
        [x0 + 4, y0 + 10, x0 + w + 4, y0 + h + 10],
        radius=18,
        fill=(0, 0, 0, 75),
    )
    img.alpha_composite(shadow)
    draw = ImageDraw.Draw(img)

    # Outer terminal card
    draw.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=16, fill=bg, outline=border, width=2)

    # Title bar
    tb_h = 46
    draw.rounded_rectangle([x0 + 2, y0 + 2, x0 + w - 2, y0 + tb_h], radius=14, fill=elev)
    draw.rectangle([x0 + 2, y0 + tb_h - 14, x0 + w - 2, y0 + tb_h], fill=elev)
    draw.line([x0 + 2, y0 + tb_h, x0 + w - 2, y0 + tb_h], fill=border, width=1)

    # Window dots
    dot_colors = [a["red"], a["yellow"], a["green"]]
    for idx, dc in enumerate(dot_colors):
        cx = x0 + 22 + idx * 20
        cy = y0 + tb_h // 2
        draw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=hex_rgb(dc))

    # Titlebar text
    title_label = f"{v['displayName']}  —  pwsh · ~/vellum-theme"
    draw.text((x0 + 92, y0 + 14), title_label, font=fonts["ui_bold"], fill=hex_rgb(fg))
    metric_badge = "11.9:1 · Lc -81" if is_dark else "12.7:1 · Lc +93"
    mb_box = draw.textbbox((0, 0), metric_badge, font=fonts["small"])
    draw.text((x0 + w - 20 - (mb_box[2] - mb_box[0]), y0 + 15), metric_badge, font=fonts["small"], fill=hex_rgb(dim))

    # Terminal lines
    tx = x0 + 24
    ty = y0 + tb_h + 20
    lh = 33

    lines = [
        [
            {"text": "~/vellum-theme", "fg": a["blue"], "bold": True},
            {"text": " on ", "fg": dim},
            {"text": "main*", "fg": a["magenta"], "bold": True},
            {"text": "  via ", "fg": dim},
            {"text": "py 3.12", "fg": a["yellow"]},
            {"text": "   14:05:16", "fg": dim},
        ],
        [
            {"text": "> ", "fg": a["green"], "bold": True},
            {"text": "git status -sb && pytest -q ", "fg": fg},
            {"text": "# 注释清晰不费眼", "fg": dim},
        ],
        [
            {"text": " M ", "fg": a["yellow"], "bold": True},
            {"text": "scripts/generate.py  ", "fg": fg},
            {"text": " A ", "fg": a["green"], "bold": True},
            {"text": "palette.json  ", "fg": a["cyan"]},
            {"text": " D ", "fg": a["red"], "bold": True},
            {"text": "old.toml", "fg": dim},
        ],
        [
            {"text": "@@ -12,3 +12,4 @@ ", "fg": a["cyan"], "bold": True},
            {"text": "def calibrate_oklch(theme):", "fg": dim},
        ],
        [
            {"text": "- background = \"#000000\"  # harsh glare & halation", "fg": a["red"]},
        ],
        [
            {"text": f"+ background = \"{v['background']}\"  # warm neutral canvas", "fg": a["green"]},
        ],
        [
            {"text": f"+ selection  = \"{v['selection']}\"  ", "fg": a["green"]},
            {"text": "选中高亮区文字仍满足 AA 对比", "fg": fg, "bg": v["selection"]},
        ],
        [],
        [
            {"text": "14:05:17 ", "fg": dim},
            {"text": "INFO", "fg": pill_fg, "bg": a["blue"], "pill": True, "bold": True},
            {"text": "  OKLCH perceptual lightness balanced (6 hues)", "fg": fg},
        ],
        [
            {"text": "14:05:17 ", "fg": dim},
            {"text": "WARN", "fg": pill_fg, "bg": a["yellow"], "pill": True, "bold": True},
            {"text": "  ANSI 8 BrightBlack floor verified ", "fg": fg},
            {"text": ">= 5.0:1 AA", "fg": a["yellow"], "bold": True},
        ],
        [
            {"text": "14:05:18 ", "fg": dim},
            {"text": "FAIL", "fg": pill_fg, "bg": a["red"], "pill": True, "bold": True},
            {"text": "  0 errors  ", "fg": a["brightRed"]},
            {"text": "PASS", "fg": pill_fg, "bg": a["green"], "pill": True, "bold": True},
            {"text": "  18 passed ", "fg": a["brightGreen"], "bold": True},
            {"text": "in 0.42s  ", "fg": dim},
            {"text": "ready", "fg": a["brightCyan"], "bold": True},
        ],
        [
            {"text": "> ", "fg": a["green"], "bold": True},
            {"text": "rg --color=always \"Vellum\" ", "fg": fg},
            {"text": "README.md", "fg": a["brightBlue"], "bold": True},
        ],
    ]

    for i, segs in enumerate(lines):
        cy = ty + i * lh
        if not segs:
            continue
        end_x = draw_segments(draw, tx, cy, segs, fonts["code"], fonts["code_bold"])
        if i == len(lines) - 1:
            # Cursor block
            draw.rounded_rectangle(
                [end_x + 4, cy + 2, end_x + 15, cy + 24],
                radius=2,
                fill=hex_rgb(v["cursor"]),
            )

    # Divider above ANSI 16 swatch strip
    sw_top = y0 + h - 154
    draw.line([x0 + 20, sw_top, x0 + w - 20, sw_top], fill=border, width=1)

    draw.text((x0 + 24, sw_top + 12), "ANSI 16 PALETTE", font=fonts["tiny_bold"], fill=hex_rgb(dim))
    core_note = f"BG {v['background']}  ·  FG {v['foreground']}  ·  CUR {v['cursor']}  ·  SEL {v['selection']}"
    cn_box = draw.textbbox((0, 0), core_note, font=fonts["tiny"])
    draw.text((x0 + w - 24 - (cn_box[2] - cn_box[0]), sw_top + 12), core_note, font=fonts["tiny"], fill=hex_rgb(dim))

    # Two rows of 8 swatches
    cols = 8
    pad_x = 24
    gap_x = 10
    sw_w = (w - pad_x * 2 - gap_x * (cols - 1)) // cols
    sw_h = 26

    for row in range(2):
        ry = sw_top + 38 + row * 54
        for col in range(cols):
            idx = row * 8 + col
            hx = a[ANSI_ORDER[idx]]
            sx = x0 + pad_x + col * (sw_w + gap_x)
            draw.rounded_rectangle(
                [sx, ry, sx + sw_w, ry + sw_h],
                radius=6,
                fill=hex_rgb(hx),
                outline=border,
                width=1,
            )
            label = hx.upper()
            lb = draw.textbbox((0, 0), label, font=fonts["tiny"])
            lx = sx + (sw_w - (lb[2] - lb[0])) // 2
            draw.text((lx, ry + sw_h + 5), label, font=fonts["tiny"], fill=hex_rgb(dim))


def main() -> None:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    w, h = 1720, 820
    img = Image.new("RGBA", (w, h), hex_rgb("#232522") + (255,))
    draw = ImageDraw.Draw(img)

    fonts = {
        "title": load_font(FONT_CANDIDATES_BOLD, 30),
        "subtitle": load_font(FONT_CANDIDATES_REG, 17),
        "ui_bold": load_font(FONT_CANDIDATES_BOLD, 16),
        "code": load_font(FONT_CANDIDATES_REG, 16),
        "code_bold": load_font(FONT_CANDIDATES_BOLD, 16),
        "small": load_font(FONT_CANDIDATES_REG, 14),
        "tiny": load_font(FONT_CANDIDATES_REG, 12),
        "tiny_bold": load_font(FONT_CANDIDATES_BOLD, 12),
    }

    # Subtle split architectural background (warm dark stone left -> soft warm sand right)
    draw.rectangle([0, 0, w // 2, h], fill=hex_rgb("#161715"))
    draw.rectangle([w // 2, 0, w, h], fill=hex_rgb("#E7E2D7"))

    # Header bar (centered pill badge over split background)
    pill_w, pill_h = 740, 56
    px0 = (w - pill_w) // 2
    py0 = 22
    draw.rounded_rectangle(
        [px0, py0, px0 + pill_w, py0 + pill_h],
        radius=14,
        fill=hex_rgb("#242623"),
        outline=hex_rgb("#3B3E39"),
        width=1,
    )
    title = "VELLUM THEME"
    sub = "Eye-Friendly OKLCH Terminal Colors · 夜砚 Dark & 素纸 Light"
    tb = draw.textbbox((0, 0), title, font=fonts["ui_bold"])
    sb = draw.textbbox((0, 0), sub, font=fonts["small"])
    gap = 16
    total_w = (tb[2] - tb[0]) + gap + (sb[2] - sb[0])
    tx = (w - total_w) // 2
    draw.text((tx, py0 + 18), title, font=fonts["ui_bold"], fill=hex_rgb("#E2B76F"))
    draw.text((tx + (tb[2] - tb[0]) + gap, py0 + 19), sub, font=fonts["small"], fill=hex_rgb("#DCD8CF"))

    # Draw Dark & Light terminal cards
    card_w = 804
    card_h = 668
    card_y = 100
    draw_terminal_card(img, draw, 40, card_y, card_w, card_h, data["variants"]["dark"], fonts)
    draw_terminal_card(img, draw, w - 40 - card_w, card_y, card_w, card_h, data["variants"]["light"], fonts)

    # Footer notes
    draw = ImageDraw.Draw(img)
    left_foot = "Warm Charcoal #1C1D1B · Low Blue Glare · Anti-OLED Smear · Comments >= 5.0:1"
    right_foot = "Unbleached Paper #F4F1EA · Mineral Inks · Deepened Brights · 10 Terminals Ready"
    draw.text((46, h - 34), left_foot, font=fonts["small"], fill=hex_rgb("#8D8B82"))
    rf_b = draw.textbbox((0, 0), right_foot, font=fonts["small"])
    draw.text((w - 46 - (rf_b[2] - rf_b[0]), h - 34), right_foot, font=fonts["small"], fill=hex_rgb("#69665E"))

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(OUT_PATH, format="PNG", optimize=True)
    print(f"Saved preview image to {OUT_PATH} ({w}x{h})")


if __name__ == "__main__":
    main()
