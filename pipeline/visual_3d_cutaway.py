#!/usr/bin/env python3
"""
visual_3d_cutaway.py — Motor Gráfico Procedimental Multi-Layout v2.0 (Camino 1 · Claude + shorts-3d-codigo).
- Lee directamente 01_Identidad_y_Marketing/blueprint_visual.json v2.0.
- Implementa los 5 layouts rotativos no solapados dentro de la Zona Segura 9:16 (x:[60,910], y:[220,1480]):
  A: Blueprint Cutaway Vertical
  B: Split Cronológico Antes/Después (usado por Ep #07 Hyundai)
  C: Mesa de Evidencia / Objeto Ancla
  D: Dossier de Archivo Pergamino
  E: Clímax Cinemático Obsidiana
- Implementa las 5 sub-paletas WCAG verificadas (luma de fondo estrictamente en [14, 244]):
  amanecer_ambar, estudio_blueprint, atardecer_portuario, boveda_obsidiana, archivo_pergamino.
- Respeta reglas universales de bucle perfecto (barra cronográfica regresa a 0 al final,
  subtítulos limpios en los últimos 6 fotogramas, pin KB siempre en solapa izquierda).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, Dict, List, Tuple

from PIL import Image, ImageDraw, ImageFont

from narrator_25d_engine import Narrator25DEngine

ROOT_DIR = Path(__file__).resolve().parent.parent
BLUEPRINT_PATH = ROOT_DIR / "01_Identidad_y_Marketing" / "blueprint_visual.json"

SAFE_X_MIN = 60
SAFE_X_MAX = 910
SAFE_Y_MIN = 220
SAFE_Y_MAX = 1480

_BLUEPRINT_CACHE: Dict[str, Any] | None = None


def get_blueprint() -> Dict[str, Any]:
    global _BLUEPRINT_CACHE
    if _BLUEPRINT_CACHE is None:
        with BLUEPRINT_PATH.open("r", encoding="utf-8") as fh:
            _BLUEPRINT_CACHE = json.load(fh)
    return _BLUEPRINT_CACHE


def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    h = hex_color.strip().lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _lerp_color(c1: Tuple[int, int, int], c2: Tuple[int, int, int], t: float) -> Tuple[int, int, int]:
    t = max(0.0, min(1.0, t))
    return (
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
    )


def get_sub_palette(palette_key: str) -> Dict[str, Tuple[int, int, int]]:
    bp = get_blueprint()
    subs = bp.get("sub_palettes", {})
    raw = subs.get(palette_key) or subs.get("atardecer_portuario") or next(iter(subs.values()))
    return {
        "bg": hex_to_rgb(raw["bg"]),
        "surface": hex_to_rgb(raw["surface"]),
        "ink": hex_to_rgb(raw["ink"]),
        "accent": hex_to_rgb(raw["accent"]),
        "accent2": hex_to_rgb(raw["accent2"]),
        "alert": hex_to_rgb(raw["alert"]),
        "glow": hex_to_rgb(raw["glow"]),
        "is_light": raw.get("luma_bg", 30) > 150,
    }


def load_font(role: str, size: int) -> ImageFont.FreeTypeFont:
    candidates_map = {
        "display": [
            "/usr/share/fonts/truetype/montserrat/Montserrat-ExtraBold.ttf",
            "/usr/share/fonts/truetype/oswald/Oswald-Bold.ttf",
            "/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf",
            "/System/Library/Fonts/Supplemental/Arial Black.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        ],
        "body": [
            "/usr/share/fonts/truetype/inter/Inter-SemiBold.ttf",
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
            "/System/Library/Fonts/Avenir Next.ttc",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        ],
        "mono": [
            "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf",
            "/System/Library/Fonts/Supplemental/Courier New Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf",
        ],
    }
    for path in candidates_map.get(role, candidates_map["body"]):
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


def create_themed_backdrop(
    width: int, height: int, theme: str, scene_type: str
) -> Image.Image:
    """
    Renders a WCAG-compliant, time-of-day backdrop strictly using Claude v2.0 sub-palettes
    (every background pixel stays within luma 14–244: zero crushed blacks, zero blown whites).
    """
    pal = get_sub_palette(theme)
    bg = pal["bg"]
    surf = pal["surface"]
    accent = pal["accent"]
    glow = pal["glow"]
    is_light = bool(pal["is_light"])

    img = Image.new("RGB", (width, height), bg)
    draw = ImageDraw.Draw(img)

    horizon_y = int(height * 0.66)
    top_c = bg
    mid_c = surf
    bot_c = _lerp_color(bg, glow, 0.25) if not is_light else surf

    for y in range(height):
        if y < horizon_y:
            c = _lerp_color(top_c, mid_c, y / float(max(1, horizon_y)))
        else:
            c = _lerp_color(mid_c, bot_c, (y - horizon_y) / float(max(1, height - horizon_y)))
        draw.line([(0, y), (width, y)], fill=c)

    # Architectural blueprint grid (18% visual weight)
    grid_col = _lerp_color(surf, pal["ink"], 0.12 if not is_light else 0.14)
    step = 64
    for gx in range(0, width, step):
        draw.line([(gx, 0), (gx, horizon_y)], fill=grid_col, width=1)
    for gy in range(0, horizon_y, step):
        draw.line([(0, gy), (width, gy)], fill=grid_col, width=1)

    # Perspective ground plane & horizon rule
    draw.line([(0, horizon_y), (width, horizon_y)], fill=accent, width=3)
    vp_x = width // 2
    for i in range(-6, 7):
        draw.line([(vp_x, horizon_y), (vp_x + i * 240, height)], fill=grid_col, width=1)

    # Subtle harbor / industrial silhouettes for tangible world depth
    if scene_type in ("empty_coast_blueprint", "shipyard_empire", "turtle_ship_cutaway"):
        sil_col = _lerp_color(bg, surf, 0.45)
        draw.rectangle([75, horizon_y - 42, 275, horizon_y], fill=sil_col)
        draw.line([(155, horizon_y), (180, horizon_y - 190)], fill=sil_col, width=8)
        draw.line([(230, horizon_y), (205, horizon_y - 190)], fill=sil_col, width=8)
        draw.line([(115, horizon_y - 190), (340, horizon_y - 190)], fill=sil_col, width=9)

    return img.convert("RGBA")


def _draw_plate_in_box(
    canvas: Image.Image,
    box: Tuple[int, int, int, int],
    brand: str,
    label: str,
    pal: Dict[str, Any],
) -> None:
    x0, y0, x1, y1 = box
    draw = ImageDraw.Draw(canvas)
    is_light = bool(pal["is_light"])
    fill_col = (*pal["surface"], 238) if is_light else (11, 17, 32, 236)
    border_col = (*pal["accent"], 255)
    draw.rounded_rectangle([x0, y0, x1, y1], radius=12, fill=fill_col, outline=border_col, width=3)
    draw.rounded_rectangle([x0 + 10, y0 + 12, x0 + 18, y1 - 12], radius=4, fill=border_col)

    h = y1 - y0
    f_brand = load_font("display", min(34, max(22, int(h * 0.36))))
    f_mono = load_font("mono", min(26, max(18, int(h * 0.27))))
    draw.text((x0 + 30, y0 + 10), brand.upper(), font=f_brand, fill=(*pal["accent"], 255))
    draw.text((x0 + 30, y0 + int(h * 0.50)), label.upper(), font=f_mono, fill=(*pal["ink"], 245))


def _draw_prop_in_box(
    canvas: Image.Image,
    box: Tuple[int, int, int, int],
    scene_type: str,
    anchor_label: str,
    progress: float,
    pal: Dict[str, Any],
    panel_badge: str = "",
) -> None:
    x0, y0, x1, y1 = box
    cw, ch = x1 - x0, y1 - y0
    mid_x, mid_y = (x0 + x1) // 2, (y0 + y1) // 2
    draw = ImageDraw.Draw(canvas)
    is_light = bool(pal["is_light"])

    panel_bg = (*pal["surface"], 238) if is_light else (11, 20, 36, 228)
    outline_col = (*pal["accent"], 230) if is_light else (*pal["accent2"], 225)
    # 2.5D cast shadow
    draw.rounded_rectangle([x0 + 8, y0 + 10, x1 + 8, y1 + 10], radius=18, fill=(9, 16, 28, 95))
    draw.rounded_rectangle([x0, y0, x1, y1], radius=18, fill=panel_bg, outline=outline_col, width=3)

    # Inner blueprint micro-grid
    g_col = _lerp_color(pal["surface"], pal["ink"], 0.10)
    for gx in range(x0 + 32, x1, 48):
        draw.line([(gx, y0 + 8), (gx, y1 - 8)], fill=(*g_col, 140), width=1)
    for gy in range(y0 + 32, y1, 48):
        draw.line([(x0 + 8, gy), (x1 - 8, gy)], fill=(*g_col, 140), width=1)

    # Seamless loop float (0 at t=0 and t=1)
    float_y = int(round(math.sin(progress * math.tau) * min(8, ch * 0.025)))
    scan_x = x0 + int(((progress * 1.0) % 1.0) * cw)
    draw.line([(scan_x, y0 + 8), (scan_x, y1 - 8)], fill=(*pal["accent"], 90), width=3)

    scale = min(cw / 800.0, ch / 420.0)
    f_mono = load_font("mono", max(18, int(24 * scale)))
    f_big = load_font("display", max(28, int(52 * scale)))
    f_med = load_font("body", max(20, int(28 * scale)))

    if panel_badge:
        bw = min(cw - 40, 260)
        draw.rounded_rectangle([x0 + 16, y0 + 14, x0 + 16 + bw, y0 + 48], radius=8, fill=(11, 17, 32, 225), outline=(*pal["accent"], 230), width=2)
        draw.text((x0 + 28, y0 + 20), panel_badge, font=load_font("mono", 20), fill=(*pal["accent"], 255))

    if scene_type == "bank_boardroom":
        bw = int(min(cw * 0.68, 520))
        bh = int(min(ch * 0.56, 230))
        bx0, by0 = mid_x - bw // 2, mid_y - bh // 2 + float_y
        bx1, by1 = mid_x + bw // 2, mid_y + bh // 2 + float_y
        draw.rounded_rectangle([bx0 + 8, by0 + 10, bx1 + 8, by1 + 10], radius=12, fill=(9, 16, 28, 160))
        draw.rounded_rectangle([bx0, by0, bx1, by1], radius=12, fill=(234, 224, 202, 255), outline=(*pal["accent"], 255), width=4)
        draw.rounded_rectangle([bx0 + 12, by0 + 12, bx1 - 12, by1 - 12], radius=8, outline=(120, 92, 52, 255), width=2)
        draw.text((bx0 + 24, by0 + 18), "500", font=f_big, fill=(28, 42, 64, 255))
        draw.text((bx1 - int(bw * 0.32), by1 - int(bh * 0.28)), "500 WON", font=f_mono, fill=(159, 69, 6, 255))
        erx, ery = int(bw * 0.21), int(bh * 0.28)
        draw.ellipse([mid_x - erx, mid_y - ery + float_y, mid_x + erx, mid_y + ery + float_y], fill=(214, 202, 178, 255), outline=(42, 64, 92, 255), width=3)
        draw.polygon(
            [(mid_x - int(erx * 0.65), mid_y + int(ery * 0.2) + float_y),
             (mid_x + int(erx * 0.65), mid_y + int(ery * 0.2) + float_y),
             (mid_x + int(erx * 0.45), mid_y + int(ery * 0.6) + float_y),
             (mid_x - int(erx * 0.45), mid_y + int(ery * 0.6) + float_y)],
            fill=(42, 64, 92, 255),
        )
        draw.chord(
            [mid_x - int(erx * 0.6), mid_y - int(ery * 0.45) + float_y, mid_x + int(erx * 0.6), mid_y + int(ery * 0.48) + float_y],
            start=180, end=360, fill=(164, 112, 34, 255), outline=(42, 64, 92, 255), width=2,
        )
        draw.text((bx0 + 24, by1 - int(bh * 0.22)), "BANK OF KOREA · 1973", font=f_mono, fill=(65, 78, 98, 255))

    elif scene_type == "empty_coast_blueprint":
        sea_y = mid_y + int(ch * 0.14)
        draw.rectangle([x0 + 22, sea_y, x1 - 22, y1 - 36], fill=(14, 62, 92, 220))
        for wy in range(sea_y + 14, y1 - 42, 18):
            off = int(math.sin(progress * math.tau + wy) * 12)
            draw.line([(x0 + 44 + off, wy), (x1 - 44 + off, wy)], fill=(6, 182, 212, 170), width=2)
        tw = int(cw * 0.48)
        tx0, ty0 = mid_x - tw // 2, sea_y - int(ch * 0.24) + float_y // 2
        draw.polygon([(tx0, ty0 + 44), (tx0 + tw, ty0 + 44), (tx0 + tw + 24, ty0 + 8), (tx0 - 12, ty0 + 16)], outline=(6, 182, 212, 235), width=3)
        draw.rounded_rectangle([mid_x - 140, y0 + 24, mid_x + 140, y0 + 78], radius=10, fill=(45, 12, 18, 235), outline=(239, 68, 68, 255), width=3)
        draw.text((mid_x - 110, y0 + 36), "CRÉDITO NEGADO", font=f_med, fill=(239, 68, 68, 255))

    elif scene_type == "turtle_ship_cutaway":
        sx, sy = mid_x, mid_y + int(ch * 0.04) + float_y
        hw = int(min(cw * 0.28, 215))
        hull = [(sx - hw, sy + 16), (sx + int(hw * 0.85), sy + 16), (sx + int(hw * 1.1), sy - 20), (sx - int(hw * 0.82), sy - 20)]
        draw.polygon(hull, fill=(18, 52, 82, 240), outline=(6, 182, 212, 255), width=3)
        draw.chord([sx - int(hw * 0.9), sy - int(ch * 0.26), sx + int(hw * 0.85), sy + 20], start=180, end=360, fill=(28, 72, 108, 245), outline=(245, 158, 11, 255), width=3)
        draw.polygon([(sx + int(hw * 0.85), sy - 20), (sx + int(hw * 1.2), sy - 52), (sx + int(hw * 1.08), sy - 8)], fill=(245, 158, 11, 255))
        label_y = (y0 + 58) if panel_badge else (y0 + 18)
        draw.text((x0 + 24, label_y), "CORTE 3D · GEOBUKSEON (S. XVI)", font=f_mono, fill=(6, 182, 212, 255))

    else:
        # shipyard_empire / modern scale
        base_y = y1 - 54
        draw.polygon(
            [(x0 + 56, base_y), (x1 - 56, base_y), (x1 - 32, base_y - int(ch * 0.24)), (x0 + 78, base_y - int(ch * 0.24))],
            fill=(24, 48, 78, 255), outline=(245, 158, 11, 255), width=4,
        )
        draw.rectangle([x1 - 180, base_y - int(ch * 0.44), x1 - 102, base_y - int(ch * 0.24)], fill=(34, 68, 104, 255), outline=(244, 239, 230, 230), width=2)
        draw.line([(x0 + 62, base_y - 12), (x1 - 52, base_y - 12)], fill=(239, 68, 68, 255), width=6)
        draw.rounded_rectangle([x0 + 28, y0 + 56 if panel_badge else y0 + 24, min(x1 - 24, x0 + 340), (y0 + 108 if panel_badge else y0 + 76)], radius=10, fill=(22, 64, 52, 235), outline=(245, 158, 11, 255), width=3)
        draw.text((x0 + 46, (y0 + 68 if panel_badge else y0 + 36)), "CRÉDITO APROBADO", font=f_med, fill=(251, 191, 36, 255))

    draw.text((x0 + 20, y1 - 32), f"ANCLA: {anchor_label}", font=load_font("mono", 19), fill=(*pal["ink"], 210))


def wrap_text_lines(text: str, font: ImageFont.FreeTypeFont, max_width: int) -> List[str]:
    words = text.split()
    lines: List[str] = []
    current = ""
    dummy = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    for word in words:
        test = f"{current} {word}".strip()
        bbox = dummy.textbbox((0, 0), test, font=font)
        if (bbox[2] - bbox[0]) <= max_width or not current:
            current = test
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def _draw_captions_in_box(
    canvas: Image.Image,
    box: Tuple[int, int, int, int],
    narration: str,
    highlight_words: List[str],
    beat_progress: float,
    pal: Dict[str, Any],
    suppress_for_loop: bool = False,
) -> None:
    if suppress_for_loop or not narration.strip():
        return
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    draw = ImageDraw.Draw(canvas)
    is_light = bool(pal["is_light"])

    pill_bg = (*pal["surface"], 235) if is_light else (11, 17, 32, 235)
    draw.rounded_rectangle([x0, y0, x1, y1], radius=16, fill=pill_bg, outline=(*pal["accent"], 210), width=3)

    words = narration.split()
    active_idx = min(len(words) - 1, int(beat_progress * len(words)))
    chunk_size = 7 if bw < 560 else 9
    chunk_start = (active_idx // chunk_size) * chunk_size
    chunk_text = " ".join(words[chunk_start : chunk_start + chunk_size])

    font_sz = 36 if bw < 560 else 40
    font = load_font("body", font_sz)
    lines = wrap_text_lines(chunk_text, font, bw - 36)[:3]

    hl_lower = " ".join(highlight_words).lower()
    active_clean = words[active_idx].strip(".,;:¡!¿?").lower()

    line_h = int(font_sz * 1.24)
    start_y = y0 + max(10, (bh - len(lines) * line_h) // 2)

    for li, line in enumerate(lines):
        lb = draw.textbbox((0, 0), line, font=font)
        cur_x = x0 + max(14, (bw - (lb[2] - lb[0])) // 2)
        cur_y = start_y + li * line_h
        for w in line.split():
            clean = w.strip(".,;:¡!¿?").lower()
            if clean == active_clean:
                col = (*pal["accent"], 255)
            elif clean and len(clean) > 3 and clean in hl_lower:
                col = (*pal["accent2"], 255)
            else:
                col = (*pal["ink"], 255)
            draw.text((cur_x, cur_y), w + " ", font=font, fill=col)
            wb = draw.textbbox((0, 0), w + " ", font=font)
            cur_x += wb[2] - wb[0]


def _draw_chrono_bar_in_box(
    canvas: Image.Image,
    box: Tuple[int, int, int, int],
    global_progress: float,
    pal: Dict[str, Any],
    start_label: str = "1973",
    end_label: str = "HOY",
) -> None:
    x0, y0, x1, y1 = box
    draw = ImageDraw.Draw(canvas)
    mid_y = (y0 + y1) // 2
    # Seamless loop rule: smoothly return progress cursor toward 0 in final 5%
    if global_progress > 0.95:
        eff_p = (1.0 - global_progress) / 0.05
    else:
        eff_p = global_progress / 0.95
    eff_p = max(0.02, min(1.0, eff_p))

    f_mono = load_font("mono", 22)
    draw.text((x0 + 4, y0 + 2), start_label, font=f_mono, fill=(*pal["ink"], 220))
    eb = draw.textbbox((0, 0), end_label, font=f_mono)
    draw.text((x1 - (eb[2] - eb[0]) - 4, y0 + 2), end_label, font=f_mono, fill=(*pal["accent"], 240))

    bar_y0, bar_y1 = mid_y + 4, mid_y + 16
    draw.rounded_rectangle([x0, bar_y0, x1, bar_y1], radius=6, fill=(*pal["surface"], 235), outline=(*pal["accent"], 120), width=1)
    fill_x = x0 + int((x1 - x0) * eff_p)
    draw.rounded_rectangle([x0, bar_y0, fill_x, bar_y1], radius=6, fill=(*pal["accent"], 255))
    draw.ellipse([fill_x - 8, bar_y0 - 2, fill_x + 8, bar_y1 + 2], fill=(*pal["ink"], 255), outline=(*pal["accent"], 255), width=2)


def compose_frame(
    backdrop: Image.Image,
    narrator_engine: Narrator25DEngine,
    avatar_badge: Image.Image,
    script: Dict[str, Any],
    beat: Dict[str, Any],
    beat_progress: float,
    global_progress: float,
) -> Image.Image:
    """
    Composes a single frame strictly following the active Layout (A–E) coordinates
    and WCAG Sub-Palette from blueprint_visual.json v2.0.
    """
    frame = backdrop.copy()
    w, h = frame.size
    is_short = h > w

    bp = get_blueprint()
    layout_id = script.get("layout_id", "A")
    layout_def = bp.get("layouts", {}).get(layout_id) or bp["layouts"]["A"]
    comps = layout_def["components"]
    pal = get_sub_palette(script.get("visual_theme", layout_def.get("palette_default", "atardecer_portuario")))

    # Extract year label for chrono bar
    era_parts = script.get("era_label", "1973").split("·")
    start_year = era_parts[0].strip()[:6] or "ORIGEN"

    if is_short:
        # 1. Placa de época
        if "placa_epoca" in comps:
            _draw_plate_in_box(frame, tuple(comps["placa_epoca"]["box"]), script["brand"], beat.get("in_world_plate", script["era_label"]), pal)

        # 2. Medalla Avatar 3D Principal (escalada exacto a la caja del layout)
        if "medalla_avatar" in comps:
            mx0, my0, mx1, my1 = comps["medalla_avatar"]["box"]
            diam = min(mx1 - mx0, my1 - my0)
            b_img = avatar_badge.resize((diam, diam), Image.Resampling.LANCZOS)
            frame.alpha_composite(b_img, (mx0 + ((mx1 - mx0) - diam) // 2, my0 + ((my1 - my0) - diam) // 2))

        # 3. Prop 3D (soporta Layout B Split Antes/Después y Layouts A/C/D/E)
        if "prop_3d_antes" in comps and "prop_3d_hoy" in comps:
            _draw_prop_in_box(
                frame, tuple(comps["prop_3d_antes"]["box"]),
                beat.get("scene_type", "bank_boardroom"),
                script.get("anchor_prop_label", script["brand"]),
                beat_progress, pal, panel_badge=f"ANTES · {start_year}",
            )
            hoy_scene = "turtle_ship_cutaway" if beat.get("role") in ("hook", "context") else "shipyard_empire"
            _draw_prop_in_box(
                frame, tuple(comps["prop_3d_hoy"]["box"]),
                hoy_scene,
                f"{script['brand'].upper()} GLOBAL",
                beat_progress, pal, panel_badge="DESPUÉS · IMPERIO",
            )
        elif "prop_3d" in comps:
            _draw_prop_in_box(
                frame, tuple(comps["prop_3d"]["box"]),
                beat.get("scene_type", "blueprint_studio"),
                script.get("anchor_prop_label", script["brand"]),
                beat_progress, pal,
            )

        # 4. Alter Ego Narrador 2.5D (nunca espejado: pin KB siempre en solapa izquierda)
        if "narrador_25d" in comps:
            nx0, ny0, nx1, ny1 = comps["narrador_25d"]["box"]
            box_w, box_h = nx1 - nx0, ny1 - ny0
            # Seamless loop: return to frontal on final 4% of video
            pose = "frontal" if global_progress > 0.96 else beat.get("pose", "frontal")
            sprite = narrator_engine.get_pose(pose, box_h)
            if sprite.width > box_w:
                ratio = box_w / float(sprite.width)
                sprite = sprite.resize((box_w, max(1, int(sprite.height * ratio))), Image.Resampling.LANCZOS)
            bob_y = int(round(math.sin(global_progress * math.tau * 5.0) * 4))
            px = nx0 + (box_w - sprite.width) // 2
            py = max(SAFE_Y_MIN, min(SAFE_Y_MAX - sprite.height, ny1 - sprite.height + bob_y))
            frame.alpha_composite(sprite, (px, py))

        # 5. Subtítulos cinéticos (vacíos en últimos ~6 frames para bucle perfecto)
        if "subtitulos_cineticos" in comps:
            _draw_captions_in_box(
                frame,
                tuple(comps["subtitulos_cineticos"]["box"]),
                beat.get("narration", ""),
                beat.get("highlight_words", []),
                beat_progress,
                pal,
                suppress_for_loop=(global_progress > 0.975),
            )

        # 6. Barra cronográfica
        if "barra_cronografica" in comps:
            _draw_chrono_bar_in_box(
                frame,
                tuple(comps["barra_cronografica"]["box"]),
                global_progress,
                pal,
                start_label=start_year,
                end_label="HOY",
            )
    else:
        # Documental Largo 1920x1080 (zona segura x:96–1824, y:54–1026)
        _draw_plate_in_box(frame, (96, 54, 620, 144), script["brand"], beat.get("in_world_plate", script["era_label"]), pal)
        b_img = avatar_badge.resize((130, 130), Image.Resampling.LANCZOS)
        frame.alpha_composite(b_img, (1694, 54))
        _draw_prop_in_box(frame, (96, 180, 1180, 790), beat.get("scene_type", "blueprint_studio"), script.get("anchor_prop_label", ""), beat_progress, pal)
        sprite = narrator_engine.get_pose(beat.get("pose", "frontal"), 540)
        frame.alpha_composite(sprite, (1320, 260))
        _draw_captions_in_box(frame, (96, 825, 1824, 965), beat.get("narration", ""), beat.get("highlight_words", []), beat_progress, pal)
        _draw_chrono_bar_in_box(frame, (96, 978, 1824, 1024), global_progress, pal, start_label=start_year, end_label="HOY")

    return frame.convert("RGB")


def generate_thumbnail(
    script: Dict[str, Any],
    narrator_engine: Narrator25DEngine,
    output_path: Path,
    mode: str = "short",
) -> Path:
    """Generates thumbnail strictly respecting blueprint_visual.json v2.0 rules."""
    is_short = mode == "short"
    w, h = (1080, 1920) if is_short else (1280, 720)
    theme = script.get("visual_theme", "atardecer_portuario")
    pal = get_sub_palette(theme)
    canvas = create_themed_backdrop(w, h, theme, "turtle_ship_cutaway")
    draw = ImageDraw.Draw(canvas)

    badge = narrator_engine.get_avatar_badge(diameter=260 if is_short else 340)
    if is_short:
        _draw_plate_in_box(canvas, (60, 220, 760, 320), script["brand"], script["era_label"], pal)
        _draw_prop_in_box(canvas, (60, 360, 910, 820), "bank_boardroom", script["anchor_prop_label"], 0.25, pal)
        canvas.alpha_composite(badge, (80, 870))
        draw.text((370, 920), script["brand"].upper(), font=load_font("display", 78), fill=(*pal["accent"], 255))
        draw.text((370, 1010), script.get("thumbnail_headline", "EL ORIGEN"), font=load_font("display", 52), fill=(*pal["ink"], 255))
    else:
        # Regla de tercios documental 1280x720
        canvas.alpha_composite(badge, (60, 180))
        draw.text((460, 120), script["brand"].upper(), font=load_font("display", 104), fill=(*pal["accent"], 255))
        draw.text((460, 250), script.get("thumbnail_headline", "EL ORIGEN"), font=load_font("display", 72), fill=(*pal["ink"], 255))
        _draw_plate_in_box(canvas, (460, 380, 1180, 480), script["anchor_prop_label"], script["era_label"], pal)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(output_path, "JPEG", quality=92)
    return output_path
