#!/usr/bin/env python3
"""
cloud_autopilot.py — Orquestador Principal 24/7 de Proyecto KronoBrand ($0.00 USD).
Invocado por .github/workflows/kronobrand_autopilot.yml o manualmente en pruebas piloto.
Cadena completa sin intervención humana:
  script_engine -> render_episode -> qa_validator -> upload_youtube -> topic_ledger.json
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from analytics_planner import build_incremental_growth_plan
from qa_validator import validate_episode
from render_episode import render_episode
from script_engine import LEDGER_PATH, PILOT_CATALOG, ROOT_DIR, generate_episode_script, load_json, save_json
from upload_youtube import upload_to_youtube


def update_ledger(script: dict, upload_res: dict) -> None:
    ledger = load_json(LEDGER_PATH) if LEDGER_PATH.exists() else {}
    ledger["updated_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    if script.get("mode") in ("medium", "long"):
        used_longs = list(ledger.get("used_long_brands", []))
        if script["brand"] not in used_longs:
            used_longs.append(script["brand"])
        ledger["used_long_brands"] = used_longs
    else:
        used_brands = list(ledger.get("used_brands", []))
        if script["brand"] not in used_brands:
            used_brands.append(script["brand"])
        ledger["used_brands"] = used_brands

    used_titles = list(ledger.get("used_titles", []))
    if script["youtube_title"] not in used_titles:
        used_titles.append(script["youtube_title"])
    ledger["used_titles"] = used_titles

    if upload_res.get("url"):
        used_urls = list(ledger.get("used_urls", []))
        if upload_res["url"] not in used_urls:
            used_urls.append(upload_res["url"])
        ledger["used_urls"] = used_urls

        published_videos = list(ledger.get("published_videos", []))
        vid_id = upload_res.get("video_id", "")
        if vid_id and not any(v.get("video_id") == vid_id for v in published_videos):
            published_videos.append({
                "video_id": vid_id,
                "brand": script["brand"],
                "sector": script["sector"],
                "mode": script.get("mode", "short"),
                "url": upload_res["url"],
                "published_at": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            })
        ledger["published_videos"] = published_videos

    sector = script["sector"]
    ledger["last_sector"] = sector
    ledger["last_layout"] = script.get("visual_theme", "")
    counters = dict(ledger.get("series_counters", {}))
    counters[sector] = int(counters.get(sector, 0)) + 1
    ledger["series_counters"] = counters
    save_json(LEDGER_PATH, ledger)

    # Archive normalized beat word sets for cross-video anti-template QA
    archive_path = ROOT_DIR / "strategy" / "script_archive.json"
    archive = load_json(archive_path) if archive_path.exists() else {"scripts": []}
    beat_word_sets = []
    for b in script.get("beats", []):
        txt = " ".join(str(b.get("narration", "")).lower().split())
        words = sorted({w.strip(".,;:¡!¿?\"'") for w in txt.split() if len(w.strip(".,;:¡!¿?\"'")) > 3})
        beat_word_sets.append(words)
    archive_entries = list(archive.get("scripts", []))[-60:]
    archive_entries.append({
        "brand": script["brand"],
        "mode": script.get("mode", "short"),
        "published_at": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "beat_word_sets": beat_word_sets,
    })
    archive["scripts"] = archive_entries
    save_json(archive_path, archive)


def mark_duplicate_as_used(script: dict) -> None:
    """Registra una marca/título ya detectado en vivo en YouTube para evitar bucles infinitos."""
    ledger = load_json(LEDGER_PATH) if LEDGER_PATH.exists() else {}
    ledger["updated_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    if script.get("mode") in ("medium", "long"):
        used_longs = list(ledger.get("used_long_brands", []))
        if script.get("brand") and script["brand"] not in used_longs:
            used_longs.append(script["brand"])
        ledger["used_long_brands"] = used_longs
    else:
        used_brands = list(ledger.get("used_brands", []))
        if script.get("brand") and script["brand"] not in used_brands:
            used_brands.append(script["brand"])
        ledger["used_brands"] = used_brands

    used_titles = list(ledger.get("used_titles", []))
    if script.get("youtube_title") and script["youtube_title"] not in used_titles:
        used_titles.append(script["youtube_title"])
    ledger["used_titles"] = used_titles
    save_json(LEDGER_PATH, ledger)


def run_autopilot(
    mode: str = "short",
    episode_id: str | None = None,
    dry_run: bool = False,
    fps: int = 24,
    allow_publish: bool = False,
) -> dict:
    import shutil

    render_mode = "short" if mode == "qa_only" else mode
    ep_tag = f"ep{episode_id.zfill(2)}" if episode_id else datetime.now(timezone.utc).strftime("auto_%Y%m%d")
    out_dir = ROOT_DIR / "episodes" / f"{ep_tag}_{render_mode}"
    script_path = out_dir / "script.json"
    max_attempts = 1 if episode_id else 3

    for attempt in range(1, max_attempts + 1):
        # 0. Analytics-Driven Growth Planner (monitors ALL published videos & plans next topic dynamically)
        growth_plan = build_incremental_growth_plan(PILOT_CATALOG, target_mode=render_mode)

        # 1. Script & retention audit (uses recommended_next_episode_id when episode_id is None)
        script = generate_episode_script(episode_id=episode_id, mode=render_mode, output_path=script_path)

        # 2. Render MP4 + Thumbnail
        meta = render_episode(script_path=script_path, output_dir=out_dir, fps=fps)

        # 3. Post-render QA Gate (enforces strict anti-duplicate gate on all real uploads!)
        qa_report = validate_episode(
            video_path=Path(meta["video_path"]),
            script_path=script_path,
            mode=render_mode,
            report_path=out_dir / "qa_report.json",
            allow_existing=(dry_run or mode == "qa_only" or not allow_publish),
        )
        # Limpiar carpeta temporal build/ tras QA para mantener Google Drive depurado
        shutil.rmtree(out_dir / "build", ignore_errors=True)
        if not qa_report["passed"]:
            raise RuntimeError(f"QA Gate FALLIDO: {qa_report['errors']}")

        # 4. Regla de aprobación previa de Christian: NUNCA subir ni publicar automáticamente
        # sin el flag explícito --allow-publish tras revisión humana.
        try:
            upload_res = upload_to_youtube(
                video_path=Path(meta["video_path"]),
                script_path=script_path,
                thumbnail_path=Path(meta["thumbnail_path"]),
                dry_run=(dry_run or mode == "qa_only" or not allow_publish),
            )
        except RuntimeError as exc:
            if "BLOQUEO YOUTUBE API ANTI-DUPLICADOS" in str(exc):
                mark_duplicate_as_used(script)
                print(
                    f"[ANTI-DUPLICATE RECOVERY] Intento {attempt}/{max_attempts}: "
                    f"'{script.get('brand')}' ya existe en vivo en YouTube. "
                    f"Marcado en topic_ledger.json y avanzando al siguiente candidato.",
                    file=sys.stderr,
                    flush=True,
                )
                if attempt < max_attempts:
                    continue
            raise

        if upload_res.get("uploaded"):
            update_ledger(script, upload_res)

        summary = {
            "status": "SUCCESS",
            "episode_id": script["episode_id"],
            "brand": script["brand"],
            "sector": script["sector"],
            "strategy_mode": growth_plan.get("strategy_mode"),
            "mode": mode,
            "attempt": attempt,
            "video_path": meta["video_path"],
            "thumbnail_path": meta["thumbnail_path"],
            "qa_passed": qa_report["passed"],
            "duration_sec": qa_report["duration_sec"],
            "audio_mean_db": qa_report["audio_mean_db"],
            "upload": upload_res,
        }
        return summary

    raise RuntimeError("No se encontró un episodio pendiente tras los intentos anti-duplicados.")


def main() -> None:
    parser = argparse.ArgumentParser(description="KronoBrand Cloud Autopilot 24/7")
    parser.add_argument("--mode", default="short", choices=["short", "medium", "long", "qa_only"])
    parser.add_argument("--episode", default=None, help="ID de episodio específico (ej. 07)")
    parser.add_argument("--dry-run", action="store_true", help="No subir a YouTube ni marcar usado")
    parser.add_argument("--allow-publish", action="store_true", help="Requerido explícitamente tras aprobación manual de Christian")
    parser.add_argument("--fps", type=int, default=24)
    args = parser.parse_args()

    try:
        summary = run_autopilot(
            mode=args.mode,
            episode_id=args.episode,
            dry_run=args.dry_run,
            fps=args.fps,
            allow_publish=args.allow_publish,
        )
        print(json.dumps(summary, indent=2, ensure_ascii=False))
    except Exception as exc:
        import traceback
        traceback.print_exc(file=sys.stderr)
        print(json.dumps({"status": "FAILED", "error": str(exc)}, indent=2, ensure_ascii=False), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
