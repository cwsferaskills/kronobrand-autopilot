#!/usr/bin/env python3
"""
analytics_planner.py — Motor de Monitoreo Continuo y Estrategia Dinámica Incremental ($0.00 USD).
Directriz obligatoria de Proyecto KronoBrand:
- Monitorea CADA Short, Video Mediano y Documental Largo publicado (vistas, likes, tasa de
  engagement y velocidad incremental).
- Define dinámicamente el siguiente tema y formato en función de las analíticas reales,
  INDEPENDIENTE del calendario inicial de 15 episodios:
  * Identifica el sector y arquetipo ganador (rivalidad, apuesta imposible, accidente de taller).
  * Decide automáticamente cuándo generar un tema 100% nuevo vía Gemini Free Tier (fuera de los
    15 episodios base) para multiplicar la tracción del nicho ganador.
  * Para Videos Medianos (3–5 min) y Documentales Largos (8–10 min), selecciona la marca de
    mayor desempeño o una historia nueva del sector líder para maximizar horas de reproducción y RPM.
"""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT_DIR = Path(__file__).resolve().parent.parent
LEDGER_PATH = ROOT_DIR / "strategy" / "topic_ledger.json"
HISTORY_PATH = ROOT_DIR / "strategy" / "analytics_history.json"
PLAN_PATH = ROOT_DIR / "strategy" / "daily_growth_plan.json"

ALL_SECTORS = [
    "motores_y_velocidad",
    "moda_calzado_y_lujo",
    "industria_cielo_y_mar",
    "entretenimiento_y_tecnologia",
    "imperios_de_consumo",
]


def _load_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def _save_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)


def _extract_video_id(url: str) -> Optional[str]:
    m = re.search(r"(?:v=|shorts/|youtu\.be/)([A-Za-z0-9_-]{11})", url)
    return m.group(1) if m else None


def fetch_public_video_metrics(video_id: str) -> Dict[str, Any]:
    """Fetches live views and likes for every published YouTube Short, Video, or Documentary."""
    try:
        import requests  # type: ignore

        url = f"https://www.youtube.com/watch?v={video_id}"
        headers = {
            "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/126.0 Safari/537.36",
            "Accept-Language": "en-US,en;q=0.9",
        }
        resp = requests.get(url, headers=headers, timeout=12)
        if resp.status_code != 200:
            return {"video_id": video_id, "views": 0, "likes": 0, "engagement_pct": 0.0, "status": f"http_{resp.status_code}"}
        html = resp.text

        views = 0
        m_v = re.search(r'"viewCount":"(\d+)"', html)
        if m_v:
            views = int(m_v.group(1))

        likes = 0
        m_l = re.search(r'"likeCount":(\d+)', html)
        if m_l:
            likes = int(m_l.group(1))
        else:
            m_l2 = re.search(r'"label":"([\d,\.]+)\s+likes"', html, re.IGNORECASE)
            if m_l2:
                likes = int(re.sub(r"[^\d]", "", m_l2.group(1)) or "0")

        eng_rate = round((likes / float(views)) * 100.0, 2) if views > 0 else 0.0
        return {
            "video_id": video_id,
            "views": views,
            "likes": likes,
            "engagement_pct": eng_rate,
            "status": "ok",
        }
    except Exception as exc:
        return {"video_id": video_id, "views": 0, "likes": 0, "engagement_pct": 0.0, "status": f"offline:{type(exc).__name__}"}


def build_incremental_growth_plan(catalog: List[Dict[str, Any]], target_mode: str = "short") -> Dict[str, Any]:
    """
    Monitors ALL published videos, computes incremental performance vs channel average,
    and dynamically plans the next publication (can trigger fresh Gemini topics independent
    of the initial 15-episode calendar whenever data favors a winning sector/archetype!).
    """
    ledger = _load_json(LEDGER_PATH, {})
    history = _load_json(HISTORY_PATH, {"snapshots": []})

    used_brands = list(ledger.get("used_brands", []))
    used_set = set(used_brands)
    used_urls = list(ledger.get("used_urls", []))
    last_sector = ledger.get("last_sector", "")

    brand_to_sector = {ep["brand"]: ep["sector"] for ep in catalog}
    published_metrics: List[Dict[str, Any]] = []
    sector_scores: Dict[str, List[float]] = {}

    for idx, url in enumerate(used_urls):
        vid = _extract_video_id(url)
        if not vid:
            continue
        m = fetch_public_video_metrics(vid)
        brand = used_brands[idx] if idx < len(used_brands) else f"Brand_{idx + 1}"
        sector = brand_to_sector.get(brand, "industria_cielo_y_mar")
        m["brand"] = brand
        m["sector"] = sector
        m["viral_score"] = m["views"] + m["likes"] * 15
        published_metrics.append(m)
        sector_scores.setdefault(sector, []).append(float(m["viral_score"]))

    avg_viral = (
        sum(m["viral_score"] for m in published_metrics) / float(len(published_metrics))
        if published_metrics
        else 0.0
    )
    sector_avg = {
        sec: round(sum(vals) / float(len(vals)), 2) for sec, vals in sector_scores.items() if vals
    }

    # Determine top performing video & sector from live analytics
    top_video = max(published_metrics, key=lambda x: x["viral_score"]) if published_metrics else None
    winning_sector = (
        max(sector_avg.items(), key=lambda kv: kv[1])[0]
        if sector_avg
        else "motores_y_velocidad"
    )

    # Pick next sector obeying Inauthentic Content rotation (never repeat last_sector)
    unused = [ep for ep in catalog if ep["brand"] not in used_set]
    pub_count = len(used_brands)
    strategy_mode = "explore_new_sector" if (pub_count % 3 == 2) else "exploit_high_retention"

    # Dynamic Independence Rule:
    # Even while the 15-episode catalog still has items, allow Gemini Free Tier to generate
    # fresh data-driven topics on every 4th publication OR once the 15 base episodes are used,
    # targeting the winning sector/archetype without repeating last_sector!
    use_dynamic_gemini_topic = (len(unused) == 0) or (pub_count >= 3 and pub_count % 4 == 0)

    if winning_sector != last_sector:
        dynamic_target_sector = winning_sector
    else:
        others = [s for s in ALL_SECTORS if s != last_sector]
        dynamic_target_sector = others[pub_count % len(others)]

    high_ctr_order = ["01", "04", "10", "15", "05", "13", "08", "14", "02", "11", "09", "03", "06", "12", "07"]
    pool = [ep for ep in (unused or catalog) if ep["sector"] != last_sector] or (unused or catalog)

    def rank_ep(ep: Dict[str, Any]) -> tuple:
        sec_score = sector_avg.get(ep["sector"], -1.0)
        untested_bonus = 1 if ep["sector"] not in sector_avg else 0
        ctr_rank = high_ctr_order.index(ep["episode_id"]) if ep["episode_id"] in high_ctr_order else 99
        if strategy_mode == "explore_new_sector":
            return (-untested_bonus, ctr_rank)
        return (-sec_score if sec_score >= 0 else 0.0, ctr_rank)

    ranked = sorted(pool, key=rank_ep)
    next_ep = ranked[0]

    # For Medium (3-5 min) and Long (8-10 min) documentaries:
    # Deep-dive the highest-performing published Short brand first (proven viral winner!),
    # or the top ranked brand if already covered in long-form.
    used_longs = set(ledger.get("used_long_brands", []))
    deep_dive_ep = next_ep
    if target_mode in ("medium", "long") and top_video:
        for ep in catalog:
            if ep["brand"] == top_video["brand"] and ep["brand"] not in used_longs:
                deep_dive_ep = ep
                break

    snapshot = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "target_mode": target_mode,
        "published_count": len(published_metrics),
        "avg_viral_score": round(avg_viral, 2),
        "winning_sector": winning_sector,
        "top_video": top_video,
        "sector_avg_scores": sector_avg,
        "videos": published_metrics,
    }
    snapshots = list(history.get("snapshots", []))[-59:]
    snapshots.append(snapshot)
    history["snapshots"] = snapshots
    history["updated_at"] = snapshot["timestamp_utc"]
    _save_json(HISTORY_PATH, history)

    plan = {
        "updated_at": snapshot["timestamp_utc"],
        "target_mode": target_mode,
        "strategy_mode": strategy_mode,
        "use_dynamic_gemini_topic": use_dynamic_gemini_topic,
        "dynamic_target_sector": dynamic_target_sector,
        "winning_sector": winning_sector,
        "top_performing_brand": top_video["brand"] if top_video else None,
        "target_benchmark_viral_score": round(avg_viral * 1.15, 2) if avg_viral > 0 else 1000.0,
        "recommended_next_episode_id": deep_dive_ep["episode_id"] if target_mode in ("medium", "long") else next_ep["episode_id"],
        "recommended_brand": deep_dive_ep["brand"] if target_mode in ("medium", "long") else next_ep["brand"],
        "recommended_sector": deep_dive_ep["sector"] if target_mode in ("medium", "long") else next_ep["sector"],
        "avoid_brands": used_brands,
        "queue_next_5": [
            {"episode_id": e["episode_id"], "brand": e["brand"], "sector": e["sector"]}
            for e in ranked[:5]
        ],
    }
    _save_json(PLAN_PATH, plan)
    return plan


if __name__ == "__main__":
    from script_engine import PILOT_CATALOG

    print(json.dumps(build_incremental_growth_plan(PILOT_CATALOG), indent=2, ensure_ascii=False))
