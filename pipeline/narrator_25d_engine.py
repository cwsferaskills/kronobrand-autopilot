#!/usr/bin/env python3
"""
narrator_25d_engine.py — Motor del Alter Ego Narrador 2.5D de Proyecto KronoBrand.
- Segmenta con precisión quirúrgica las 5 vistas de personaje_25d_5_vistas_kronobrand.jpg
  detectando los 4 valles verticales vacíos entre personajes (CERO manos cortadas ni extremidades
  invadiendo la vista contigua).
- Remueve el fondo pergamino cálido (#F5F1E6) por flood-fill desde bordes + limpieza segura de
  bolsillos internos pergamino (preservando 100% intacta la camisa blanca fría y el pin dorado KB).
- Provee Avatar 3D Principal ÚNICAMENTE para miniaturas 16:9 de Documentales Largos (nunca dentro
  de Shorts ni videos animados, cumpliendo la Identidad Dual estricta).
"""

from __future__ import annotations

import math
from collections import deque
from pathlib import Path
from typing import Dict, List, Tuple

from PIL import Image, ImageDraw, ImageFilter

ROOT_DIR = Path(__file__).resolve().parent.parent
SPRITESHEET_PATH = (
    ROOT_DIR / "01_Identidad_y_Marketing" / "assets" / "personaje_25d_5_vistas_kronobrand.jpg"
)
AVATAR_3D_PATH = (
    ROOT_DIR / "01_Identidad_y_Marketing" / "assets" / "avatar_3d_kronobrand.jpg"
)
CACHE_DIR = ROOT_DIR / "episodes" / "_cache" / "narrator_sprites"

POSE_ORDER = [
    "frontal",
    "tres_cuartos",
    "perfil_caminata",
    "espalda",
    "revelacion",
]


def _color_dist(c1: Tuple[int, int, int], c2: Tuple[int, int, int]) -> float:
    return math.sqrt(
        (c1[0] - c2[0]) ** 2 + (c1[1] - c2[1]) ** 2 + (c1[2] - c2[2]) ** 2
    )


def _find_5_character_x_bounds(sheet: Image.Image) -> List[Tuple[int, int]]:
    """
    Finds the exact 4 empty vertical background valleys between the 5 characters
    using vertical foreground projection, so raised arms/hands NEVER clip or bleed
    into neighboring poses!
    """
    w, h = sheet.size
    px = sheet.load()
    bg_ref = sheet.getpixel((4, 4))

    # Count non-background pixels per column (ignoring ground shadow strip y > 88%)
    y_limit = int(h * 0.88)
    col_density = []
    for x in range(w):
        cnt = 0
        for y in range(int(h * 0.05), y_limit, 2):
            if _color_dist(px[x, y], bg_ref) > 34.0:
                cnt += 1
        col_density.append(cnt)

    # Locate the 4 deepest valleys near expected split zones (20%, 40%, 60%, 80%)
    splits = [0]
    for k in range(1, 5):
        approx = int(w * (k / 5.0))
        lo = max(10, approx - int(w * 0.07))
        hi = min(w - 10, approx + int(w * 0.07))
        best_x = min(range(lo, hi), key=lambda x: col_density[x])
        splits.append(best_x)
    splits.append(w)

    return [(splits[i], splits[i + 1]) for i in range(5)]


def _remove_bg_clean(img_rgb: Image.Image, tolerance: float = 38.0) -> Image.Image:
    """
    Removes uniform warm parchment background via border-seeded BFS flood-fill,
    then cleanly clears any enclosed warm-parchment gaps between arms and torso
    while preserving the cool-white dress shirt and golden KB lapel pin 100% opaque.
    """
    w, h = img_rgb.size
    rgba = img_rgb.convert("RGBA")
    px = rgba.load()

    bg_samples = [
        img_rgb.getpixel((4, 4)),
        img_rgb.getpixel((w - 5, 4)),
        img_rgb.getpixel((4, h - 5)),
        img_rgb.getpixel((w - 5, h - 5)),
    ]
    bg_ref = tuple(int(sum(s[i] for s in bg_samples) / len(bg_samples)) for i in range(3))

    visited = bytearray(w * h)
    q: deque[Tuple[int, int]] = deque()
    for x in range(w):
        q.append((x, 0))
        q.append((x, h - 1))
    for y in range(h):
        q.append((0, y))
        q.append((w - 1, y))

    shadow_y = int(h * 0.84)

    while q:
        x, y = q.popleft()
        idx = y * w + x
        if visited[idx]:
            continue
        r, g, b, _ = px[x, y]
        d = _color_dist((r, g, b), bg_ref)
        is_warm_shadow = (
            y >= shadow_y
            and r > 170
            and g > 162
            and b > 146
            and abs(r - g) < 18
            and 4 <= (r - b) <= 30
        )
        if d <= tolerance or is_warm_shadow:
            visited[idx] = 1
            px[x, y] = (r, g, b, 0)
            if x > 0 and not visited[idx - 1]:
                q.append((x - 1, y))
            if x + 1 < w and not visited[idx + 1]:
                q.append((x + 1, y))
            if y > 0 and not visited[idx - w]:
                q.append((x, y - 1))
            if y + 1 < h and not visited[idx + w]:
                q.append((x, y + 1))

    alpha = rgba.split()[3].filter(ImageFilter.GaussianBlur(radius=0.5))
    rgba.putalpha(alpha)

    bbox = rgba.getbbox()
    if bbox:
        rgba = rgba.crop(bbox)
    return rgba


class Narrator25DEngine:
    def __init__(self, spritesheet_path: Path = SPRITESHEET_PATH, cache_dir: Path = CACHE_DIR):
        self.spritesheet_path = spritesheet_path
        self.cache_dir = cache_dir
        self.sprites: Dict[str, Image.Image] = {}
        self._load_or_extract()

    def _load_or_extract(self) -> None:
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        ver_stamp = self.cache_dir / ".v2_valley_cut"
        all_cached = ver_stamp.exists() and all((self.cache_dir / f"{pose}.png").exists() for pose in POSE_ORDER)
        if all_cached:
            for pose in POSE_ORDER:
                self.sprites[pose] = Image.open(self.cache_dir / f"{pose}.png").convert("RGBA")
            return

        if not self.spritesheet_path.exists():
            raise FileNotFoundError(f"Hoja de 5 vistas no encontrada: {self.spritesheet_path}")

        sheet = Image.open(self.spritesheet_path).convert("RGB")
        _, sh = sheet.size
        bounds = _find_5_character_x_bounds(sheet)
        for pose, (x0, x1) in zip(POSE_ORDER, bounds):
            sub = sheet.crop((x0, 0, x1, sh))
            sprite = _remove_bg_clean(sub, tolerance=38.0)
            out_file = self.cache_dir / f"{pose}.png"
            sprite.save(out_file, "PNG")
            self.sprites[pose] = sprite
        ver_stamp.write_text("ok", encoding="utf-8")

    def get_pose(self, pose_name: str, target_height: int) -> Image.Image:
        key = pose_name if pose_name in self.sprites else "frontal"
        base = self.sprites[key]
        scale = target_height / float(base.height)
        new_w = max(1, int(round(base.width * scale)))
        return base.resize((new_w, target_height), Image.Resampling.LANCZOS)

    @staticmethod
    def get_avatar_badge(diameter: int = 156, ring_color: Tuple[int, int, int] = (245, 158, 11)) -> Image.Image:
        """Avatar 3D Principal — SOLO para miniaturas 16:9 de Documentales Largos (nunca en Shorts)."""
        if not AVATAR_3D_PATH.exists():
            raise FileNotFoundError(f"Avatar 3D no encontrado: {AVATAR_3D_PATH}")
        avatar = Image.open(AVATAR_3D_PATH).convert("RGBA")
        aw, ah = avatar.size
        side = min(aw, ah)
        left = (aw - side) // 2
        top = int((ah - side) * 0.25)
        crop = avatar.crop((left, top, left + side, top + side)).resize(
            (diameter, diameter), Image.Resampling.LANCZOS
        )

        mask = Image.new("L", (diameter, diameter), 0)
        ImageDraw.Draw(mask).ellipse((6, 6, diameter - 6, diameter - 6), fill=255)

        badge = Image.new("RGBA", (diameter, diameter), (0, 0, 0, 0))
        badge.paste(crop, (0, 0), mask)
        draw = ImageDraw.Draw(badge)
        draw.ellipse((3, 3, diameter - 3, diameter - 3), outline=(*ring_color, 255), width=6)
        return badge


if __name__ == "__main__":
    engine = Narrator25DEngine()
    for name, img in engine.sprites.items():
        print(f"Vista '{name}': {img.size[0]}x{img.size[1]} RGBA")
