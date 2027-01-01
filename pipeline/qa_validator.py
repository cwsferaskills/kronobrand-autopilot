#!/usr/bin/env python3
"""
qa_validator.py — Gate Constitucional de Auto-Inspección Visual, Geométrica y Editorial de KronoBrand.
Directrices OBLIGATORIAS (bloqueo duro si alguna falla):
1. Resolución exacta (1080x1920 Shorts, 1920x1080 Videos Medianos y Documentales).
2. Duración en rango y volumen de audio > -42.0 dB.
3. Auto-inspección de luminancia en fotogramas muestreados (15%, 50%, 85%).
4. PROHIBICIÓN ABSOLUTA DE ESCENAS GENÉRICAS (FORBIDDEN_GENERIC_SCENES) y fuga de matriz entre marcas.
5. VERIFICACIÓN GEOMÉTRICA DE CERO SUPERPOSICIÓN DEL CTA DE SUSCRIPCIÓN:
   Verifica que el rectángulo de la píldora de suscripción tenga 0% de intersección con
   el rótulo de época, el gancho, el escenario/props y los subtítulos.
6. Auditoría de retención (@vivedelotuyo) y escudo Inauthentic Content.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Tuple

from PIL import Image

from _pure_mp4_muxer import probe_mp4_pure
from script_engine import CONFIG_PATH, audit_script, load_json
from visual_3d_cutaway import FORBIDDEN_GENERIC_SCENES, SCENE_TO_ENV, compute_hud_boxes


def _boxes_overlap(a: Tuple[int, int, int, int], b: Tuple[int, int, int, int]) -> bool:
    if a == (0, 0, 0, 0) or b == (0, 0, 0, 0):
        return False
    return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])


def audit_cta_non_overlap(width: int, height: int) -> Dict[str, Any]:
    """Verifies mathematically that the Subscribe CTA pill NEVER overlaps any other HUD or stage graphic."""
    boxes = compute_hud_boxes(width, height, is_last_beat=True)
    cta = boxes["cta_pill"]
    collisions: List[str] = []
    for name in ("wall_sign", "hook_banner", "stage_zone", "captions_zone"):
        if _boxes_overlap(cta, boxes[name]):
            collisions.append(f"PROHIBIDO: CTA de suscripción {cta} se superpone con '{name}' {boxes[name]}.")
    return {"passed": len(collisions) == 0, "cta_box": cta, "collisions": collisions}


def _probe_with_ffmpeg(video_path: Path, frames_dir: Path) -> Dict[str, Any]:
    ffprobe_bin = shutil.which("ffprobe")
    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffprobe_bin or not ffmpeg_bin:
        raise RuntimeError("ffmpeg/ffprobe no disponibles")

    probe_out = subprocess.check_output(
        [
            ffprobe_bin,
            "-v",
            "error",
            "-show_entries",
            "format=duration:stream=codec_type,width,height",
            "-of",
            "json",
            str(video_path),
        ],
        text=True,
    )
    info = json.loads(probe_out)
    duration = float(info.get("format", {}).get("duration", 0.0))
    width, height, has_audio = 0, 0, False
    for st in info.get("streams", []):
        if st.get("codec_type") == "video":
            width = int(st.get("width", 0))
            height = int(st.get("height", 0))
        elif st.get("codec_type") == "audio":
            has_audio = True

    vol_proc = subprocess.run(
        [ffmpeg_bin, "-i", str(video_path), "-af", "volumedetect", "-f", "null", "-"],
        capture_output=True,
        text=True,
    )
    m = re.search(r"mean_volume:\s*([-\d.]+)\s*dB", vol_proc.stderr)
    mean_db = float(m.group(1)) if m else -99.0

    frames: List[str] = []
    for tag, frac in [("15", 0.15), ("50", 0.50), ("85", 0.85)]:
        ts = max(0.0, duration * frac)
        out_png = frames_dir / f"qa_frame_{tag}.png"
        subprocess.run(
            [ffmpeg_bin, "-y", "-ss", f"{ts:.3f}", "-i", str(video_path), "-frames:v", "1", str(out_png)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        if out_png.exists():
            frames.append(str(out_png))

    return {
        "duration": duration,
        "width": width,
        "height": height,
        "has_audio": has_audio,
        "audio_mean_db": mean_db,
        "frames": frames,
    }


def analyze_frame_luminance(frame_path: Path) -> Tuple[float, float, float]:
    gray = Image.open(frame_path).convert("L")
    hist = gray.histogram()
    total = float(sum(hist)) or 1.0
    overexposed = sum(hist[245:256]) / total
    dark = sum(hist[0:13]) / total
    mean_lum = sum(i * c for i, c in enumerate(hist)) / total
    return overexposed, dark, mean_lum


def audit_scene_text_alignment(script_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    HARD GATE:
    1. Rejects ANY forbidden generic scene (ZERO generic templates allowed!).
    2. Rejects unregistered scenes (must be in SCENE_TO_ENV or parametric 'era_*').
    3. Rejects cross-brand scene leaks (e.g., Hyundai scenes in Nike or Adidas vs Puma).
    4. Requires >= 3 distinct era rooms and a complete modern-day conclusion.
    """
    mismatches: List[str] = []
    brand = script_data.get("brand", "").lower()
    exclusive_sets = {
        "hyundai": {"bank_desk_intro", "banknote_closeup_desk", "banknote_500_table", "empty_coast", "bank_rejected", "turtle_ship_museum", "shipyard_approved", "shipyard_loop"},
        "lamborghini": {"italian_courtyard_ferrari", "italian_garage_clutch", "maranello_confrontation", "v12_blueprint_design", "lamborghini_showroom_modern"},
        "nike": {"kitchen_waffle_1971", "oregon_track_1971", "kitchen_waffle_ruined_1971", "waffle_sole_blueprint_1971", "nike_stadium_modern"},
        "adidas vs puma": {"dassler_laundry_workshop_1948", "aurach_river_divided_town_1948", "brother_feud_courthouse_1948", "bern_1954_cleats_stadium", "adidas_puma_global_arena"},
    }

    beats = script_data.get("beats", [])
    beats_checked = []
    distinct_scenes = set()
    for beat in beats:
        sc = beat.get("scene_type", "")
        distinct_scenes.add(sc)
        beats_checked.append({"id": beat.get("id"), "scene_type": sc, "narration": beat.get("narration")})

        if sc in FORBIDDEN_GENERIC_SCENES:
            mismatches.append(f"PROHIBIDO — Escena genérica detectada ('{sc}') en beat '{beat.get('id')}'.")
        elif sc not in SCENE_TO_ENV and not str(sc).startswith("era_"):
            mismatches.append(f"PROHIBIDO — Escena no registrada ('{sc}') en beat '{beat.get('id')}'.")

        for owner_brand, owner_scenes in exclusive_sets.items():
            if brand != owner_brand and sc in owner_scenes:
                mismatches.append(f"PROHIBIDO — Fuga de matriz '{owner_brand}' ('{sc}') usada en '{script_data.get('brand')}'.")

    if len(distinct_scenes) < 3:
        mismatches.append(f"Escasa variedad visual: solo {len(distinct_scenes)} escenarios históricos distintos (mínimo 3).")

    if beats:
        last_txt = beats[-1].get("narration", "").strip().lower()
        if last_txt.endswith("cuando") or last_txt.endswith("..."):
            mismatches.append(f"Cierre inconcluso prohibido en último beat: '{beats[-1].get('narration')}'.")

    return {
        "passed": len(mismatches) == 0,
        "beats_count": len(beats_checked),
        "distinct_scenes": len(distinct_scenes),
        "mismatches": mismatches,
        "beat_scene_map": beats_checked,
    }


def analyze_frame_difference(frame_a: Path, frame_b: Path) -> float:
    """Computes mean absolute pixel difference (0..255) between two sampled frames to detect frozen/identical video."""
    im_a = Image.open(frame_a).convert("L").resize((160, 160))
    im_b = Image.open(frame_b).convert("L").resize((160, 160))
    pa = list(im_a.getdata())
    pb = list(im_b.getdata())
    return sum(abs(x - y) for x, y in zip(pa, pb)) / float(len(pa) or 1)


def audit_cross_video_uniqueness(script_data: Dict[str, Any], allow_existing: bool = False) -> Dict[str, Any]:
    """
    HARD GATE: Compares every beat of the new script against ALL previously published scripts
    in strategy/script_archive.json AND blocks banned generic boilerplate phrases so two brands
    (e.g., Hyundai vs Mercedes-Benz) can NEVER share identical or templated dialogues!
    """
    errors: List[str] = []
    banned_boilerplate = [
        "el mercado de aquella época estaba dominado por gigantes establecidos",
        "las corporaciones dominantes controlaban la distribución",
        "los primeros intentos de",
        "en lugar de copiar lo que hacían los líderes del sector",
        "ese giro inesperado cambió las reglas del juego por completo",
    ]
    new_beats = script_data.get("beats", [])
    new_brand = str(script_data.get("brand", "")).strip()
    new_sets: List[Tuple[str, set]] = []

    for b in new_beats:
        txt = " ".join(str(b.get("narration", "")).lower().split())
        for bp in banned_boilerplate:
            if bp in txt:
                errors.append(f"PROHIBIDO — Frase de plantilla genérica detectada en '{b.get('id')}': '{bp}'.")
        words = {w.strip(".,;:¡!¿?\"'") for w in txt.split() if len(w.strip(".,;:¡!¿?\"'")) > 3}
        new_sets.append((str(b.get("id", "?")), words))

    if not allow_existing:
        archive_path = Path(__file__).resolve().parent.parent / "strategy" / "script_archive.json"
        if archive_path.exists():
            archive = load_json(archive_path)
            for prev in archive.get("scripts", []):
                prev_brand = str(prev.get("brand", ""))
                if prev_brand.lower() == new_brand.lower():
                    continue
                prev_word_sets = [set(ws) for ws in prev.get("beat_word_sets", [])]
                overlap_hits = 0
                for bid, w_new in new_sets:
                    if not w_new:
                        continue
                    for w_prev in prev_word_sets:
                        if not w_prev:
                            continue
                        jaccard = len(w_new & w_prev) / float(len(w_new | w_prev))
                        if jaccard >= 0.50:
                            overlap_hits += 1
                            break
                if overlap_hits >= 2:
                    errors.append(
                        f"PROHIBIDO — Diálogo duplicado entre marcas: '{new_brand}' comparte {overlap_hits} beats "
                        f"similares (>=50%) con el video ya publicado de '{prev_brand}'."
                    )

    return {"passed": len(errors) == 0, "errors": errors}


def audit_intra_video_uniqueness(script_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    HARD GATE: Prevents ANY video (Short, Medium, or Long) from repeating beats/paragraphs
    internally (e.g., repeating the script at the 50% halfway mark).
    Checks exact duplicates AND Jaccard lexical similarity (>0.58) across all beat pairs.
    """
    beats = script_data.get("beats", [])
    errors: List[str] = []
    norm_texts: List[Tuple[str, str, set]] = []
    for b in beats:
        bid = str(b.get("id", "?"))
        txt = " ".join(str(b.get("narration", "")).lower().split())
        words = {w.strip(".,;:¡!¿?\"'") for w in txt.split() if len(w.strip(".,;:¡!¿?\"'")) > 3}
        norm_texts.append((bid, txt, words))

    for i in range(len(norm_texts)):
        bid_i, txt_i, w_i = norm_texts[i]
        for j in range(i + 1, len(norm_texts)):
            bid_j, txt_j, w_j = norm_texts[j]
            if txt_i and txt_i == txt_j:
                errors.append(f"PROHIBIDO — Repetición exacta dentro del mismo video entre beats '{bid_i}' y '{bid_j}'.")
            elif w_i and w_j:
                jaccard = len(w_i & w_j) / float(len(w_i | w_j))
                if jaccard >= 0.58:
                    errors.append(
                        f"PROHIBIDO — Repetición de guion ({jaccard:.0%} similitud) dentro del mismo video entre '{bid_i}' y '{bid_j}'."
                    )
    return {"passed": len(errors) == 0, "beats_checked": len(beats), "errors": errors}


def audit_anti_duplicate(script_data: Dict[str, Any], mode: str, allow_existing: bool = False) -> Dict[str, Any]:
    """HARD GATE: Blocks publishing any brand or title already recorded in strategy/topic_ledger.json."""
    if allow_existing:
        return {"passed": True, "skipped": True, "errors": []}
    ledger_path = Path(__file__).resolve().parent.parent / "strategy" / "topic_ledger.json"
    if not ledger_path.exists():
        return {"passed": True, "errors": []}
    ledger = load_json(ledger_path)
    brand = str(script_data.get("brand", "")).strip()
    title = str(script_data.get("youtube_title", "")).strip()
    errors: List[str] = []
    if mode == "short":
        if brand in set(ledger.get("used_brands", [])):
            errors.append(f"PROHIBIDO — Duplicado detectado: '{brand}' ya fue publicada como Short en topic_ledger.json.")
    else:
        if brand in set(ledger.get("used_long_brands", [])):
            errors.append(f"PROHIBIDO — Duplicado detectado: '{brand}' ya fue publicada en formato {mode}.")
    if title and title in set(ledger.get("used_titles", [])):
        errors.append(f"PROHIBIDO — Título duplicado detectado: '{title}' ya existe en topic_ledger.json.")
    return {"passed": len(errors) == 0, "errors": errors}


def validate_episode(
    video_path: Path,
    script_path: Path | None = None,
    mode: str = "short",
    report_path: Path | None = None,
    allow_existing: bool = False,
) -> Dict[str, Any]:
    config = load_json(CONFIG_PATH)
    thresholds = config["qa_thresholds"]
    expected_sz = config["safe_zones"]["short_9_16" if mode == "short" else "long_16_9"]

    errors: List[str] = []
    frame_metrics: List[Dict[str, Any]] = []

    if not video_path.exists():
        raise FileNotFoundError(f"Video no encontrado para QA: {video_path}")

    with tempfile.TemporaryDirectory(prefix="kronobrand_qa_") as tmpdir:
        frames_dir = Path(tmpdir)
        if shutil.which("ffprobe") and shutil.which("ffmpeg"):
            probe = _probe_with_ffmpeg(video_path, frames_dir)
            probe_backend = "ffprobe+ffmpeg"
        else:
            probe = probe_mp4_pure(video_path, frames_dir)
            probe_backend = "pure_python_isobmff"

        dur = float(probe["duration"])
        w, h = int(probe["width"]), int(probe["height"])
        mean_db = float(probe["audio_mean_db"])

        if (w, h) != (expected_sz["width"], expected_sz["height"]):
            errors.append(f"Resolución incorrecta: {w}x{h} (esperado {expected_sz['width']}x{expected_sz['height']}).")

        if mode == "short":
            if dur < thresholds["short_min_seconds"] or dur > thresholds["short_max_seconds"]:
                errors.append(f"Duración Short fuera de rango: {dur:.2f}s.")
        elif mode == "medium":
            if dur < 120.0 or dur > 420.0:
                errors.append(f"Duración Video Mediano fuera de rango: {dur:.2f}s (rango 120s–420s).")
        else:
            if dur < 190.0:
                errors.append(f"Duración Documental Largo insuficiente: {dur:.2f}s (mínimo 190s).")

        if not probe.get("has_audio") or mean_db < thresholds["min_audio_mean_db"]:
            errors.append(f"Audio fallido: has_audio={probe.get('has_audio')}, mean_volume={mean_db:.2f} dB.")

        for f_str in probe.get("frames", []):
            fp = Path(f_str)
            over_r, dark_r, mean_l = analyze_frame_luminance(fp)
            frame_metrics.append({
                "frame": fp.name,
                "overexposed_ratio": round(over_r, 4),
                "dark_ratio": round(dark_r, 4),
                "mean_luminance": round(mean_l, 2),
            })
            if over_r > thresholds["max_overexposed_ratio"]:
                errors.append(f"{fp.name}: sobreexposición {over_r:.2%}.")
            if dark_r > thresholds["max_dark_ratio"]:
                errors.append(f"{fp.name}: frame negro {dark_r:.2%}.")

        if not frame_metrics:
            errors.append("No se pudieron extraer fotogramas para auto-inspección visual.")
        elif len(probe.get("frames", [])) >= 3:
            fpaths = [Path(p) for p in probe["frames"][:3]]
            d12 = analyze_frame_difference(fpaths[0], fpaths[1])
            d23 = analyze_frame_difference(fpaths[1], fpaths[2])
            if d12 < 5.0 and d23 < 5.0:
                errors.append(
                    f"PROHIBIDO — Video estático o fotogramas repetidos (diff 15%-50%={d12:.1f}, 50%-85%={d23:.1f})."
                )

    cta_audit = audit_cta_non_overlap(expected_sz["width"], expected_sz["height"])
    if not cta_audit["passed"]:
        errors.extend(cta_audit["collisions"])

    script_audit = None
    scene_sync_audit = None
    duplicate_audit = None
    intra_unique_audit = None
    cross_unique_audit = None
    if script_path and script_path.exists():
        script_data = load_json(script_path)
        script_audit = audit_script(script_data, config)
        if not script_audit["passed"]:
            errors.extend(script_audit["errors"])
        scene_sync_audit = audit_scene_text_alignment(script_data)
        if not scene_sync_audit["passed"]:
            errors.extend(scene_sync_audit["mismatches"])
        intra_unique_audit = audit_intra_video_uniqueness(script_data)
        if not intra_unique_audit["passed"]:
            errors.extend(intra_unique_audit["errors"])
        cross_unique_audit = audit_cross_video_uniqueness(script_data, allow_existing=allow_existing)
        if not cross_unique_audit["passed"]:
            errors.extend(cross_unique_audit["errors"])
        duplicate_audit = audit_anti_duplicate(script_data, mode=mode, allow_existing=allow_existing)
        if not duplicate_audit["passed"]:
            errors.extend(duplicate_audit["errors"])

    report = {
        "passed": len(errors) == 0,
        "video_path": str(video_path),
        "mode": mode,
        "probe_backend": probe_backend,
        "resolution": f"{w}x{h}",
        "duration_sec": round(dur, 2),
        "audio_mean_db": round(mean_db, 2),
        "cta_non_overlap_audit": cta_audit,
        "intra_video_uniqueness_audit": intra_unique_audit,
        "cross_video_uniqueness_audit": cross_unique_audit,
        "duplicate_audit": duplicate_audit,
        "frames_inspected": frame_metrics,
        "script_audit": script_audit,
        "scene_sync_audit": scene_sync_audit,
        "errors": errors,
    }

    if report_path:
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="KronoBrand QA Validator")
    parser.add_argument("--video", required=True)
    parser.add_argument("--script", default=None)
    parser.add_argument("--mode", default="short", choices=["short", "medium", "long"])
    parser.add_argument("--report", default=None)
    args = parser.parse_args()

    report = validate_episode(
        video_path=Path(args.video),
        script_path=Path(args.script) if args.script else None,
        mode=args.mode,
        report_path=Path(args.report) if args.report else None,
    )
    print(json.dumps(report, indent=2, ensure_ascii=False))
    sys.exit(0 if report["passed"] else 1)


if __name__ == "__main__":
    main()
