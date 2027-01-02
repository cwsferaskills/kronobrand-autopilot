#!/usr/bin/env python3
"""
visual_3d_cutaway.py — Motor Cinematográfico Estudio Stickman 2.5D con Ambientación Histórica 100% Única.
Directriz Constitucional Obligatoria de Proyecto KronoBrand:
- PROHIBIDO usar escenas genéricas o reutilizar la misma matriz visual entre marcas/episodios.
- Cada marca y episodio se ambienta en su época, país, paleta cromática, tipografía y props 2.5D reales:
  * Adidas vs Puma (1948 · Herzogenaurach, Alemania): taller lavandería Dassler, río Aurach pueblo dividido,
    sala de disputa 1948, estadio Berna 1954 con tacos atornillados, arena mundial dual.
  * Lamborghini (1963 · Italia), Hyundai (1973 · Seúl/Londres), Nike (1971 · Oregón),
    Nintendo (1889 · Kioto), IKEA (1956 · Suecia), Mercedes-Benz (1959 · Sindelfingen),
    Audi (1909 · Zwickau), Zara (1975 · La Coruña), Caterpillar (1904 · Stockton),
    Boeing (1916 · Seattle), LEGO (1932 · Billund), Netflix (1997 · California),
    Coca-Cola (1886 · Atlanta), Red Bull (1984 · Bangkok/Austria),
    + motor paramétrico `era_*` para marcas dinámicas futuras generadas por Gemini.
- El gráfico/píldora de Suscripción JAMÁS se superpone sobre rótulos, props, personaje ni subtítulos
  (banda dedicada verificada por QA geométrico).
- 100% Alter Ego Stickman 2.5D dentro de Shorts/Videos/Documentales (Avatar 3D solo en miniaturas 16:9).
"""

from __future__ import annotations

import hashlib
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

FORBIDDEN_GENERIC_SCENES = {
    "garage_workbench",
    "garage_prop_closeup",
    "crisis_office",
    "museum_prop_showcase",
    "empire_showcase",
    "empire_loop",
}

# Per-brand typography & accent identity (adapts colors + font role per story/era)
BRAND_TYPOGRAPHY_AND_ACCENTS: Dict[str, Dict[str, Any]] = {
    "Hyundai": {"accent": (245, 158, 11), "secondary": (6, 182, 212), "caption_hl": (251, 191, 36), "header_role": "display", "plate_role": "mono"},
    "Lamborghini": {"accent": (234, 179, 8), "secondary": (186, 28, 28), "caption_hl": (251, 191, 36), "header_role": "display", "plate_role": "mono"},
    "Nike": {"accent": (249, 115, 22), "secondary": (28, 92, 168), "caption_hl": (251, 146, 60), "header_role": "display", "plate_role": "mono"},
    "Adidas vs Puma": {"accent": (37, 99, 235), "secondary": (220, 38, 38), "caption_hl": (250, 204, 21), "header_role": "display", "plate_role": "mono"},
    "Nintendo": {"accent": (220, 38, 38), "secondary": (245, 158, 11), "caption_hl": (252, 165, 165), "header_role": "display", "plate_role": "mono"},
    "IKEA": {"accent": (0, 88, 163), "secondary": (255, 219, 0), "caption_hl": (255, 219, 0), "header_role": "body", "plate_role": "mono"},
    "Mercedes-Benz": {"accent": (148, 163, 184), "secondary": (56, 189, 248), "caption_hl": (186, 230, 253), "header_role": "display", "plate_role": "mono"},
    "Audi": {"accent": (203, 213, 225), "secondary": (185, 28, 28), "caption_hl": (248, 250, 252), "header_role": "display", "plate_role": "mono"},
    "Zara": {"accent": (226, 214, 194), "secondary": (180, 130, 70), "caption_hl": (245, 222, 179), "header_role": "body", "plate_role": "mono"},
    "Caterpillar": {"accent": (250, 204, 21), "secondary": (120, 82, 42), "caption_hl": (250, 204, 21), "header_role": "display", "plate_role": "mono"},
    "Boeing": {"accent": (37, 99, 235), "secondary": (185, 28, 28), "caption_hl": (147, 197, 253), "header_role": "display", "plate_role": "mono"},
    "LEGO": {"accent": (239, 68, 68), "secondary": (250, 204, 21), "caption_hl": (253, 224, 71), "header_role": "display", "plate_role": "mono"},
    "Netflix": {"accent": (229, 9, 20), "secondary": (245, 158, 11), "caption_hl": (248, 113, 113), "header_role": "display", "plate_role": "mono"},
    "Coca-Cola": {"accent": (214, 40, 40), "secondary": (244, 235, 216), "caption_hl": (252, 211, 77), "header_role": "display", "plate_role": "mono"},
    "Red Bull": {"accent": (29, 78, 216), "secondary": (239, 68, 68), "caption_hl": (251, 191, 36), "header_role": "display", "plate_role": "mono"},
}


def get_brand_style(script: Dict[str, Any]) -> Dict[str, Any]:
    brand = script.get("brand", "KronoBrand")
    if brand in BRAND_TYPOGRAPHY_AND_ACCENTS:
        return BRAND_TYPOGRAPHY_AND_ACCENTS[brand]
    spec = script.get("era_visual_spec") or {}
    if isinstance(spec, dict) and spec.get("accent_rgb"):
        ac = tuple(spec["accent_rgb"][:3])
        sec = tuple(spec.get("secondary_rgb", [245, 158, 11])[:3])
        return {"accent": ac, "secondary": sec, "caption_hl": AMBER_BRIGHT, "header_role": "display", "plate_role": "mono"}
    # Deterministic unique palette for any future dynamic brand
    h = int(hashlib.md5(brand.encode("utf-8")).hexdigest()[:6], 16)
    palettes = [
        ((234, 88, 12), (30, 64, 175)),
        ((16, 185, 129), (245, 158, 11)),
        ((139, 92, 246), (236, 72, 153)),
        ((217, 119, 6), (20, 83, 45)),
        ((225, 29, 72), (15, 118, 110)),
    ]
    ac, sec = palettes[h % len(palettes)]
    return {"accent": ac, "secondary": sec, "caption_hl": AMBER_BRIGHT, "header_role": "display", "plate_role": "mono"}


def compute_hud_boxes(width: int, height: int, is_last_beat: bool = False) -> Dict[str, Tuple[int, int, int, int]]:
    """
    Canonical non-overlapping HUD layout contract (used by both renderer and QA geometric gate).
    Guarantees 0% overlap between wall sign, hook banner, stage/props, viral captions, and Subscribe CTA.
    """
    is_short = height > width
    if is_short:
        cx = (SAFE_X_MIN + SAFE_X_MAX) // 2
        wall_sign = (SAFE_X_MIN + 20, 224, SAFE_X_MAX - 20, 292)
        hook_banner = (SAFE_X_MIN + 12, 304, SAFE_X_MAX - 12, 386)
        stage_zone = (SAFE_X_MIN, 400, SAFE_X_MAX, 1210)
        if is_last_beat:
            # Shift captions cleanly up by 45px on final beat so Subscribe CTA has its own dedicated band
            captions_zone = (SAFE_X_MIN + 12, 1220, SAFE_X_MAX - 12, 1394)
            cta_pill = (cx - 340, 1410, cx + 340, 1474)
        else:
            captions_zone = (SAFE_X_MIN + 12, 1272, SAFE_X_MAX - 12, 1456)
            cta_pill = (0, 0, 0, 0)
    else:
        # 16:9 Horizontal (1920x1080): wall sign top-left, Subscribe CTA dedicated top-right, zero collisions
        wall_sign = (64, 34, 820, 100)
        hook_banner = (460, 118, 1460, 194)
        stage_zone = (80, 210, 1840, 860)
        captions_zone = (140, 882, 1780, 1020)
        cta_pill = (1260, 34, 1856, 100) if is_last_beat else (0, 0, 0, 0)
    return {
        "wall_sign": wall_sign,
        "hook_banner": hook_banner,
        "stage_zone": stage_zone,
        "captions_zone": captions_zone,
        "cta_pill": cta_pill,
    }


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
    border = int(min(w, h) * 0.12)
    vd.rectangle([0, 0, w, border], fill=(14, 18, 28, vignette_alpha))
    vd.rectangle([0, h - border, w, h], fill=(14, 18, 28, int(vignette_alpha * 1.1)))
    vd.rectangle([0, 0, int(border * 0.55), h], fill=(14, 18, 28, int(vignette_alpha * 0.75)))
    vd.rectangle([w - int(border * 0.55), 0, w, h], fill=(14, 18, 28, int(vignette_alpha * 0.75)))
    vig = vig.filter(ImageFilter.GaussianBlur(radius=55))
    return Image.alpha_composite(out, vig)


def _draw_wall_sign(
    canvas: Image.Image,
    text: str,
    border_color: Tuple[int, int, int],
    light_room: bool = True,
) -> None:
    """Places the era plate strictly inside the canonical non-overlapping wall_sign HUD box."""
    w, h = canvas.size
    boxes = compute_hud_boxes(w, h, is_last_beat=False)
    bx0, by0, bx1, by1 = boxes["wall_sign"]
    draw = ImageDraw.Draw(canvas)
    font = load_font("mono", 28 if h > w else 26)
    label = text.upper()[:34]
    tb = draw.textbbox((0, 0), label, font=font)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    pad_x = 28
    pw = min(bx1 - bx0, tw + pad_x * 2)
    ph = by1 - by0
    if h > w:
        x0 = (bx0 + bx1 - pw) // 2
    else:
        x0 = bx0
    y0 = by0
    x1, y1 = x0 + pw, y0 + ph
    draw.rounded_rectangle([x0 + 5, y0 + 7, x1 + 5, y1 + 7], radius=10, fill=(20, 24, 32, 65))
    fill_c = (238, 232, 220, 245) if light_room else (18, 24, 38, 240)
    txt_c = (26, 30, 38, 255) if light_room else (246, 242, 232, 255)
    draw.rounded_rectangle([x0, y0, x1, y1], radius=10, fill=fill_c, outline=(*border_color, 255), width=4)
    draw.text((x0 + (pw - tw) // 2, y0 + (ph - th) // 2 - 2), label, font=font, fill=txt_c)


def _draw_ground_shadow(canvas: Image.Image, cx: int, cy: int, rx: int, ry: int, alpha: int = 95) -> None:
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(12, 16, 24, alpha))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=14))
    canvas.alpha_composite(sh)


# ==============================================================================
# ESCENARIOS HISTÓRICOS 100% ÚNICOS POR MARCA Y ÉPOCA (CERO ESCENAS GENÉRICAS)
# ==============================================================================

def _fill_grad_v(draw: ImageDraw.ImageDraw, w: int, y0: int, y1: int, c1: Tuple[int, int, int], c2: Tuple[int, int, int]) -> None:
    span = max(1, y1 - y0)
    for y in range(y0, y1):
        draw.line([(0, y), (w, y)], fill=_lerp(c1, c2, (y - y0) / float(span)))


def _draw_perspective_floor(draw: ImageDraw.ImageDraw, w: int, h: int, horizon_y: int, line_col: Tuple[int, int, int], step: int = 110) -> None:
    for i in range(-6, 7):
        draw.line([(w // 2 + i * step, horizon_y), (w // 2 + i * (step * 3), h)], fill=line_col, width=2)


@lru_cache(maxsize=64)
def _draw_era_environment(width: int, height: int, env_style: str, wall_sign_text: str) -> Image.Image:
    img = Image.new("RGB", (width, height), (30, 36, 48))
    draw = ImageDraw.Draw(img)
    horizon_y = int(height * 0.56)

    # ---------------- ADIDAS VS PUMA (1948 · HERZOGENAURACH, ALEMANIA) ----------------
    if env_style == "bavaria_laundry_1948":
        # 1948 Bavarian stone & timber cobbler laundry workshop (Dassler mother's washroom)
        _fill_grad_v(draw, width, 0, horizon_y, (186, 174, 152), (156, 144, 124))
        # Dark Bavarian half-timber (Fachwerk) diagonal wood beams
        beam = (76, 52, 34)
        for bx in range(60, width, 260):
            draw.line([(bx, 0), (bx, horizon_y)], fill=beam, width=14)
            draw.line([(bx, 180), (bx + 150, horizon_y)], fill=beam, width=10)
        draw.line([(0, int(horizon_y * 0.48)), (width, int(horizon_y * 0.48))], fill=beam, width=12)
        # Arched cellar window on right with warm daylight
        draw.rectangle([width - 370, int(horizon_y * 0.22), width - 110, int(horizon_y * 0.68)], fill=(214, 224, 232), outline=beam, width=10)
        draw.line([(width - 240, int(horizon_y * 0.22)), (width - 240, int(horizon_y * 0.68))], fill=beam, width=6)
        # Worn Bavarian flagstone floor
        _fill_grad_v(draw, width, horizon_y, height, (124, 118, 110), (78, 74, 68))
        draw.line([(0, horizon_y), (width, horizon_y)], fill=INK, width=5)
        _draw_perspective_floor(draw, width, height, horizon_y, (96, 90, 82))
        rgba = _apply_spotlight_and_vignette(img, (width // 2, 420), 460, (255, 234, 192), 90, 95)
        _draw_wall_sign(rgba, wall_sign_text, (37, 99, 235), light_room=True)
        return rgba

    elif env_style == "aurach_river_1948":
        # Herzogenaurach town literally split in two by the Aurach River (blue left vs crimson right)
        sky_y = int(height * 0.40)
        _fill_grad_v(draw, width, 0, sky_y, (68, 102, 146), (186, 198, 212))
        # Left bank (Adidas cobalt-blue Bavarian gable houses)
        draw.rectangle([0, sky_y - 40, width // 2 - 45, horizon_y], fill=(208, 218, 230))
        draw.polygon([(0, sky_y - 40), (width // 4, sky_y - 165), (width // 2 - 45, sky_y - 40)], fill=(30, 64, 148))
        # Right bank (Puma crimson-red Bavarian gable houses)
        draw.rectangle([width // 2 + 45, sky_y - 40, width, horizon_y], fill=(232, 212, 208))
        draw.polygon([(width // 2 + 45, sky_y - 40), (int(width * 0.75), sky_y - 165), (width, sky_y - 40)], fill=(185, 28, 28))
        # Aurach River cutting dramatically down the center foreground!
        _fill_grad_v(draw, width, horizon_y, height, (132, 136, 142), (76, 80, 88))
        river = [
            (width // 2 - 42, horizon_y),
            (width // 2 + 42, horizon_y),
            (width // 2 + 230, height),
            (width // 2 - 230, height),
        ]
        draw.polygon(river, fill=(36, 98, 146), outline=INK, width=5)
        draw.line([(width // 2, horizon_y), (width // 2, height)], fill=(147, 197, 253), width=3)
        rgba = _apply_spotlight_and_vignette(img, (width // 2, sky_y), 480, (236, 244, 255), 85, 95)
        _draw_wall_sign(rgba, wall_sign_text, (220, 38, 38), light_room=True)
        return rgba

    elif env_style == "brother_feud_hall_1948":
        # 1948 Post-war German dark oak council hall (the brothers' bitter separation)
        _fill_grad_v(draw, width, 0, horizon_y, (44, 34, 32), (74, 52, 46))
        # Split crimson & cobalt heraldic vertical banners on back wall
        draw.rectangle([int(width * 0.14), 160, int(width * 0.30), horizon_y - 35], fill=(30, 64, 148), outline=AMBER, width=4)
        draw.rectangle([int(width * 0.70), 160, int(width * 0.86), horizon_y - 35], fill=(185, 28, 28), outline=AMBER, width=4)
        _fill_grad_v(draw, width, horizon_y, height, (86, 64, 48), (48, 34, 26))
        draw.line([(0, horizon_y), (width, horizon_y)], fill=AMBER, width=5)
        rgba = _apply_spotlight_and_vignette(img, (width // 2, 460), 460, (255, 212, 170), 85, 115)
        _draw_wall_sign(rgba, wall_sign_text, (220, 38, 38), light_room=False)
        return rgba

    elif env_style == "bern_stadium_1954":
        # 1954 Bern Wankdorf rainy football stadium (Miracle of Bern screw-in cleats)
        sky_y = int(height * 0.44)
        _fill_grad_v(draw, width, 0, sky_y, (52, 66, 84), (118, 134, 148))
        # Stadium stands & rain streaks
        draw.rectangle([0, sky_y, width, horizon_y], fill=(42, 54, 66))
        for rx in range(40, width, 68):
            draw.line([(rx, 90), (rx - 32, sky_y + 30)], fill=(180, 198, 214), width=2)
        # Muddy emerald football pitch with white chalk lines
        _fill_grad_v(draw, width, horizon_y, height, (44, 112, 62), (28, 74, 42))
        draw.line([(0, horizon_y), (width, horizon_y)], fill=WHITE, width=6)
        _draw_perspective_floor(draw, width, height, horizon_y, (218, 232, 220), step=140)
        rgba = _apply_spotlight_and_vignette(img, (width // 2, sky_y + 40), 480, (218, 238, 226), 90, 95)
        _draw_wall_sign(rgba, wall_sign_text, (37, 99, 235), light_room=False)
        return rgba

    elif env_style == "adidas_puma_arena_modern":
        # Modern split-spotlight world sports arena (Cobalt Adidas vs Crimson Puma)
        _fill_grad_v(draw, width, 0, horizon_y, (14, 20, 36), (28, 36, 56))
        # Left cobalt light beam & right crimson light beam
        draw.polygon([(0, 0), (width // 2, 0), (width // 2 - 40, horizon_y), (0, horizon_y)], fill=(22, 46, 98))
        draw.polygon([(width // 2, 0), (width, 0), (width, horizon_y), (width // 2 + 40, horizon_y)], fill=(96, 22, 32))
        draw.line([(width // 2, 0), (width // 2, height)], fill=AMBER_BRIGHT, width=6)
        _fill_grad_v(draw, width, horizon_y, height, (34, 42, 58), (16, 20, 30))
        draw.line([(0, horizon_y), (width, horizon_y)], fill=AMBER_BRIGHT, width=5)
        rgba = _apply_spotlight_and_vignette(img, (width // 2, 420), 500, (255, 236, 190), 95, 110)
        _draw_wall_sign(rgba, wall_sign_text, AMBER_BRIGHT, light_room=False)
        return rgba

    # ---------------- LAMBORGHINI (1963 · SANT'AGATA, ITALIA) ----------------
    elif env_style == "italian_courtyard_1963":
        sky_y = int(height * 0.34)
        _fill_grad_v(draw, width, 0, sky_y, (72, 134, 192), (218, 198, 164))
        _fill_grad_v(draw, width, sky_y, horizon_y, (216, 178, 128), (188, 146, 98))
        draw.rectangle([0, sky_y - 18, width, sky_y + 22], fill=(156, 62, 42))
        for rx in range(0, width, 44):
            draw.arc([rx, sky_y - 8, rx + 44, sky_y + 26], start=0, end=180, fill=(108, 38, 24), width=3)
        draw.chord([width - 420, sky_y + 70, width - 90, sky_y + 290], start=180, end=360, fill=(44, 38, 34), outline=(126, 92, 62), width=6)
        draw.rectangle([width - 420, sky_y + 180, width - 90, horizon_y], fill=(44, 38, 34), outline=(126, 92, 62), width=6)
        _fill_grad_v(draw, width, horizon_y, height, (182, 168, 148), (130, 118, 102))
        draw.line([(0, horizon_y), (width, horizon_y)], fill=(96, 82, 68), width=5)
        _draw_perspective_floor(draw, width, height, horizon_y, (138, 126, 110), step=95)
        rgba = _apply_spotlight_and_vignette(img, (int(width * 0.35), sky_y), 480, (255, 242, 200), 85, 85)
        _draw_wall_sign(rgba, wall_sign_text, FERRARI_RED, light_room=True)
        return rgba

    elif env_style == "italian_garage_1963":
        _fill_grad_v(draw, width, 0, horizon_y, (66, 74, 68), (94, 102, 92))
        draw.rectangle([0, int(horizon_y * 0.65), width, horizon_y], fill=(54, 60, 56))
        draw.line([(0, int(horizon_y * 0.65)), (width, int(horizon_y * 0.65))], fill=(180, 146, 74), width=4)
        draw.rectangle([width - 410, int(horizon_y * 0.35), width - 95, int(horizon_y * 0.60)], fill=(78, 56, 38), outline=INK, width=5)
        _fill_grad_v(draw, width, horizon_y, height, (124, 126, 122), (82, 86, 84))
        draw.line([(0, horizon_y), (width, horizon_y)], fill=INK, width=5)
        rgba = _apply_spotlight_and_vignette(img, (width // 2, 420), 460, (255, 236, 190), 95, 110)
        _draw_wall_sign(rgba, wall_sign_text, AMBER, light_room=False)
        return rgba

    elif env_style == "maranello_office_1963":
        _fill_grad_v(draw, width, 0, horizon_y, (216, 204, 186), (196, 182, 164))
        draw.rectangle([0, int(horizon_y * 0.56), width, int(horizon_y * 0.64)], fill=FERRARI_RED)
        _fill_grad_v(draw, width, horizon_y, height, (176, 166, 152), (124, 114, 102))
        draw.line([(0, horizon_y), (width, horizon_y)], fill=INK, width=5)
        _draw_perspective_floor(draw, width, height, horizon_y, (140, 130, 118))
        rgba = _apply_spotlight_and_vignette(img, (width // 2, 460), 440, (255, 238, 210), 85, 95)
        _draw_wall_sign(rgba, wall_sign_text, FERRARI_RED, light_room=True)
        return rgba

    elif env_style == "engineering_blueprint_1963":
        _fill_grad_v(draw, width, 0, horizon_y, (18, 48, 78), (24, 66, 104))
        for gx in range(0, width, 56):
            draw.line([(gx, 0), (gx, horizon_y)], fill=(38, 92, 134), width=1)
        for gy in range(0, horizon_y, 56):
            draw.line([(0, gy), (width, gy)], fill=(38, 92, 134), width=1)
        _fill_grad_v(draw, width, horizon_y, height, (30, 44, 62), (18, 26, 38))
        draw.line([(0, horizon_y), (width, horizon_y)], fill=CYAN, width=4)
        rgba = _apply_spotlight_and_vignette(img, (width // 2 + 60, 540), 460, (190, 244, 255), 85, 110)
        _draw_wall_sign(rgba, wall_sign_text, CYAN, light_room=False)
        return rgba

    elif env_style == "showroom_modern_gold":
        _fill_grad_v(draw, width, 0, horizon_y, (20, 22, 28), (38, 36, 34))
        draw.line([(120, 165), (width - 120, 165)], fill=GOLD, width=6)
        _fill_grad_v(draw, width, horizon_y, height, (48, 44, 38), (22, 24, 30))
        draw.line([(0, horizon_y), (width, horizon_y)], fill=GOLD, width=5)
        rgba = _apply_spotlight_and_vignette(img, (width // 2 + 80, horizon_y - 40), 500, (255, 224, 140), 105, 115)
        _draw_wall_sign(rgba, wall_sign_text, GOLD, light_room=False)
        return rgba

    # ---------------- NIKE (1971 · OREGÓN) ----------------
    elif env_style == "american_kitchen_1971":
        _fill_grad_v(draw, width, 0, horizon_y, (188, 214, 198), (218, 224, 206))
        for gy in range(280, horizon_y, 52):
            draw.line([(0, gy), (width, gy)], fill=(166, 188, 174), width=2)
        _fill_grad_v(draw, width, horizon_y, height, (216, 204, 184), (166, 154, 136))
        draw.line([(0, horizon_y), (width, horizon_y)], fill=INK, width=4)
        rgba = _apply_spotlight_and_vignette(img, (width // 2, 480), 460, (255, 248, 224), 85, 90)
        _draw_wall_sign(rgba, wall_sign_text, AMBER, light_room=True)
        return rgba

    elif env_style == "oregon_track_1971":
        sky_y = int(height * 0.44)
        _fill_grad_v(draw, width, 0, sky_y, (64, 128, 186), (176, 212, 232))
        for tx in range(30, width, 110):
            draw.polygon([(tx, sky_y - 120), (tx - 58, sky_y + 10), (tx + 58, sky_y + 10)], fill=(34, 72, 52))
        draw.rectangle([0, sky_y, width, horizon_y], fill=(92, 108, 122))
        _fill_grad_v(draw, width, horizon_y, height, (184, 68, 48), (132, 44, 32))
        draw.line([(0, horizon_y), (width, horizon_y)], fill=WHITE, width=6)
        _draw_perspective_floor(draw, width, height, horizon_y, (238, 234, 226), step=115)
        rgba = _apply_spotlight_and_vignette(img, (width // 2, sky_y - 20), 460, (255, 246, 220), 85, 85)
        _draw_wall_sign(rgba, wall_sign_text, (234, 88, 12), light_room=True)
        return rgba

    elif env_style == "nike_design_studio_1971":
        _fill_grad_v(draw, width, 0, horizon_y, (36, 42, 52), (56, 62, 74))
        for gx in range(0, width, 64):
            draw.line([(gx, 0), (gx, horizon_y)], fill=(74, 82, 94), width=1)
        draw.rectangle([0, int(horizon_y * 0.72), width, horizon_y], fill=(234, 88, 12))
        _fill_grad_v(draw, width, horizon_y, height, (64, 68, 76), (34, 38, 44))
        draw.line([(0, horizon_y), (width, horizon_y)], fill=AMBER_BRIGHT, width=5)
        rgba = _apply_spotlight_and_vignette(img, (width // 2 + 60, 500), 480, (255, 214, 150), 95, 100)
        _draw_wall_sign(rgba, wall_sign_text, (234, 88, 12), light_room=False)
        return rgba

    elif env_style == "nike_stadium_modern":
        sky_y = int(height * 0.48)
        _fill_grad_v(draw, width, 0, sky_y, (18, 28, 56), (48, 66, 112))
        for fx in (140, width - 140):
            draw.line([(fx, sky_y + 40), (fx, 210)], fill=(140, 154, 174), width=10)
            draw.rectangle([fx - 46, 175, fx + 46, 222], fill=(246, 248, 252), outline=INK, width=4)
        draw.rectangle([0, sky_y, width, horizon_y], fill=(28, 38, 64))
        _fill_grad_v(draw, width, horizon_y, height, (28, 92, 168), (18, 58, 114))
        draw.line([(0, horizon_y), (width, horizon_y)], fill=(249, 115, 22), width=7)
        _draw_perspective_floor(draw, width, height, horizon_y, (180, 216, 248), step=115)
        rgba = _apply_spotlight_and_vignette(img, (width // 2, 340), 520, (220, 238, 255), 100, 105)
        _draw_wall_sign(rgba, wall_sign_text, (249, 115, 22), light_room=False)
        return rgba

    # ---------------- HYUNDAI (1973 · SEÚL / LONDRES) ----------------
    elif env_style == "london_bank":
        _fill_grad_v(draw, width, 0, horizon_y, (42, 34, 30), (66, 52, 42))
        panel_top = int(horizon_y * 0.45)
        draw.rectangle([0, panel_top, width, horizon_y], fill=(74, 48, 34))
        for px in range(40, width, 220):
            draw.rectangle([px, panel_top + 24, px + 180, horizon_y - 24], outline=(104, 72, 48), width=3)
        _fill_grad_v(draw, width, horizon_y, height, (94, 66, 44), (54, 36, 24))
        draw.line([(0, horizon_y), (width, horizon_y)], fill=(34, 22, 14), width=5)
        rgba = _apply_spotlight_and_vignette(img, (width // 2, int(horizon_y * 0.7)), 460, (255, 222, 165), 85, 120)
        _draw_wall_sign(rgba, wall_sign_text, AMBER, light_room=False)
        return rgba

    elif env_style == "ulsan_coast":
        sea_y, shore_y = int(height * 0.48), int(height * 0.64)
        _fill_grad_v(draw, width, 0, sea_y, (38, 56, 86), (218, 152, 98))
        draw.polygon([(0, sea_y), (180, sea_y - 110), (420, sea_y - 50), (740, sea_y - 140), (width, sea_y - 60), (width, sea_y)], fill=(58, 66, 84))
        _fill_grad_v(draw, width, sea_y, shore_y, (42, 86, 118), (28, 62, 90))
        _fill_grad_v(draw, width, shore_y, height, (186, 164, 130), (132, 112, 84))
        draw.line([(0, shore_y), (width, shore_y)], fill=(230, 224, 210), width=6)
        rgba = _apply_spotlight_and_vignette(img, (int(width * 0.65), sea_y - 40), 420, (255, 206, 135), 95, 95)
        _draw_wall_sign(rgba, wall_sign_text, AMBER, light_room=False)
        return rgba

    elif env_style == "shipyard_dusk":
        sea_y, dock_y = int(height * 0.50), int(height * 0.64)
        _fill_grad_v(draw, width, 0, sea_y, (22, 34, 62), (176, 88, 56))
        _fill_grad_v(draw, width, sea_y, dock_y, (36, 56, 84), (20, 32, 52))
        for cx in (140, 620):
            draw.line([(cx, dock_y), (cx + 45, sea_y - 260)], fill=(24, 34, 52), width=16)
            draw.line([(cx + 180, dock_y), (cx + 135, sea_y - 260)], fill=(24, 34, 52), width=16)
            draw.rectangle([cx - 40, sea_y - 285, cx + 240, sea_y - 245], fill=AMBER, outline=INK, width=4)
        _fill_grad_v(draw, width, dock_y, height, (96, 102, 114), (56, 62, 72))
        draw.rectangle([0, dock_y, width, dock_y + 16], fill=AMBER)
        rgba = _apply_spotlight_and_vignette(img, (width // 2, sea_y - 60), 480, (255, 190, 110), 90, 115)
        _draw_wall_sign(rgba, wall_sign_text, AMBER, light_room=False)
        return rgba

    elif env_style == "seoul_turtle_museum":
        _fill_grad_v(draw, width, 0, horizon_y, (210, 204, 192), (228, 222, 210))
        _fill_grad_v(draw, width, horizon_y, height, (206, 198, 184), (172, 164, 150))
        draw.line([(0, horizon_y), (width, horizon_y)], fill=(70, 66, 60), width=4)
        _draw_perspective_floor(draw, width, height, horizon_y, (168, 160, 146))
        rgba = _apply_spotlight_and_vignette(img, (width // 2 + 120, horizon_y - 120), 420, (255, 250, 235), 95, 100)
        _draw_wall_sign(rgba, wall_sign_text, (46, 158, 134), light_room=True)
        return rgba

    # ---------------- NINTENDO (1889 · KIOTO) ----------------
    elif env_style in ("kyoto_shoji_1889", "kyoto_decline_1960s", "kyoto_toy_lab_1966", "nintendo_arcade_modern"):
        presets = {
            "kyoto_shoji_1889": ((224, 212, 188), (206, 190, 162), (176, 152, 110), (124, 102, 72), CRIMSON, True),
            "kyoto_decline_1960s": ((92, 98, 108), (122, 126, 134), (104, 102, 98), (64, 66, 72), (185, 28, 28), False),
            "kyoto_toy_lab_1966": ((236, 228, 208), (218, 210, 192), (164, 186, 178), (118, 142, 136), (220, 38, 38), True),
            "nintendo_arcade_modern": ((178, 20, 28), (116, 14, 22), (238, 240, 244), (196, 202, 212), WHITE, False),
        }
        w1, w2, f1, f2, ac, lr = presets[env_style]
        _fill_grad_v(draw, width, 0, horizon_y, w1, w2)
        if env_style == "kyoto_shoji_1889":
            for sx in range(80, width, 160):
                draw.line([(sx, 140), (sx, horizon_y)], fill=(104, 72, 46), width=6)
            for sy in range(220, horizon_y, 130):
                draw.line([(0, sy), (width, sy)], fill=(104, 72, 46), width=5)
        elif env_style == "nintendo_arcade_modern":
            for gx in range(60, width, 90):
                draw.rectangle([gx, 160, gx + 36, 196], fill=(250, 204, 21))
        _fill_grad_v(draw, width, horizon_y, height, f1, f2)
        draw.line([(0, horizon_y), (width, horizon_y)], fill=INK, width=5)
        rgba = _apply_spotlight_and_vignette(img, (width // 2, 440), 460, (255, 236, 205), 88, 95)
        _draw_wall_sign(rgba, wall_sign_text, ac, light_room=lr)
        return rgba

    # ---------------- IKEA (1956 · SUECIA) ----------------
    elif env_style in ("sweden_carpentry_1956", "sweden_car_trunk_1956", "sweden_postal_1956", "ikea_blueprint_1956", "ikea_warehouse_modern"):
        presets = {
            "sweden_carpentry_1956": ((234, 226, 210), (218, 206, 186), (196, 168, 128), (154, 128, 92), (0, 88, 163), True),
            "sweden_car_trunk_1956": ((142, 182, 214), (206, 220, 228), (154, 152, 146), (108, 108, 104), (0, 88, 163), True),
            "sweden_postal_1956": ((168, 142, 112), (138, 114, 88), (114, 96, 78), (74, 62, 50), (255, 219, 0), False),
            "ikea_blueprint_1956": ((0, 74, 142), (0, 96, 178), (224, 216, 198), (186, 176, 158), (255, 219, 0), False),
            "ikea_warehouse_modern": ((0, 88, 163), (0, 62, 122), (210, 214, 218), (156, 162, 170), (255, 219, 0), False),
        }
        w1, w2, f1, f2, ac, lr = presets[env_style]
        _fill_grad_v(draw, width, 0, horizon_y, w1, w2)
        if env_style == "ikea_warehouse_modern":
            draw.rectangle([0, int(horizon_y * 0.72), width, horizon_y], fill=(255, 219, 0))
        _fill_grad_v(draw, width, horizon_y, height, f1, f2)
        draw.line([(0, horizon_y), (width, horizon_y)], fill=INK, width=5)
        _draw_perspective_floor(draw, width, height, horizon_y, (132, 136, 142))
        rgba = _apply_spotlight_and_vignette(img, (width // 2, 440), 460, (255, 248, 214), 85, 92)
        _draw_wall_sign(rgba, wall_sign_text, ac, light_room=lr)
        return rgba

    # ---------------- REMAINING 10 BESPOKE BRAND ERAS (ZERO GENERIC!) ----------------
    else:
        era_catalog = {
            # Mercedes-Benz 1959
            "sindelfingen_crash_1959": ((132, 152, 170), (184, 196, 206), (112, 116, 122), (74, 78, 84), (250, 204, 21), True, "hazard_wall"),
            "sindelfingen_lab_1959": ((48, 62, 78), (68, 84, 102), (144, 150, 158), (94, 100, 108), (56, 189, 248), False, "grid"),
            "barenyi_blueprint_1959": ((16, 44, 76), (26, 68, 112), (42, 56, 74), (24, 34, 48), (56, 189, 248), False, "grid"),
            "mercedes_stuttgart_modern": ((214, 220, 228), (184, 192, 204), (62, 68, 78), (34, 38, 46), (148, 163, 184), True, "glass"),
            # Audi 1909
            "zwickau_boardroom_1909": ((52, 38, 30), (78, 58, 44), (96, 72, 52), (58, 42, 30), (203, 213, 225), False, "wainscot"),
            "zwickau_study_1909": ((188, 168, 134), (156, 136, 104), (118, 92, 64), (78, 58, 40), (185, 28, 28), True, "wainscot"),
            "saxony_foundry_1932": ((42, 32, 30), (96, 48, 28), (68, 62, 58), (36, 34, 34), (245, 158, 11), False, "foundry"),
            "audi_ingolstadt_modern": ((186, 192, 198), (148, 154, 162), (56, 60, 68), (28, 32, 38), (220, 38, 38), True, "glass"),
            # Zara 1975
            "coruna_street_1975": ((168, 184, 196), (218, 212, 198), (152, 146, 138), (104, 100, 94), (180, 130, 70), True, "arcade"),
            "coruna_bar_1975": ((124, 78, 52), (92, 56, 38), (146, 136, 124), (98, 90, 82), (245, 158, 11), False, "arcade"),
            "coruna_molds_1975": ((228, 220, 206), (204, 194, 178), (168, 142, 108), (124, 102, 76), (24, 24, 28), True, "wainscot"),
            "zara_flagship_modern": ((240, 238, 234), (222, 218, 212), (206, 200, 192), (168, 162, 154), (24, 24, 28), True, "glass"),
            # Caterpillar 1904
            "stockton_mud_1904": ((142, 164, 182), (212, 196, 168), (104, 76, 48), (64, 44, 28), (250, 204, 21), True, "horizon"),
            "holt_barn_1904": ((118, 78, 46), (86, 54, 32), (124, 96, 66), (82, 60, 40), (250, 204, 21), False, "wainscot"),
            "holt_tracks_1904": ((98, 136, 172), (196, 204, 184), (118, 92, 58), (76, 56, 34), (250, 204, 21), True, "horizon"),
            "caterpillar_modern": ((36, 40, 46), (58, 62, 68), (82, 76, 68), (44, 40, 36), (250, 204, 21), False, "hazard_wall"),
            # Boeing 1916
            "seattle_red_barn_1916": ((146, 42, 36), (112, 28, 24), (154, 124, 88), (106, 82, 56), (245, 158, 11), False, "wainscot"),
            "seattle_spruce_1916": ((212, 184, 136), (182, 152, 106), (146, 118, 82), (102, 80, 54), (37, 99, 235), True, "grid"),
            "puget_sound_1916": ((66, 112, 158), (176, 204, 222), (38, 84, 124), (22, 52, 82), (147, 197, 253), True, "horizon"),
            "boeing_hangar_modern": ((24, 48, 88), (42, 78, 132), (166, 174, 184), (112, 120, 132), (56, 189, 248), False, "glass"),
            # LEGO 1932
            "billund_carpentry_1932": ((224, 196, 154), (196, 166, 122), (168, 134, 92), (122, 94, 62), (239, 68, 68), True, "wainscot"),
            "billund_fire_1942": ((38, 22, 20), (148, 52, 22), (54, 38, 32), (28, 20, 18), (251, 146, 60), False, "foundry"),
            "billund_press_1958": ((186, 208, 222), (156, 182, 202), (128, 136, 146), (86, 94, 104), (239, 68, 68), True, "grid"),
            "lego_studio_modern": ((242, 244, 248), (220, 226, 236), (250, 204, 21), (234, 179, 8), (239, 68, 68), True, "blocks"),
            # Netflix 1997
            "california_postbox_1997": ((84, 148, 206), (218, 206, 186), (168, 162, 152), (118, 114, 108), (229, 9, 20), True, "horizon"),
            "video_store_1997": ((18, 48, 124), (28, 68, 156), (54, 60, 74), (32, 36, 46), (250, 204, 21), False, "blocks"),
            "netflix_mailhub_1999": ((48, 24, 28), (82, 24, 28), (74, 76, 84), (42, 44, 52), (229, 9, 20), False, "grid"),
            "netflix_cinema_modern": ((14, 14, 18), (36, 12, 16), (26, 26, 32), (12, 12, 16), (229, 9, 20), False, "glass"),
            # Coca-Cola 1886
            "atlanta_pharmacy_1886": ((196, 172, 142), (166, 140, 110), (144, 118, 96), (98, 78, 62), (214, 40, 40), True, "wainscot"),
            "atlanta_soda_1886": ((228, 214, 192), (206, 188, 162), (186, 174, 158), (138, 128, 116), (214, 40, 40), True, "arcade"),
            "atlanta_script_1886": ((78, 44, 34), (108, 62, 46), (124, 88, 62), (82, 56, 38), (252, 211, 77), False, "wainscot"),
            "cocacola_modern": ((186, 24, 28), (132, 14, 18), (236, 232, 224), (192, 186, 178), WHITE, False, "glass"),
            # Red Bull 1984
            "bangkok_market_1984": ((32, 22, 58), (94, 36, 78), (68, 56, 72), (38, 32, 44), (251, 191, 36), False, "neon"),
            "vienna_boardroom_1987": ((198, 208, 218), (168, 180, 194), (128, 134, 142), (86, 92, 100), (239, 68, 68), True, "glass"),
            "london_club_1987": ((24, 30, 48), (44, 52, 74), (62, 66, 76), (34, 38, 46), (56, 189, 248), False, "neon"),
            "redbull_arena_modern": ((18, 42, 108), (28, 68, 156), (48, 56, 72), (24, 28, 38), (239, 68, 68), False, "glass"),
        }
        if env_style in era_catalog:
            w1, w2, f1, f2, ac, lr, motif = era_catalog[env_style]
        elif env_style.startswith("era_"):
            # Parametric bespoke room for future Gemini dynamic brands
            hv = int(hashlib.md5(env_style.encode("utf-8")).hexdigest()[:6], 16)
            w1 = (40 + (hv & 0x3F), 48 + ((hv >> 6) & 0x3F), 62 + ((hv >> 12) & 0x3F))
            w2 = (min(220, w1[0] + 45), min(220, w1[1] + 40), min(220, w1[2] + 35))
            f1 = (110 + (hv & 0x2F), 102 + ((hv >> 4) & 0x2F), 92 + ((hv >> 8) & 0x2F))
            f2 = (max(30, f1[0] - 40), max(30, f1[1] - 40), max(30, f1[2] - 40))
            ac = AMBER_BRIGHT
            lr = False
            motif = ["wainscot", "grid", "glass", "arcade"][hv % 4]
        else:
            raise ValueError(f"PROHIBIDO: env_style genérico o no registrado '{env_style}'.")

        _fill_grad_v(draw, width, 0, horizon_y, w1, w2)
        if motif == "grid":
            for gx in range(0, width, 64):
                draw.line([(gx, 0), (gx, horizon_y)], fill=_lerp(w2, WHITE, 0.18), width=1)
            for gy in range(0, horizon_y, 64):
                draw.line([(0, gy), (width, gy)], fill=_lerp(w2, WHITE, 0.18), width=1)
        elif motif == "hazard_wall":
            stripe_y = int(horizon_y * 0.80)
            draw.rectangle([0, stripe_y, width, horizon_y], fill=(250, 204, 21))
            for sx in range(-40, width + 40, 80):
                draw.polygon([(sx, horizon_y), (sx + 36, horizon_y), (sx + 68, stripe_y), (sx + 32, stripe_y)], fill=INK)
        elif motif == "wainscot":
            draw.rectangle([0, int(horizon_y * 0.56), width, horizon_y], fill=_lerp(w2, INK, 0.28))
            draw.line([(0, int(horizon_y * 0.56)), (width, int(horizon_y * 0.56))], fill=ac, width=4)
        elif motif == "blocks":
            cols = [(239, 68, 68), (37, 99, 235), (250, 204, 21), (22, 163, 74)]
            for idx, bx in enumerate(range(60, width - 80, 190)):
                draw.rectangle([bx, int(horizon_y * 0.62), bx + 130, horizon_y - 12], fill=cols[idx % 4], outline=INK, width=4)
        elif motif == "neon":
            draw.line([(80, 175), (width - 80, 175)], fill=ac, width=8)
            draw.line([(120, 205), (width - 120, 205)], fill=CYAN, width=4)
        elif motif == "foundry":
            draw.rectangle([0, int(horizon_y * 0.72), width, horizon_y], fill=(194, 72, 24))
        elif motif == "arcade":
            for ax in range(90, width - 90, 260):
                draw.chord([ax, int(horizon_y * 0.35), ax + 180, int(horizon_y * 0.75)], start=180, end=360, outline=_lerp(w2, INK, 0.35), width=6)

        _fill_grad_v(draw, width, horizon_y, height, f1, f2)
        draw.line([(0, horizon_y), (width, horizon_y)], fill=INK, width=5)
        _draw_perspective_floor(draw, width, height, horizon_y, _lerp(f1, INK, 0.25))
        rgba = _apply_spotlight_and_vignette(img, (width // 2, 440), 460, (255, 242, 212), 88, 96)
        _draw_wall_sign(rgba, wall_sign_text, ac, light_room=lr)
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


def _draw_dassler_cleat_boot(canvas: Image.Image, cx: int, cy: int, scale: float = 1.0, brand_side: str = "adidas") -> None:
    """Adidas vs Puma 1948/1954 bespoke prop: Classic leather football boot with 3 stripes / Puma stripe + metal screw-in cleats."""
    draw = ImageDraw.Draw(canvas)
    w2, h2 = int(245 * scale), int(112 * scale)
    _draw_ground_shadow(canvas, cx, cy + h2 - 8, w2 + 12, 24, alpha=115)
    leather = (34, 38, 46, 255) if brand_side == "adidas" else (58, 34, 28, 255)
    upper = [
        (cx - w2, cy + 28),
        (cx - int(w2 * 0.84), cy - int(h2 * 0.70)),
        (cx - int(w2 * 0.18), cy - int(h2 * 0.72)),
        (cx + int(w2 * 0.34), cy - int(h2 * 0.16)),
        (cx + w2, cy + 10),
        (cx + w2, cy + 46),
        (cx - w2, cy + 46),
    ]
    draw.polygon(upper, fill=leather, outline=INK, width=6)
    if brand_side == "adidas":
        # Iconic 3 diagonal white stripes
        for off in (-34, 0, 34):
            draw.line([(cx - 42 + off, cy + 38), (cx - 6 + off, cy - 34)], fill=WHITE, width=int(14 * scale))
    else:
        # Puma crimson sweeping formstrip
        draw.line([(cx - 110, cy + 28), (cx + 25, cy - 18), (cx + 125, cy + 18)], fill=(220, 38, 38, 255), width=int(20 * scale))
    # Leather sole + metal screw-in cleats (1954 Bern innovation!)
    draw.rectangle([cx - w2, cy + 46, cx + w2, cy + 68], fill=(168, 126, 78, 255), outline=INK, width=4)
    for sx in range(cx - w2 + 26, cx + w2 - 20, int(64 * scale)):
        draw.rectangle([sx, cy + 68, sx + int(22 * scale), cy + 98], fill=(196, 206, 218, 255), outline=INK, width=4)


def _draw_split_factory_emblem(canvas: Image.Image, cx: int, cy: int, pulse: float) -> None:
    """Adidas vs Puma bespoke prop: Torn 1948 factory blueprint split by lightning bolt (3 Stripes vs Puma Cat)."""
    draw = ImageDraw.Draw(canvas)
    gap = int(12 + math.sin(pulse * math.tau) * 6)
    # Left half — ADIDAS (Cobalt)
    draw.rounded_rectangle([cx - 250 - gap, cy - 135, cx - 12 - gap, cy + 135], radius=14, fill=(30, 64, 148, 245), outline=WHITE, width=5)
    for i in range(3):
        bx = cx - 195 - gap + i * 48
        bh = 54 + i * 28
        draw.rectangle([bx, cy + 52 - bh, bx + 28, cy + 52], fill=WHITE)
    draw.text((cx - 210 - gap, cy + 72), "ADIDAS", font=load_font("display", 34), fill=WHITE)
    # Right half — PUMA (Crimson)
    draw.rounded_rectangle([cx + 12 + gap, cy - 135, cx + 250 + gap, cy + 135], radius=14, fill=(185, 28, 28, 245), outline=AMBER_BRIGHT, width=5)
    # Stylized leaping cat silhouette
    draw.polygon([(cx + 68 + gap, cy + 28), (cx + 138 + gap, cy - 42), (cx + 210 + gap, cy - 54), (cx + 195 + gap, cy - 12), (cx + 128 + gap, cy + 36)], fill=AMBER_BRIGHT, outline=INK, width=3)
    draw.text((cx + 76 + gap, cy + 72), "PUMA", font=load_font("display", 34), fill=AMBER_BRIGHT)


def _draw_clutch_gear_prop(canvas: Image.Image, cx: int, cy: int, radius: int, broken: bool = True, rot: float = 0.0) -> None:
    draw = ImageDraw.Draw(canvas)
    _draw_ground_shadow(canvas, cx + 10, cy + radius - 6, radius + 14, 24, alpha=110)
    for i in range(12):
        ang = (i * math.tau / 12.0) + rot
        tx, ty = cx + int(math.cos(ang) * (radius + 14)), cy + int(math.sin(ang) * (radius + 14))
        draw.ellipse([tx - 16, ty - 16, tx + 16, ty + 16], fill=(134, 144, 156, 255), outline=INK, width=4)
    draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], fill=(168, 178, 190, 255), outline=INK, width=6)
    inner, hub = int(radius * 0.68), int(radius * 0.28)
    draw.ellipse([cx - inner, cy - inner, cx + inner, cy + inner], fill=(96, 106, 118, 255), outline=INK, width=4)
    draw.ellipse([cx - hub, cy - hub, cx + hub, cy + hub], fill=(42, 48, 56, 255), outline=AMBER, width=4)
    for i in range(6):
        ang = (i * math.tau / 6.0) + rot
        sx, sy = cx + int(math.cos(ang) * (radius * 0.48)), cy + int(math.sin(ang) * (radius * 0.48))
        draw.ellipse([sx - 15, sy - 15, sx + 15, sy + 15], fill=AMBER, outline=INK, width=3)
    if broken:
        crack = [(cx - radius + 12, cy - 28), (cx - 22, cy - 8), (cx + 12, cy + 16), (cx + radius - 14, cy - 10)]
        draw.line(crack, fill=CRIMSON, width=9)
        draw.line(crack, fill=INK, width=3)


def _draw_v12_engine_prop(canvas: Image.Image, cx: int, cy: int, w_box: int, h_box: int, pulse: float) -> None:
    draw = ImageDraw.Draw(canvas)
    x0, y0, x1, y1 = cx - w_box // 2, cy - h_box // 2, cx + w_box // 2, cy + h_box // 2
    _draw_ground_shadow(canvas, cx + 8, y1 + 8, w_box // 2 + 12, 24, alpha=110)
    draw.rounded_rectangle([x0 + 20, y0 + 80, x1 - 20, y1 - 15], radius=16, fill=(112, 122, 134, 255), outline=INK, width=6)
    step = (w_box - 90) // 6
    for i in range(6):
        px = x0 + 52 + i * step
        piston_y = int(math.sin(pulse * math.tau * 2 + i * 1.1) * 10)
        draw.rectangle([px, y0 + 18, px + 34, y0 + 92], fill=(214, 222, 232, 255), outline=INK, width=4)
        draw.ellipse([px - 4, y0 + 8, px + 38, y0 + 28], fill=AMBER_BRIGHT, outline=INK, width=3)
        draw.rectangle([px + 4, y0 + 108, px + 30, y1 - 36], fill=(32, 42, 56, 255), outline=CYAN, width=2)
        draw.rectangle([px + 6, y0 + 132 + piston_y, px + 28, y0 + 164 + piston_y], fill=AMBER, outline=INK, width=2)
    draw.text((cx - 115, y1 - 68), "V12 · 1963", font=load_font("display", 38), fill=(*AMBER_BRIGHT, 255), stroke_width=4, stroke_fill=INK)


def _draw_lamborghini_supercar_showroom(canvas: Image.Image, cx: int, floor_y: int, progress: float) -> None:
    draw = ImageDraw.Draw(canvas)
    shift = int(round(math.sin(progress * math.tau) * 8))
    base_y = floor_y - 16
    _draw_ground_shadow(canvas, cx + shift, base_y + 10, 320, 30, alpha=130)
    body = [(cx - 310 + shift, base_y - 34), (cx - 250 + shift, base_y - 94), (cx - 60 + shift, base_y - 156), (cx + 150 + shift, base_y - 148), (cx + 285 + shift, base_y - 98), (cx + 315 + shift, base_y - 34)]
    draw.polygon(body, fill=AMBER_BRIGHT, outline=INK, width=6)
    cabin = [(cx - 125 + shift, base_y - 98), (cx - 35 + shift, base_y - 142), (cx + 125 + shift, base_y - 138), (cx + 165 + shift, base_y - 96)]
    draw.polygon(cabin, fill=(28, 42, 62, 255), outline=INK, width=4)
    for wx in (cx - 175 + shift, cx + 185 + shift):
        draw.ellipse([wx - 54, base_y - 84, wx + 54, base_y + 24], fill=(24, 28, 34, 255), outline=INK, width=5)
        draw.ellipse([wx - 32, base_y - 62, wx + 32, base_y + 2], fill=(176, 184, 194, 255), outline=INK, width=3)


def _draw_ferrari_red_car_1963(canvas: Image.Image, cx: int, floor_y: int) -> None:
    draw = ImageDraw.Draw(canvas)
    base_y = floor_y - 12
    _draw_ground_shadow(canvas, cx, base_y + 10, 260, 26, alpha=110)
    body = [(cx - 240, base_y - 28), (cx - 210, base_y - 92), (cx - 75, base_y - 140), (cx + 100, base_y - 135), (cx + 225, base_y - 84), (cx + 245, base_y - 28)]
    draw.polygon(body, fill=FERRARI_RED, outline=INK, width=6)
    draw.line([(cx + 95, base_y - 98), (cx + 215, base_y - 175)], fill=FERRARI_RED, width=10)
    for wx in (cx - 140, cx + 145):
        draw.ellipse([wx - 44, base_y - 68, wx + 44, base_y + 20], fill=(28, 30, 34, 255), outline=INK, width=5)
        draw.ellipse([wx - 24, base_y - 48, wx + 24, base_y], fill=(208, 212, 218, 255), outline=INK, width=3)


def _draw_waffle_iron_prop(canvas: Image.Image, cx: int, cy: int, size: int, ruined: bool = False) -> None:
    draw = ImageDraw.Draw(canvas)
    r = size // 2
    _draw_ground_shadow(canvas, cx + 8, cy + r - 8, r + 14, 22, alpha=100)
    draw.rounded_rectangle([cx - r, cy - r + 20, cx + r, cy + r], radius=24, fill=(182, 190, 198, 255), outline=INK, width=6)
    g0, g1, step = cx - r + 26, cy - r + 46, (size - 52) // 4
    for row in range(4):
        for col in range(4):
            draw.rectangle([g0 + col * step + 4, g1 + row * step + 4, g0 + (col + 1) * step - 4, g1 + (row + 1) * step - 4], fill=(26, 26, 30, 255) if ruined else (54, 42, 34, 255), outline=CRIMSON if ruined else AMBER, width=3)
    if ruined:
        for sx, sy, sr in [(cx - 50, cy - r - 10, 34), (cx + 10, cy - r - 36, 42), (cx + 68, cy - r - 18, 30)]:
            draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(120, 126, 134, 175), outline=INK, width=3)


def _draw_waffle_sole_shoe(canvas: Image.Image, cx: int, cy: int, scale: float = 1.0) -> None:
    draw = ImageDraw.Draw(canvas)
    w2, h2 = int(260 * scale), int(115 * scale)
    _draw_ground_shadow(canvas, cx, cy + h2 - 8, w2 + 12, 24, alpha=115)
    upper = [(cx - w2, cy + 28), (cx - int(w2 * 0.85), cy - int(h2 * 0.65)), (cx - int(w2 * 0.20), cy - int(h2 * 0.72)), (cx + int(w2 * 0.35), cy - int(h2 * 0.18)), (cx + w2, cy + 8), (cx + w2, cy + 48), (cx - w2, cy + 48)]
    draw.polygon(upper, fill=(28, 78, 168, 255), outline=INK, width=6)
    draw.polygon([(cx - int(w2 * 0.55), cy + 12), (cx + int(w2 * 0.45), cy - 18), (cx + int(w2 * 0.55), cy + 4), (cx - int(w2 * 0.48), cy + 34)], fill=(249, 115, 22, 255), outline=INK, width=3)
    draw.rectangle([cx - w2, cy + 48, cx + w2, cy + 74], fill=(244, 240, 232, 255), outline=INK, width=5)
    stud_w = int(34 * scale)
    for sx in range(cx - w2 + 12, cx + w2 - stud_w, int(48 * scale)):
        draw.rectangle([sx, cy + 74, sx + stud_w, cy + 96], fill=AMBER_BRIGHT, outline=INK, width=4)


def _draw_hanafuda_card_prop(canvas: Image.Image, cx: int, cy: int, w_card: int, h_card: int) -> None:
    draw = ImageDraw.Draw(canvas)
    x0, y0, x1, y1 = cx - w_card // 2, cy - h_card // 2, cx + w_card // 2, cy + h_card // 2
    draw.rounded_rectangle([x0 + 10, y0 + 12, x1 + 10, y1 + 12], radius=14, fill=(14, 18, 24, 120))
    draw.rounded_rectangle([x0, y0, x1, y1], radius=14, fill=(242, 234, 214, 255), outline=INK, width=8)
    draw.ellipse([cx - 56, y0 + 34, cx + 56, y0 + 146], fill=CRIMSON, outline=INK, width=4)
    draw.polygon([(x0 + 22, y1 - 24), (cx, y1 - 140), (x1 - 22, y1 - 24)], fill=(32, 42, 54, 255))
    draw.text((x0 + 28, y1 - 58), "1889 · KIOTO", font=load_font("mono", 22), fill=AMBER_BRIGHT)


def _draw_flatpack_prop(canvas: Image.Image, cx: int, cy: int, w_box: int, h_box: int) -> None:
    draw = ImageDraw.Draw(canvas)
    x0, y0, x1, y1 = cx - w_box // 2, cy - h_box // 2, cx + w_box // 2, cy + h_box // 2
    draw.rounded_rectangle([x0 + 10, y0 + 12, x1 + 10, y1 + 12], radius=10, fill=(14, 18, 24, 110))
    draw.rectangle([x0, y0, x1, y1], fill=(198, 162, 114, 255), outline=INK, width=6)
    draw.rectangle([x0 + 22, y0 + 24, x0 + 190, y0 + 78], fill=(24, 78, 152, 255), outline=AMBER_BRIGHT, width=4)
    draw.text((x0 + 44, y0 + 34), "FLATPACK", font=load_font("mono", 24), fill=AMBER_BRIGHT)
    draw.line([(x1 - 110, y1 - 40), (x1 - 30, y1 - 40), (x1 - 30, y0 + 42)], fill=(196, 204, 214, 255), width=16)


def _draw_banknote_500_won(canvas: Image.Image, cx: int, cy: int, bw: int, bh: int, tilt_px: int = 0) -> None:
    draw = ImageDraw.Draw(canvas)
    x0, y0, x1, y1 = cx - bw // 2, cy - bh // 2 + tilt_px, cx + bw // 2, cy + bh // 2 + tilt_px
    draw.rounded_rectangle([x0 + 14, y0 + 18, x1 + 14, y1 + 18], radius=16, fill=(14, 18, 26, 130))
    draw.rounded_rectangle([x0, y0, x1, y1], radius=16, fill=(236, 224, 196, 255), outline=INK, width=6)
    draw.rounded_rectangle([x0 + 16, y0 + 16, x1 - 16, y1 - 16], radius=10, outline=(138, 102, 54, 255), width=3)
    draw.text((x0 + 26, y0 + 18), "500", font=load_font("display", max(28, int(bh * 0.24))), fill=(32, 46, 72, 255))
    draw.text((x1 - 140, y0 + 24), "500 WON", font=load_font("mono", max(16, int(bh * 0.095))), fill=(148, 72, 18, 255))
    erx, ery = int(bw * 0.20), int(bh * 0.25)
    draw.ellipse([cx - erx, cy - ery + tilt_px, cx + erx, cy + ery + tilt_px], fill=(214, 198, 168, 255), outline=(36, 52, 76, 255), width=4)
    draw.chord([cx - int(erx * 0.62), cy - int(ery * 0.46) + tilt_px, cx + int(erx * 0.62), cy + int(ery * 0.42) + tilt_px], start=180, end=360, fill=(168, 114, 38, 255), outline=(28, 40, 60, 255), width=3)


def _draw_bespoke_brand_prop(canvas: Image.Image, cx: int, cy: int, anchor_prop: str, label: str, pulse: float) -> None:
    """Renders a 100% unique 2.5D hero prop for every single brand in KronoBrand."""
    draw = ImageDraw.Draw(canvas)
    bob = int(math.sin(pulse * math.tau) * 6)
    cy = cy + bob
    if anchor_prop == "split_factory":
        _draw_split_factory_emblem(canvas, cx, cy, pulse)
    elif anchor_prop == "banknote_500_won":
        _draw_banknote_500_won(canvas, cx, cy, 420, 215)
    elif anchor_prop == "clutch_gear":
        _draw_clutch_gear_prop(canvas, cx, cy, 125, broken=True, rot=pulse * 0.5)
    elif anchor_prop == "waffle_iron":
        _draw_waffle_iron_prop(canvas, cx, cy, 240)
    elif anchor_prop == "hanafuda_card":
        _draw_hanafuda_card_prop(canvas, cx, cy, 190, 270)
    elif anchor_prop == "flatpack_table":
        _draw_flatpack_prop(canvas, cx, cy, 270, 185)
    elif anchor_prop == "four_rings":
        for i in range(4):
            rx = cx - 135 + i * 90
            draw.ellipse([rx - 54, cy - 54, rx + 54, cy + 54], outline=(226, 232, 240, 255), width=14)
            draw.ellipse([rx - 54, cy - 54, rx + 54, cy + 54], outline=INK, width=3)
    elif anchor_prop == "wooden_duck":
        # LEGO iconic 2x4 interlocking brick + 1932 duck badge
        draw.rounded_rectangle([cx - 150, cy - 72, cx + 150, cy + 88], radius=12, fill=(220, 38, 38, 255), outline=INK, width=6)
        for sx in range(cx - 110, cx + 115, 72):
            draw.rounded_rectangle([sx - 24, cy - 104, sx + 24, cy - 68], radius=8, fill=(239, 68, 68, 255), outline=INK, width=5)
        draw.text((cx - 64, cy - 8), "LEGO", font=load_font("display", 46), fill=AMBER_BRIGHT, stroke_width=4, stroke_fill=INK)
    elif anchor_prop == "red_envelope":
        draw.rounded_rectangle([cx - 175, cy - 110, cx + 175, cy + 110], radius=12, fill=(229, 9, 20, 255), outline=INK, width=6)
        draw.polygon([(cx - 170, cy - 104), (cx, cy + 16), (cx + 170, cy - 104)], fill=(185, 16, 24, 255), outline=INK, width=4)
        draw.ellipse([cx - 44, cy - 44, cx + 44, cy + 44], fill=(226, 232, 240, 255), outline=INK, width=4)
        draw.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=INK)
    elif anchor_prop == "pharmacy_glass":
        draw.polygon([(cx - 72, cy - 125), (cx + 72, cy - 125), (cx + 50, cy + 115), (cx - 50, cy + 115)], fill=(116, 48, 22, 245), outline=WHITE, width=6)
        draw.rectangle([cx - 78, cy - 135, cx + 78, cy - 108], fill=(244, 238, 226, 255), outline=INK, width=4)
        draw.text((cx - 42, cy - 18), "1886", font=load_font("display", 34), fill=WHITE)
    elif anchor_prop == "thai_bottle":
        # Silver/blue Red Bull can & amber tonic bottle
        draw.rounded_rectangle([cx - 68, cy - 135, cx + 68, cy + 125], radius=18, fill=(214, 222, 234, 255), outline=INK, width=6)
        draw.rectangle([cx - 64, cy - 60, cx, cy + 55], fill=(29, 78, 216, 255))
        draw.rectangle([cx, cy - 60, cx + 64, cy + 55], fill=(226, 232, 240, 255))
        draw.ellipse([cx - 32, cy - 32, cx + 32, cy + 32], fill=AMBER_BRIGHT, outline=CRIMSON, width=5)
    elif anchor_prop == "spruce_wing":
        # Boeing 1916 B&W timber biplane wing silhouette
        draw.rounded_rectangle([cx - 210, cy - 75, cx + 210, cy - 28], radius=14, fill=(218, 186, 132, 255), outline=INK, width=5)
        draw.rounded_rectangle([cx - 190, cy + 28, cx + 190, cy + 75], radius=14, fill=(204, 170, 118, 255), outline=INK, width=5)
        for sx in (-120, 0, 120):
            draw.line([(cx + sx, cy - 28), (cx + sx, cy + 28)], fill=INK, width=8)
    elif anchor_prop == "wooden_tracks":
        # Caterpillar crawler track loop in iconic yellow/black
        draw.rounded_rectangle([cx - 195, cy - 75, cx + 195, cy + 75], radius=68, fill=(38, 42, 48, 255), outline=INK, width=8)
        draw.rounded_rectangle([cx - 160, cy - 44, cx + 160, cy + 44], radius=40, fill=(250, 204, 21, 255), outline=INK, width=5)
        for wx in (-105, 0, 105):
            draw.ellipse([cx + wx - 28, cy - 28, cx + wx + 28, cy + 28], fill=(32, 36, 42, 255), outline=INK, width=4)
    elif anchor_prop == "crumple_zone":
        # Mercedes 1959 cutaway safety cell vs crumple nose
        draw.rounded_rectangle([cx - 210, cy - 65, cx + 190, cy + 65], radius=18, fill=(186, 196, 208, 255), outline=INK, width=6)
        draw.rectangle([cx - 95, cy - 58, cx + 65, cy + 58], fill=(34, 197, 94, 220), outline=INK, width=4)
        draw.polygon([(cx + 65, cy - 58), (cx + 185, cy - 34), (cx + 165, cy), (cx + 190, cy + 38), (cx + 65, cy + 58)], fill=CRIMSON, outline=INK, width=4)
    elif anchor_prop == "store_letters":
        # Zara rearranged brass letter tiles Z A R A
        for idx, ch in enumerate(["Z", "A", "R", "A"]):
            tx = cx - 165 + idx * 92
            draw.rounded_rectangle([tx, cy - 64, tx + 78, cy + 64], radius=10, fill=(244, 240, 232, 255), outline=INK, width=5)
            draw.text((tx + 18, cy - 36), ch, font=load_font("display", 58), fill=INK)
    elif anchor_prop == "prancing_horse_shield":
        # Ferrari 1947 iconic yellow Modena shield + racing stripe + crimson sports silhouette
        shield = [(cx - 120, cy - 135), (cx + 120, cy - 135), (cx + 108, cy + 32), (cx, cy + 140), (cx - 108, cy + 32)]
        draw.polygon(shield, fill=(250, 204, 21, 255), outline=INK, width=7)
        draw.rectangle([cx - 110, cy - 125, cx + 110, cy - 102], fill=(22, 163, 74, 255))
        draw.rectangle([cx - 110, cy - 102, cx + 110, cy - 82], fill=WHITE)
        draw.rectangle([cx - 110, cy - 82, cx + 110, cy - 62], fill=CRIMSON)
        draw.text((cx - 72, cy - 28), "125 S", font=load_font("display", 52), fill=INK)
        draw.text((cx - 66, cy + 34), "1947", font=load_font("mono", 30), fill=CRIMSON)
    elif anchor_prop == "oyster_aquarium_watch":
        # Rolex 1926 Oyster watch submerged inside glass water aquarium!
        draw.rounded_rectangle([cx - 175, cy - 125, cx + 175, cy + 125], radius=16, fill=(14, 116, 144, 215), outline=WHITE, width=6)
        draw.rectangle([cx - 165, cy - 80, cx + 165, cy + 115], fill=(6, 182, 212, 175))
        draw.ellipse([cx - 72, cy - 58, cx + 72, cy + 86], fill=(234, 179, 8, 255), outline=INK, width=6)
        draw.ellipse([cx - 54, cy - 40, cx + 54, cy + 68], fill=(20, 83, 45, 255), outline=WHITE, width=3)
        draw.line([(cx, cy + 14), (cx, cy - 22)], fill=WHITE, width=6)
        draw.line([(cx, cy + 14), (cx + 28, cy + 14)], fill=AMBER_BRIGHT, width=5)
        for bx, by in [(cx - 115, cy - 35), (cx + 108, cy - 15), (cx - 95, cy + 55)]:
            draw.ellipse([bx - 12, by - 12, bx + 12, by + 12], outline=(224, 242, 254, 220), width=3)
    elif anchor_prop == "mickey_sketch_1928":
        # Disney 1928 parchment animation cel with iconic 3-circle silhouette + pencil
        draw.rounded_rectangle([cx - 170, cy - 125, cx + 170, cy + 125], radius=12, fill=(244, 236, 214, 255), outline=INK, width=6)
        draw.ellipse([cx - 58, cy - 36, cx + 58, cy + 80], fill=INK)
        draw.ellipse([cx - 88, cy - 88, cx - 18, cy - 18], fill=INK)
        draw.ellipse([cx + 18, cy - 88, cx + 88, cy - 18], fill=INK)
        draw.text((cx - 70, cy + 84), "1928 · CEL", font=load_font("mono", 24), fill=CRIMSON)
    elif anchor_prop == "tennis_court_chalk":
        # McDonald's 1948 green tennis court blueprint with white chalk kitchen lines & golden arches
        draw.rounded_rectangle([cx - 185, cy - 115, cx + 185, cy + 115], radius=12, fill=(22, 101, 52, 255), outline=WHITE, width=6)
        draw.line([(cx, cy - 115), (cx, cy + 115)], fill=WHITE, width=4)
        draw.rectangle([cx - 140, cy - 75, cx - 25, cy + 75], outline=WHITE, width=4)
        draw.rectangle([cx + 25, cy - 75, cx + 140, cy + 75], outline=WHITE, width=4)
        draw.arc([cx - 95, cy - 72, cx + 5, cy + 95], start=180, end=360, fill=(250, 204, 21, 255), width=14)
        draw.arc([cx - 5, cy - 72, cx + 95, cy + 95], start=180, end=360, fill=(250, 204, 21, 255), width=14)
    elif anchor_prop == "apple_contract_1976":
        # Apple 1976 10% partnership contract + $800 check stamp
        draw.rounded_rectangle([cx - 165, cy - 130, cx + 165, cy + 130], radius=12, fill=(242, 236, 222, 255), outline=INK, width=6)
        draw.text((cx - 118, cy - 102), "APPLE · 1976", font=load_font("display", 34), fill=INK)
        draw.text((cx - 105, cy - 42), "10% → $800", font=load_font("display", 42), fill=CRIMSON)
        draw.rounded_rectangle([cx - 115, cy + 32, cx + 115, cy + 92], radius=8, outline=CRIMSON, width=5)
        draw.text((cx - 88, cy + 46), "VENDIDO 12D", font=load_font("mono", 26), fill=CRIMSON)
    elif anchor_prop == "porsche_356_sawmill":
        # Porsche 1948 sleek silver aluminum 356 silhouette in Austrian sawmill
        body = [(cx - 210, cy + 40), (cx - 165, cy - 28), (cx - 45, cy - 72), (cx + 95, cy - 64), (cx + 205, cy - 4), (cx + 215, cy + 40)]
        draw.polygon(body, fill=(203, 213, 225, 255), outline=INK, width=6)
        for wx in (cx - 125, cx + 125):
            draw.ellipse([wx - 42, cy + 4, wx + 42, cy + 88], fill=(24, 28, 34, 255), outline=INK, width=5)
            draw.ellipse([wx - 22, cy + 24, wx + 22, cy + 68], fill=AMBER_BRIGHT)
        draw.text((cx - 64, cy - 30), "356", font=load_font("display", 44), fill=INK)
    elif anchor_prop == "flat_trunk_1854":
        # Louis Vuitton 1858 flat stackable luxury canvas trunk with brass corners
        draw.rounded_rectangle([cx - 180, cy - 95, cx + 180, cy + 95], radius=10, fill=(116, 78, 48, 255), outline=INK, width=6)
        draw.rectangle([cx - 180, cy - 16, cx + 180, cy + 16], fill=(234, 179, 8, 255), outline=INK, width=4)
        for lx in (cx - 90, cx + 90):
            draw.rectangle([lx - 14, cy - 95, lx + 14, cy + 95], fill=(82, 54, 32, 255), outline=INK, width=3)
        draw.text((cx - 56, cy - 76), "1858", font=load_font("display", 40), fill=AMBER_BRIGHT)
    elif anchor_prop == "chanel_no5_bottle":
        # Chanel No. 5 minimalist crystal perfume bottle
        draw.rounded_rectangle([cx - 105, cy - 92, cx + 105, cy + 125], radius=14, fill=(245, 210, 120, 235), outline=INK, width=6)
        draw.rectangle([cx - 44, cy - 142, cx + 44, cy - 92], fill=(236, 240, 245, 245), outline=INK, width=5)
        draw.rectangle([cx - 72, cy - 42, cx + 72, cy + 72], fill=WHITE, outline=INK, width=4)
        draw.text((cx - 48, cy - 26), "N°5", font=load_font("display", 48), fill=INK)
        draw.text((cx - 54, cy + 32), "PARIS", font=load_font("mono", 24), fill=INK)
    elif anchor_prop in ("automatic_loom", "noodle_crates_1938", "copper_rivets_1873", "rice_cooker_1946", "espresso_bar_milan", "bic_cristal_1950", "assembly_rope_1913"):
        # High-contrast illustrated vintage emblem medallion (circular 3D coin/badge — NEVER a plain text rectangle!)
        draw.ellipse([cx - 135, cy - 135, cx + 135, cy + 135], fill=(234, 179, 8, 255), outline=INK, width=8)
        draw.ellipse([cx - 108, cy - 108, cx + 108, cy + 108], fill=(24, 34, 52, 255), outline=WHITE, width=4)
        words = (label or "ORIGEN").upper().split()
        line1 = words[0][:10] if words else "ORIGEN"
        line2 = " ".join(words[1:])[:12] if len(words) > 1 else ""
        f1 = load_font("display", 34)
        b1 = draw.textbbox((0, 0), line1, font=f1)
        draw.text((cx - (b1[2] - b1[0]) // 2, cy - 36), line1, font=f1, fill=AMBER_BRIGHT)
        if line2:
            f2 = load_font("mono", 24)
            b2 = draw.textbbox((0, 0), line2, font=f2)
            draw.text((cx - (b2[2] - b2[0]) // 2, cy + 16), line2, font=f2, fill=WHITE)
    else:
        # Illustrated golden vintage seal medallion for dynamic Gemini brands (zero plain dark text boxes!)
        draw.ellipse([cx - 132, cy - 132, cx + 132, cy + 132], fill=(245, 158, 11, 255), outline=INK, width=8)
        draw.ellipse([cx - 104, cy - 104, cx + 104, cy + 104], fill=(22, 30, 46, 255), outline=AMBER_BRIGHT, width=4)
        txt = (label or "ORIGEN").upper()[:12]
        font = load_font("display", 30)
        tb = draw.textbbox((0, 0), txt, font=font)
        draw.text((cx - (tb[2] - tb[0]) // 2, cy - (tb[3] - tb[1]) // 2), txt, font=font, fill=WHITE)


def _draw_desk_dossier(canvas: Image.Image, desk_top_y: int, stamp_text: str, stamp_col: Tuple[int, int, int]) -> None:
    _draw_wooden_bench(canvas, desk_top_y)
    draw = ImageDraw.Draw(canvas)
    w = canvas.width
    dx0, dy0, dx1, dy1 = (470, desk_top_y - 2, 875, desk_top_y + 150) if w < 1400 else (1050, desk_top_y - 2, 1650, desk_top_y + 160)
    draw.polygon([(dx0, dy1), (dx1, dy1), (dx1 - 22, dy0), (dx0 + 22, dy0)], fill=(238, 230, 212, 255), outline=INK, width=4)
    draw.rounded_rectangle([dx0 + 36, dy0 + 36, dx1 - 36, dy0 + 112], radius=8, outline=(*stamp_col, 255), width=5)
    f_st = load_font("display", 32)
    tb = draw.textbbox((0, 0), stamp_text, font=f_st)
    draw.text((dx0 + ((dx1 - dx0) - (tb[2] - tb[0])) // 2, dy0 + 54), stamp_text, font=f_st, fill=(*stamp_col, 255))


def _draw_supertanker_in_drydock(canvas: Image.Image, dock_y: int, progress: float) -> None:
    draw = ImageDraw.Draw(canvas)
    shift = int(round(math.sin(progress * math.tau) * 8))
    base_y = dock_y - 8
    draw.polygon([(110 + shift, base_y), (940 + shift, base_y), (995 + shift, base_y - 185), (170 + shift, base_y - 185)], fill=(32, 48, 72, 255), outline=INK, width=6)
    draw.polygon([(122 + shift, base_y), (932 + shift, base_y), (946 + shift, base_y - 38), (138 + shift, base_y - 38)], fill=CRIMSON, outline=INK, width=3)
    draw.rectangle([710 + shift, base_y - 340, 885 + shift, base_y - 185], fill=(232, 226, 214, 255), outline=INK, width=5)
    draw.text((485 + shift, base_y - 130), "HYUNDAI", font=load_font("display", 58), fill=(244, 239, 230, 245))


def _draw_viral_captions(
    canvas: Image.Image,
    narration: str,
    highlight_words: List[str],
    beat_progress: float,
    brand_style: Dict[str, Any],
    is_short: bool = True,
    is_last_beat: bool = False,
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
    boxes = compute_hud_boxes(canvas.width, canvas.height, is_last_beat=is_last_beat)
    cx0, cy0, cx1, cy1 = boxes["captions_zone"]
    max_w = max(200, cx1 - cx0)
    font_size = (66 if is_last_beat else 72) if is_short else 54
    font = load_font(brand_style.get("header_role", "display"), font_size)
    # Auto-fit font size so captions NEVER clip outside the Safe Zone!
    while font_size > 28 and any((draw.textbbox((0, 0), ln, font=font)[2] - draw.textbbox((0, 0), ln, font=font)[0]) > max_w for ln in lines):
        font_size -= 4
        font = load_font(brand_style.get("header_role", "display"), font_size)
    active_clean = words[active_idx].strip(".,;:¡!¿?").lower()
    hl_lower = " ".join(highlight_words).lower()
    hl_col = brand_style.get("caption_hl", AMBER_BRIGHT)

    center_x = (cx0 + cx1) // 2
    base_y = cy0 + 8
    line_h = int(font_size * 1.12)

    for li, line in enumerate(lines):
        lb = draw.textbbox((0, 0), line, font=font)
        lw = lb[2] - lb[0]
        cur_x = max(cx0, center_x - lw // 2)
        cur_y = base_y + li * line_h
        for w in line.split():
            clean = w.strip(".,;:¡!¿?").lower()
            is_key = (clean == active_clean) or (len(clean) > 3 and clean in hl_lower)
            fill_c = (*hl_col, 255) if is_key else (*WHITE, 255)
            draw.text((cur_x + 4, cur_y + 6), w + " ", font=font, fill=(8, 12, 20, 175), stroke_width=9, stroke_fill=(8, 12, 20, 175))
            draw.text((cur_x, cur_y), w + " ", font=font, fill=fill_c, stroke_width=9, stroke_fill=(12, 16, 24, 255))
            wb = draw.textbbox((0, 0), w + " ", font=font)
            cur_x += wb[2] - wb[0]


# Complete 100% bespoke scene registry (ZERO generic scenes permitted!)
SCENE_TO_ENV: Dict[str, Tuple[str, str]] = {
    # Adidas vs Puma (1948 · Herzogenaurach, Alemania)
    "dassler_laundry_workshop_1948": ("bavaria_laundry_1948", "HERZOGENAURACH · 1948"),
    "aurach_river_divided_town_1948": ("aurach_river_1948", "PUEBLO DIVIDIDO · RÍO AURACH"),
    "brother_feud_courthouse_1948": ("brother_feud_hall_1948", "RUPTURA DASSLER · 1948"),
    "bern_1954_cleats_stadium": ("bern_stadium_1954", "BERNA · MUNDIAL 1954"),
    "adidas_puma_global_arena": ("adidas_puma_arena_modern", "ADIDAS VS PUMA · HOY"),
    # Lamborghini (1963 · Italia)
    "italian_courtyard_ferrari": ("italian_courtyard_1963", "SANT'AGATA · 1963"),
    "italian_garage_clutch": ("italian_garage_1963", "EMBRAGUE DE TRACTOR"),
    "maranello_confrontation": ("maranello_office_1963", "MARANELLO · ENZO FERRARI"),
    "v12_blueprint_design": ("engineering_blueprint_1963", "MOTOR V12 · 4 MESES"),
    "lamborghini_showroom_modern": ("showroom_modern_gold", "LAMBORGHINI · HOY"),
    # Hyundai (1973 · Seúl / Londres)
    "bank_desk_intro": ("london_bank", "LONDRES · 1973"),
    "banknote_closeup_desk": ("london_bank", "LONDRES · 1973"),
    "empty_coast": ("ulsan_coast", "ULSAN · PLAYA VACÍA"),
    "bank_rejected": ("london_bank", "BANCOS DE LONDRES"),
    "banknote_500_table": ("london_bank", "BILLETE DE 500 WON"),
    "turtle_ship_museum": ("seoul_turtle_museum", "GEOBUKSEON · SIGLO XVI"),
    "shipyard_approved": ("shipyard_dusk", "HYUNDAI HEAVY INDUSTRIES"),
    "shipyard_loop": ("shipyard_dusk", "HYUNDAI · HOY"),
    # Nike (1971 · Oregón)
    "kitchen_waffle_1971": ("american_kitchen_1971", "OREGÓN · 1971"),
    "oregon_track_1971": ("oregon_track_1971", "PISTA DE ATLETISMO · 1971"),
    "kitchen_waffle_ruined_1971": ("american_kitchen_1971", "PRIMER INTENTO · 1971"),
    "waffle_sole_blueprint_1971": ("nike_design_studio_1971", "SUELA WAFFLE"),
    "nike_stadium_modern": ("nike_stadium_modern", "NIKE · LÍDER MUNDIAL"),
    # Nintendo (1889 · Kioto)
    "kyoto_hanafuda_1889": ("kyoto_shoji_1889", "KIOTO · 1889"),
    "kyoto_decline_1960s": ("kyoto_decline_1960s", "NINTENDO · CRISIS 1960"),
    "kyoto_toy_lab_1966": ("kyoto_toy_lab_1966", "LABORATORIO KIOTO · 1966"),
    "nintendo_global_era": ("nintendo_arcade_modern", "NINTENDO · HOY"),
    # IKEA (1956 · Suecia)
    "sweden_carpentry_1956": ("sweden_carpentry_1956", "ÄLMHULT · SUECIA 1956"),
    "sweden_car_trunk_1956": ("sweden_car_trunk_1956", "MALETERO · 1956"),
    "sweden_shipping_crisis_1956": ("sweden_postal_1956", "ENVÍO DE MUEBLES · 1956"),
    "ikea_flatpack_blueprint_1956": ("ikea_blueprint_1956", "EMPAQUE PLANO · IKEA"),
    "ikea_warehouse_modern": ("ikea_warehouse_modern", "IKEA · HOY"),
    # Mercedes-Benz (1959 · Alemania)
    "sindelfingen_crash_track_1959": ("sindelfingen_crash_1959", "SINDELFINGEN · 1959"),
    "sindelfingen_steel_myth_1959": ("sindelfingen_lab_1959", "MITO DEL ACERO · 1959"),
    "barenyi_crumple_blueprint_1959": ("barenyi_blueprint_1959", "CARROCERÍA DEFORMABLE"),
    "mercedes_safety_standard_modern": ("mercedes_stuttgart_modern", "MERCEDES-BENZ · HOY"),
    # Audi (1909 · Alemania)
    "zwickau_boardroom_1909": ("zwickau_boardroom_1909", "ZWICKAU · 1909"),
    "zwickau_latin_study_1909": ("zwickau_study_1909", "HORCH = AUDI · 1909"),
    "saxony_four_rings_foundry_1932": ("saxony_foundry_1932", "CUATRO AROS · 1932"),
    "audi_ingolstadt_modern": ("audi_ingolstadt_modern", "AUDI · HOY"),
    # Zara (1975 · La Coruña)
    "coruna_street_shop_1975": ("coruna_street_1975", "LA CORUÑA · 1975"),
    "coruna_bar_dispute_1975": ("coruna_bar_1975", "BAR ZORBA · 1975"),
    "coruna_letter_molds_1975": ("coruna_molds_1975", "LETRAS ZORBA → ZARA"),
    "zara_flagship_modern": ("zara_flagship_modern", "ZARA · INDITEX HOY"),
    # Caterpillar (1904 · California)
    "stockton_mud_delta_1904": ("stockton_mud_1904", "STOCKTON · CALIFORNIA 1904"),
    "holt_wheel_workshop_1904": ("holt_barn_1904", "TALLER HOLT · 1904"),
    "holt_wooden_tracks_1904": ("holt_tracks_1904", "ORUGAS DE MADERA · 1904"),
    "caterpillar_heavy_modern": ("caterpillar_modern", "CATERPILLAR · HOY"),
    # Boeing (1916 · Seattle)
    "seattle_red_barn_1916": ("seattle_red_barn_1916", "COBERTIZO ROJO · 1916"),
    "seattle_spruce_wing_1916": ("seattle_spruce_1916", "ALAS DE ABETO · 1916"),
    "puget_sound_biplane_1916": ("puget_sound_1916", "PRIMER VUELO · SEATTLE"),
    "boeing_aviation_hangar_modern": ("boeing_hangar_modern", "BOEING · HOY"),
    # LEGO (1932 · Dinamarca)
    "billund_carpentry_1932": ("billund_carpentry_1932", "BILLUND · DINAMARCA 1932"),
    "billund_workshop_fire_1942": ("billund_fire_1942", "INCENDIO DEL TALLER · 1942"),
    "billund_molding_press_1958": ("billund_press_1958", "PATENTE LADRILLO · 1958"),
    "lego_colorful_studio_modern": ("lego_studio_modern", "LEGO · HOY"),
    # Netflix (1997 · California)
    "california_postbox_1997": ("california_postbox_1997", "CALIFORNIA · 1997"),
    "video_store_late_fees_1997": ("video_store_1997", "MULTAS DE ALQUILER · 1997"),
    "netflix_red_envelope_hub_1999": ("netflix_mailhub_1999", "SOBRES ROJOS · 1999"),
    "netflix_cinema_stream_modern": ("netflix_cinema_modern", "NETFLIX · HOY"),
    # Coca-Cola (1886 · Atlanta)
    "atlanta_pharmacy_1886": ("atlanta_pharmacy_1886", "FARMACIA JACOBS · 1886"),
    "atlanta_nine_glasses_1886": ("atlanta_soda_1886", "9 VASOS AL DÍA · 1886"),
    "atlanta_cursive_script_1886": ("atlanta_script_1886", "LOGO MANUSCRITO · 1886"),
    "cocacola_global_icon_modern": ("cocacola_modern", "COCA-COLA · HOY"),
    # Red Bull (1984 · Bangkok / Austria)
    "bangkok_night_market_1984": ("bangkok_market_1984", "BANGKOK · 1984"),
    "vienna_focus_group_1987": ("vienna_boardroom_1987", "EUROPA · 1987"),
    "london_club_bins_1987": ("london_club_1987", "CLUBES DE LONDRES · 1987"),
    "redbull_extreme_arena_modern": ("redbull_arena_modern", "RED BULL · HOY"),
}


def create_themed_backdrop(
    width: int, height: int, theme: str, scene_type: str, plate_text: str = ""
) -> Image.Image:
    """Renders ONLY bespoke historical era backdrops — strictly forbids generic fallback scenes."""
    if scene_type in FORBIDDEN_GENERIC_SCENES:
        raise ValueError(f"PROHIBIDO: escena genérica '{scene_type}' bloqueada por directriz KronoBrand.")
    if scene_type in SCENE_TO_ENV:
        env_style, default_sign = SCENE_TO_ENV[scene_type]
    elif scene_type.startswith("era_"):
        env_style, default_sign = scene_type, plate_text or "ARCHIVO HISTÓRICO"
    else:
        raise ValueError(f"PROHIBIDO: scene_type no registrado '{scene_type}'. Registra su escenario de época.")
    return _draw_era_environment(width, height, env_style, plate_text or default_sign)


def _draw_hook_banner(canvas: Image.Image, headline: str, progress: float, brand_style: Dict[str, Any], is_short: bool = True) -> None:
    if not headline or progress > 0.85:
        return
    boxes = compute_hud_boxes(canvas.width, canvas.height, is_last_beat=False)
    hx0, hy0, hx1, hy1 = boxes["hook_banner"]
    draw = ImageDraw.Draw(canvas)
    font = load_font(brand_style.get("header_role", "display"), 68 if is_short else 66)
    text = headline.upper().strip()
    tb = draw.textbbox((0, 0), text, font=font)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    x = max(hx0, (hx0 + hx1 - tw) // 2)
    y = hy0 + max(0, (hy1 - hy0 - th) // 2)
    hl_c = brand_style.get("caption_hl", AMBER_BRIGHT)
    draw.text((x + 4, y + 6), text, font=font, fill=(8, 12, 20, 190), stroke_width=9, stroke_fill=(8, 12, 20, 190))
    draw.text((x, y), text, font=font, fill=(*hl_c, 255), stroke_width=9, stroke_fill=(12, 16, 24, 255))


def _draw_subscribe_cta_pill(canvas: Image.Image, brand_style: Dict[str, Any], is_short: bool = True) -> None:
    """
    Renders the Subscribe CTA strictly inside its dedicated non-overlapping HUD band:
    - 9:16 Shorts: y = 1410..1474 (below captions, inside SAFE_Y_MAX=1480, 0px overlap!)
    - 16:9 Videos: top-right x = 1260..1856, y = 34..100 (0px overlap with wall sign, narrator, props, captions!)
    """
    boxes = compute_hud_boxes(canvas.width, canvas.height, is_last_beat=True)
    x0, y0, x1, y1 = boxes["cta_pill"]
    draw = ImageDraw.Draw(canvas)
    txt = "SUSCRÍBETE · ¿QUÉ MARCA SIGUE?"
    font = load_font("display", 28 if is_short else 26)
    tb = draw.textbbox((0, 0), txt, font=font)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    ac = brand_style.get("accent", AMBER_BRIGHT)
    draw.rounded_rectangle([x0 + 4, y0 + 5, x1 + 4, y1 + 5], radius=14, fill=(8, 12, 20, 145))
    draw.rounded_rectangle([x0, y0, x1, y1], radius=14, fill=(214, 48, 49, 248), outline=(*ac, 255), width=4)
    draw.text((x0 + (x1 - x0 - tw) // 2, y0 + (y1 - y0 - th) // 2 - 2), txt, font=font, fill=(*WHITE, 255))


def _apply_ken_burns(img: Image.Image, progress: float, zoom_range: float = 0.05, hook_punch: bool = False, pan_dir: int = 1) -> Image.Image:
    """
    Dynamic 2.2s micro-cut framing: switches camera framing cleanly at the midpoint of each beat
    so the viewer gets a fresh visual stimulus every ~2.2 seconds instead of staring at a static shot!
    """
    w, h = img.size
    if hook_punch:
        t = min(1.0, progress / 0.35)
        zoom = 1.15 - 0.13 * t
    else:
        # Sub-beat dynamic zoom punch on second half of beat (micro-cut every ~2.2s!)
        if progress < 0.50:
            local_p = progress / 0.50
            zoom = 1.02 + zoom_range * local_p
        else:
            local_p = (progress - 0.50) / 0.50
            zoom = 1.09 - 0.04 * local_p
    if zoom <= 1.001:
        return img
    nw, nh = int(round(w * zoom)), int(round(h * zoom))
    scaled = img.resize((nw, nh), Image.Resampling.BILINEAR)
    max_shift_x = max(0, (nw - w) // 2)
    shift_x = int(round((progress - 0.5) * 2.0 * min(max_shift_x, 24) * pan_dir))
    left = max(0, min(nw - w, (nw - w) // 2 + shift_x))
    top = (nh - h) // 2
    return scaled.crop((left, top, left + w, top + h))


def _scene_atmosphere_kind(scene_type: str) -> str:
    s = scene_type.lower()
    if any(k in s for k in ("bern_1954", "puget_sound", "stockton_mud", "ulsan_coast")):
        return "rain"
    if any(k in s for k in ("fire", "foundry", "ruined", "garage", "crash")):
        return "embers"
    if any(k in s for k in ("modern", "arena", "showroom", "stadium", "cinema", "hangar")):
        return "bokeh"
    return "dust"


def _draw_era_atmosphere_particles(
    canvas: Image.Image,
    scene_type: str,
    global_progress: float,
    brand_style: Dict[str, Any],
) -> None:
    """
    Studio-grade 2.5D animated atmosphere layer (rain, rising workshop embers,
    sunlit volumetric dust motes, or modern bokeh reflections) — 100% procedural $0.00 USD.
    """
    w, h = canvas.size
    kind = _scene_atmosphere_kind(scene_type)
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    ac = brand_style.get("accent", AMBER_BRIGHT)

    if kind == "rain":
        # Crisp diagonal cinematic rainfall streaks
        for i in range(34):
            seed = (i * 197 + 41) % 997
            x = int(((seed * 13 + global_progress * w * 0.45) % (w + 120)) - 60)
            y = int(((seed * 29 + global_progress * h * 3.8) % (h + 160)) - 80)
            length = 34 + (i % 4) * 14
            od.line([(x, y), (x - 14, y + length)], fill=(210, 228, 245, 92), width=2)
    elif kind == "embers":
        # Warm rising workshop/fire sparks with soft glow
        for i in range(26):
            seed = (i * 223 + 17) % 991
            base_x = (seed * 17) % w
            x = int(base_x + math.sin(global_progress * math.tau * 2.5 + i) * 28)
            y = int(h - ((seed * 23 + global_progress * h * 1.65) % (h + 80)))
            r = 3 + (i % 4) * 2
            od.ellipse([x - r * 2, y - r * 2, x + r * 2, y + r * 2], fill=(255, 148, 36, 55))
            od.ellipse([x - r, y - r, x + r, y + r], fill=(255, 224, 140, 175))
    elif kind == "bokeh":
        # Subtle modern architectural light orbs & diagonal light beam
        od.polygon([(int(w * 0.62), 0), (int(w * 0.88), 0), (int(w * 0.54), h), (int(w * 0.24), h)], fill=(*ac, 18))
        for i in range(16):
            seed = (i * 151 + 83) % 977
            x = int(((seed * 19 + math.sin(global_progress * math.tau + i) * 35) % w))
            y = int(((seed * 31 + math.cos(global_progress * math.tau * 0.7 + i) * 24) % int(h * 0.72)))
            r = 12 + (i % 5) * 8
            od.ellipse([x - r, y - r, x + r, y + r], fill=(255, 248, 230, 26))
    else:
        # Sunlit historical room volumetric dust motes + soft diagonal light shaft
        od.polygon([(int(w * 0.08), 0), (int(w * 0.34), 0), (int(w * 0.68), h), (int(w * 0.36), h)], fill=(255, 242, 206, 16))
        for i in range(24):
            seed = (i * 179 + 53) % 983
            x = int(((seed * 23 + global_progress * 110) % w))
            y = int(((seed * 37 + math.sin(global_progress * math.tau * 1.5 + i) * 30) % int(h * 0.78)))
            r = 2 + (i % 3) * 2
            od.ellipse([x - r, y - r, x + r, y + r], fill=(255, 244, 212, 78))

    canvas.alpha_composite(overlay)


def _draw_chrono_progress_bar(canvas: Image.Image, global_progress: float, brand_style: Dict[str, Any]) -> None:
    """
    Subtle 6px chronological retention progress bar placed cleanly outside all HUD boxes
    (y=206 on 9:16 Shorts, y=12 on 16:9 Videos — 0px overlap guaranteed).
    """
    w, h = canvas.size
    is_short = h > w
    x0 = SAFE_X_MIN + 20 if is_short else 64
    x1 = SAFE_X_MAX - 20 if is_short else w - 64
    y0 = 158 if is_short else 8
    bar_h = 6
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle([x0, y0, x1, y0 + bar_h], radius=3, fill=(20, 26, 38, 130))
    fill_x = x0 + max(8, int((x1 - x0) * max(0.0, min(1.0, global_progress))))
    ac = brand_style.get("caption_hl", AMBER_BRIGHT)
    draw.rounded_rectangle([x0, y0, fill_x, y0 + bar_h], radius=3, fill=(*ac, 235))


def _apply_scene_cut_polish(canvas: Image.Image, beat_progress: float) -> None:
    """Soft studio fade-in on the first ~10% of each beat so cuts feel smooth and cinematic."""
    if beat_progress >= 0.09:
        return
    alpha = int((1.0 - beat_progress / 0.09) * 85)
    if alpha > 2:
        veil = Image.new("RGBA", canvas.size, (10, 14, 22, alpha))
        canvas.alpha_composite(veil)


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
    Composes a 100% bespoke historical 2.5D frame using ONLY the active brand's era room,
    props, color palette, typography, Alter Ego Stickman 2.5D, and non-overlapping Subscribe CTA.
    """
    w, h = backdrop.size
    is_short = h > w
    scene_type = beat.get("scene_type", "")
    if scene_type in FORBIDDEN_GENERIC_SCENES or not scene_type:
        raise ValueError(f"PROHIBIDO: escena genérica '{scene_type}' en compose_frame.")

    anchor_prop = script.get("anchor_prop", "custom")
    brand_style = get_brand_style(script)
    frame = backdrop.copy()
    # Apply 2.5D era atmosphere particles (rain, sparks, sunlit dust, or modern bokeh)
    _draw_era_atmosphere_particles(frame, scene_type, global_progress, brand_style)

    floor_y = int(h * 0.69) if is_short else int(h * 0.78)
    bob = int(round(math.sin(global_progress * math.tau * 5.0) * 5))
    # Smooth cubic ease-out entrance on the first 12% of each beat + subtle 2.5D foreground parallax
    enter_t = min(1.0, beat_progress / 0.12)
    ease_out = 1.0 - (1.0 - enter_t) ** 3
    enter_dx = int(round((1.0 - ease_out) * 28))
    parallax_fg = int(round((beat_progress - 0.5) * 14))
    narr_h = int(h * 0.46) if is_short else int(h * 0.58)
    nx_left = (95 if is_short else 210) - enter_dx + parallax_fg
    prop_cx = (640 if is_short else 1280) + enter_dx - parallax_fg
    prop_cy = int(h * 0.52) if is_short else int(h * 0.50)

    # --- ADIDAS VS PUMA 1948 BESPOKE COMPOSITIONS ---
    if scene_type == "dassler_laundry_workshop_1948":
        sprite = narrator_engine.get_pose(beat.get("pose", "frontal"), narr_h)
        frame.alpha_composite(sprite, (nx_left, floor_y - int(narr_h * 0.78) + bob))
        _draw_wooden_bench(frame, int(h * 0.59), wood_top=(148, 108, 70), wood_front=(94, 66, 42))
        _draw_dassler_cleat_boot(frame, prop_cx, int(h * 0.53), scale=0.88 if is_short else 1.05, brand_side="adidas")

    elif scene_type == "aurach_river_divided_town_1948":
        _draw_split_factory_emblem(frame, prop_cx, prop_cy - 30, beat_progress)
        sprite = narrator_engine.get_pose(beat.get("pose", "tres_cuartos"), narr_h)
        ny = floor_y - narr_h + 100
        _draw_ground_shadow(frame, nx_left + sprite.width // 2, ny + narr_h - 14, int(sprite.width * 0.42), 24)
        frame.alpha_composite(sprite, (nx_left, ny))

    elif scene_type == "brother_feud_courthouse_1948":
        sprite = narrator_engine.get_pose("espalda", narr_h)
        frame.alpha_composite(sprite, (nx_left, floor_y - int(narr_h * 0.76)))
        _draw_desk_dossier(frame, int(h * 0.59), "DIVIDIDOS · 1948", CRIMSON)

    elif scene_type == "bern_1954_cleats_stadium":
        _draw_dassler_cleat_boot(frame, prop_cx, prop_cy + 10, scale=0.95 if is_short else 1.15, brand_side="adidas")
        sprite = narrator_engine.get_pose("revelacion", narr_h)
        ny = floor_y - narr_h + 105
        _draw_ground_shadow(frame, nx_left + sprite.width // 2, ny + narr_h - 14, int(sprite.width * 0.42), 24)
        frame.alpha_composite(sprite, (nx_left, ny))

    elif scene_type == "adidas_puma_global_arena":
        _draw_split_factory_emblem(frame, prop_cx, prop_cy - 40, beat_progress)
        sprite = narrator_engine.get_pose(beat.get("pose", "frontal"), narr_h)
        ny = floor_y - narr_h + 105
        _draw_ground_shadow(frame, nx_left + sprite.width // 2, ny + narr_h - 14, int(sprite.width * 0.42), 24)
        frame.alpha_composite(sprite, (nx_left, ny))

    # --- LAMBORGHINI 1963 BESPOKE COMPOSITIONS ---
    elif scene_type == "italian_courtyard_ferrari":
        _draw_ferrari_red_car_1963(frame, prop_cx, floor_y - 35)
        sprite = narrator_engine.get_pose(beat.get("pose", "frontal"), narr_h)
        frame.alpha_composite(sprite, (nx_left, floor_y - narr_h + 105))

    elif scene_type == "italian_garage_clutch":
        sprite = narrator_engine.get_pose(beat.get("pose", "tres_cuartos"), narr_h)
        frame.alpha_composite(sprite, (nx_left, floor_y - int(narr_h * 0.78) + bob))
        _draw_wooden_bench(frame, int(h * 0.59), wood_top=(118, 92, 66), wood_front=(76, 58, 42))
        _draw_clutch_gear_prop(frame, prop_cx, int(h * 0.53), 150, broken=True, rot=beat_progress * 0.5)

    elif scene_type == "maranello_confrontation":
        sprite = narrator_engine.get_pose("espalda", narr_h)
        frame.alpha_composite(sprite, (nx_left, floor_y - int(narr_h * 0.76)))
        _draw_desk_dossier(frame, int(h * 0.59), "SOLO TRACTORES", FERRARI_RED)

    elif scene_type == "v12_blueprint_design":
        _draw_v12_engine_prop(frame, prop_cx, int(h * 0.42), 520 if is_short else 720, 270, beat_progress)
        sprite = narrator_engine.get_pose("revelacion", narr_h)
        frame.alpha_composite(sprite, (nx_left, floor_y - narr_h + 105))

    elif scene_type == "lamborghini_showroom_modern":
        _draw_lamborghini_supercar_showroom(frame, prop_cx, floor_y - 30, beat_progress)
        sprite = narrator_engine.get_pose(beat.get("pose", "revelacion"), narr_h)
        frame.alpha_composite(sprite, (nx_left, floor_y - narr_h + 105))

    # --- HYUNDAI 1973 BESPOKE COMPOSITIONS ---
    elif scene_type == "bank_desk_intro":
        sprite = narrator_engine.get_pose("frontal", narr_h)
        frame.alpha_composite(sprite, (nx_left, floor_y - int(narr_h * 0.76) + bob))
        _draw_desk_dossier(frame, int(h * 0.60), "LONDRES", AMBER)
        _draw_banknote_500_won(frame, 265 if is_short else 660, int(h * 0.64), 320, 165, tilt_px=bob // 2)

    elif scene_type in ("banknote_closeup_desk", "banknote_500_table"):
        _draw_desk_dossier(frame, int(h * 0.56), "500 WON", AMBER)
        _draw_banknote_500_won(frame, w // 2, int(h * 0.46), 700 if is_short else 760, 355, tilt_px=int(math.sin(beat_progress * math.tau) * 6))

    elif scene_type == "empty_coast":
        sprite = narrator_engine.get_pose("tres_cuartos", narr_h)
        frame.alpha_composite(sprite, (nx_left + 20, floor_y - narr_h + 105))

    elif scene_type == "bank_rejected":
        sprite = narrator_engine.get_pose("espalda", narr_h)
        frame.alpha_composite(sprite, (nx_left, floor_y - int(narr_h * 0.76)))
        _draw_desk_dossier(frame, int(h * 0.59), "RECHAZADO", CRIMSON)

    elif scene_type in ("shipyard_approved", "shipyard_loop"):
        _draw_supertanker_in_drydock(frame, int(h * 0.62), beat_progress)
        sprite = narrator_engine.get_pose(beat.get("pose", "revelacion"), narr_h)
        frame.alpha_composite(sprite, (nx_left, floor_y - narr_h + 105))

    # --- NIKE 1971 BESPOKE COMPOSITIONS ---
    elif scene_type == "kitchen_waffle_1971":
        sprite = narrator_engine.get_pose(beat.get("pose", "frontal"), narr_h)
        frame.alpha_composite(sprite, (nx_left, floor_y - int(narr_h * 0.76) + bob))
        _draw_wooden_bench(frame, int(h * 0.60), wood_top=(216, 186, 140), wood_front=(164, 134, 96))
        _draw_waffle_iron_prop(frame, prop_cx, int(h * 0.54), 250, ruined=False)

    elif scene_type == "kitchen_waffle_ruined_1971":
        sprite = narrator_engine.get_pose("espalda", narr_h)
        frame.alpha_composite(sprite, (nx_left, floor_y - int(narr_h * 0.76)))
        _draw_wooden_bench(frame, int(h * 0.59), wood_top=(216, 186, 140), wood_front=(164, 134, 96))
        _draw_waffle_iron_prop(frame, prop_cx, int(h * 0.52), 285, ruined=True)

    elif scene_type in ("oregon_track_1971", "waffle_sole_blueprint_1971", "nike_stadium_modern"):
        _draw_waffle_sole_shoe(frame, prop_cx, prop_cy, scale=0.88 if is_short else 1.08)
        sprite = narrator_engine.get_pose(beat.get("pose", "revelacion"), narr_h)
        frame.alpha_composite(sprite, (nx_left, floor_y - narr_h + 105))

    # --- ALL OTHER BESPOKE BRAND SCENES (NINTENDO, IKEA, MERCEDES, AUDI, ZARA, CAT, BOEING, LEGO, NETFLIX, COCA-COLA, RED BULL, ERA_*) ---
    else:
        sprite = narrator_engine.get_pose(beat.get("pose", "frontal"), narr_h)
        ny = floor_y - narr_h + 105
        _draw_ground_shadow(frame, nx_left + sprite.width // 2, ny + narr_h - 14, int(sprite.width * 0.42), 24)
        frame.alpha_composite(sprite, (nx_left, ny + bob // 2))
        _draw_bespoke_brand_prop(
            frame,
            prop_cx,
            prop_cy,
            anchor_prop,
            script.get("anchor_prop_label", script.get("brand", "")),
            beat_progress,
        )

    is_first_beat = beat.get("id", "").startswith("01_")
    is_last_beat = (beat.get("id") == script["beats"][-1].get("id")) if script.get("beats") else False
    beat_idx = 0
    for bi, b in enumerate(script.get("beats", [])):
        if b.get("id") == beat.get("id"):
            beat_idx = bi
            break
    frame = _apply_ken_burns(
        frame,
        beat_progress,
        zoom_range=0.04,
        hook_punch=is_first_beat,
        pan_dir=(1 if beat_idx % 2 == 0 else -1),
    )
    if not is_first_beat:
        _apply_scene_cut_polish(frame, beat_progress)

    _draw_chrono_progress_bar(frame, global_progress, brand_style)

    if is_first_beat:
        _draw_hook_banner(frame, script.get("thumbnail_headline", ""), beat_progress, brand_style, is_short)

    if global_progress <= 0.992:
        _draw_viral_captions(
            frame,
            beat.get("narration", ""),
            beat.get("highlight_words", []),
            beat_progress,
            brand_style,
            is_short=is_short,
            is_last_beat=is_last_beat,
        )

    if is_last_beat:
        _draw_subscribe_cta_pill(frame, brand_style, is_short=is_short)

    return frame.convert("RGB")


def generate_thumbnail(
    script: Dict[str, Any],
    narrator_engine: Narrator25DEngine,
    output_path: Path,
    mode: str = "short",
) -> Path:
    is_short = mode == "short"
    w, h = (1080, 1920) if is_short else (1280, 720)
    first_scene = script["beats"][0].get("scene_type", "")
    brand_style = get_brand_style(script)
    canvas = create_themed_backdrop(w, h, script.get("visual_theme", ""), first_scene, plate_text=script.get("era_label", ""))
    draw = ImageDraw.Draw(canvas)
    hl_c = brand_style.get("caption_hl", AMBER_BRIGHT)

    if is_short:
        _draw_bespoke_brand_prop(canvas, 680, 960, script.get("anchor_prop", "custom"), script.get("anchor_prop_label", ""), 0.25)
        sprite = narrator_engine.get_pose("revelacion", 860)
        _draw_ground_shadow(canvas, 240, 1290, 115, 24)
        canvas.alpha_composite(sprite, (85, 435))
        draw.text((85, 1340), script["brand"].upper(), font=load_font("display", 86), fill=(*hl_c, 255), stroke_width=10, stroke_fill=(12, 16, 24, 255))
    else:
        # 16:9 Long/Medium Thumbnail: Avatar 3D Principal (left) + Brand's Bespoke Prop (right) + Auto-fit Title
        badge = narrator_engine.get_avatar_badge(diameter=360)
        canvas.alpha_composite(badge, (56, 200))
        _draw_bespoke_brand_prop(canvas, 900, 485, script.get("anchor_prop", "custom"), script.get("anchor_prop_label", ""), 0.25)
        max_tw = w - 455 - 45
        t_sz = 82
        t_font = load_font("display", t_sz)
        while t_sz > 36 and (draw.textbbox((0, 0), script["brand"].upper(), font=t_font)[2]) > max_tw:
            t_sz -= 4
            t_font = load_font("display", t_sz)
        h_sz = 54
        h_text = script.get("thumbnail_headline", "EL ORIGEN").upper()
        h_font = load_font("display", h_sz)
        while h_sz > 28 and (draw.textbbox((0, 0), h_text, font=h_font)[2]) > max_tw:
            h_sz -= 4
            h_font = load_font("display", h_sz)
        draw.text((455, 115), script["brand"].upper(), font=t_font, fill=(*hl_c, 255), stroke_width=9, stroke_fill=(12, 16, 24, 255))
        draw.text((455, 212), h_text, font=h_font, fill=(*WHITE, 255), stroke_width=7, stroke_fill=(12, 16, 24, 255))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(output_path, "JPEG", quality=92)
    return output_path
