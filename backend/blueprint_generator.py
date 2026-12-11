"""
Generates high-resolution ISO-style CAD engineering blueprint PNGs for Mahindra sample parts.
These real raster engineering drawings are displayed in the Blueprint Inspector AND passed
directly to Gemini 4 Hydrogen's multimodal vision API for genuine visual extraction.
"""
from __future__ import annotations

import math
from pathlib import Path
from typing import Dict, Tuple

from PIL import Image, ImageDraw, ImageFont

ASSETS_DIR = Path(__file__).parent / "assets" / "blueprints"

# Blueprint aesthetic: crisp industrial technical dark-blueprint slate
BG_COLOR = (13, 21, 36)        # Deep CAD blueprint navy
GRID_COLOR = (22, 36, 58)      # Fine engineering grid
BORDER_COLOR = (96, 165, 250)  # Cyan-blue ISO frame
LINE_MAIN = (238, 246, 255)    # Bright white part outline
LINE_HIDDEN = (120, 155, 195)  # Dashed hidden lines
LINE_CENTER = (248, 113, 113)  # Red-coral centerlines
DIM_COLOR = (56, 189, 248)     # Sky-cyan dimension arrows & text
GDT_BG = (19, 34, 58)
GDT_BORDER = (250, 204, 21)    # Amber GD&T callouts
TEXT_MUTED = (148, 163, 184)
ACCENT_RED = (227, 24, 55)     # Mahindra Rise Crimson


def _get_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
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


def _draw_dashed_line(draw: ImageDraw.ImageDraw, p1: Tuple[int, int], p2: Tuple[int, int], color, width=2, dash=12, gap=8):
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


def _draw_dim_h(draw: ImageDraw.ImageDraw, x1: int, x2: int, y: int, label: str, font, ext_y_from: int):
    draw.line([(x1, ext_y_from), (x1, y - 8 if y < ext_y_from else y + 8)], fill=DIM_COLOR, width=1)
    draw.line([(x2, ext_y_from), (x2, y - 8 if y < ext_y_from else y + 8)], fill=DIM_COLOR, width=1)
    draw.line([(x1, y), (x2, y)], fill=DIM_COLOR, width=2)
    # Arrowheads
    draw.polygon([(x1, y), (x1 + 10, y - 4), (x1 + 10, y + 4)], fill=DIM_COLOR)
    draw.polygon([(x2, y), (x2 - 10, y - 4), (x2 - 10, y + 4)], fill=DIM_COLOR)
    mid = (x1 + x2) // 2
    bbox = draw.textbbox((0, 0), label, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.rectangle([mid - tw // 2 - 6, y - th // 2 - 3, mid + tw // 2 + 6, y + th // 2 + 3], fill=BG_COLOR)
    draw.text((mid - tw // 2, y - th // 2 - 1), label, fill=DIM_COLOR, font=font)


def _draw_dim_v(draw: ImageDraw.ImageDraw, x: int, y1: int, y2: int, label: str, font, ext_x_from: int):
    draw.line([(ext_x_from, y1), (x - 8 if x < ext_x_from else x + 8, y1)], fill=DIM_COLOR, width=1)
    draw.line([(ext_x_from, y2), (x - 8 if x < ext_x_from else x + 8, y2)], fill=DIM_COLOR, width=1)
    draw.line([(x, y1), (x, y2)], fill=DIM_COLOR, width=2)
    draw.polygon([(x, y1), (x - 4, y1 + 10), (x + 4, y1 + 10)], fill=DIM_COLOR)
    draw.polygon([(x, y2), (x - 4, y2 - 10), (x + 4, y2 - 10)], fill=DIM_COLOR)
    mid = (y1 + y2) // 2
    bbox = draw.textbbox((0, 0), label, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.rectangle([x - tw // 2 - 6, mid - th // 2 - 3, x + tw // 2 + 6, mid + th // 2 + 3], fill=BG_COLOR)
    draw.text((x - tw // 2, mid - th // 2 - 1), label, fill=DIM_COLOR, font=font)


def _draw_gdt_box(draw: ImageDraw.ImageDraw, x: int, y: int, cells: list[str], font):
    cx = x
    h = 30
    for cell in cells:
        bbox = draw.textbbox((0, 0), cell, font=font)
        w = (bbox[2] - bbox[0]) + 18
        draw.rectangle([cx, y, cx + w, y + h], fill=GDT_BG, outline=GDT_BORDER, width=2)
        draw.text((cx + 9, y + 6), cell, fill=GDT_BORDER, font=font)
        cx += w


def _draw_iso_frame_and_titleblock(
    draw: ImageDraw.ImageDraw,
    w: int,
    h: int,
    part: Dict,
    notes: list[str],
):
    font_sm = _get_font(14)
    font_md = _get_font(17)
    font_lg = _get_font(22)
    font_xl = _get_font(26)

    # Fine CAD grid
    for gx in range(40, w - 40, 40):
        draw.line([(gx, 40), (gx, h - 40)], fill=GRID_COLOR, width=1)
    for gy in range(40, h - 40, 40):
        draw.line([(40, gy), (w - 40, gy)], fill=GRID_COLOR, width=1)

    # Outer & inner ISO border
    draw.rectangle([20, 20, w - 20, h - 20], outline=BORDER_COLOR, width=2)
    draw.rectangle([42, 42, w - 42, h - 42], outline=BORDER_COLOR, width=2)

    # Zone labels (1..8 top/bottom, A..D left/right)
    cols = 8
    for i in range(cols):
        zx = 42 + int((w - 84) * (i + 0.5) / cols)
        draw.text((zx, 24), str(i + 1), fill=TEXT_MUTED, font=font_sm)
        draw.text((zx, h - 38), str(i + 1), fill=TEXT_MUTED, font=font_sm)
    for j, letter in enumerate(["A", "B", "C", "D"]):
        zy = 42 + int((h - 84) * (j + 0.5) / 4)
        draw.text((26, zy), letter, fill=TEXT_MUTED, font=font_sm)
        draw.text((w - 36, zy), letter, fill=TEXT_MUTED, font=font_sm)

    # Engineering Notes Panel (Bottom Left)
    nx, ny = 60, h - 255
    draw.rectangle([nx, ny, nx + 760, h - 55], fill=(16, 27, 46), outline=BORDER_COLOR, width=2)
    draw.text((nx + 16, ny + 10), "ENGINEERING & MANUFACTURING NOTES (ISO 2768-mK / UNLESS SPECIFIED):", fill=GDT_BORDER, font=font_md)
    for idx, line in enumerate(notes[:6]):
        draw.text((nx + 16, ny + 38 + idx * 25), f"{idx + 1}. {line}", fill=LINE_MAIN, font=font_sm)

    # Title Block (Bottom Right)
    tx, ty = w - 690, h - 255
    draw.rectangle([tx, ty, w - 42, h - 42], fill=(15, 24, 42), outline=BORDER_COLOR, width=2)
    # Mahindra crimson accent bar
    draw.rectangle([tx, ty, tx + 10, h - 42], fill=ACCENT_RED)
    draw.line([(tx + 10, ty + 52), (w - 42, ty + 52)], fill=BORDER_COLOR, width=1)
    draw.line([(tx + 10, ty + 110), (w - 42, ty + 110)], fill=BORDER_COLOR, width=1)
    draw.line([(tx + 10, ty + 160), (w - 42, ty + 160)], fill=BORDER_COLOR, width=1)
    draw.line([(tx + 360, ty + 110), (tx + 360, h - 42)], fill=BORDER_COLOR, width=1)

    draw.text((tx + 24, ty + 14), "MAHINDRA & MAHINDRA LTD. | AUTO & EV ENG.", fill=LINE_MAIN, font=_get_font(19))
    draw.text((tx + 24, ty + 62), part["part_name"][:46], fill=DIM_COLOR, font=_get_font(19))
    draw.text((tx + 24, ty + 88), f"PROGRAM: {part['vehicle_program'][:52]}", fill=TEXT_MUTED, font=font_sm)

    draw.text((tx + 24, ty + 118), f"PART NO: {part['part_number']}", fill=LINE_MAIN, font=_get_font(15))
    draw.text((tx + 24, ty + 140), f"REV: {part['drawing_revision']}", fill=GDT_BORDER, font=font_sm)
    draw.text((tx + 374, ty + 118), f"MATERIAL: {part['material_code']}", fill=LINE_MAIN, font=_get_font(15))
    draw.text((tx + 374, ty + 140), f"NET MASS: {part['target_weight_kg']} kg", fill=DIM_COLOR, font=font_sm)

    draw.text((tx + 24, ty + 170), f"COMMODITY: {part['commodity'][:28]}", fill=LINE_MAIN, font=font_sm)
    draw.text((tx + 24, ty + 192), f"RFQ: {part['rfq_id']} | {part['annual_volume']:,}/YR", fill=TEXT_MUTED, font=_get_font(13))
    draw.text((tx + 374, ty + 170), "PROJECTION: 1st ANGLE ISO", fill=TEXT_MUTED, font=_get_font(13))
    draw.text((tx + 374, ty + 192), "UNITS: mm | SCALE 1:2", fill=TEXT_MUTED, font=_get_font(13))

    # Top header banner
    draw.text((62, 56), f"TECHNICAL RELEASE DRAWING  //  {part['part_number']}  //  CONFIDENTIAL - MAHINDRA SOVEREIGN", fill=TEXT_MUTED, font=font_md)
    _ = font_xl


def _draw_casting_knuckle(draw: ImageDraw.ImageDraw, font_md, font_sm):
    # Front View (Left)
    cx, cy = 460, 440
    draw.text((150, 105), "VIEW A — FRONT ELEVATION (HPDC + 5-AXIS CNC)", fill=DIM_COLOR, font=font_md)

    # Outer structural cast knuckle body (polygon with ribs & bosses)
    poly = [
        (cx - 210, cy - 110), (cx - 120, cy - 220), (cx + 120, cy - 220),
        (cx + 215, cy - 100), (cx + 215, cy + 125), (cx + 130, cy + 215),
        (cx - 140, cy + 215), (cx - 210, cy + 115)
    ]
    draw.polygon(poly, fill=(24, 42, 68), outline=LINE_MAIN, width=4)

    # Structural lightening pockets / ribs
    draw.polygon([(cx - 155, cy - 85), (cx - 90, cy - 155), (cx - 85, cy - 60)], fill=(15, 25, 42), outline=LINE_HIDDEN, width=2)
    draw.polygon([(cx + 155, cy - 80), (cx + 90, cy - 155), (cx + 85, cy - 55)], fill=(15, 25, 42), outline=LINE_HIDDEN, width=2)

    # Main central Bearing Bore Ø72.00 +0.025/-0.000
    r_outer, r_inner = 115, 82
    draw.ellipse([cx - r_outer, cy - r_outer, cx + r_outer, cy + r_outer], outline=LINE_MAIN, width=3)
    draw.ellipse([cx - r_inner, cy - r_inner, cx + r_inner, cy + r_inner], fill=BG_COLOR, outline=LINE_MAIN, width=4)
    _draw_dashed_line(draw, (cx - 145, cy), (cx + 145, cy), LINE_CENTER, width=2)
    _draw_dashed_line(draw, (cx, cy - 240), (cx, cy + 240), LINE_CENTER, width=2)

    # 4x M12x1.5 Caliper/Hub Mounting Bosses
    bosses = [(cx - 135, cy - 150), (cx + 135, cy - 150), (cx - 145, cy + 145), (cx + 145, cy + 145)]
    for bx, by in bosses:
        draw.ellipse([bx - 28, by - 28, bx + 28, by + 28], fill=(30, 52, 82), outline=LINE_MAIN, width=3)
        draw.ellipse([bx - 13, by - 13, bx + 13, by + 13], fill=BG_COLOR, outline=LINE_MAIN, width=2)
        draw.ellipse([bx - 18, by - 18, bx + 18, by + 18], outline=LINE_HIDDEN, width=1)

    # Dimensions
    _draw_dim_h(draw, cx - 210, cx + 215, cy - 265, "268.0 ±0.25", font_sm, cy - 220)
    _draw_dim_v(draw, cx - 270, cy - 220, cy + 215, "194.0 ±0.20", font_sm, cx - 210)

    # Bearing bore callout & GD&T
    draw.line([(cx + 60, cy - 55), (cx + 260, cy - 195), (cx + 390, cy - 195)], fill=GDT_BORDER, width=2)
    draw.text((cx + 268, cy - 222), "Ø72.00 +0.025/-0.000 (H7)  Ra 0.8", fill=GDT_BORDER, font=font_md)
    _draw_gdt_box(draw, cx + 265, cy - 188, ["CYL", "0.015", "A"], font_sm)
    _draw_gdt_box(draw, cx + 265, cy - 152, ["POS", "Ø0.05", "A", "B"], font_sm)

    # 4x M12 callout
    draw.line([(cx + 155, cy + 145), (cx + 270, cy + 175), (cx + 420, cy + 175)], fill=DIM_COLOR, width=2)
    draw.text((cx + 276, cy + 148), "4x M12x1.5-6H x 26 DEEP", fill=DIM_COLOR, font=font_sm)
    draw.text((cx + 276, cy + 182), "2x PRESSED STEEL INSERTS", fill=LINE_MAIN, font=font_sm)

    # Section B-B View (Right)
    sx, sy = 1280, 440
    draw.text((1040, 105), "SECTION B-B — CROSS-SECTIONAL WALL & BOSS PROFILE", fill=DIM_COLOR, font=font_md)
    # Cross section profile
    draw.rectangle([sx - 120, sy - 200, sx + 110, sy + 200], fill=(24, 42, 68), outline=LINE_MAIN, width=3)
    draw.rectangle([sx - 120, sy - 82, sx + 110, sy + 82], fill=BG_COLOR, outline=LINE_MAIN, width=3)
    # Hatching lines on upper/lower walls
    for hx in range(sx - 110, sx + 100, 18):
        draw.line([(hx, sy - 200), (hx + 22, sy - 178)], fill=LINE_HIDDEN, width=1)
        draw.line([(hx, sy + 178), (hx + 22, sy + 200)], fill=LINE_HIDDEN, width=1)
    # Machined datum face A
    draw.line([(sx - 120, sy - 220), (sx - 120, sy + 220)], fill=GDT_BORDER, width=3)
    _draw_gdt_box(draw, sx - 160, sy + 225, ["DATUM", "A"], font_sm)
    _draw_dim_h(draw, sx - 120, sx + 110, sy - 250, "96.0 ±0.15", font_sm, sy - 200)
    draw.text((sx + 135, sy - 110), "NOMINAL WALL: 4.5 mm", fill=LINE_MAIN, font=font_sm)
    draw.text((sx + 135, sy - 82), "DRAFT ANGLE: 1.5° MAX", fill=LINE_MAIN, font=font_sm)
    draw.text((sx + 135, sy - 54), "X-RAY: ASTM E505 LVL 2", fill=GDT_BORDER, font=font_sm)
    draw.text((sx + 135, sy - 26), "MACHINED FACES: Ra 1.6", fill=DIM_COLOR, font=font_sm)


def _draw_forging_arm(draw: ImageDraw.ImageDraw, font_md, font_sm):
    draw.text((150, 105), "VIEW A — CLOSED-DIE HOT FORGED STEERING ARM (42CrMo4)", fill=DIM_COLOR, font=font_md)
    cx, cy = 480, 440
    # Arm body connecting big mounting flange to tapered tie-rod boss
    arm_poly = [
        (cx - 290, cy - 95), (cx - 110, cy - 115), (cx + 210, cy - 58),
        (cx + 280, cy - 42), (cx + 280, cy + 42), (cx + 210, cy + 58),
        (cx - 110, cy + 115), (cx - 290, cy + 95)
    ]
    draw.polygon(arm_poly, fill=(26, 44, 70), outline=LINE_MAIN, width=4)
    # Forged I-beam web recess
    draw.rectangle([cx - 95, cy - 36, cx + 165, cy + 36], fill=(16, 28, 48), outline=LINE_HIDDEN, width=2)
    # 3x Mounting holes on left flange
    for hy in [cy - 62, cy, cy + 62]:
        draw.ellipse([cx - 245, hy - 16, cx - 213, hy + 16], fill=BG_COLOR, outline=LINE_MAIN, width=3)
    # Tapered Tie-Rod Boss on right
    draw.ellipse([cx + 210, cy - 38, cx + 276, cy + 38], fill=(32, 54, 86), outline=LINE_MAIN, width=3)
    draw.ellipse([cx + 224, cy - 22, cx + 262, cy + 22], fill=BG_COLOR, outline=GDT_BORDER, width=3)
    _draw_dashed_line(draw, (cx - 320, cy), (cx + 310, cy), LINE_CENTER, width=2)

    _draw_dim_h(draw, cx - 290, cx + 280, cy - 165, "215.0 ±0.30", font_sm, cy - 115)
    _draw_dim_v(draw, cx - 345, cy - 115, cy + 115, "78.0 ±0.20", font_sm, cx - 290)

    # Taper callout
    draw.line([(cx + 250, cy - 22), (cx + 320, cy - 140), (cx + 510, cy - 140)], fill=GDT_BORDER, width=2)
    draw.text((cx + 328, cy - 168), "1:10 TAPER BORE Ø18.40 ±0.03 (Ra 1.6)", fill=GDT_BORDER, font=font_md)
    _draw_gdt_box(draw, cx + 328, cy - 130, ["POS", "Ø0.08", "A", "B"], font_sm)

    # Right side heat-treat & grain flow schematic
    sx, sy = 1280, 440
    draw.text((1040, 105), "FORGING GRAIN FLOW & SECTION C-C (54 mm DEPTH)", fill=DIM_COLOR, font=font_md)
    draw.rectangle([sx - 180, sy - 75, sx + 180, sy + 75], fill=(24, 42, 68), outline=LINE_MAIN, width=3)
    for gy in range(sy - 55, sy + 60, 18):
        _draw_dashed_line(draw, (sx - 170, gy), (sx + 170, gy), DIM_COLOR, width=1, dash=18, gap=6)
    _draw_dim_v(draw, sx + 225, sy - 75, sy + 75, "54.0 ±0.25", font_sm, sx + 180)
    draw.text((sx - 175, sy + 100), "HARDNESS: 28 - 32 HRC (Q&T)", fill=GDT_BORDER, font=font_md)
    draw.text((sx - 175, sy + 130), "NDT: 100% WET FLUORESCENT MPI (ZERO CRACKS)", fill=LINE_MAIN, font=font_sm)
    draw.text((sx - 175, sy + 158), "COATING: GEOMET 321 ZINC-FLAKE (1000h NSS)", fill=DIM_COLOR, font=font_sm)


def _draw_sheet_metal_beam(draw: ImageDraw.ImageDraw, font_md, font_sm):
    draw.text((150, 105), "VIEW A — EV BATTERY SIDE-IMPACT CROSS-MEMBER (HSLA 340 / DP590 2.0mm)", fill=DIM_COLOR, font=font_md)
    x1, x2, cy = 170, 1060, 390
    # Long hat-section beam
    draw.rectangle([x1, cy - 58, x2, cy + 58], fill=(24, 42, 68), outline=LINE_MAIN, width=4)
    draw.line([(x1, cy - 34), (x2, cy - 34)], fill=LINE_MAIN, width=2)
    draw.line([(x1, cy + 34), (x2, cy + 34)], fill=LINE_MAIN, width=2)
    # End mounting brackets
    draw.rectangle([x1 - 35, cy - 82, x1 + 20, cy + 82], fill=(35, 58, 92), outline=LINE_MAIN, width=3)
    draw.rectangle([x2 - 20, cy - 82, x2 + 35, cy + 82], fill=(35, 58, 92), outline=LINE_MAIN, width=3)
    # 6x M8 Projection weld nuts along flanges
    for nx in [260, 440, 620, 800, 960, 530]:
        draw.ellipse([nx - 10, cy - 10, nx + 10, cy + 10], fill=BG_COLOR, outline=GDT_BORDER, width=2)
    # Robotic MIG weld symbols
    for wx in [x1 + 20, x2 - 20]:
        for wy in [cy - 55, cy, cy + 55]:
            draw.polygon([(wx - 6, wy - 6), (wx + 6, wy), (wx - 6, wy + 6)], fill=ACCENT_RED)

    _draw_dim_h(draw, x1 - 35, x2 + 35, cy - 135, "1140.0 ±0.50", font_sm, cy - 82)
    _draw_dim_v(draw, x1 - 90, cy - 82, cy + 82, "92.0 ±0.3", font_sm, x1 - 35)
    draw.text((220, cy + 110), "18x INTERMITTENT ROBOTIC MIG WELDS (40mm LEG, AWS D1.3)", fill=ACCENT_RED, font=font_md)
    draw.text((220, cy + 142), "6x M8 CLASS-10 PROJECTION WELD NUTS  |  CED E-COAT 22-28 um (720h NSS)", fill=DIM_COLOR, font=font_sm)

    # Hat cross section on right
    sx, sy = 1420, 420
    draw.text((1240, 105), "SECTION A-A — HAT PROFILE", fill=DIM_COLOR, font=font_md)
    hat_pts = [
        (sx - 140, sy + 70), (sx - 75, sy + 70), (sx - 55, sy - 70),
        (sx + 55, sy - 70), (sx + 75, sy + 70), (sx + 140, sy + 70)
    ]
    draw.line(hat_pts, fill=LINE_MAIN, width=8)
    _draw_dim_h(draw, sx - 140, sx + 140, sy + 125, "92.0 mm", font_sm, sy + 70)
    _draw_dim_v(draw, sx + 185, sy - 70, sy + 70, "68.0 mm", font_sm, sx + 140)
    draw.text((sx - 130, sy - 115), "SHEET THICKNESS: t = 2.00 ±0.08 mm", fill=GDT_BORDER, font=font_md)


def _draw_wiring_harness(draw: ImageDraw.ImageDraw, font_md, font_sm):
    draw.text((150, 105), "2D FORMBOARD SCHEMATIC — FRONT BUMPER ADAS RADAR & USS HARNESS (24 CIRCUITS)", fill=DIM_COLOR, font=font_md)
    # Main trunk
    y0 = 420
    draw.line([(200, y0), (1460, y0)], fill=LINE_MAIN, width=10)
    draw.line([(200, y0), (1460, y0)], fill=(250, 204, 21), width=3)  # Corrugated conduit highlight

    # Inline 16-pin TE connector on left
    draw.rectangle([100, y0 - 45, 205, y0 + 45], fill=(35, 58, 92), outline=DIM_COLOR, width=3)
    draw.text((112, y0 - 20), "C1: TE 16P", fill=LINE_MAIN, font=font_sm)
    draw.text((112, y0 + 4), "SEALED", fill=GDT_BORDER, font=font_sm)

    # Center Bosch Radar branch
    draw.line([(820, y0), (820, y0 - 155)], fill=LINE_MAIN, width=7)
    draw.rectangle([730, y0 - 230, 910, y0 - 155], fill=(45, 30, 50), outline=ACCENT_RED, width=3)
    draw.text((744, y0 - 212), "C2: BOSCH RADAR", fill=LINE_MAIN, font=font_sm)
    draw.text((744, y0 - 186), "8-PIN IP69K + CAN-FD", fill=GDT_BORDER, font=font_sm)

    # 4x Ultrasonic Sensor branches
    for idx, bx in enumerate([420, 660, 1020, 1280]):
        draw.line([(bx, y0), (bx, y0 + 130)], fill=LINE_MAIN, width=5)
        draw.rectangle([bx - 58, y0 + 130, bx + 58, y0 + 190], fill=(24, 48, 72), outline=DIM_COLOR, width=2)
        draw.text((bx - 48, y0 + 144), f"USS-{idx+1} (3P)", fill=LINE_MAIN, font=font_sm)
        draw.text((bx - 48, y0 + 166), "SEALED CPA", fill=TEXT_MUTED, font=font_sm)

    # 2x Ultrasonic splice nodes
    for spx in [540, 1140]:
        draw.ellipse([spx - 14, y0 - 14, spx + 14, y0 + 14], fill=ACCENT_RED, outline=LINE_MAIN, width=2)
        draw.text((spx - 42, y0 - 42), "US SPLICE", fill=ACCENT_RED, font=font_sm)

    _draw_dim_h(draw, 200, 1460, y0 + 240, "TOTAL TRUNK LENGTH: 1860 ±15 mm", font_sm, y0 + 190)
    draw.text((1100, 170), "CONDUCTOR: FLRY-B 0.35-0.75 mm² Cu (0.44 kg)", fill=LINE_MAIN, font=font_sm)
    draw.text((1100, 198), "CAN-FD: TWISTED SHIELDED PAIR (50mm LAY)", fill=GDT_BORDER, font=font_sm)
    draw.text((1100, 226), "EOL TEST: 100% CONTINUITY + HI-POT + CLIP CHECK", fill=DIM_COLOR, font=font_sm)


def _draw_ev_busbar(draw: ImageDraw.ImageDraw, font_md, font_sm):
    draw.text((150, 105), "EV 800V SiC INVERTER LAMINATED COPPER BUSBAR + PPS-GF40 OVERMOLD", fill=DIM_COLOR, font=font_md)
    cx, cy = 540, 420
    # Overmolded PPS-GF40 dielectric body
    draw.rounded_rectangle([cx - 260, cy - 125, cx + 260, cy + 125], radius=18, fill=(28, 38, 62), outline=LINE_MAIN, width=4)
    # 3-phase ETP Copper busbar tabs protruding top & bottom
    cu_color = (234, 142, 74)
    for idx, bx in enumerate([cx - 150, cx, cx + 150]):
        # Top DC-Link / AC tabs
        draw.rectangle([bx - 34, cy - 210, bx + 34, cy - 115], fill=cu_color, outline=LINE_MAIN, width=2)
        draw.ellipse([bx - 12, cy - 180, bx + 12, cy - 156], fill=BG_COLOR, outline=LINE_MAIN, width=2)
        draw.text((bx - 22, cy - 236), f"PH-{['U','V','W'][idx]}", fill=GDT_BORDER, font=font_sm)
        # Embedded internal conductor trace (dashed)
        draw.rectangle([bx - 34, cy - 115, bx + 34, cy + 115], outline=cu_color, width=2)
        # Bottom IGBT laser-weld tabs
        draw.rectangle([bx - 28, cy + 115, bx + 28, cy + 195], fill=cu_color, outline=LINE_MAIN, width=2)
        draw.ellipse([bx - 10, cy + 148, bx + 10, cy + 168], fill=BG_COLOR, outline=LINE_MAIN, width=2)

    _draw_dim_h(draw, cx - 260, cx + 260, cy - 265, "245.0 ±0.20", font_sm, cy - 210)
    _draw_dim_v(draw, cx - 325, cy - 210, cy + 195, "188.0 ±0.15", font_sm, cx - 260)

    # Right side EV dielectric & stackup specs
    sx, sy = 1260, 380
    draw.text((1040, 105), "HV STACKUP & DIELECTRIC CLEARANCE (800V DC)", fill=DIM_COLOR, font=font_md)
    draw.rectangle([sx - 180, sy - 75, sx + 180, sy + 75], fill=(28, 38, 62), outline=LINE_MAIN, width=3)
    draw.rectangle([sx - 150, sy - 35, sx + 150, sy - 10], fill=cu_color, outline=LINE_MAIN, width=2)
    draw.rectangle([sx - 150, sy + 10, sx + 150, sy + 35], fill=cu_color, outline=LINE_MAIN, width=2)
    draw.text((sx - 175, sy + 105), "CONDUCTOR: 2.5mm ETP Cu C11000 (0.62 kg) + 3um Sn", fill=cu_color, font=font_sm)
    draw.text((sx - 175, sy + 135), "OVERMOLD: UL94 V-0 PPS-GF40 (0.28 kg) CTI >= 600V", fill=GDT_BORDER, font=font_sm)
    draw.text((sx - 175, sy + 165), "COPLANARITY: ±0.15 mm  |  CREEPAGE >= 12 mm", fill=LINE_MAIN, font=font_sm)
    draw.text((sx - 175, sy + 195), "EOL HV TEST: 4.5 kV DC HI-POT + PARTIAL DISCHARGE", fill=DIM_COLOR, font=font_sm)


def generate_blueprint_for_part(part: Dict) -> Path:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = ASSETS_DIR / f"{part['id']}.png"

    w, h = 1800, 1150
    img = Image.new("RGB", (w, h), BG_COLOR)
    draw = ImageDraw.Draw(img)
    font_md = _get_font(17)
    font_sm = _get_font(14)

    style = part.get("blueprint_style", "casting_knuckle")
    notes_map = {
        "casting_knuckle": [
            "MATERIAL: ADC12 / AlSi9Cu3 ALUMINUM ALLOY, NET MACHINED MASS 2.42 kg.",
            "POROSITY: ASTM E505 LEVEL 2 MAX IN BEARING & CALIPER BOSS ZONES.",
            "CRITICAL BORE Ø72.00 +0.025/-0.000 (H7), CYLINDRICITY 0.015, FINISH Ra 0.8.",
            "2x M12x1.5 PRESSED STEEL THREAD INSERTS ON CALIPER MOUNTING EARS.",
            "ALL UNSPECIFIED FILLETS R3.0, DRAFT 1.5° MAX, DEBURR ALL SHARP EDGES.",
            "100% AIR-GAUGE BORE CHECK & CMM AUDIT PER MAHINDRA EV-Q104."
        ],
        "forging_arm": [
            "MATERIAL: 42CrMo4 (EN19) ALLOY STEEL FORGING, NET MASS 1.86 kg.",
            "HEAT TREATMENT: QUENCH & TEMPER TO 28-32 HRC, FINE TEMPERED MARTENSITE.",
            "SAFETY-CRITICAL STEERING PART: 100% WET FLUORESCENT MPI CRACK INSPECTION.",
            "TAPERED TIE-ROD BORE: 1:10 TAPER Ø18.40 ±0.03, SURFACE FINISH Ra 1.6.",
            "SURFACE PROTECTION: ZINC-FLAKE GEOMET 321 (1000h NEUTRAL SALT SPRAY).",
            "GRAIN FLOW MUST FOLLOW ARM CONTOUR CONTINUOUSLY WITHOUT FLASH FOLD."
        ],
        "sheet_metal_beam": [
            "MATERIAL: HSLA 340 / DP590 AUTOMOTIVE STEEL COIL, THICKNESS 2.00 ±0.08 mm.",
            "OVERALL LENGTH 1140.0 ±0.50 mm, NET ASSEMBLY MASS 3.85 kg.",
            "6x M8 CLASS-10 PROJECTION WELD NUTS WITH TORQUE-OUT >= 35 Nm.",
            "18x ROBOTIC MIG STITCH WELDS (40mm LEG) TO END BRACKETS PER AWS D1.3.",
            "COATING: AUTOMOTIVE CED / E-COAT 22-28 MICRON, 720h NSS CORROSION SPEC.",
            "SPRINGBACK & BOW TOLERANCE <= 1.2 mm OVER FULL 1140 mm SPAN."
        ],
        "wiring_harness": [
            "CONDUCTORS: 24 CIRCUITS FLRY-B (0.35-0.75 mm²) + 1x SHIELDED CAN-FD PAIR.",
            "TOTAL COPPER NET MASS: 0.44 kg; CONDUIT: SLIT PP CORRUGATED LOOM + TESA TAPE.",
            "CONNECTORS: 1x TE 16P SEALED INLINE, 1x BOSCH 8P IP69K RADAR, 4x USS 3P SEALED.",
            "2x ULTRASONIC WELDS SEALED WITH DUAL-WALL ADHESIVE HEAT SHRINK TUBING.",
            "100% AUTOMATED EOL CONTINUITY, HI-POT, SEAL PRESENCE & CLIP CHECKER.",
            "ROUTING & BRANCH TOLERANCE ±15 mm PER MAHINDRA E&E-W402."
        ],
        "ev_busbar": [
            "CONDUCTORS: 2.5 mm ETP COPPER C11000 (0.62 kg), 3-MICRON SELECTIVE MATTE TIN.",
            "INSULATION: UL94 V-0 PPS-GF40 OVERMOLD (0.28 kg), CTI >= 600V (800V CLASS).",
            "TERMINAL COPLANARITY <= ±0.15 mm FOR AUTOMATED SiC IGBT LASER WELDING.",
            "6x M6 A2-70 CAPTIVE STAINLESS NUTS INSERT-MOLDED WITH ZERO RESIN FLASH.",
            "CREEPAGE >= 12 mm, CLEARANCE >= 8 mm PER ISO 6469-3 EV HIGH VOLTAGE.",
            "100% EOL TEST: 4.5 kV DC HI-POT (60s) & PARTIAL DISCHARGE < 5 pC."
        ],
    }

    _draw_iso_frame_and_titleblock(draw, w, h, part, notes_map.get(style, notes_map["casting_knuckle"]))

    if style == "casting_knuckle":
        _draw_casting_knuckle(draw, font_md, font_sm)
    elif style == "forging_arm":
        _draw_forging_arm(draw, font_md, font_sm)
    elif style == "sheet_metal_beam":
        _draw_sheet_metal_beam(draw, font_md, font_sm)
    elif style == "wiring_harness":
        _draw_wiring_harness(draw, font_md, font_sm)
    else:
        _draw_ev_busbar(draw, font_md, font_sm)

    img.save(out_path, format="PNG", optimize=True)
    return out_path


def ensure_all_blueprints(parts: list[Dict]) -> Dict[str, str]:
    paths = {}
    for p in parts:
        path = generate_blueprint_for_part(p)
        paths[p["id"]] = str(path)
    return paths
