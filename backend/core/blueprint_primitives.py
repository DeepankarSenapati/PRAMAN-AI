"""
PRAMAN-CORE Shared Technical Blueprint & Schematic Drawing Primitives (Pillow).
Dark industrial CAD aesthetic: deep obsidian-navy canvas, crisp cyan dimensions,
amber spec callouts, emerald audit markers, and Mahindra crimson accent strip.
"""
from __future__ import annotations

import math
from pathlib import Path
from typing import Dict, List, Tuple

from PIL import Image, ImageDraw, ImageFont

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets" / "blueprints"

BG_COLOR = (12, 19, 34)        # Deep industrial blueprint navy
PANEL_BG = (16, 27, 46)        # Title block / callout panel
GRID_COLOR = (22, 36, 58)      # Fine engineering grid
BORDER_COLOR = (71, 130, 218)  # Crisp ISO frame blue
LINE_MAIN = (238, 246, 255)    # Bright crisp white lines
LINE_HIDDEN = (120, 155, 195)  # Dashed hidden lines
LINE_CENTER = (248, 113, 113)  # Red-coral centerlines / danger zones
DIM_COLOR = (56, 189, 248)     # Sky-cyan dimension arrows
AMBER = (250, 204, 21)         # Amber tolerances / flags
EMERALD = (16, 185, 129)       # Emerald verified / savings
VIOLET = (167, 139, 250)       # Violet electrical / EV
TEXT_MUTED = (148, 163, 184)
ACCENT_RED = (227, 24, 55)     # Mahindra Rise Crimson
GDT_BG = (19, 34, 58)


def get_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/System/Library/Fonts/Supplemental/Menlo.ttc",
        "/System/Library/Fonts/Menlo.ttc",
        "/System/Library/Fonts/SFNSMono.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/Library/Fonts/Arial.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size=size)
            except Exception:
                continue
    return ImageFont.load_default()


def draw_dashed_line(
    draw: ImageDraw.ImageDraw,
    p1: Tuple[int, int],
    p2: Tuple[int, int],
    color=LINE_HIDDEN,
    width: int = 2,
    dash: int = 12,
    gap: int = 8,
):
    x1, y1 = p1
    x2, y2 = p2
    dist = math.hypot(x2 - x1, y2 - y1)
    if dist == 0:
        return
    dx, dy = (x2 - x1) / dist, (y2 - y1) / dist
    pos = 0.0
    while pos < dist:
        end = min(pos + dash, dist)
        draw.line(
            [(x1 + dx * pos, y1 + dy * pos), (x1 + dx * end, y1 + dy * end)],
            fill=color,
            width=width,
        )
        pos += dash + gap


def draw_dim_h(
    draw: ImageDraw.ImageDraw,
    x1: int,
    x2: int,
    y: int,
    label: str,
    font,
    ext_y_from: int,
    color=DIM_COLOR,
):
    draw.line([(x1, ext_y_from), (x1, y - 8 if y < ext_y_from else y + 8)], fill=color, width=1)
    draw.line([(x2, ext_y_from), (x2, y - 8 if y < ext_y_from else y + 8)], fill=color, width=1)
    draw.line([(x1, y), (x2, y)], fill=color, width=2)
    draw.polygon([(x1, y), (x1 + 10, y - 4), (x1 + 10, y + 4)], fill=color)
    draw.polygon([(x2, y), (x2 - 10, y - 4), (x2 - 10, y + 4)], fill=color)
    mid = (x1 + x2) // 2
    bbox = draw.textbbox((0, 0), label, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.rectangle([mid - tw // 2 - 6, y - th // 2 - 3, mid + tw // 2 + 6, y + th // 2 + 3], fill=BG_COLOR)
    draw.text((mid - tw // 2, y - th // 2 - 1), label, fill=color, font=font)


def draw_dim_v(
    draw: ImageDraw.ImageDraw,
    x: int,
    y1: int,
    y2: int,
    label: str,
    font,
    ext_x_from: int,
    color=DIM_COLOR,
):
    draw.line([(ext_x_from, y1), (x - 8 if x < ext_x_from else x + 8, y1)], fill=color, width=1)
    draw.line([(ext_x_from, y2), (x - 8 if x < ext_x_from else x + 8, y2)], fill=color, width=1)
    draw.line([(x, y1), (x, y2)], fill=color, width=2)
    draw.polygon([(x, y1), (x - 4, y1 + 10), (x + 4, y1 + 10)], fill=color)
    draw.polygon([(x, y2), (x - 4, y2 - 10), (x + 4, y2 - 10)], fill=color)
    mid = (y1 + y2) // 2
    bbox = draw.textbbox((0, 0), label, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.rectangle([x - tw // 2 - 6, mid - th // 2 - 3, x + tw // 2 + 6, mid + th // 2 + 3], fill=BG_COLOR)
    draw.text((x - tw // 2, mid - th // 2 - 1), label, fill=color, font=font)


def draw_callout_box(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    cells: List[str],
    font,
    border=AMBER,
):
    cx = x
    h = 30
    for cell in cells:
        bbox = draw.textbbox((0, 0), cell, font=font)
        w = (bbox[2] - bbox[0]) + 18
        draw.rectangle([cx, y, cx + w, y + h], fill=GDT_BG, outline=border, width=2)
        draw.text((cx + 9, y + 6), cell, fill=border, font=font)
        cx += w


def create_blueprint_canvas(
    *,
    w: int = 1600,
    h: int = 1040,
    org_header: str,
    pack_code: str,
    title: str,
    subtitle: str,
    doc_code: str,
    revision: str,
    spec_label: str,
    metric_label: str,
    notes_title: str,
    notes: List[str],
    accent: Tuple[int, int, int] = ACCENT_RED,
) -> Tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (w, h), BG_COLOR)
    draw = ImageDraw.Draw(img)

    font_sm = get_font(14)
    font_md = get_font(16)

    # Fine CAD engineering grid
    for gx in range(40, w - 40, 40):
        draw.line([(gx, 40), (gx, h - 40)], fill=GRID_COLOR, width=1)
    for gy in range(40, h - 40, 40):
        draw.line([(40, gy), (w - 40, gy)], fill=GRID_COLOR, width=1)

    # Outer & inner ISO border
    draw.rectangle([20, 20, w - 20, h - 20], outline=BORDER_COLOR, width=2)
    draw.rectangle([42, 42, w - 42, h - 42], outline=BORDER_COLOR, width=2)

    # Zone labels
    for i in range(8):
        zx = 42 + int((w - 84) * (i + 0.5) / 8)
        draw.text((zx, 24), str(i + 1), fill=TEXT_MUTED, font=font_sm)
        draw.text((zx, h - 38), str(i + 1), fill=TEXT_MUTED, font=font_sm)
    for j, letter in enumerate(["A", "B", "C", "D"]):
        zy = 42 + int((h - 84) * (j + 0.5) / 4)
        draw.text((26, zy), letter, fill=TEXT_MUTED, font=font_sm)
        draw.text((w - 36, zy), letter, fill=TEXT_MUTED, font=font_sm)

    # Top pack ribbon badge
    draw.rectangle([60, 56, 360, 88], fill=PANEL_BG, outline=accent, width=2)
    draw.rectangle([60, 56, 68, 88], fill=accent)
    draw.text((80, 63), f"{pack_code}  |  SOVEREIGN AUDIT", fill=LINE_MAIN, font=get_font(14))

    # Notes Panel (Bottom Left)
    nx, ny = 60, h - 252
    draw.rectangle([nx, ny, nx + 790, h - 54], fill=PANEL_BG, outline=BORDER_COLOR, width=2)
    draw.text((nx + 16, ny + 10), notes_title[:78], fill=AMBER, font=font_md)
    for idx, line in enumerate(notes[:6]):
        draw.text((nx + 16, ny + 38 + idx * 25), f"{idx + 1}. {line[:88]}", fill=LINE_MAIN, font=font_sm)

    # Title Block (Bottom Right)
    tx, ty = w - 700, h - 252
    draw.rectangle([tx, ty, w - 42, h - 42], fill=(15, 24, 42), outline=BORDER_COLOR, width=2)
    draw.rectangle([tx, ty, tx + 10, h - 42], fill=accent)
    draw.line([(tx + 10, ty + 50), (w - 42, ty + 50)], fill=BORDER_COLOR, width=1)
    draw.line([(tx + 10, ty + 110), (w - 42, ty + 110)], fill=BORDER_COLOR, width=1)
    draw.line([(tx + 10, ty + 162), (w - 42, ty + 162)], fill=BORDER_COLOR, width=1)
    draw.line([(tx + 355, ty + 110), (tx + 355, h - 42)], fill=BORDER_COLOR, width=1)

    draw.text((tx + 22, ty + 14), org_header[:44], fill=LINE_MAIN, font=get_font(18))
    draw.text((tx + 22, ty + 60), title[:46], fill=DIM_COLOR, font=get_font(18))
    draw.text((tx + 22, ty + 86), subtitle[:58], fill=TEXT_MUTED, font=font_sm)

    draw.text((tx + 22, ty + 118), f"DOC: {doc_code[:24]}", fill=LINE_MAIN, font=get_font(14))
    draw.text((tx + 22, ty + 140), f"REV: {revision[:24]}", fill=AMBER, font=font_sm)
    draw.text((tx + 368, ty + 118), spec_label[:26], fill=LINE_MAIN, font=get_font(14))
    draw.text((tx + 368, ty + 140), metric_label[:28], fill=EMERALD, font=font_sm)
    draw.text((tx + 22, ty + 174), "PRAMAN-AI SOVEREIGN ENGINE • ZERO LLM MATH", fill=TEXT_MUTED, font=get_font(13))

    return img, draw
