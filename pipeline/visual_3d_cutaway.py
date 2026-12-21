#!/usr/bin/env python3
"""
visual_3d_cutaway.py — Motor Cinematográfico Estudio Stickman 2.5D (estilo @vivedelotuyo / -6x-sy6qsK0).
Arquitectura visual 100% full-bleed 3D-lit (CERO tarjetas/dashboards HUD):
- Habitaciones y mundos arquitectónicos 3D en perspectiva real (pared trasera, paredes laterales,
  zócalo, piso en perspectiva con baldosas/madera/concreto, foco cenital volumétrico y viñeta).
- Carteles diegéticos colgados EN LA PARED de la escena (estilo "HUESCA · FABERSANITAS").
- Alter Ego Narrador 2.5D GRANDE (50%–66% de altura) plantado sobre el piso 3D con sombra de
  contacto real bajo los pies, interactuando con escritorios, vitrinas y props 3D.
- Props 3D/2.5D físicos integrados en el mundo (vitrina de cristal sobre pedestal iluminado con
  Barco Tortuga Geobukseon, escritorio de caoba del banco de Londres con billete de 500 won,
  primer plano heroico del billete, costa vacía de Ulsan y astillero monumental Hyundai).
- Subtítulos virales SIN caja de fondo: 1–3 palabras MAYÚSCULAS BOLD con contorno negro grueso
  (10 px) y palabra activa en Ámbar Crono (#FBBF24) dentro de la Zona Segura 9:16.
- Movimiento continuo de cámara (Ken Burns zoom/pan suave) y cortes cada 3–4 segundos.
"""

from __future__ import annotations

import json
import math
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Tuple

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from narrator_25d_engine import Narrator25DEngine

ROOT_DIR = Path(__file__).resolve().parent.parent
BLUEPRINT_PATH = ROOT_DIR / "01_Identidad_y_Marketing" / "blueprint_visual.json"

SAFE_X_MIN = 60
SAFE_X_MAX = 910
SAFE_Y_MIN = 220
SAFE_Y_MAX = 1480

# Paleta editorial 2.5D
OBSIDIAN = (14, 20, 34)
CREAM_WALL = (224, 218, 206)
CREAM_FLOOR = (206, 198, 184)
WARM_WOOD = (92, 58, 36)
DARK_WOOD = (58, 36, 22)
BRICK_WALL = (128, 66, 52)
HANGAR_WALL = (54, 68, 86)
AMBER = (245, 158, 11)
AMBER_BRIGHT = (251, 191, 36)
CYAN = (6, 182, 212)
TEAL_GLOW = (56, 214, 198)
CRIMSON = (220, 58, 58)
INK = (20, 26, 38)
WHITE = (248, 250, 252)


def load_font(role: str, size: int) -> ImageFont.FreeTypeFont:
    candidates_map = {
        "display": [
            "/usr/share/fonts/truetype/montserrat/Montserrat-ExtraBold.ttf",
            "/usr/share/fonts/truetype/oswald/Oswald-Bold.ttf",
            "/System/Library/Fonts/Supplemental/Arial Black.ttf",
            "/System/Library/Fonts/Supplemental/Impact.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        ],
        "body": [
            "/usr/share/fonts/truetype/inter/Inter-SemiBold.ttf",
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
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


def _lerp(c1: Tuple[int, int, int], c2: Tuple[int, int, int], t: float) -> Tuple[int, int, int]:
    t = max(0.0, min(1.0, t))
    return (
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
    )


def _apply_spotlight_and_vignette(
    img: Image.Image,
    spot_center: Tuple[int, int],
    spot_radius: int,
    spot_color: Tuple[int, int, int] = (255, 244, 220),
    spot_alpha: int = 75,
    vignette_alpha: int = 115,
) -> Image.Image:
    """Adds soft cinematic 3D overhead spotlight bloom + subtle edge vignette."""
    w, h = img.size
    out = img.convert("RGBA")

    # Overhead volumetric spotlight cone + radial bloom
    light_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ld = ImageDraw.Draw(light_layer)
    sx, sy = spot_center
    # Soft light cone from ceiling
    ld.polygon(
        [(sx - 90, 0), (sx + 90, 0), (sx + spot_radius, sy + spot_radius), (sx - spot_radius, sy + spot_radius)],
        fill=(*spot_color, max(12, spot_alpha // 3)),
    )
    for step in range(4, 0, -1):
        r = int(spot_radius * (step / 4.0))
        a = int(spot_alpha * (1.0 - (step - 1) / 4.5) * 0.45)
        ld.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(*spot_color, a))
    light_layer = light_layer.filter(ImageFilter.GaussianBlur(radius=45))
    out = Image.alpha_composite(out, light_layer)

    # Subtle edge vignette (keeps center bright, edges moody)
    vig = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    border = int(min(w, h) * 0.16)
    vd.rectangle([0, 0, w, border], fill=(12, 16, 26, vignette_alpha))
    vd.rectangle([0, h - border, w, h], fill=(12, 16, 26, int(vignette_alpha * 1.15)))
    vd.rectangle([0, 0, int(border * 0.65), h], fill=(12, 16, 26, int(vignette_alpha * 0.85)))
    vd.rectangle([w - int(border * 0.65), 0, w, h], fill=(12, 16, 26, int(vignette_alpha * 0.85)))
    vig = vig.filter(ImageFilter.GaussianBlur(radius=65))
    return Image.alpha_composite(out, vig)


def _draw_wall_sign(
    canvas: Image.Image,
    text: str,
    border_color: Tuple[int, int, int],
    x_center: int,
    y_top: int,
    light_room: bool = True,
) -> None:
    """Draws a diegetic physical wall plaque mounted on the 3D back wall (like 'HUESCA · FABERSANITAS')."""
    draw = ImageDraw.Draw(canvas)
    font = load_font("mono", 30)
    tb = draw.textbbox((0, 0), text.upper(), font=font)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    pad_x, pad_y = 32, 18
    pw = min(760, tw + pad_x * 2)
    ph = th + pad_y * 2
    x0 = max(SAFE_X_MIN + 10, min(SAFE_X_MAX - pw - 10, x_center - pw // 2))
    y0 = max(SAFE_Y_MIN + 10, y_top)
    x1, y1 = x0 + pw, y0 + ph

    # Soft wall drop shadow
    draw.rounded_rectangle([x0 + 6, y0 + 8, x1 + 6, y1 + 8], radius=10, fill=(20, 24, 32, 65))
    fill_c = (232, 226, 214, 245) if light_room else (22, 30, 46, 240)
    txt_c = (32, 36, 44, 255) if light_room else (244, 239, 230, 255)
    draw.rounded_rectangle([x0, y0, x1, y1], radius=10, fill=fill_c, outline=(*border_color, 255), width=4)
    draw.text((x0 + (pw - tw) // 2, y0 + (ph - th) // 2 - 2), text.upper(), font=font, fill=txt_c)


@lru_cache(maxsize=16)
def _draw_3d_room(
    width: int,
    height: int,
    room_style: str,
    wall_sign_text: str,
) -> Image.Image:
    """
    Renders a full-bleed 3D architectural room (1-point perspective: ceiling, back wall,
    side walls, baseboard/wainscot, tiled or wood floor, overhead spotlight & vignette).
    Zero floating HUD cards!
    """
    img = Image.new("RGB", (width, height), (30, 36, 48))
    draw = ImageDraw.Draw(img)
    horizon_y = int(height * 0.56)

    if room_style == "museum_cream":
        # Clean museum/lab room (directly inspired by 7:20 "HUESCA · FABERSANITAS")
        for y in range(horizon_y):
            c = _lerp((210, 204, 192), (228, 222, 210), y / float(horizon_y))
            draw.line([(0, y), (width, y)], fill=c)
        # Floor perspective gradient
        for y in range(horizon_y, height):
            t = (y - horizon_y) / float(height - horizon_y)
            c = _lerp((206, 198, 184), (172, 164, 150), t)
            draw.line([(0, y), (width, y)], fill=c)
        # Subtle back-wall corner lines & baseboard trim
        draw.line([(0, horizon_y), (width, horizon_y)], fill=(70, 66, 60), width=4)
        draw.rectangle([0, horizon_y - 26, width, horizon_y], fill=(196, 188, 174))
        draw.line([(0, horizon_y - 26), (width, horizon_y - 26)], fill=(140, 132, 120), width=2)
        # Side room corner lines
        draw.line([(120, 0), (120, horizon_y)], fill=(176, 168, 154), width=3)
        draw.line([(120, horizon_y), (0, int(height * 0.72))], fill=(140, 132, 120), width=3)
        # Perspective floor tile grid
        vp_x = width // 2
        for i in range(-5, 6):
            draw.line([(vp_x + i * 110, horizon_y), (vp_x + i * 320, height)], fill=(168, 160, 146), width=2)
        for ry in [0.08, 0.20, 0.36, 0.56, 0.78]:
            fy = horizon_y + int((height - horizon_y) * ry)
            draw.line([(0, fy), (width, fy)], fill=(174, 166, 152), width=2)
        rgba = _apply_spotlight_and_vignette(img, (width // 2 + 120, horizon_y - 120), 420, (255, 250, 235), 95, 105)
        _draw_wall_sign(rgba, wall_sign_text, (46, 158, 134), 415, 260, light_room=True)
        return rgba

    elif room_style == "london_bank":
        # Warm executive mahogany London bank boardroom (1973)
        for y in range(horizon_y):
            c = _lerp((42, 34, 30), (66, 52, 42), y / float(horizon_y))
            draw.line([(0, y), (width, y)], fill=c)
        # Classical wood wainscoting panels on back wall
        panel_top = int(horizon_y * 0.45)
        draw.rectangle([0, panel_top, width, horizon_y], fill=(74, 48, 34))
        draw.line([(0, panel_top), (width, panel_top)], fill=(120, 84, 54), width=5)
        for px in range(40, width, 220):
            draw.rectangle([px, panel_top + 24, px + 180, horizon_y - 24], outline=(104, 72, 48), width=3)
        # Tall bank window glow in upper right
        draw.rectangle([width - 340, 160, width - 90, panel_top - 30], fill=(138, 156, 174), outline=(48, 34, 24), width=8)
        draw.line([(width - 215, 160), (width - 215, panel_top - 30)], fill=(48, 34, 24), width=6)
        # Polished parquet floor
        for y in range(horizon_y, height):
            t = (y - horizon_y) / float(height - horizon_y)
            c = _lerp((94, 66, 44), (54, 36, 24), t)
            draw.line([(0, y), (width, y)], fill=c)
        draw.line([(0, horizon_y), (width, horizon_y)], fill=(34, 22, 14), width=5)
        for i in range(-5, 6):
            draw.line([(width // 2 + i * 100, horizon_y), (width // 2 + i * 310, height)], fill=(64, 42, 28), width=2)
        rgba = _apply_spotlight_and_vignette(img, (width // 2, int(horizon_y * 0.7)), 460, (255, 222, 165), 85, 125)
        _draw_wall_sign(rgba, wall_sign_text, AMBER, 415, 255, light_room=False)
        return rgba

    elif room_style == "ulsan_coast":
        # Outdoor 2.5D empty Ulsan coastline at golden dawn (tangible sky, mountains, ocean, sandy shore)
        sea_y = int(height * 0.48)
        shore_y = int(height * 0.64)
        for y in range(sea_y):
            c = _lerp((38, 56, 86), (218, 152, 98), y / float(sea_y))
            draw.line([(0, y), (width, y)], fill=c)
        # Distant Korean coastal hills
        draw.polygon([(0, sea_y), (180, sea_y - 110), (420, sea_y - 50), (740, sea_y - 140), (width, sea_y - 60), (width, sea_y)], fill=(58, 66, 84))
        # Sea band with sunlit ripples
        for y in range(sea_y, shore_y):
            t = (y - sea_y) / float(shore_y - sea_y)
            c = _lerp((42, 86, 118), (28, 62, 90), t)
            draw.line([(0, y), (width, y)], fill=c)
        for wy in range(sea_y + 18, shore_y - 12, 24):
            draw.line([(160, wy), (520, wy)], fill=(180, 198, 210), width=2)
            draw.line([(620, wy + 8), (940, wy + 8)], fill=(235, 194, 138), width=2)
        # Sandy beach foreground
        for y in range(shore_y, height):
            t = (y - shore_y) / float(height - shore_y)
            c = _lerp((186, 164, 130), (132, 112, 84), t)
            draw.line([(0, y), (width, y)], fill=c)
        draw.line([(0, shore_y), (width, shore_y)], fill=(230, 224, 210), width=6)
        rgba = _apply_spotlight_and_vignette(img, (int(width * 0.65), sea_y - 40), 420, (255, 206, 135), 95, 95)
        _draw_wall_sign(rgba, wall_sign_text, AMBER, 415, 255, light_room=False)
        return rgba

    elif room_style == "brick_workshop":
        # Classic red-brick workshop room (inspired by 7:07 Zaragoza workshop in -6x-sy6qsK0)
        for y in range(horizon_y):
            c = _lerp((108, 54, 42), (138, 72, 56), y / float(horizon_y))
            draw.line([(0, y), (width, y)], fill=c)
        for row, by in enumerate(range(60, horizon_y, 44)):
            draw.line([(0, by), (width, by)], fill=(86, 44, 34), width=2)
            off = 45 if row % 2 else 0
            for bx in range(off, width, 96):
                draw.line([(bx, by), (bx, by + 44)], fill=(86, 44, 34), width=2)
        for y in range(horizon_y, height):
            t = (y - horizon_y) / float(height - horizon_y)
            c = _lerp((152, 140, 124), (108, 98, 86), t)
            draw.line([(0, y), (width, y)], fill=c)
        draw.line([(0, horizon_y), (width, horizon_y)], fill=(48, 34, 26), width=5)
        rgba = _apply_spotlight_and_vignette(img, (width // 2, int(horizon_y * 0.65)), 460, (255, 232, 185), 95, 110)
        _draw_wall_sign(rgba, wall_sign_text, AMBER, 415, 255, light_room=False)
        return rgba

    else:
        # shipyard_dusk — Massive Hyundai Ulsan Shipyard drydock at dramatic sunset
        sea_y = int(height * 0.50)
        dock_y = int(height * 0.64)
        for y in range(sea_y):
            c = _lerp((22, 34, 62), (176, 88, 56), y / float(sea_y))
            draw.line([(0, y), (width, y)], fill=c)
        for y in range(sea_y, dock_y):
            t = (y - sea_y) / float(dock_y - sea_y)
            c = _lerp((36, 56, 84), (20, 32, 52), t)
            draw.line([(0, y), (width, y)], fill=c)
        # Giant industrial gantry cranes across horizon
        crane_col = (24, 34, 52)
        for cx in (140, 620):
            draw.line([(cx, dock_y), (cx + 45, sea_y - 260)], fill=crane_col, width=16)
            draw.line([(cx + 180, dock_y), (cx + 135, sea_y - 260)], fill=crane_col, width=16)
            draw.rectangle([cx - 40, sea_y - 285, cx + 240, sea_y - 245], fill=AMBER, outline=INK, width=4)
        # Concrete shipyard quay foreground
        for y in range(dock_y, height):
            t = (y - dock_y) / float(height - dock_y)
            c = _lerp((96, 102, 114), (56, 62, 72), t)
            draw.line([(0, y), (width, y)], fill=c)
        # Safety yellow hazard curb on dock edge
        draw.rectangle([0, dock_y, width, dock_y + 16], fill=AMBER)
        rgba = _apply_spotlight_and_vignette(img, (width // 2, sea_y - 60), 480, (255, 190, 110), 90, 115)
        _draw_wall_sign(rgba, wall_sign_text, AMBER, 415, 255, light_room=False)
        return rgba


def _draw_ground_shadow(canvas: Image.Image, cx: int, cy: int, rx: int, ry: int, alpha: int = 95) -> None:
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(12, 16, 24, alpha))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=14))
    canvas.alpha_composite(sh)


def _draw_banknote_500_won(
    canvas: Image.Image,
    cx: int,
    cy: int,
    bw: int,
    bh: int,
    tilt_px: int = 0,
) -> None:
    """Draws a crisp, tactile illustrated 1973 500 Won banknote prop with thick 2.5D outline."""
    draw = ImageDraw.Draw(canvas)
    x0, y0 = cx - bw // 2, cy - bh // 2 + tilt_px
    x1, y1 = cx + bw // 2, cy + bh // 2 + tilt_px

    # Cast shadow
    draw.rounded_rectangle([x0 + 14, y0 + 18, x1 + 14, y1 + 18], radius=16, fill=(14, 18, 26, 130))
    # Paper body + thick 2.5D ink outline
    draw.rounded_rectangle([x0, y0, x1, y1], radius=16, fill=(236, 224, 196, 255), outline=(24, 30, 42, 255), width=6)
    draw.rounded_rectangle([x0 + 16, y0 + 16, x1 - 16, y1 - 16], radius=10, outline=(138, 102, 54, 255), width=3)

    f_big = load_font("display", max(28, int(bh * 0.24)))
    f_mono = load_font("mono", max(16, int(bh * 0.095)))
    draw.text((x0 + 26, y0 + 18), "500", font=f_big, fill=(32, 46, 72, 255))
    w_txt = "500 WON"
    wb = draw.textbbox((0, 0), w_txt, font=f_mono)
    draw.text((x1 - (wb[2] - wb[0]) - 26, y0 + 24), w_txt, font=f_mono, fill=(148, 72, 18, 255))
    b_txt = "BANK OF KOREA · 1973"
    bb = draw.textbbox((0, 0), b_txt, font=f_mono)
    draw.text((cx - (bb[2] - bb[0]) // 2, y1 - (bb[3] - bb[1]) - 22), b_txt, font=f_mono, fill=(68, 76, 90, 255))

    # Central engraved oval with Geobukseon turtle ship (cleanly spaced away from text)
    erx, ery = int(bw * 0.20), int(bh * 0.25)
    draw.ellipse([cx - erx, cy - ery + tilt_px, cx + erx, cy + ery + tilt_px], fill=(214, 198, 168, 255), outline=(36, 52, 76, 255), width=4)
    # Turtle ship silhouette inside note
    draw.polygon(
        [(cx - int(erx * 0.68), cy + int(ery * 0.18) + tilt_px),
         (cx + int(erx * 0.68), cy + int(ery * 0.18) + tilt_px),
         (cx + int(erx * 0.48), cy + int(ery * 0.56) + tilt_px),
         (cx - int(erx * 0.48), cy + int(ery * 0.56) + tilt_px)],
        fill=(36, 54, 82, 255),
    )
    draw.chord(
        [cx - int(erx * 0.62), cy - int(ery * 0.46) + tilt_px, cx + int(erx * 0.62), cy + int(ery * 0.42) + tilt_px],
        start=180, end=360, fill=(168, 114, 38, 255), outline=(28, 40, 60, 255), width=3,
    )


def _draw_museum_pedestal_with_turtle_ship(canvas: Image.Image, cx: int, floor_y: int, pulse: float) -> None:
    """
    Draws a 3D museum pedestal + illuminated glass display case containing the 3D Geobukseon
    turtle ship (directly matching the iconic 7:20 glass case aesthetic from -6x-sy6qsK0!).
    """
    draw = ImageDraw.Draw(canvas)
    pw, ph = 330, 310
    px0, py0 = cx - pw // 2, floor_y - ph
    px1, py1 = cx + pw // 2, floor_y

    _draw_ground_shadow(canvas, cx + 10, floor_y + 6, pw // 2 + 24, 34, alpha=110)

    # Pedestal front face & darker top cap (3D volume)
    draw.rectangle([px0, py0 + 28, px1, py1], fill=(192, 182, 166, 255), outline=INK, width=5)
    draw.polygon([(px0 - 12, py0 + 28), (px1 + 12, py0 + 28), (px1 - 4, py0 - 8), (px0 + 4, py0 - 8)], fill=(86, 72, 58, 255), outline=INK, width=4)

    # Glass display case resting on pedestal
    gw, gh = 290, 240
    gx0, gy0 = cx - gw // 2, py0 - gh + 2
    gx1, gy1 = cx + gw // 2, py0 + 4

    # Soft cyan/teal illuminated interior glow
    glow_layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow_layer)
    gd.rectangle([gx0, gy0, gx1, gy1], fill=(190, 232, 238, 65))
    gd.ellipse([cx - 95, gy0 + 20, cx + 95, gy1 - 20], fill=(56, 214, 198, int(70 + 25 * math.sin(pulse * math.tau))))
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=14))
    canvas.alpha_composite(glow_layer)

    # 3D Geobukseon Turtle Ship inside glass case
    sx, sy = cx, (gy0 + gy1) // 2 + 18 + int(round(math.sin(pulse * math.tau) * 6))
    draw.polygon([(sx - 105, sy + 14), (sx + 92, sy + 14), (sx + 115, sy - 10), (sx - 85, sy - 10)], fill=(48, 86, 118, 255), outline=INK, width=4)
    draw.chord([sx - 92, sy - 68, sx + 88, sy + 16], start=180, end=360, fill=(194, 134, 42, 255), outline=INK, width=4)
    draw.polygon([(sx + 84, sy - 12), (sx + 124, sy - 38), (sx + 112, sy - 4)], fill=AMBER_BRIGHT, outline=INK, width=3)
    # Glass case wireframe edges + diagonal glass specular reflection
    draw.rectangle([gx0, gy0, gx1, gy1], outline=(58, 66, 78, 220), width=4)
    draw.line([(gx0 + 22, gy0 + 18), (gx0 + 68, gy1 - 24)], fill=(255, 255, 255, 115), width=8)
    draw.line([(gx0 + 48, gy0 + 18), (gx0 + 82, gy1 - 48)], fill=(255, 255, 255, 70), width=4)


def _draw_foreground_bank_desk(canvas: Image.Image, desk_top_y: int, stamp_text: str, stamp_col: Tuple[int, int, int]) -> None:
    """Draws a solid mahogany foreground bank desk with ledger + bold stamp (narrator stands behind it)."""
    w, h = canvas.size
    draw = ImageDraw.Draw(canvas)
    # Desk top perspective slab
    draw.polygon([(0, desk_top_y + 42), (w, desk_top_y + 42), (w, desk_top_y - 14), (0, desk_top_y - 14)], fill=(116, 74, 46, 255), outline=INK, width=5)
    draw.rectangle([0, desk_top_y + 42, w, h], fill=(72, 44, 28, 255))
    draw.line([(0, desk_top_y + 42), (w, desk_top_y + 42)], fill=INK, width=6)

    # Credit dossier paper resting on desk right side
    dx0, dy0, dx1, dy1 = 470, desk_top_y - 2, 875, desk_top_y + 150
    draw.polygon([(dx0, dy1), (dx1, dy1), (dx1 - 22, dy0), (dx0 + 22, dy0)], fill=(238, 230, 212, 255), outline=INK, width=4)
    draw.rounded_rectangle([dx0 + 52, dy0 + 38, dx1 - 52, dy0 + 112], radius=8, outline=(*stamp_col, 255), width=5)
    f_st = load_font("display", 36)
    tb = draw.textbbox((0, 0), stamp_text, font=f_st)
    draw.text((dx0 + ((dx1 - dx0) - (tb[2] - tb[0])) // 2, dy0 + 54), stamp_text, font=f_st, fill=(*stamp_col, 255))


def _draw_supertanker_in_drydock(canvas: Image.Image, dock_y: int, progress: float) -> None:
    """Draws a massive 3D-shaded Hyundai supertanker hull in the shipyard harbor."""
    draw = ImageDraw.Draw(canvas)
    shift = int(round(math.sin(progress * math.tau) * 8))
    base_y = dock_y - 8
    hull = [(110 + shift, base_y), (940 + shift, base_y), (995 + shift, base_y - 185), (170 + shift, base_y - 185)]
    draw.polygon(hull, fill=(32, 48, 72, 255), outline=INK, width=6)
    # Red lower hull stripe
    draw.polygon([(122 + shift, base_y), (932 + shift, base_y), (946 + shift, base_y - 38), (138 + shift, base_y - 38)], fill=CRIMSON, outline=INK, width=3)
    # Superstructure bridge tower
    draw.rectangle([710 + shift, base_y - 340, 885 + shift, base_y - 185], fill=(232, 226, 214, 255), outline=INK, width=5)
    draw.rectangle([730 + shift, base_y - 315, 865 + shift, base_y - 280], fill=(38, 74, 108, 255))
    # Funnel with amber stripe
    draw.rectangle([770 + shift, base_y - 395, 835 + shift, base_y - 340], fill=AMBER, outline=INK, width=4)
    # Bold hull lettering (positioned cleanly to the right of the narrator)
    draw.text((485 + shift, base_y - 130), "HYUNDAI", font=load_font("display", 58), fill=(244, 239, 230, 245))


def _draw_viral_captions(
    canvas: Image.Image,
    narration: str,
    highlight_words: List[str],
    beat_progress: float,
    is_short: bool = True,
) -> None:
    """
    Viral -6x-sy6qsK0 caption style:
    - ZERO background box/pill!
    - 2–3 bold UPPERCASE words per beat, centered cleanly inside Safe Zone (y ≈ 1280–1455).
    - Thick dark ink stroke (10 px) + soft drop shadow; active keyword in bright Amber (#FBBF24).
    """
    words = narration.split()
    if not words:
        return

    # Show 2–3 word punchy viral chunks synced to speech progress
    chunk_size = 3 if is_short else 5
    active_idx = min(len(words) - 1, int(beat_progress * len(words)))
    chunk_start = (active_idx // chunk_size) * chunk_size
    chunk = words[chunk_start : chunk_start + chunk_size]

    # Split 3 words into 2 punchy stacked lines (e.g. 1-2 words top, 1 word bottom)
    if is_short and len(chunk) >= 3:
        lines = [" ".join(chunk[:2]).upper(), chunk[2].upper()]
    elif is_short and len(chunk) == 2:
        lines = [chunk[0].upper(), chunk[1].upper()]
    else:
        lines = [" ".join(chunk).upper()]

    draw = ImageDraw.Draw(canvas)
    font_size = 76 if is_short else 66
    font = load_font("display", font_size)
    active_clean = words[active_idx].strip(".,;:¡!¿?").lower()
    hl_lower = " ".join(highlight_words).lower()

    center_x = (SAFE_X_MIN + SAFE_X_MAX) // 2 if is_short else canvas.width // 2
    base_y = 1285 if is_short else 885
    line_h = int(font_size * 1.12)

    for li, line in enumerate(lines):
        lb = draw.textbbox((0, 0), line, font=font)
        lw = lb[2] - lb[0]
        cur_x = max(SAFE_X_MIN + 12, center_x - lw // 2) if is_short else (center_x - lw // 2)
        cur_y = base_y + li * line_h

        for w in line.split():
            clean = w.strip(".,;:¡!¿?").lower()
            is_key = (clean == active_clean) or (len(clean) > 3 and clean in hl_lower)
            fill_c = (*AMBER_BRIGHT, 255) if is_key else (*WHITE, 255)
            # Soft drop shadow
            draw.text((cur_x + 4, cur_y + 6), w + " ", font=font, fill=(8, 12, 20, 175), stroke_width=10, stroke_fill=(8, 12, 20, 175))
            # Crisp main text with thick dark outline
            draw.text((cur_x, cur_y), w + " ", font=font, fill=fill_c, stroke_width=10, stroke_fill=(12, 16, 24, 255))
            wb = draw.textbbox((0, 0), w + " ", font=font)
            cur_x += wb[2] - wb[0]


def create_themed_backdrop(width: int, height: int, theme: str, scene_type: str, plate_text: str = "") -> Image.Image:
    """Creates full-bleed 3D room backdrop per exact 1-to-1 scene_type (no HUD boxes)."""
    mapping = {
        "bank_desk_intro": ("london_bank", "LONDRES · 1973"),
        "banknote_closeup_desk": ("london_bank", "LONDRES · 1973"),
        "bank_boardroom": ("london_bank", "LONDRES · 1973"),
        "empty_coast": ("ulsan_coast", "ULSAN · PLAYA VACÍA"),
        "empty_coast_blueprint": ("ulsan_coast", "ULSAN · PLAYA VACÍA"),
        "bank_rejected": ("london_bank", "RECHAZADO"),
        "banknote_500_table": ("london_bank", "BILLETE DE 500 WON"),
        "turtle_ship_museum": ("museum_cream", "GEOBUKSEON · SIGLO XVI"),
        "turtle_ship_cutaway": ("museum_cream", "GEOBUKSEON · SIGLO XVI"),
        "museum_prop_showcase": ("museum_cream", "ARCHIVO KRONOBRAND"),
        "garage_workbench": ("brick_workshop", "TALLER DE ORIGEN"),
        "garage_prop_closeup": ("brick_workshop", "EL PRIMER PASO"),
        "shipyard_approved": ("shipyard_dusk", "HYUNDAI HEAVY INDUSTRIES"),
        "shipyard_loop": ("shipyard_dusk", "HYUNDAI · KRONOBRAND"),
        "shipyard_empire": ("shipyard_dusk", "HYUNDAI HEAVY INDUSTRIES"),
        "empire_showcase": ("shipyard_dusk", "EL IMPERIO GLOBAL"),
        "empire_loop": ("shipyard_dusk", "KRONOBRAND"),
    }
    room_style, default_sign = mapping.get(scene_type, ("museum_cream", "KRONOBRAND"))
    return _draw_3d_room(width, height, room_style, plate_text or default_sign)


def _apply_ken_burns(img: Image.Image, progress: float, zoom_range: float = 0.05) -> Image.Image:
    """Applies smooth continuous documentary camera push-in (returns to 1.0 at start/end for clean loop)."""
    w, h = img.size
    zoom = 1.0 + zoom_range * math.sin(progress * math.pi)
    if zoom <= 1.001:
        return img
    nw, nh = int(round(w * zoom)), int(round(h * zoom))
    scaled = img.resize((nw, nh), Image.Resampling.BILINEAR)
    x0 = (nw - w) // 2
    y0 = (nh - h) // 2
    return scaled.crop((x0, y0, x0 + w, y0 + h))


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
    Composes a full-bleed 2.5D animated documentary frame with EXACT 1-to-1 sync
    between spoken narration, viral captions, and visual scene (ZERO scene-text drift):
    - 100% Alter Ego Stickman 2.5D (ZERO 3D Avatar inside Shorts)
    - Grounded 50%–62% character with floor shadow
    - Dedicated scene per exact narrative beat
    """
    w, h = backdrop.size
    is_short = h > w
    scene_type = beat.get("scene_type", "turtle_ship_museum")

    frame = backdrop.copy()
    floor_y = int(h * 0.72) if is_short else int(h * 0.80)
    bob = int(round(math.sin(global_progress * math.tau * 5.0) * 5))

    if scene_type in ("bank_desk_intro", "bank_boardroom"):
        # Shot 1: Stickman 2.5D behind mahogany bank desk holding/presenting the 500 Won banknote
        narr_h = int(h * 0.54) if is_short else int(h * 0.70)
        sprite = narrator_engine.get_pose("frontal", narr_h)
        frame.alpha_composite(sprite, (105 if is_short else 240, floor_y - int(narr_h * 0.76) + bob))
        _draw_foreground_bank_desk(frame, int(h * 0.61), "LONDRES", AMBER)
        _draw_banknote_500_won(frame, 265 if is_short else 660, int(h * 0.65), 340, 175, tilt_px=bob // 2)

    elif scene_type == "banknote_closeup_desk":
        # Shot 2: Close-up of the bank table & 500 Won banknote facing the British banker
        _draw_foreground_bank_desk(frame, int(h * 0.58), "1973", AMBER)
        tilt = int(round(math.sin(beat_progress * math.tau) * 6))
        _draw_banknote_500_won(frame, w // 2 - 40 if is_short else w // 2, int(h * 0.45), 720 if is_short else 780, 360, tilt_px=tilt)

    elif scene_type in ("empty_coast", "empty_coast_blueprint"):
        # Shot 3: Empty Ulsan sandy beach & sea — Stickman 2.5D pointing at the empty shore
        narr_h = int(h * 0.52) if is_short else int(h * 0.68)
        sprite = narrator_engine.get_pose("tres_cuartos", narr_h)
        nx = 120 if is_short else 260
        ny = floor_y - narr_h + 120
        _draw_ground_shadow(frame, nx + sprite.width // 2, ny + narr_h - 14, int(sprite.width * 0.42), 26)
        frame.alpha_composite(sprite, (nx, ny))

    elif scene_type == "bank_rejected":
        # Shot 4: London bank desk stamped RECHAZADO — Stickman 2.5D looking at rejection
        narr_h = int(h * 0.54) if is_short else int(h * 0.70)
        sprite = narrator_engine.get_pose("espalda", narr_h)
        frame.alpha_composite(sprite, (100 if is_short else 220, floor_y - int(narr_h * 0.76)))
        _draw_foreground_bank_desk(frame, int(h * 0.60), "RECHAZADO", CRIMSON)

    elif scene_type == "banknote_500_table":
        # Shot 5: EXACT SYNC with "puso aquel billete de 500 won sobre la mesa"
        _draw_foreground_bank_desk(frame, int(h * 0.56), "500 WON", AMBER)
        tilt = int(round(math.sin(beat_progress * math.tau) * 6))
        _draw_banknote_500_won(frame, w // 2 - 40 if is_short else w // 2, int(h * 0.46), 740 if is_short else 800, 380, tilt_px=tilt)

    elif scene_type in ("turtle_ship_museum", "turtle_ship_cutaway"):
        # Shot 6: EXACT SYNC with "un barco tortuga blindado construido por Corea hace cuatro siglos"
        narr_h = int(h * 0.52) if is_short else int(h * 0.68)
        sprite = narrator_engine.get_pose("revelacion", narr_h)
        nx = 120 if is_short else 260
        ny = floor_y - narr_h + 110
        _draw_ground_shadow(frame, nx + sprite.width // 2, ny + narr_h - 14, int(sprite.width * 0.42), 26)
        frame.alpha_composite(sprite, (nx, ny))
        _draw_museum_pedestal_with_turtle_ship(frame, 680 if is_short else 1280, floor_y + 100, beat_progress)

    elif scene_type == "garage_workbench":
        narr_h = int(h * 0.54) if is_short else int(h * 0.70)
        sprite = narrator_engine.get_pose(beat.get("pose", "frontal"), narr_h)
        frame.alpha_composite(sprite, (105 if is_short else 240, floor_y - int(narr_h * 0.76) + bob))
        _draw_foreground_bank_desk(frame, int(h * 0.61), script.get("brand", "ORIGEN").upper(), AMBER)

    elif scene_type == "garage_prop_closeup":
        _draw_foreground_bank_desk(frame, int(h * 0.56), script.get("anchor_prop_label", "OBJETO ANCLA")[:18], AMBER)
        narr_h = int(h * 0.52) if is_short else int(h * 0.68)
        sprite = narrator_engine.get_pose("tres_cuartos", narr_h)
        frame.alpha_composite(sprite, (110 if is_short else 240, floor_y - int(narr_h * 0.76) + bob))

    elif scene_type == "museum_prop_showcase":
        narr_h = int(h * 0.52) if is_short else int(h * 0.68)
        sprite = narrator_engine.get_pose("revelacion", narr_h)
        nx = 120 if is_short else 260
        ny = floor_y - narr_h + 110
        _draw_ground_shadow(frame, nx + sprite.width // 2, ny + narr_h - 14, int(sprite.width * 0.42), 26)
        frame.alpha_composite(sprite, (nx, ny))
        _draw_museum_pedestal_with_turtle_ship(frame, 680 if is_short else 1280, floor_y + 100, beat_progress)

    elif scene_type in ("shipyard_approved", "shipyard_empire", "empire_showcase"):
        if script.get("brand", "").lower() == "hyundai":
            _draw_supertanker_in_drydock(frame, int(h * 0.64), beat_progress)
            badge_lbl = "CRÉDITO APROBADO"
        else:
            badge_lbl = f"IMPERIO {script.get('brand', '').upper()}"[:18]
        draw = ImageDraw.Draw(frame)
        draw.rounded_rectangle([500 if is_short else 1280, 355, 890 if is_short else 1720, 425], radius=10, fill=(20, 62, 48, 235), outline=AMBER, width=4)
        draw.text((525 if is_short else 1310, 372), badge_lbl, font=load_font("display", 32), fill=(*AMBER_BRIGHT, 255))
        narr_h = int(h * 0.50) if is_short else int(h * 0.66)
        sprite = narrator_engine.get_pose("revelacion", narr_h)
        nx = 120 if is_short else 220
        ny = floor_y - narr_h + 125
        _draw_ground_shadow(frame, nx + sprite.width // 2, ny + narr_h - 14, int(sprite.width * 0.42), 26)
        frame.alpha_composite(sprite, (nx, ny))

    else:
        if script.get("brand", "").lower() == "hyundai":
            _draw_supertanker_in_drydock(frame, int(h * 0.64), beat_progress)
        pose = "frontal" if global_progress > 0.94 else "perfil_caminata"
        narr_h = int(h * 0.54) if is_short else int(h * 0.70)
        sprite = narrator_engine.get_pose(pose, narr_h)
        nx = int(125 + (1.0 - min(1.0, beat_progress)) * 35) if is_short else 360
        ny = floor_y - narr_h + 115
        _draw_ground_shadow(frame, nx + sprite.width // 2, ny + narr_h - 14, int(sprite.width * 0.42), 26)
        frame.alpha_composite(sprite, (nx, ny))

    # Apply subtle documentary Ken Burns camera motion BEFORE drawing crisp captions
    frame = _apply_ken_burns(frame, beat_progress, zoom_range=0.04)

    # Identidad Dual estricta: DENTRO de Shorts y Documentales SOLO aparece el Alter Ego Stickman 2.5D
    if global_progress <= 0.975:
        _draw_viral_captions(
            frame,
            beat.get("narration", ""),
            beat.get("highlight_words", []),
            beat_progress,
            is_short,
        )

    return frame.convert("RGB")


def generate_thumbnail(
    script: Dict[str, Any],
    narrator_engine: Narrator25DEngine,
    output_path: Path,
    mode: str = "short",
) -> Path:
    """Generates high-CTR full-bleed cinematic thumbnail (Avatar 3D + Hero Prop + <=3 words)."""
    is_short = mode == "short"
    w, h = (1080, 1920) if is_short else (1280, 720)
    canvas = _draw_3d_room(w, h, "museum_cream", script["era_label"])
    draw = ImageDraw.Draw(canvas)

    if is_short:
        _draw_museum_pedestal_with_turtle_ship(canvas, 660, 1340, 0.25)
        sprite = narrator_engine.get_pose("revelacion", 920)
        _draw_ground_shadow(canvas, 250, 1350, 120, 26)
        canvas.alpha_composite(sprite, (90, 445))
        draw.text((90, 1380), script["brand"].upper(), font=load_font("display", 96), fill=(*AMBER_BRIGHT, 255), stroke_width=10, stroke_fill=(12, 16, 24, 255))
    else:
        badge = narrator_engine.get_avatar_badge(diameter=360)
        canvas.alpha_composite(badge, (60, 180))
        _draw_banknote_500_won(canvas, 920, 470, 460, 230)
        draw.text((480, 95), script["brand"].upper(), font=load_font("display", 104), fill=(*AMBER_BRIGHT, 255), stroke_width=10, stroke_fill=(12, 16, 24, 255))
        draw.text((480, 215), script.get("thumbnail_headline", "EL ORIGEN"), font=load_font("display", 68), fill=(*WHITE, 255), stroke_width=8, stroke_fill=(12, 16, 24, 255))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(output_path, "JPEG", quality=92)
    return output_path
