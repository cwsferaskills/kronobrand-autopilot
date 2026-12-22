#!/usr/bin/env python3
"""
visual_3d_cutaway.py — Motor Cinematográfico Estudio Stickman 2.5D con Ambientación Histórica Única.
Directriz obligatoria de Proyecto KronoBrand:
- PROHIBIDO estandarizar o reutilizar la misma matriz visual entre marcas/episodios.
- Cada episodio se ambienta en su época, país y arquitectura real:
  * Italia 1963 (patio mediterráneo terracota, taller mecánico, oficina Maranello rojo/crema,
    mesa de planos V12 y showroom moderno dorado de superdeportivos) -> Lamborghini
  * Londres & Corea 1973 (banco inglés de caoba, costa vacía de Ulsan, museo Geobukseon,
    astillero Hyundai al atardecer) -> Hyundai
  * Oregón 1971 (cocina americana retro 70s, pista de atletismo roja, museo Nike) -> Nike
  * Kioto 1889 (taller japonés shoji de madera cálida y salón tech) -> Nintendo
  * Suecia 1956 (taller escandinavo madera clara y almacén moderno azul/amarillo) -> IKEA
  * Más habitaciones de época dedicadas para cada sector multi-industria.
- Cada marca renderiza SU PROPIO objeto físico ancla 2.5D (embrague de tractor, motor V12,
  superdeportivo cuña + toro dorado, billete 500 won, barco tortuga, waflera, baraja Hanafuda,
  mesa plana + llave hexagonal, etc.) — NUNCA el objeto de otra marca.
- 100% Alter Ego Stickman 2.5D dentro de Shorts/Videos/Documentales (cero Avatar 3D interno).
"""

from __future__ import annotations

import math
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Tuple

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from narrator_25d_engine import Narrator25DEngine

SAFE_X_MIN = 60
SAFE_X_MAX = 910
SAFE_Y_MIN = 220
SAFE_Y_MAX = 1480

AMBER = (245, 158, 11)
AMBER_BRIGHT = (251, 191, 36)
GOLD = (234, 179, 8)
CYAN = (6, 182, 212)
CRIMSON = (214, 48, 49)
FERRARI_RED = (186, 28, 28)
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
    vignette_alpha: int = 105,
) -> Image.Image:
    w, h = img.size
    out = img.convert("RGBA")
    light_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ld = ImageDraw.Draw(light_layer)
    sx, sy = spot_center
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

    vig = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    border = int(min(w, h) * 0.14)
    vd.rectangle([0, 0, w, border], fill=(14, 18, 28, vignette_alpha))
    vd.rectangle([0, h - border, w, h], fill=(14, 18, 28, int(vignette_alpha * 1.1)))
    vd.rectangle([0, 0, int(border * 0.6), h], fill=(14, 18, 28, int(vignette_alpha * 0.8)))
    vd.rectangle([w - int(border * 0.6), 0, w, h], fill=(14, 18, 28, int(vignette_alpha * 0.8)))
    vig = vig.filter(ImageFilter.GaussianBlur(radius=60))
    return Image.alpha_composite(out, vig)


def _draw_wall_sign(
    canvas: Image.Image,
    text: str,
    border_color: Tuple[int, int, int],
    x_center: int,
    y_top: int,
    light_room: bool = True,
) -> None:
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
    draw.rounded_rectangle([x0 + 6, y0 + 8, x1 + 6, y1 + 8], radius=10, fill=(20, 24, 32, 65))
    fill_c = (236, 230, 218, 245) if light_room else (20, 26, 40, 240)
    txt_c = (28, 32, 40, 255) if light_room else (244, 239, 230, 255)
    draw.rounded_rectangle([x0, y0, x1, y1], radius=10, fill=fill_c, outline=(*border_color, 255), width=4)
    draw.text((x0 + (pw - tw) // 2, y0 + (ph - th) // 2 - 2), text.upper(), font=font, fill=txt_c)


def _draw_ground_shadow(canvas: Image.Image, cx: int, cy: int, rx: int, ry: int, alpha: int = 95) -> None:
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(12, 16, 24, alpha))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=14))
    canvas.alpha_composite(sh)


# ==============================================================================
# ESCENARIOS HISTÓRICOS ÚNICOS POR ÉPOCA Y PAÍS (CERO MATRIZ REPETIDA)
# ==============================================================================

@lru_cache(maxsize=32)
def _draw_era_environment(width: int, height: int, env_style: str, wall_sign_text: str) -> Image.Image:
    img = Image.new("RGB", (width, height), (30, 36, 48))
    draw = ImageDraw.Draw(img)
    horizon_y = int(height * 0.56)

    if env_style == "italian_courtyard_1963":
        # Sunny 1963 Sant'Agata Bolognese courtyard — warm Italian sky, ochre stucco wall, stone arch, cobblestones
        sky_y = int(height * 0.34)
        for y in range(sky_y):
            draw.line([(0, y), (width, y)], fill=_lerp((72, 134, 192), (218, 198, 164), y / float(sky_y)))
        # Warm Italian terracotta/ochre stucco workshop facade
        for y in range(sky_y, horizon_y):
            t = (y - sky_y) / float(horizon_y - sky_y)
            draw.line([(0, y), (width, y)], fill=_lerp((216, 178, 128), (188, 146, 98), t))
        # Red clay roof tiles strip
        draw.rectangle([0, sky_y - 18, width, sky_y + 22], fill=(156, 62, 42))
        for rx in range(0, width, 44):
            draw.arc([rx, sky_y - 8, rx + 44, sky_y + 26], start=0, end=180, fill=(108, 38, 24), width=3)
        # Open workshop arched doorway on right
        draw.chord([width - 420, sky_y + 70, width - 90, sky_y + 290], start=180, end=360, fill=(44, 38, 34), outline=(126, 92, 62), width=6)
        draw.rectangle([width - 420, sky_y + 180, width - 90, horizon_y], fill=(44, 38, 34), outline=(126, 92, 62), width=6)
        # Italian cobblestone courtyard ground
        for y in range(horizon_y, height):
            t = (y - horizon_y) / float(height - horizon_y)
            draw.line([(0, y), (width, y)], fill=_lerp((182, 168, 148), (130, 118, 102), t))
        draw.line([(0, horizon_y), (width, horizon_y)], fill=(96, 82, 68), width=5)
        for i in range(-6, 7):
            draw.line([(width // 2 + i * 95, horizon_y), (width // 2 + i * 310, height)], fill=(138, 126, 110), width=2)
        rgba = _apply_spotlight_and_vignette(img, (int(width * 0.35), sky_y), 480, (255, 242, 200), 85, 85)
        _draw_wall_sign(rgba, wall_sign_text, FERRARI_RED, 430, 245, light_room=True)
        return rgba

    elif env_style == "italian_garage_1963":
        # 1963 Italian mechanical workshop — olive/industrial plaster wall, pegboard with wrenches, concrete oil floor
        for y in range(horizon_y):
            draw.line([(0, y), (width, y)], fill=_lerp((66, 74, 68), (94, 102, 92), y / float(horizon_y)))
        # Lower dark industrial wainscoting
        draw.rectangle([0, int(horizon_y * 0.65), width, horizon_y], fill=(54, 60, 56))
        draw.line([(0, int(horizon_y * 0.65)), (width, int(horizon_y * 0.65))], fill=(180, 146, 74), width=4)
        # Mechanical tool pegboard on right wall
        draw.rectangle([width - 410, 390, width - 95, 620], fill=(78, 56, 38), outline=INK, width=5)
        for tx in range(width - 375, width - 120, 52):
            draw.line([(tx, 430), (tx, 575)], fill=(186, 194, 202), width=7)
            draw.ellipse([tx - 12, 418, tx + 12, 442], outline=(186, 194, 202), width=4)
        # Concrete workshop floor
        for y in range(horizon_y, height):
            t = (y - horizon_y) / float(height - horizon_y)
            draw.line([(0, y), (width, y)], fill=_lerp((124, 126, 122), (82, 86, 84), t))
        draw.line([(0, horizon_y), (width, horizon_y)], fill=INK, width=5)
        rgba = _apply_spotlight_and_vignette(img, (width // 2, 420), 460, (255, 236, 190), 95, 110)
        _draw_wall_sign(rgba, wall_sign_text, AMBER, 420, 245, light_room=False)
        return rgba

    elif env_style == "maranello_office_1963":
        # 1963 Maranello executive office (Enzo Ferrari confrontation) — cream & Ferrari crimson racing heritage wall
        for y in range(horizon_y):
            draw.line([(0, y), (width, y)], fill=_lerp((216, 204, 186), (196, 182, 164), y / float(horizon_y)))
        # Racing crimson horizontal heritage band on wall
        draw.rectangle([0, int(horizon_y * 0.56), width, int(horizon_y * 0.64)], fill=FERRARI_RED)
        # Framed racing poster on right wall
        draw.rectangle([width - 370, 355, width - 110, 620], fill=(242, 236, 224), outline=(42, 30, 24), width=8)
        draw.rectangle([width - 348, 380, width - 132, 540], fill=FERRARI_RED)
        draw.text((width - 332, 558), "MARANELLO", font=load_font("mono", 24), fill=INK)
        # Italian marble checkered floor
        for y in range(horizon_y, height):
            t = (y - horizon_y) / float(height - horizon_y)
            draw.line([(0, y), (width, y)], fill=_lerp((176, 166, 152), (124, 114, 102), t))
        draw.line([(0, horizon_y), (width, horizon_y)], fill=INK, width=5)
        for i in range(-5, 6):
            draw.line([(width // 2 + i * 110, horizon_y), (width // 2 + i * 320, height)], fill=(140, 130, 118), width=2)
        rgba = _apply_spotlight_and_vignette(img, (width // 2, 460), 440, (255, 238, 210), 85, 95)
        _draw_wall_sign(rgba, wall_sign_text, FERRARI_RED, 420, 245, light_room=True)
        return rgba

    elif env_style == "engineering_blueprint_1963":
        # Bright architectural drafting studio — blueprint table aesthetic with warm drafting lamp
        for y in range(horizon_y):
            draw.line([(0, y), (width, y)], fill=_lerp((18, 48, 78), (24, 66, 104), y / float(horizon_y)))
        for gx in range(0, width, 56):
            draw.line([(gx, 0), (gx, horizon_y)], fill=(38, 92, 134), width=1)
        for gy in range(0, horizon_y, 56):
            draw.line([(0, gy), (width, gy)], fill=(38, 92, 134), width=1)
        for y in range(horizon_y, height):
            t = (y - horizon_y) / float(height - horizon_y)
            draw.line([(0, y), (width, y)], fill=_lerp((30, 44, 62), (18, 26, 38), t))
        draw.line([(0, horizon_y), (width, horizon_y)], fill=CYAN, width=4)
        rgba = _apply_spotlight_and_vignette(img, (width // 2 + 60, 540), 460, (190, 244, 255), 85, 110)
        _draw_wall_sign(rgba, wall_sign_text, CYAN, 420, 245, light_room=False)
        return rgba

    elif env_style == "showroom_modern_gold":
        # Modern luxury supercar showroom — carbon-slate gallery, golden ceiling light strips, glossy dark floor
        for y in range(horizon_y):
            draw.line([(0, y), (width, y)], fill=_lerp((20, 22, 28), (38, 36, 34), y / float(horizon_y)))
        # Dramatic golden architectural light beams on gallery back wall
        draw.line([(120, 180), (960, 180)], fill=GOLD, width=6)
        draw.line([(180, 210), (900, 210)], fill=(120, 96, 32), width=3)
        # Glossy reflective showroom floor
        for y in range(horizon_y, height):
            t = (y - horizon_y) / float(height - horizon_y)
            draw.line([(0, y), (width, y)], fill=_lerp((48, 44, 38), (22, 24, 30), t))
        draw.line([(0, horizon_y), (width, horizon_y)], fill=GOLD, width=5)
        rgba = _apply_spotlight_and_vignette(img, (width // 2 + 80, horizon_y - 40), 500, (255, 224, 140), 105, 115)
        _draw_wall_sign(rgba, wall_sign_text, GOLD, 420, 245, light_room=False)
        return rgba

    elif env_style == "american_kitchen_1971":
        # 1971 Oregon retro kitchen (Nike Waffle Iron) — mint/cream tiled wall, retro checkered linoleum floor
        for y in range(horizon_y):
            draw.line([(0, y), (width, y)], fill=_lerp((188, 214, 198), (218, 224, 206), y / float(horizon_y)))
        for gy in range(280, horizon_y, 52):
            draw.line([(0, gy), (width, gy)], fill=(166, 188, 174), width=2)
        for y in range(horizon_y, height):
            t = (y - horizon_y) / float(height - horizon_y)
            draw.line([(0, y), (width, y)], fill=_lerp((216, 204, 184), (166, 154, 136), t))
        draw.line([(0, horizon_y), (width, horizon_y)], fill=INK, width=4)
        rgba = _apply_spotlight_and_vignette(img, (width // 2, 480), 460, (255, 248, 224), 85, 90)
        _draw_wall_sign(rgba, wall_sign_text, AMBER, 420, 245, light_room=True)
        return rgba

    elif env_style == "oregon_track_1971":
        # 1971 University of Oregon Hayward Field running track — crisp morning sky, Pacific NW pine trees, red clay/synthetic lanes
        sky_y = int(height * 0.44)
        for y in range(sky_y):
            draw.line([(0, y), (width, y)], fill=_lerp((64, 128, 186), (176, 212, 232), y / float(sky_y)))
        # Pacific Northwest evergreen pine silhouette ridge
        for tx in range(30, width, 110):
            draw.polygon([(tx, sky_y - 120), (tx - 58, sky_y + 10), (tx + 58, sky_y + 10)], fill=(34, 72, 52))
        # Stadium bleachers rail
        draw.rectangle([0, sky_y, width, horizon_y], fill=(92, 108, 122))
        draw.line([(0, sky_y + 22), (width, sky_y + 22)], fill=(224, 230, 236), width=5)
        # Iconic terracotta-red Oregon running track with white perspective lane lines
        for y in range(horizon_y, height):
            t = (y - horizon_y) / float(height - horizon_y)
            draw.line([(0, y), (width, y)], fill=_lerp((184, 68, 48), (132, 44, 32), t))
        draw.line([(0, horizon_y), (width, horizon_y)], fill=WHITE, width=6)
        for i in range(-4, 5):
            draw.line([(width // 2 + i * 115, horizon_y), (width // 2 + i * 340, height)], fill=(238, 234, 226), width=4)
        rgba = _apply_spotlight_and_vignette(img, (width // 2, sky_y - 20), 460, (255, 246, 220), 85, 85)
        _draw_wall_sign(rgba, wall_sign_text, (234, 88, 12), 420, 245, light_room=True)
        return rgba

    elif env_style == "nike_design_studio_1971":
        # Athletic shoe design studio — warm slate & energetic athletic orange grid
        for y in range(horizon_y):
            draw.line([(0, y), (width, y)], fill=_lerp((36, 42, 52), (56, 62, 74), y / float(horizon_y)))
        for gx in range(0, width, 64):
            draw.line([(gx, 0), (gx, horizon_y)], fill=(74, 82, 94), width=1)
        for gy in range(0, horizon_y, 64):
            draw.line([(0, gy), (width, gy)], fill=(74, 82, 94), width=1)
        draw.rectangle([0, int(horizon_y * 0.72), width, horizon_y], fill=(234, 88, 12))
        for y in range(horizon_y, height):
            draw.line([(0, y), (width, y)], fill=_lerp((64, 68, 76), (34, 38, 44), (y - horizon_y) / float(height - horizon_y)))
        draw.line([(0, horizon_y), (width, horizon_y)], fill=AMBER_BRIGHT, width=5)
        rgba = _apply_spotlight_and_vignette(img, (width // 2 + 60, 500), 480, (255, 214, 150), 95, 100)
        _draw_wall_sign(rgba, wall_sign_text, (234, 88, 12), 420, 245, light_room=False)
        return rgba

    elif env_style == "nike_stadium_modern":
        # Modern Olympic championship stadium at twilight — bright stadium floodlights, royal blue track & energetic orange accents
        sky_y = int(height * 0.48)
        for y in range(sky_y):
            draw.line([(0, y), (width, y)], fill=_lerp((18, 28, 56), (48, 66, 112), y / float(sky_y)))
        # Stadium floodlight towers left & right
        for fx in (140, width - 140):
            draw.line([(fx, sky_y + 40), (fx, 210)], fill=(140, 154, 174), width=10)
            draw.rectangle([fx - 46, 175, fx + 46, 222], fill=(246, 248, 252), outline=INK, width=4)
        # Crowd stands silhouette band
        draw.rectangle([0, sky_y, width, horizon_y], fill=(28, 38, 64))
        # Championship Olympic blue running track foreground
        for y in range(horizon_y, height):
            t = (y - horizon_y) / float(height - horizon_y)
            draw.line([(0, y), (width, y)], fill=_lerp((28, 92, 168), (18, 58, 114), t))
        draw.line([(0, horizon_y), (width, horizon_y)], fill=(249, 115, 22), width=7)
        for i in range(-4, 5):
            draw.line([(width // 2 + i * 115, horizon_y), (width // 2 + i * 330, height)], fill=(180, 216, 248), width=3)
        rgba = _apply_spotlight_and_vignette(img, (width // 2, 340), 520, (220, 238, 255), 100, 105)
        _draw_wall_sign(rgba, wall_sign_text, (249, 115, 22), 420, 245, light_room=False)
        return rgba

    elif env_style == "crisis_office_generic":
        # Neutral editorial crisis/challenge room (distinct from Hyundai's mahogany London bank)
        for y in range(horizon_y):
            draw.line([(0, y), (width, y)], fill=_lerp((54, 62, 74), (78, 86, 98), y / float(horizon_y)))
        draw.rectangle([0, int(horizon_y * 0.62), width, horizon_y], fill=(44, 50, 60))
        for y in range(horizon_y, height):
            draw.line([(0, y), (width, y)], fill=_lerp((112, 116, 124), (70, 74, 82), (y - horizon_y) / float(height - horizon_y)))
        draw.line([(0, horizon_y), (width, horizon_y)], fill=CRIMSON, width=5)
        rgba = _apply_spotlight_and_vignette(img, (width // 2, 460), 460, (255, 220, 200), 85, 110)
        _draw_wall_sign(rgba, wall_sign_text, CRIMSON, 420, 245, light_room=False)
        return rgba

    elif env_style == "kyoto_shoji_1889":
        # 1889 Kyoto wood & shoji screen workshop (Nintendo Hanafuda)
        for y in range(horizon_y):
            draw.line([(0, y), (width, y)], fill=_lerp((224, 212, 188), (206, 190, 162), y / float(horizon_y)))
        # Traditional shoji wooden lattice grid
        for sx in range(80, width, 160):
            draw.line([(sx, 140), (sx, horizon_y)], fill=(104, 72, 46), width=6)
        for sy in range(220, horizon_y, 130):
            draw.line([(0, sy), (width, sy)], fill=(104, 72, 46), width=5)
        for y in range(horizon_y, height):
            t = (y - horizon_y) / float(height - horizon_y)
            draw.line([(0, y), (width, y)], fill=_lerp((176, 152, 110), (124, 102, 72), t))
        draw.line([(0, horizon_y), (width, horizon_y)], fill=(72, 48, 30), width=6)
        rgba = _apply_spotlight_and_vignette(img, (width // 2, 460), 460, (255, 232, 186), 85, 95)
        _draw_wall_sign(rgba, wall_sign_text, CRIMSON, 420, 245, light_room=True)
        return rgba

    elif env_style == "london_bank":
        for y in range(horizon_y):
            draw.line([(0, y), (width, y)], fill=_lerp((42, 34, 30), (66, 52, 42), y / float(horizon_y)))
        panel_top = int(horizon_y * 0.45)
        draw.rectangle([0, panel_top, width, horizon_y], fill=(74, 48, 34))
        for px in range(40, width, 220):
            draw.rectangle([px, panel_top + 24, px + 180, horizon_y - 24], outline=(104, 72, 48), width=3)
        draw.rectangle([width - 340, 160, width - 90, panel_top - 30], fill=(138, 156, 174), outline=(48, 34, 24), width=8)
        for y in range(horizon_y, height):
            draw.line([(0, y), (width, y)], fill=_lerp((94, 66, 44), (54, 36, 24), (y - horizon_y) / float(height - horizon_y)))
        draw.line([(0, horizon_y), (width, horizon_y)], fill=(34, 22, 14), width=5)
        rgba = _apply_spotlight_and_vignette(img, (width // 2, int(horizon_y * 0.7)), 460, (255, 222, 165), 85, 120)
        _draw_wall_sign(rgba, wall_sign_text, AMBER, 420, 245, light_room=False)
        return rgba

    elif env_style == "ulsan_coast":
        sea_y, shore_y = int(height * 0.48), int(height * 0.64)
        for y in range(sea_y):
            draw.line([(0, y), (width, y)], fill=_lerp((38, 56, 86), (218, 152, 98), y / float(sea_y)))
        draw.polygon([(0, sea_y), (180, sea_y - 110), (420, sea_y - 50), (740, sea_y - 140), (width, sea_y - 60), (width, sea_y)], fill=(58, 66, 84))
        for y in range(sea_y, shore_y):
            draw.line([(0, y), (width, y)], fill=_lerp((42, 86, 118), (28, 62, 90), (y - sea_y) / float(shore_y - sea_y)))
        for y in range(shore_y, height):
            draw.line([(0, y), (width, y)], fill=_lerp((186, 164, 130), (132, 112, 84), (y - shore_y) / float(height - shore_y)))
        draw.line([(0, shore_y), (width, shore_y)], fill=(230, 224, 210), width=6)
        rgba = _apply_spotlight_and_vignette(img, (int(width * 0.65), sea_y - 40), 420, (255, 206, 135), 95, 95)
        _draw_wall_sign(rgba, wall_sign_text, AMBER, 420, 245, light_room=False)
        return rgba

    elif env_style == "shipyard_dusk":
        sea_y, dock_y = int(height * 0.50), int(height * 0.64)
        for y in range(sea_y):
            draw.line([(0, y), (width, y)], fill=_lerp((22, 34, 62), (176, 88, 56), y / float(sea_y)))
        for y in range(sea_y, dock_y):
            draw.line([(0, y), (width, y)], fill=_lerp((36, 56, 84), (20, 32, 52), (y - sea_y) / float(dock_y - sea_y)))
        for cx in (140, 620):
            draw.line([(cx, dock_y), (cx + 45, sea_y - 260)], fill=(24, 34, 52), width=16)
            draw.line([(cx + 180, dock_y), (cx + 135, sea_y - 260)], fill=(24, 34, 52), width=16)
            draw.rectangle([cx - 40, sea_y - 285, cx + 240, sea_y - 245], fill=AMBER, outline=INK, width=4)
        for y in range(dock_y, height):
            draw.line([(0, y), (width, y)], fill=_lerp((96, 102, 114), (56, 62, 72), (y - dock_y) / float(height - dock_y)))
        draw.rectangle([0, dock_y, width, dock_y + 16], fill=AMBER)
        rgba = _apply_spotlight_and_vignette(img, (width // 2, sea_y - 60), 480, (255, 190, 110), 90, 115)
        _draw_wall_sign(rgba, wall_sign_text, AMBER, 420, 245, light_room=False)
        return rgba

    else:
        # museum_cream (clean gallery room)
        for y in range(horizon_y):
            draw.line([(0, y), (width, y)], fill=_lerp((210, 204, 192), (228, 222, 210), y / float(horizon_y)))
        for y in range(horizon_y, height):
            draw.line([(0, y), (width, y)], fill=_lerp((206, 198, 184), (172, 164, 150), (y - horizon_y) / float(height - horizon_y)))
        draw.line([(0, horizon_y), (width, horizon_y)], fill=(70, 66, 60), width=4)
        for i in range(-5, 6):
            draw.line([(width // 2 + i * 110, horizon_y), (width // 2 + i * 320, height)], fill=(168, 160, 146), width=2)
        rgba = _apply_spotlight_and_vignette(img, (width // 2 + 120, horizon_y - 120), 420, (255, 250, 235), 95, 100)
        _draw_wall_sign(rgba, wall_sign_text, (46, 158, 134), 420, 245, light_room=True)
        return rgba


# ==============================================================================
# PROPS 2.5D FÍSICOS ESPECÍFICOS POR MARCA (NUNCA REUTILIZAR EL PROP DE OTRA MARCA)
# ==============================================================================

def _draw_wooden_bench(canvas: Image.Image, top_y: int, wood_top=(132, 86, 52), wood_front=(88, 54, 32)) -> None:
    w, h = canvas.size
    draw = ImageDraw.Draw(canvas)
    draw.polygon([(0, top_y + 44), (w, top_y + 44), (w, top_y - 12), (0, top_y - 12)], fill=(*wood_top, 255), outline=INK, width=5)
    draw.rectangle([0, top_y + 44, w, h], fill=(*wood_front, 255))
    draw.line([(0, top_y + 44), (w, top_y + 44)], fill=INK, width=6)


def _draw_clutch_gear_prop(canvas: Image.Image, cx: int, cy: int, radius: int, broken: bool = True, rot: float = 0.0) -> None:
    """Lamborghini anchor prop: Metallic broken clutch disc & tractor gear with thick 2.5D ink outline."""
    draw = ImageDraw.Draw(canvas)
    _draw_ground_shadow(canvas, cx + 10, cy + radius - 6, radius + 14, 24, alpha=110)

    # Outer gear teeth (12 teeth rotating subtly)
    for i in range(12):
        ang = (i * math.tau / 12.0) + rot
        tx = cx + int(math.cos(ang) * (radius + 14))
        ty = cy + int(math.sin(ang) * (radius + 14))
        draw.ellipse([tx - 16, ty - 16, tx + 16, ty + 16], fill=(134, 144, 156, 255), outline=INK, width=4)

    # Main metallic clutch disc
    draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], fill=(168, 178, 190, 255), outline=INK, width=6)
    inner = int(radius * 0.68)
    draw.ellipse([cx - inner, cy - inner, cx + inner, cy + inner], fill=(96, 106, 118, 255), outline=INK, width=4)
    hub = int(radius * 0.28)
    draw.ellipse([cx - hub, cy - hub, cx + hub, cy + hub], fill=(42, 48, 56, 255), outline=AMBER, width=4)

    # 6 brass friction springs around hub
    for i in range(6):
        ang = (i * math.tau / 6.0) + rot
        sx = cx + int(math.cos(ang) * (radius * 0.48))
        sy = cy + int(math.sin(ang) * (radius * 0.48))
        draw.ellipse([sx - 15, sy - 15, sx + 15, sy + 15], fill=AMBER, outline=INK, width=3)

    if broken:
        # Jagged crack lightning bolt across the clutch disc
        crack = [(cx - radius + 12, cy - 28), (cx - 22, cy - 8), (cx + 12, cy + 16), (cx + radius - 14, cy - 10)]
        draw.line(crack, fill=CRIMSON, width=9)
        draw.line(crack, fill=INK, width=3)


def _draw_v12_engine_prop(canvas: Image.Image, cx: int, cy: int, w_box: int, h_box: int, pulse: float) -> None:
    """Lamborghini 1963 3.5L V12 Engine 2.5D cutaway with 6 visible chrome velocity stacks + amber pistons."""
    draw = ImageDraw.Draw(canvas)
    x0, y0 = cx - w_box // 2, cy - h_box // 2
    x1, y1 = cx + w_box // 2, cy + h_box // 2
    _draw_ground_shadow(canvas, cx + 8, y1 + 8, w_box // 2 + 12, 24, alpha=110)

    # Engine block casting
    draw.rounded_rectangle([x0 + 20, y0 + 80, x1 - 20, y1 - 15], radius=16, fill=(112, 122, 134, 255), outline=INK, width=6)
    # 6 glowing velocity stacks / cylinder trumpets across top
    step = (w_box - 90) // 6
    for i in range(6):
        px = x0 + 52 + i * step
        piston_y = int(math.sin(pulse * math.tau * 2 + i * 1.1) * 10)
        draw.rectangle([px, y0 + 18, px + 34, y0 + 92], fill=(214, 222, 232, 255), outline=INK, width=4)
        draw.ellipse([px - 4, y0 + 8, px + 38, y0 + 28], fill=AMBER_BRIGHT, outline=INK, width=3)
        # Animated cylinder bore window
        draw.rectangle([px + 4, y0 + 108, px + 30, y1 - 36], fill=(32, 42, 56, 255), outline=CYAN, width=2)
        draw.rectangle([px + 6, y0 + 132 + piston_y, px + 28, y0 + 164 + piston_y], fill=AMBER, outline=INK, width=2)
    draw.text((cx - 115, y1 - 68), "V12 · 1963", font=load_font("display", 38), fill=(*AMBER_BRIGHT, 255), stroke_width=4, stroke_fill=INK)


def _draw_lamborghini_supercar_showroom(canvas: Image.Image, cx: int, floor_y: int, progress: float) -> None:
    """Modern Lamborghini iconic sharp-wedge supercar + golden raging bull shield in showroom."""
    draw = ImageDraw.Draw(canvas)
    shift = int(round(math.sin(progress * math.tau) * 8))
    base_y = floor_y - 16
    _draw_ground_shadow(canvas, cx + shift, base_y + 10, 320, 30, alpha=130)

    # Iconic sharp wedge supercar silhouette in Lamborghini Giallo / Amber Gold
    body = [
        (cx - 310 + shift, base_y - 34),
        (cx - 250 + shift, base_y - 94),
        (cx - 60 + shift, base_y - 156),
        (cx + 150 + shift, base_y - 148),
        (cx + 285 + shift, base_y - 98),
        (cx + 315 + shift, base_y - 34),
    ]
    draw.polygon(body, fill=AMBER_BRIGHT, outline=INK, width=6)
    # Tinted angular glass cockpit
    cabin = [
        (cx - 125 + shift, base_y - 98),
        (cx - 35 + shift, base_y - 142),
        (cx + 125 + shift, base_y - 138),
        (cx + 165 + shift, base_y - 96),
    ]
    draw.polygon(cabin, fill=(28, 42, 62, 255), outline=INK, width=4)
    # Sharp side air intake
    draw.polygon([(cx + 60 + shift, base_y - 84), (cx + 165 + shift, base_y - 92), (cx + 150 + shift, base_y - 46), (cx + 72 + shift, base_y - 46)], fill=INK)
    # Alloy wheels
    for wx in (cx - 175 + shift, cx + 185 + shift):
        draw.ellipse([wx - 54, base_y - 84, wx + 54, base_y + 24], fill=(24, 28, 34, 255), outline=INK, width=5)
        draw.ellipse([wx - 32, base_y - 62, wx + 32, base_y + 2], fill=(176, 184, 194, 255), outline=INK, width=3)
        draw.ellipse([wx - 10, base_y - 40, wx + 10, base_y - 20], fill=GOLD)

    # Golden shield crest above car ("TORO DORADO")
    sx, sy = cx + 220, base_y - 310
    shield = [(sx - 64, sy - 70), (sx + 64, sy - 70), (sx + 56, sy + 18), (sx, sy + 72), (sx - 56, sy + 18)]
    draw.polygon(shield, fill=(20, 22, 28, 255), outline=GOLD, width=6)
    draw.text((sx - 38, sy - 38), "V12", font=load_font("display", 42), fill=(*GOLD, 255))
    draw.text((sx - 44, sy + 8), "ITALIA", font=load_font("mono", 20), fill=(*WHITE, 230))


def _draw_ferrari_red_car_1963(canvas: Image.Image, cx: int, floor_y: int) -> None:
    """Classic 1963 red Italian GT car parked in Ferruccio's courtyard with hood open."""
    draw = ImageDraw.Draw(canvas)
    base_y = floor_y - 12
    _draw_ground_shadow(canvas, cx, base_y + 10, 260, 26, alpha=110)
    body = [(cx - 240, base_y - 28), (cx - 210, base_y - 92), (cx - 75, base_y - 140), (cx + 100, base_y - 135), (cx + 225, base_y - 84), (cx + 245, base_y - 28)]
    draw.polygon(body, fill=FERRARI_RED, outline=INK, width=6)
    # Open hood raised showing smoke/steam
    draw.line([(cx + 95, base_y - 98), (cx + 215, base_y - 175)], fill=FERRARI_RED, width=10)
    draw.line([(cx + 95, base_y - 98), (cx + 215, base_y - 175)], fill=INK, width=3)
    draw.polygon([(cx - 80, base_y - 92), (cx - 40, base_y - 130), (cx + 80, base_y - 126), (cx + 98, base_y - 92)], fill=(44, 62, 82, 255), outline=INK, width=4)
    for wx in (cx - 140, cx + 145):
        draw.ellipse([wx - 44, base_y - 68, wx + 44, base_y + 20], fill=(28, 30, 34, 255), outline=INK, width=5)
        draw.ellipse([wx - 24, base_y - 48, wx + 24, base_y], fill=(208, 212, 218, 255), outline=INK, width=3)


def _draw_waffle_iron_prop(canvas: Image.Image, cx: int, cy: int, size: int, ruined: bool = False) -> None:
    """Nike 1971 anchor prop: Open metallic kitchen waffle iron with liquid rubber grid (or ruined smoke)."""
    draw = ImageDraw.Draw(canvas)
    r = size // 2
    _draw_ground_shadow(canvas, cx + 8, cy + r - 8, r + 14, 22, alpha=100)
    draw.rounded_rectangle([cx - r, cy - r + 20, cx + r, cy + r], radius=24, fill=(182, 190, 198, 255), outline=INK, width=6)
    g0, g1 = cx - r + 26, cy - r + 46
    step = (size - 52) // 4
    for row in range(4):
        for col in range(4):
            sq_col = (26, 26, 30, 255) if ruined else (54, 42, 34, 255)
            out_col = CRIMSON if ruined else AMBER
            draw.rectangle([g0 + col * step + 4, g1 + row * step + 4, g0 + (col + 1) * step - 4, g1 + (row + 1) * step - 4], fill=sq_col, outline=out_col, width=3)
    if ruined:
        # Puffs of smoke rising from the sealed rubber waffle iron
        for sx, sy, sr in [(cx - 50, cy - r - 10, 34), (cx + 10, cy - r - 36, 42), (cx + 68, cy - r - 18, 30)]:
            draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(120, 126, 134, 175), outline=INK, width=3)
        draw.rounded_rectangle([cx - 120, cy - 28, cx + 120, cy + 32], radius=10, fill=(48, 14, 16, 235), outline=CRIMSON, width=5)
        draw.text((cx - 94, cy - 16), "ARRUINADA", font=load_font("display", 32), fill=CRIMSON)


def _draw_waffle_sole_shoe(canvas: Image.Image, cx: int, cy: int, scale: float = 1.0) -> None:
    """Nike 1971 iconic Waffle Trainer running shoe + raised square waffle-traction studs."""
    draw = ImageDraw.Draw(canvas)
    w2 = int(260 * scale)
    h2 = int(115 * scale)
    _draw_ground_shadow(canvas, cx, cy + h2 - 8, w2 + 12, 24, alpha=115)
    # Shoe upper body (athletic royal blue & vibrant orange swoosh-inspired racing stripe)
    upper = [
        (cx - w2, cy + 28),
        (cx - int(w2 * 0.85), cy - int(h2 * 0.65)),
        (cx - int(w2 * 0.20), cy - int(h2 * 0.72)),
        (cx + int(w2 * 0.35), cy - int(h2 * 0.18)),
        (cx + w2, cy + 8),
        (cx + w2, cy + 48),
        (cx - w2, cy + 48),
    ]
    draw.polygon(upper, fill=(28, 78, 168, 255), outline=INK, width=6)
    # Energetic orange racing side slash
    slash = [(cx - int(w2 * 0.55), cy + 12), (cx + int(w2 * 0.45), cy - 18), (cx + int(w2 * 0.55), cy + 4), (cx - int(w2 * 0.48), cy + 34)]
    draw.polygon(slash, fill=(249, 115, 22, 255), outline=INK, width=3)
    # White midsole
    draw.rectangle([cx - w2, cy + 48, cx + w2, cy + 74], fill=(244, 240, 232, 255), outline=INK, width=5)
    # Iconic WAFFLE traction rubber studs along bottom!
    stud_w = int(34 * scale)
    for sx in range(cx - w2 + 12, cx + w2 - stud_w, int(48 * scale)):
        draw.rectangle([sx, cy + 74, sx + stud_w, cy + 96], fill=AMBER_BRIGHT, outline=INK, width=4)


def _draw_hanafuda_card_prop(canvas: Image.Image, cx: int, cy: int, w_card: int, h_card: int) -> None:
    """Nintendo 1889 anchor prop: Hand-painted Japanese Hanafuda flower card."""
    draw = ImageDraw.Draw(canvas)
    x0, y0 = cx - w_card // 2, cy - h_card // 2
    x1, y1 = cx + w_card // 2, cy + h_card // 2
    draw.rounded_rectangle([x0 + 10, y0 + 12, x1 + 10, y1 + 12], radius=14, fill=(14, 18, 24, 120))
    draw.rounded_rectangle([x0, y0, x1, y1], radius=14, fill=(242, 234, 214, 255), outline=INK, width=8)
    draw.ellipse([cx - 56, y0 + 34, cx + 56, y0 + 146], fill=CRIMSON, outline=INK, width=4)
    draw.polygon([(x0 + 22, y1 - 24), (cx, y1 - 140), (x1 - 22, y1 - 24)], fill=(32, 42, 54, 255))
    draw.text((x0 + 28, y1 - 58), "1889 · KIOTO", font=load_font("mono", 22), fill=AMBER_BRIGHT)


def _draw_flatpack_prop(canvas: Image.Image, cx: int, cy: int, w_box: int, h_box: int) -> None:
    """IKEA 1956 anchor prop: Flatpack cardboard box + iconic metallic Allen hex key."""
    draw = ImageDraw.Draw(canvas)
    x0, y0 = cx - w_box // 2, cy - h_box // 2
    x1, y1 = cx + w_box // 2, cy + h_box // 2
    draw.rounded_rectangle([x0 + 10, y0 + 12, x1 + 10, y1 + 12], radius=10, fill=(14, 18, 24, 110))
    draw.rectangle([x0, y0, x1, y1], fill=(198, 162, 114, 255), outline=INK, width=6)
    draw.rectangle([x0 + 22, y0 + 24, x0 + 190, y0 + 78], fill=(24, 78, 152, 255), outline=AMBER_BRIGHT, width=4)
    draw.text((x0 + 44, y0 + 34), "FLATPACK", font=load_font("mono", 24), fill=AMBER_BRIGHT)
    # Iconic L-shaped Allen hex key
    draw.line([(x1 - 110, y1 - 40), (x1 - 30, y1 - 40), (x1 - 30, y0 + 42)], fill=(196, 204, 214, 255), width=16)
    draw.line([(x1 - 110, y1 - 40), (x1 - 30, y1 - 40), (x1 - 30, y0 + 42)], fill=INK, width=3)


def _draw_banknote_500_won(canvas: Image.Image, cx: int, cy: int, bw: int, bh: int, tilt_px: int = 0) -> None:
    draw = ImageDraw.Draw(canvas)
    x0, y0 = cx - bw // 2, cy - bh // 2 + tilt_px
    x1, y1 = cx + bw // 2, cy + bh // 2 + tilt_px
    draw.rounded_rectangle([x0 + 14, y0 + 18, x1 + 14, y1 + 18], radius=16, fill=(14, 18, 26, 130))
    draw.rounded_rectangle([x0, y0, x1, y1], radius=16, fill=(236, 224, 196, 255), outline=INK, width=6)
    draw.rounded_rectangle([x0 + 16, y0 + 16, x1 - 16, y1 - 16], radius=10, outline=(138, 102, 54, 255), width=3)
    f_big = load_font("display", max(28, int(bh * 0.24)))
    f_mono = load_font("mono", max(16, int(bh * 0.095)))
    draw.text((x0 + 26, y0 + 18), "500", font=f_big, fill=(32, 46, 72, 255))
    wb = draw.textbbox((0, 0), "500 WON", font=f_mono)
    draw.text((x1 - (wb[2] - wb[0]) - 26, y0 + 24), "500 WON", font=f_mono, fill=(148, 72, 18, 255))
    bb = draw.textbbox((0, 0), "BANK OF KOREA · 1973", font=f_mono)
    draw.text((cx - (bb[2] - bb[0]) // 2, y1 - (bb[3] - bb[1]) - 22), "BANK OF KOREA · 1973", font=f_mono, fill=(68, 76, 90, 255))
    erx, ery = int(bw * 0.20), int(bh * 0.25)
    draw.ellipse([cx - erx, cy - ery + tilt_px, cx + erx, cy + ery + tilt_px], fill=(214, 198, 168, 255), outline=(36, 52, 76, 255), width=4)
    draw.polygon([(cx - int(erx * 0.68), cy + int(ery * 0.18) + tilt_px), (cx + int(erx * 0.68), cy + int(ery * 0.18) + tilt_px), (cx + int(erx * 0.48), cy + int(ery * 0.56) + tilt_px), (cx - int(erx * 0.48), cy + int(ery * 0.56) + tilt_px)], fill=(36, 54, 82, 255))
    draw.chord([cx - int(erx * 0.62), cy - int(ery * 0.46) + tilt_px, cx + int(erx * 0.62), cy + int(ery * 0.42) + tilt_px], start=180, end=360, fill=(168, 114, 38, 255), outline=(28, 40, 60, 255), width=3)


def _draw_glass_pedestal_prop(canvas: Image.Image, cx: int, floor_y: int, anchor_prop: str, pulse: float) -> None:
    """Museum glass display case on pedestal — renders ONLY the active brand's true anchor prop!"""
    draw = ImageDraw.Draw(canvas)
    pw, ph = 340, 310
    px0, py0, px1, py1 = cx - pw // 2, floor_y - ph, cx + pw // 2, floor_y
    _draw_ground_shadow(canvas, cx + 10, floor_y + 6, pw // 2 + 24, 34, alpha=110)
    draw.rectangle([px0, py0 + 28, px1, py1], fill=(192, 182, 166, 255), outline=INK, width=5)
    draw.polygon([(px0 - 12, py0 + 28), (px1 + 12, py0 + 28), (px1 - 4, py0 - 8), (px0 + 4, py0 - 8)], fill=(86, 72, 58, 255), outline=INK, width=4)

    gw, gh = 300, 250
    gx0, gy0, gx1, gy1 = cx - gw // 2, py0 - gh + 2, cx + gw // 2, py0 + 4
    mid_y = (gy0 + gy1) // 2

    glow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([cx - 95, gy0 + 20, cx + 95, gy1 - 20], fill=(245, 198, 92, 65))
    canvas.alpha_composite(glow.filter(ImageFilter.GaussianBlur(radius=14)))

    # Brand-specific prop inside display case!
    if anchor_prop == "banknote_500_won":
        sx, sy = cx, mid_y + 16 + int(round(math.sin(pulse * math.tau) * 5))
        draw.polygon([(sx - 105, sy + 14), (sx + 92, sy + 14), (sx + 115, sy - 10), (sx - 85, sy - 10)], fill=(48, 86, 118, 255), outline=INK, width=4)
        draw.chord([sx - 92, sy - 68, sx + 88, sy + 16], start=180, end=360, fill=(194, 134, 42, 255), outline=INK, width=4)
        draw.polygon([(sx + 84, sy - 12), (sx + 124, sy - 38), (sx + 112, sy - 4)], fill=AMBER_BRIGHT, outline=INK, width=3)
    elif anchor_prop == "clutch_gear":
        _draw_clutch_gear_prop(canvas, cx, mid_y + 4, 82, broken=True, rot=pulse * 0.6)
    elif anchor_prop == "waffle_iron":
        _draw_waffle_iron_prop(canvas, cx, mid_y + 4, 170)
    elif anchor_prop == "hanafuda_card":
        _draw_hanafuda_card_prop(canvas, cx, mid_y + 4, 145, 205)
    elif anchor_prop == "flatpack_table":
        _draw_flatpack_prop(canvas, cx, mid_y + 4, 220, 150)
    else:
        # Clean golden emblem prop for other brands
        draw.ellipse([cx - 72, mid_y - 72, cx + 72, mid_y + 72], fill=AMBER, outline=INK, width=6)
        draw.ellipse([cx - 48, mid_y - 48, cx + 48, mid_y + 48], fill=(32, 46, 72, 255), outline=WHITE, width=3)

    draw.rectangle([gx0, gy0, gx1, gy1], outline=(58, 66, 78, 220), width=4)
    draw.line([(gx0 + 22, gy0 + 18), (gx0 + 68, gy1 - 24)], fill=(255, 255, 255, 115), width=8)


def _draw_desk_dossier(canvas: Image.Image, desk_top_y: int, stamp_text: str, stamp_col: Tuple[int, int, int]) -> None:
    _draw_wooden_bench(canvas, desk_top_y)
    draw = ImageDraw.Draw(canvas)
    dx0, dy0, dx1, dy1 = 470, desk_top_y - 2, 875, desk_top_y + 150
    draw.polygon([(dx0, dy1), (dx1, dy1), (dx1 - 22, dy0), (dx0 + 22, dy0)], fill=(238, 230, 212, 255), outline=INK, width=4)
    draw.rounded_rectangle([dx0 + 44, dy0 + 38, dx1 - 44, dy0 + 112], radius=8, outline=(*stamp_col, 255), width=5)
    f_st = load_font("display", 34)
    tb = draw.textbbox((0, 0), stamp_text, font=f_st)
    draw.text((dx0 + ((dx1 - dx0) - (tb[2] - tb[0])) // 2, dy0 + 54), stamp_text, font=f_st, fill=(*stamp_col, 255))


def _draw_supertanker_in_drydock(canvas: Image.Image, dock_y: int, progress: float) -> None:
    draw = ImageDraw.Draw(canvas)
    shift = int(round(math.sin(progress * math.tau) * 8))
    base_y = dock_y - 8
    draw.polygon([(110 + shift, base_y), (940 + shift, base_y), (995 + shift, base_y - 185), (170 + shift, base_y - 185)], fill=(32, 48, 72, 255), outline=INK, width=6)
    draw.polygon([(122 + shift, base_y), (932 + shift, base_y), (946 + shift, base_y - 38), (138 + shift, base_y - 38)], fill=CRIMSON, outline=INK, width=3)
    draw.rectangle([710 + shift, base_y - 340, 885 + shift, base_y - 185], fill=(232, 226, 214, 255), outline=INK, width=5)
    draw.rectangle([730 + shift, base_y - 315, 865 + shift, base_y - 280], fill=(38, 74, 108, 255))
    draw.rectangle([770 + shift, base_y - 395, 835 + shift, base_y - 340], fill=AMBER, outline=INK, width=4)
    draw.text((485 + shift, base_y - 130), "HYUNDAI", font=load_font("display", 58), fill=(244, 239, 230, 245))


def _draw_viral_captions(
    canvas: Image.Image, narration: str, highlight_words: List[str], beat_progress: float, is_short: bool = True
) -> None:
    words = narration.split()
    if not words:
        return
    chunk_size = 3 if is_short else 5
    active_idx = min(len(words) - 1, int(beat_progress * len(words)))
    chunk_start = (active_idx // chunk_size) * chunk_size
    chunk = words[chunk_start : chunk_start + chunk_size]

    if is_short and len(chunk) >= 3:
        lines = [" ".join(chunk[:2]).upper(), chunk[2].upper()]
    elif is_short and len(chunk) == 2:
        lines = [chunk[0].upper(), chunk[1].upper()]
    else:
        lines = [" ".join(chunk).upper()]

    draw = ImageDraw.Draw(canvas)
    font_size = 74 if is_short else 64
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
            draw.text((cur_x + 4, cur_y + 6), w + " ", font=font, fill=(8, 12, 20, 175), stroke_width=10, stroke_fill=(8, 12, 20, 175))
            draw.text((cur_x, cur_y), w + " ", font=font, fill=fill_c, stroke_width=10, stroke_fill=(12, 16, 24, 255))
            wb = draw.textbbox((0, 0), w + " ", font=font)
            cur_x += wb[2] - wb[0]


def create_themed_backdrop(
    width: int, height: int, theme: str, scene_type: str, plate_text: str = ""
) -> Image.Image:
    """Maps each bespoke historical scene_type to its authentic era environment (NEVER one static matrix)."""
    mapping = {
        # Lamborghini 1963 · Italia
        "italian_courtyard_ferrari": ("italian_courtyard_1963", "SANT'AGATA · 1963"),
        "italian_garage_clutch": ("italian_garage_1963", "EMBRAGUE DE TRACTOR"),
        "maranello_confrontation": ("maranello_office_1963", "MARANELLO · ENZO FERRARI"),
        "v12_blueprint_design": ("engineering_blueprint_1963", "MOTOR V12 · 4 MESES"),
        "lamborghini_showroom_modern": ("showroom_modern_gold", "LAMBORGHINI · HOY"),
        # Hyundai 1973 · Seúl / Londres
        "bank_desk_intro": ("london_bank", "LONDRES · 1973"),
        "banknote_closeup_desk": ("london_bank", "LONDRES · 1973"),
        "empty_coast": ("ulsan_coast", "ULSAN · PLAYA VACÍA"),
        "bank_rejected": ("london_bank", "BANCOS DE LONDRES"),
        "banknote_500_table": ("london_bank", "BILLETE DE 500 WON"),
        "turtle_ship_museum": ("museum_cream", "GEOBUKSEON · SIGLO XVI"),
        "shipyard_approved": ("shipyard_dusk", "HYUNDAI HEAVY INDUSTRIES"),
        "shipyard_loop": ("shipyard_dusk", "HYUNDAI · HOY"),
        # Nike 1971 · Oregón (5 escenarios 100% exclusivos — CERO escenas de Hyundai)
        "kitchen_waffle_1971": ("american_kitchen_1971", "OREGÓN · 1971"),
        "oregon_track_1971": ("oregon_track_1971", "PISTA DE ATLETISMO · 1971"),
        "kitchen_waffle_ruined_1971": ("american_kitchen_1971", "PRIMER INTENTO · 1971"),
        "waffle_sole_blueprint_1971": ("nike_design_studio_1971", "SUELA WAFFLE"),
        "nike_stadium_modern": ("nike_stadium_modern", "NIKE · LÍDER MUNDIAL"),
        # Nintendo 1889 · Kioto
        "kyoto_hanafuda_1889": ("kyoto_shoji_1889", "KIOTO · 1889"),
        # Multi-industry clean scenes
        "crisis_office": ("crisis_office_generic", "EL OBSTÁCULO"),
        "garage_workbench": ("italian_garage_1963", "TALLER DE ORIGEN"),
        "garage_prop_closeup": ("engineering_blueprint_1963", "OBJETO ANCLA"),
        "museum_prop_showcase": ("museum_cream", "ARCHIVO HISTÓRICO"),
        "empire_showcase": ("showroom_modern_gold", "IMPERIO GLOBAL HOY"),
        "empire_loop": ("showroom_modern_gold", "KRONOBRAND"),
    }
    env_style, default_sign = mapping.get(scene_type, ("museum_cream", "KRONOBRAND"))
    return _draw_era_environment(width, height, env_style, plate_text or default_sign)


def _draw_hook_banner(canvas: Image.Image, headline: str, progress: float, is_short: bool = True) -> None:
    """
    High-retention 0–2.5s visual hook banner to boost 'Viewed vs Swiped' from 58% -> 72%+:
    bold 2-3 word headline at top of Safe Zone with slight pop-in scale.
    """
    if not headline or progress > 0.85:
        return
    draw = ImageDraw.Draw(canvas)
    font = load_font("display", 74 if is_short else 72)
    text = headline.upper().strip()
    tb = draw.textbbox((0, 0), text, font=font)
    tw = tb[2] - tb[0]
    cx = (SAFE_X_MIN + SAFE_X_MAX) // 2 if is_short else canvas.width // 2
    x = max(SAFE_X_MIN + 12, cx - tw // 2) if is_short else (cx - tw // 2)
    y = 335 if is_short else 145
    draw.text((x + 4, y + 6), text, font=font, fill=(8, 12, 20, 190), stroke_width=10, stroke_fill=(8, 12, 20, 190))
    draw.text((x, y), text, font=font, fill=(*AMBER_BRIGHT, 255), stroke_width=10, stroke_fill=(12, 16, 24, 255))


def _draw_subscribe_cta_pill(canvas: Image.Image, is_short: bool = True) -> None:
    """Subtle high-converting Subscribe + Comment Debate CTA pill on the final closing beat."""
    draw = ImageDraw.Draw(canvas)
    txt = "SUSCRÍBETE · ¿QUÉ MARCA SIGUE?"
    font = load_font("display", 32 if is_short else 34)
    tb = draw.textbbox((0, 0), txt, font=font)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    cx = (SAFE_X_MIN + SAFE_X_MAX) // 2 if is_short else canvas.width // 2
    x0, y0 = cx - tw // 2 - 26, (345 if is_short else 155)
    x1, y1 = cx + tw // 2 + 26, y0 + th + 24
    draw.rounded_rectangle([x0 + 4, y0 + 6, x1 + 4, y1 + 6], radius=14, fill=(8, 12, 20, 140))
    draw.rounded_rectangle([x0, y0, x1, y1], radius=14, fill=(214, 48, 49, 245), outline=(*AMBER_BRIGHT, 255), width=4)
    draw.text((x0 + 26, y0 + 10), txt, font=font, fill=(*WHITE, 255))


def _apply_ken_burns(img: Image.Image, progress: float, zoom_range: float = 0.04, hook_punch: bool = False) -> Image.Image:
    w, h = img.size
    if hook_punch:
        # Fast scroll-stopping punch-in zoom on first beat (1.12x -> 1.00x in first 45% of beat)
        t = min(1.0, progress / 0.45)
        zoom = 1.12 - 0.12 * t
    else:
        zoom = 1.0 + zoom_range * math.sin(progress * math.pi)
    if zoom <= 1.001:
        return img
    nw, nh = int(round(w * zoom)), int(round(h * zoom))
    scaled = img.resize((nw, nh), Image.Resampling.BILINEAR)
    return scaled.crop(((nw - w) // 2, (nh - h) // 2, (nw - w) // 2 + w, (nh - h) // 2 + h))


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
    Composes a bespoke historical 2.5D frame using ONLY the active brand's era environment,
    anchor prop, and 100% Alter Ego Stickman 2.5D (ZERO Avatar 3D inside videos).
    """
    w, h = backdrop.size
    is_short = h > w
    scene_type = beat.get("scene_type", "museum_prop_showcase")
    anchor_prop = script.get("anchor_prop", "generic")

    frame = backdrop.copy()
    floor_y = int(h * 0.72) if is_short else int(h * 0.80)
    bob = int(round(math.sin(global_progress * math.tau * 5.0) * 5))

    # --- LAMBORGHINI 1963 · ITALIA BESPOKE SCENES ---
    if scene_type == "italian_courtyard_ferrari":
        _draw_ferrari_red_car_1963(frame, 660 if is_short else 1280, floor_y - 45)
        narr_h = int(h * 0.52) if is_short else int(h * 0.68)
        sprite = narrator_engine.get_pose(beat.get("pose", "frontal"), narr_h)
        nx = 105 if is_short else 240
        ny = floor_y - narr_h + 120
        _draw_ground_shadow(frame, nx + sprite.width // 2, ny + narr_h - 14, int(sprite.width * 0.42), 26)
        frame.alpha_composite(sprite, (nx, ny))

    elif scene_type == "italian_garage_clutch":
        narr_h = int(h * 0.52) if is_short else int(h * 0.68)
        sprite = narrator_engine.get_pose(beat.get("pose", "tres_cuartos"), narr_h)
        frame.alpha_composite(sprite, (95 if is_short else 220, floor_y - int(narr_h * 0.78) + bob))
        _draw_wooden_bench(frame, int(h * 0.60), wood_top=(118, 92, 66), wood_front=(76, 58, 42))
        _draw_clutch_gear_prop(frame, 620 if is_short else 1220, int(h * 0.54), 165 if is_short else 185, broken=True, rot=beat_progress * 0.5)

    elif scene_type == "maranello_confrontation":
        narr_h = int(h * 0.54) if is_short else int(h * 0.70)
        sprite = narrator_engine.get_pose("espalda", narr_h)
        frame.alpha_composite(sprite, (105 if is_short else 220, floor_y - int(narr_h * 0.76)))
        _draw_desk_dossier(frame, int(h * 0.60), "SOLO TRACTORES", FERRARI_RED)

    elif scene_type == "v12_blueprint_design":
        _draw_v12_engine_prop(frame, 620 if is_short else 1180, int(h * 0.36), 560 if is_short else 760, 290, beat_progress)
        narr_h = int(h * 0.48) if is_short else int(h * 0.64)
        sprite = narrator_engine.get_pose("revelacion", narr_h)
        nx = 95 if is_short else 240
        ny = floor_y - narr_h + 130
        _draw_ground_shadow(frame, nx + sprite.width // 2, ny + narr_h - 14, int(sprite.width * 0.42), 26)
        frame.alpha_composite(sprite, (nx, ny))

    elif scene_type == "lamborghini_showroom_modern":
        _draw_lamborghini_supercar_showroom(frame, 600 if is_short else 1220, floor_y - 35, beat_progress)
        narr_h = int(h * 0.50) if is_short else int(h * 0.66)
        sprite = narrator_engine.get_pose(beat.get("pose", "revelacion"), narr_h)
        nx = 95 if is_short else 220
        ny = floor_y - narr_h + 125
        _draw_ground_shadow(frame, nx + sprite.width // 2, ny + narr_h - 14, int(sprite.width * 0.42), 26)
        frame.alpha_composite(sprite, (nx, ny))

    # --- HYUNDAI 1973 · SEÚL / LONDRES BESPOKE SCENES ---
    elif scene_type == "bank_desk_intro":
        narr_h = int(h * 0.54) if is_short else int(h * 0.70)
        sprite = narrator_engine.get_pose("frontal", narr_h)
        frame.alpha_composite(sprite, (105 if is_short else 240, floor_y - int(narr_h * 0.76) + bob))
        _draw_desk_dossier(frame, int(h * 0.61), "LONDRES", AMBER)
        _draw_banknote_500_won(frame, 265 if is_short else 660, int(h * 0.65), 340, 175, tilt_px=bob // 2)

    elif scene_type in ("banknote_closeup_desk", "banknote_500_table"):
        _draw_desk_dossier(frame, int(h * 0.56), "500 WON", AMBER)
        tilt = int(round(math.sin(beat_progress * math.tau) * 6))
        _draw_banknote_500_won(frame, w // 2 - 40 if is_short else w // 2, int(h * 0.46), 740 if is_short else 800, 380, tilt_px=tilt)

    elif scene_type == "empty_coast":
        narr_h = int(h * 0.52) if is_short else int(h * 0.68)
        sprite = narrator_engine.get_pose("tres_cuartos", narr_h)
        nx, ny = 120 if is_short else 260, floor_y - narr_h + 120
        _draw_ground_shadow(frame, nx + sprite.width // 2, ny + narr_h - 14, int(sprite.width * 0.42), 26)
        frame.alpha_composite(sprite, (nx, ny))

    elif scene_type == "bank_rejected":
        narr_h = int(h * 0.54) if is_short else int(h * 0.70)
        sprite = narrator_engine.get_pose("espalda", narr_h)
        frame.alpha_composite(sprite, (100 if is_short else 220, floor_y - int(narr_h * 0.76)))
        _draw_desk_dossier(frame, int(h * 0.60), "RECHAZADO", CRIMSON)

    elif scene_type in ("turtle_ship_museum", "museum_prop_showcase"):
        narr_h = int(h * 0.52) if is_short else int(h * 0.68)
        sprite = narrator_engine.get_pose("revelacion", narr_h)
        nx, ny = 120 if is_short else 260, floor_y - narr_h + 110
        _draw_ground_shadow(frame, nx + sprite.width // 2, ny + narr_h - 14, int(sprite.width * 0.42), 26)
        frame.alpha_composite(sprite, (nx, ny))
        _draw_glass_pedestal_prop(frame, 680 if is_short else 1280, floor_y + 100, anchor_prop, beat_progress)

    elif scene_type == "kitchen_waffle_1971":
        narr_h = int(h * 0.54) if is_short else int(h * 0.70)
        sprite = narrator_engine.get_pose(beat.get("pose", "frontal"), narr_h)
        frame.alpha_composite(sprite, (95 if is_short else 220, floor_y - int(narr_h * 0.76) + bob))
        _draw_wooden_bench(frame, int(h * 0.61), wood_top=(216, 186, 140), wood_front=(164, 134, 96))
        _draw_waffle_iron_prop(frame, 640 if is_short else 1240, int(h * 0.55), 270, ruined=False)

    elif scene_type == "oregon_track_1971":
        _draw_waffle_sole_shoe(frame, 660 if is_short else 1260, floor_y - 90, scale=0.82)
        narr_h = int(h * 0.52) if is_short else int(h * 0.68)
        sprite = narrator_engine.get_pose("tres_cuartos", narr_h)
        nx, ny = 105 if is_short else 240, floor_y - narr_h + 120
        _draw_ground_shadow(frame, nx + sprite.width // 2, ny + narr_h - 14, int(sprite.width * 0.42), 26)
        frame.alpha_composite(sprite, (nx, ny))

    elif scene_type == "kitchen_waffle_ruined_1971":
        narr_h = int(h * 0.52) if is_short else int(h * 0.68)
        sprite = narrator_engine.get_pose("espalda", narr_h)
        frame.alpha_composite(sprite, (95 if is_short else 220, floor_y - int(narr_h * 0.76)))
        _draw_wooden_bench(frame, int(h * 0.60), wood_top=(216, 186, 140), wood_front=(164, 134, 96))
        _draw_waffle_iron_prop(frame, 620 if is_short else 1220, int(h * 0.53), 310, ruined=True)

    elif scene_type == "waffle_sole_blueprint_1971":
        _draw_waffle_sole_shoe(frame, 635 if is_short else 1220, int(h * 0.45), scale=1.02)
        narr_h = int(h * 0.50) if is_short else int(h * 0.66)
        sprite = narrator_engine.get_pose("revelacion", narr_h)
        nx, ny = 95 if is_short else 220, floor_y - narr_h + 125
        _draw_ground_shadow(frame, nx + sprite.width // 2, ny + narr_h - 14, int(sprite.width * 0.42), 26)
        frame.alpha_composite(sprite, (nx, ny))

    elif scene_type == "nike_stadium_modern":
        _draw_waffle_sole_shoe(frame, 645 if is_short else 1260, floor_y - 105, scale=0.95)
        narr_h = int(h * 0.50) if is_short else int(h * 0.66)
        sprite = narrator_engine.get_pose(beat.get("pose", "revelacion"), narr_h)
        nx, ny = 95 if is_short else 220, floor_y - narr_h + 125
        _draw_ground_shadow(frame, nx + sprite.width // 2, ny + narr_h - 14, int(sprite.width * 0.42), 26)
        frame.alpha_composite(sprite, (nx, ny))

    elif scene_type == "crisis_office":
        narr_h = int(h * 0.54) if is_short else int(h * 0.70)
        sprite = narrator_engine.get_pose("espalda", narr_h)
        frame.alpha_composite(sprite, (100 if is_short else 220, floor_y - int(narr_h * 0.76)))
        _draw_desk_dossier(frame, int(h * 0.60), "OBSTÁCULO", CRIMSON)

    elif scene_type == "kyoto_hanafuda_1889":
        narr_h = int(h * 0.52) if is_short else int(h * 0.68)
        sprite = narrator_engine.get_pose(beat.get("pose", "frontal"), narr_h)
        nx, ny = 105 if is_short else 240, floor_y - narr_h + 115
        _draw_ground_shadow(frame, nx + sprite.width // 2, ny + narr_h - 14, int(sprite.width * 0.42), 26)
        frame.alpha_composite(sprite, (nx, ny))
        _draw_hanafuda_card_prop(frame, 660 if is_short else 1260, int(h * 0.52), 210, 300)

    elif scene_type in ("garage_workbench", "garage_prop_closeup"):
        narr_h = int(h * 0.54) if is_short else int(h * 0.70)
        sprite = narrator_engine.get_pose(beat.get("pose", "frontal"), narr_h)
        frame.alpha_composite(sprite, (105 if is_short else 240, floor_y - int(narr_h * 0.76) + bob))
        _draw_desk_dossier(frame, int(h * 0.61), script.get("anchor_prop_label", script["brand"])[:16], AMBER)

    elif scene_type in ("shipyard_approved", "shipyard_loop"):
        _draw_supertanker_in_drydock(frame, int(h * 0.64), beat_progress)
        if scene_type == "shipyard_approved":
            draw = ImageDraw.Draw(frame)
            draw.rounded_rectangle([500 if is_short else 1280, 355, 890 if is_short else 1720, 425], radius=10, fill=(20, 62, 48, 235), outline=AMBER, width=4)
            draw.text((525 if is_short else 1310, 372), "CRÉDITO APROBADO", font=load_font("display", 32), fill=(*AMBER_BRIGHT, 255))
        narr_h = int(h * 0.50) if is_short else int(h * 0.66)
        sprite = narrator_engine.get_pose(beat.get("pose", "revelacion"), narr_h)
        nx, ny = 120 if is_short else 220, floor_y - narr_h + 125
        _draw_ground_shadow(frame, nx + sprite.width // 2, ny + narr_h - 14, int(sprite.width * 0.42), 26)
        frame.alpha_composite(sprite, (nx, ny))

    else:
        # empire_showcase / empire_loop — modern golden gallery showcasing the brand's current global icon status
        draw = ImageDraw.Draw(frame)
        badge_lbl = f"{script.get('brand', '').upper()} · HOY"[:18]
        draw.rounded_rectangle([460 if is_short else 1240, 355, 890 if is_short else 1720, 425], radius=10, fill=(24, 28, 38, 235), outline=GOLD, width=4)
        draw.text((488 if is_short else 1270, 372), badge_lbl, font=load_font("display", 32), fill=(*GOLD, 255))
        _draw_glass_pedestal_prop(frame, 680 if is_short else 1280, floor_y + 100, anchor_prop, beat_progress)
        narr_h = int(h * 0.50) if is_short else int(h * 0.66)
        sprite = narrator_engine.get_pose(beat.get("pose", "revelacion"), narr_h)
        nx, ny = 110 if is_short else 220, floor_y - narr_h + 125
        _draw_ground_shadow(frame, nx + sprite.width // 2, ny + narr_h - 14, int(sprite.width * 0.42), 26)
        frame.alpha_composite(sprite, (nx, ny))

    is_first_beat = beat.get("id", "").startswith("01_")
    is_last_beat = (beat.get("id") == script["beats"][-1].get("id")) if script.get("beats") else False
    frame = _apply_ken_burns(frame, beat_progress, zoom_range=0.04, hook_punch=is_first_beat)

    if is_first_beat:
        _draw_hook_banner(frame, script.get("thumbnail_headline", ""), beat_progress, is_short)
    elif is_last_beat:
        _draw_subscribe_cta_pill(frame, is_short)

    if global_progress <= 0.985:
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
    is_short = mode == "short"
    w, h = (1080, 1920) if is_short else (1280, 720)
    first_scene = script["beats"][0].get("scene_type", "museum_prop_showcase") if script.get("beats") else "museum_prop_showcase"
    canvas = create_themed_backdrop(w, h, script.get("visual_theme", ""), first_scene, plate_text=script.get("era_label", ""))
    draw = ImageDraw.Draw(canvas)

    if is_short:
        _draw_glass_pedestal_prop(canvas, 660, 1340, script.get("anchor_prop", "generic"), 0.25)
        sprite = narrator_engine.get_pose("revelacion", 920)
        _draw_ground_shadow(canvas, 250, 1350, 120, 26)
        canvas.alpha_composite(sprite, (90, 445))
        draw.text((90, 1380), script["brand"].upper(), font=load_font("display", 92), fill=(*AMBER_BRIGHT, 255), stroke_width=10, stroke_fill=(12, 16, 24, 255))
    else:
        badge = narrator_engine.get_avatar_badge(diameter=360)
        canvas.alpha_composite(badge, (60, 180))
        _draw_glass_pedestal_prop(canvas, 960, 680, script.get("anchor_prop", "generic"), 0.25)
        draw.text((480, 95), script["brand"].upper(), font=load_font("display", 104), fill=(*AMBER_BRIGHT, 255), stroke_width=10, stroke_fill=(12, 16, 24, 255))
        draw.text((480, 215), script.get("thumbnail_headline", "EL ORIGEN"), font=load_font("display", 68), fill=(*WHITE, 255), stroke_width=8, stroke_fill=(12, 16, 24, 255))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(output_path, "JPEG", quality=92)
    return output_path
