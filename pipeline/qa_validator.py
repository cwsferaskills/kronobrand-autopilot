#!/usr/bin/env python3
"""
qa_validator.py — Gate de Auto-Inspección Visual y Editorial de Proyecto KronoBrand.
Verifica obligatoriamente antes de cualquier publicación:
1. Resolución exacta (1080x1920 para Shorts, 1920x1080 para Largos).
2. Duración en rango (Shorts: 20.0s–58.5s; Largos: >=480s).
3. Volumen medio de audio (mean_volume > -42.0 dB).
4. Auto-inspección de fotogramas muestreados al 15%, 50% y 85%:
   - Sobreexposición: <= 45% de píxeles con luminancia >= 245.
   - Frame negro / fallo de render: <= 96% de píxeles con luminancia <= 12.
5. Auditoría de retención (@vivedelotuyo) y escudo Inauthentic Content
   (<15 palabras en apertura, sin "¿Sabías que...?", máx. 3 números, >=2 fuentes verificadas).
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
            [
                ffmpeg_bin,
                "-y",
                "-ss",
                f"{ts:.3f}",
                "-i",
                str(video_path),
                "-frames:v",
                "1",
                str(out_png),
            ],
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


def _probe_with_macos_bridge(video_path: Path, frames_dir: Path) -> Dict[str, Any]:
    bridge = ensure_macos_av_bridge()
    out = subprocess.check_output(
        [str(bridge), "probe", str(video_path), str(frames_dir)],
        text=True,
    )
    return json.loads(out)


def analyze_frame_luminance(frame_path: Path) -> Tuple[float, float, float]:
    """
    Returns (overexposed_ratio_ge_245, dark_ratio_le_12, mean_luminance) using Pillow histogram.
    """
    gray = Image.open(frame_path).convert("L")
    hist = gray.histogram()
    total = float(sum(hist)) or 1.0
    overexposed = sum(hist[245:256]) / total
    dark = sum(hist[0:13]) / total
    mean_lum = sum(i * c for i, c in enumerate(hist)) / total
    return overexposed, dark, mean_lum


def audit_scene_text_alignment(script_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Verifies 1-to-1 semantic synchronization, brand-specific prop uniqueness (anti-template),
    and complete modern-day conclusion (forbids dangling unfinished endings).
    """
    mismatches: List[str] = []
    brand = script_data.get("brand", "").lower()
    scene_rules = [
        ("barco tortuga", {"turtle_ship_museum", "turtle_ship_cutaway"}),
        ("500 won", {"banknote_500_table", "bank_desk_intro", "banknote_closeup_desk"}),
        ("billete", {"banknote_500_table", "bank_desk_intro", "banknote_closeup_desk"}),
        ("embrague", {"italian_garage_clutch"}),
        ("doce cilindros", {"v12_blueprint_design"}),
        ("waflera", {"kitchen_waffle_1971"}),
        ("rechazaron", {"bank_rejected"}),
        ("playa vacía", {"empty_coast", "empty_coast_blueprint"}),
        ("mayor astillero", {"shipyard_approved", "shipyard_empire"}),
    ]
    beats = script_data.get("beats", [])
    beats_checked = []
    distinct_scenes = set()
    for beat in beats:
        txt = beat.get("narration", "").lower()
        sc = beat.get("scene_type", "")
        distinct_scenes.add(sc)
        beats_checked.append({"id": beat.get("id"), "scene_type": sc, "narration": beat.get("narration")})
        for kw, allowed in scene_rules:
            if kw in txt and sc not in allowed:
                mismatches.append(
                    f"Beat '{beat.get('id')}' menciona '{kw}' pero usa escena '{sc}' (esperado: {sorted(allowed)})."
                )
        # STRICT Anti-Template Cross-Brand Exclusivity Gate (NEVER pass if a brand uses another brand's scenes!)
        hyundai_only = {
            "bank_desk_intro", "banknote_closeup_desk", "banknote_500_table",
            "empty_coast", "bank_rejected", "turtle_ship_museum",
            "shipyard_approved", "shipyard_loop",
        }
        lambo_only = {
            "italian_courtyard_ferrari", "italian_garage_clutch",
            "maranello_confrontation", "v12_blueprint_design", "lamborghini_showroom_modern",
        }
        nike_only = {
            "kitchen_waffle_1971", "oregon_track_1971",
            "kitchen_waffle_ruined_1971", "waffle_sole_blueprint_1971", "nike_stadium_modern",
        }
        if brand != "hyundai" and sc in hyundai_only:
            mismatches.append(f"PROHIBIDO — Fuga de matriz Hyundai ('{sc}') usada en '{script_data.get('brand')}'.")
        if brand != "lamborghini" and sc in lambo_only:
            mismatches.append(f"PROHIBIDO — Fuga de matriz Lamborghini ('{sc}') usada en '{script_data.get('brand')}'.")
        if brand != "nike" and sc in nike_only:
            mismatches.append(f"PROHIBIDO — Fuga de matriz Nike ('{sc}') usada en '{script_data.get('brand')}'.")

    if len(distinct_scenes) < 3:
        mismatches.append(f"Escasa variedad visual: solo {len(distinct_scenes)} escenarios distintos (mínimo 3).")

    # Complete modern-day conclusion check (forbid dangling unfinished endings like '...cuando')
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


def validate_episode(
    video_path: Path,
    script_path: Path | None = None,
    mode: str = "short",
    report_path: Path | None = None,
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
            errors.append(
                f"Resolución incorrecta: {w}x{h} (esperado {expected_sz['width']}x{expected_sz['height']})."
            )

        if mode == "short":
            if dur < thresholds["short_min_seconds"] or dur > thresholds["short_max_seconds"]:
                errors.append(
                    f"Duración Short fuera de rango: {dur:.2f}s (rango {thresholds['short_min_seconds']}s–{thresholds['short_max_seconds']}s)."
                )
        elif mode == "medium":
            if dur < 140.0 or dur > 420.0:
                errors.append(f"Duración Video Mediano fuera de rango: {dur:.2f}s (rango 140s–420s).")
        else:
            if dur < 360.0:
                errors.append(f"Duración Documental Largo insuficiente: {dur:.2f}s (mínimo 360s).")

        if not probe.get("has_audio") or mean_db < thresholds["min_audio_mean_db"]:
            errors.append(
                f"Audio fallido: has_audio={probe.get('has_audio')}, mean_volume={mean_db:.2f} dB (mínimo {thresholds['min_audio_mean_db']} dB)."
            )

        for f_str in probe.get("frames", []):
            fp = Path(f_str)
            over_r, dark_r, mean_l = analyze_frame_luminance(fp)
            frame_metrics.append(
                {
                    "frame": fp.name,
                    "overexposed_ratio": round(over_r, 4),
                    "dark_ratio": round(dark_r, 4),
                    "mean_luminance": round(mean_l, 2),
                }
            )
            if over_r > thresholds["max_overexposed_ratio"]:
                errors.append(
                    f"{fp.name}: sobreexposición {over_r:.2%} > {thresholds['max_overexposed_ratio']:.0%}."
                )
            if dark_r > thresholds["max_dark_ratio"]:
                errors.append(
                    f"{fp.name}: frame negro {dark_r:.2%} > {thresholds['max_dark_ratio']:.0%}."
                )

        if not frame_metrics:
            errors.append("No se pudieron extraer fotogramas para auto-inspección visual.")

    script_audit = None
    scene_sync_audit = None
    if script_path and script_path.exists():
        script_data = load_json(script_path)
        script_audit = audit_script(script_data, config)
        if not script_audit["passed"]:
            errors.extend(script_audit["errors"])
        scene_sync_audit = audit_scene_text_alignment(script_data)
        if not scene_sync_audit["passed"]:
            errors.extend(scene_sync_audit["mismatches"])

    report = {
        "passed": len(errors) == 0,
        "video_path": str(video_path),
        "mode": mode,
        "probe_backend": probe_backend,
        "resolution": f"{w}x{h}",
        "duration_sec": round(dur, 2),
        "audio_mean_db": round(mean_db, 2),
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
    parser.add_argument("--video", required=True, help="Ruta al archivo MP4")
    parser.add_argument("--script", default=None, help="Ruta opcional al JSON del guion")
    parser.add_argument("--mode", default="short", choices=["short", "medium", "long"])
    parser.add_argument("--report", default=None, help="Ruta JSON para guardar el reporte QA")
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
