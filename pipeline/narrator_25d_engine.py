#!/usr/bin/env python3
"""
narrator_25d_engine.py — Motor de Identidad Dual de Proyecto KronoBrand.
- Recorta automáticamente las 5 vistas del Alter Ego Narrador 2.5D desde
  01_Identidad_y_Marketing/assets/personaje_25d_5_vistas_kronobrand.jpg
  (frontal, tres_cuartos, perfil_caminata, espalda, revelacion).
- Remueve el fondo pergamino por flood-fill desde los bordes (preservando intacta
  la camisa blanca y el pin dorado KB en la solapa).
- Entrega el Avatar 3D Principal en medalla circular dorada para intros/cierres y
  miniaturas de Documentales Largos.
"""

from __future__ import annotations

import math
from collections import deque
from pathlib import Path
from typing import Dict, Tuple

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


def _remove_bg_floodfill(img_rgb: Image.Image, tolerance: float = 36.0) -> Image.Image:
    """
    Removes uniform parchment background via border-seeded BFS flood-fill.
    Keeps internal white shirt and bright lapel pin 100% opaque.
    Also softens the ground ellipse shadow under the shoes cleanly.
    """
    w, h = img_rgb.size
    rgba = img_rgb.convert("RGBA")
    px = rgba.load()

    # Sample background color from top-left corner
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

    # Ground shadow color tolerance (slightly darker beige near feet y > 82% height)
    shadow_y = int(h * 0.82)

    while q:
        x, y = q.popleft()
        idx = y * w + x
        if visited[idx]:
            continue
        r, g, b, _ = px[x, y]
        d = _color_dist((r, g, b), bg_ref)

        # Allow slightly wider warm-beige tolerance near the bottom shadow ellipse
        is_warm_shadow = (
            y >= shadow_y
            and r > 175
            and g > 168
            and b > 152
            and abs(r - g) < 18
            and (r - b) >= 4
            and (r - b) <= 28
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

    # Soften 1px anti-alias fringe
    alpha = rgba.split()[3].filter(ImageFilter.GaussianBlur(radius=0.6))
    rgba.putalpha(alpha)

    # Tight crop to non-transparent pixels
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
        all_cached = all((self.cache_dir / f"{pose}.png").exists() for pose in POSE_ORDER)
        if all_cached:
            for pose in POSE_ORDER:
                self.sprites[pose] = Image.open(self.cache_dir / f"{pose}.png").convert("RGBA")
            return

        if not self.spritesheet_path.exists():
            raise FileNotFoundError(f"Hoja de 5 vistas no encontrada: {self.spritesheet_path}")

        sheet = Image.open(self.spritesheet_path).convert("RGB")
        sw, sh = sheet.size
        # 5 evenly spaced horizontal columns
        slice_w = sw / 5.0
        for idx, pose in enumerate(POSE_ORDER):
            x0 = int(round(idx * slice_w))
            x1 = int(round((idx + 1) * slice_w))
            sub = sheet.crop((x0, 0, x1, sh))
            sprite = _remove_bg_floodfill(sub, tolerance=38.0)
            out_file = self.cache_dir / f"{pose}.png"
            sprite.save(out_file, "PNG")
            self.sprites[pose] = sprite

    def get_pose(self, pose_name: str, target_height: int) -> Image.Image:
        key = pose_name if pose_name in self.sprites else "frontal"
        base = self.sprites[key]
        scale = target_height / float(base.height)
        new_w = max(1, int(round(base.width * scale)))
        return base.resize((new_w, target_height), Image.Resampling.LANCZOS)

    @staticmethod
    def get_avatar_badge(diameter: int = 156, ring_color: Tuple[int, int, int] = (245, 158, 11)) -> Image.Image:
        """Returns circular Avatar 3D Principal badge with Amber Chrono golden ring."""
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
