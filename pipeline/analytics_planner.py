#!/usr/bin/env python3
"""
analytics_planner.py — Motor de Crecimiento Incremental basado en Analíticas Diarias ($0.00 USD).
- Consulta las métricas reales (vistas, likes, ratio de engagement) de todos los videos
  publicados en strategy/topic_ledger.json.
- Aplica una estrategia dinámica 70/30 (Exploit/Explore):
  * 70% Exploit: prioriza los sectores, ganchos de conflicto/apuesta y estructuras con mayor
    tracción incremental que el promedio histórico del canal.
  * 30% Explore: rota inteligentemente hacia sectores aún no explotados para descubrir nuevos
    picos virales y mantener blindado el Escudo Inauthentic Content de YouTube.
- Genera/actualiza strategy/analytics_history.json y strategy/daily_growth_plan.json para que
  script_engine.py seleccione automáticamente el episodio de mayor potencial cada día.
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
    """
    Fetches live views and likes for a published YouTube video without requiring extra OAuth scopes.
    Falls back cleanly to zeros when offline (e.g. local sandbox).
    """
    try:
        import requests  # type: ignore

        url = f"https://www.youtube.com/watch?v={video_id}"
        headers = {
            "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/126.0 Safari/537.36",
            "Accept-Language": "en-US,en;q=0.9",
        }
        resp = requests.get(url, headers=headers, timeout=12)
        if resp.status_code != 200:
            return {"video_id": video_id, "views": 0, "likes": 0, "status": f"http_{resp.status_code}"}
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


def build_incremental_growth_plan(catalog: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Analyzes published videos' live metrics, scores each of the 5 sectors, and picks the
    next highest-potential unused episode using a 70/30 Exploit/Explore growth strategy.
    """
    ledger = _load_json(LEDGER_PATH, {})
    history = _load_json(HISTORY_PATH, {"snapshots": []})

    used_brands = set(ledger.get("used_brands", []))
    used_urls = list(ledger.get("used_urls", []))
    last_sector = ledger.get("last_sector", "")

    # Map known brand -> sector from catalog
    brand_to_sector = {ep["brand"]: ep["sector"] for ep in catalog}
    published_metrics: List[Dict[str, Any]] = []
    sector_scores: Dict[str, List[float]] = {}

    for idx, url in enumerate(used_urls):
        vid = _extract_video_id(url)
        if not vid:
            continue
        m = fetch_public_video_metrics(vid)
        brand = ledger.get("used_brands", [])[idx] if idx < len(ledger.get("used_brands", [])) else "Unknown"
        sector = brand_to_sector.get(brand, "industria_cielo_y_mar")
        m["brand"] = brand
        m["sector"] = sector
        # Composite viral score: views + weighted likes (1 like = 15 view-equivalents)
        m["viral_score"] = m["views"] + m["likes"] * 15
        published_metrics.append(m)
        sector_scores.setdefault(sector, []).append(float(m["viral_score"]))

    avg_viral = (
        sum(m["viral_score"] for m in published_metrics) / float(len(published_metrics))
        if published_metrics
        else 0.0
    )

    # Sector average scores
    sector_avg = {
        sec: round(sum(vals) / float(len(vals)), 2) for sec, vals in sector_scores.items() if vals
    }

    # Incremental strategy:
    # - Never repeat the immediately previous sector (YouTube Inauthentic Content diversity shield)
    # - Every 3rd publication -> Explore an untested sector; otherwise -> Exploit top high-curiosity
    #   rivalries / underdog bets (prioritizing sectors with strong viral score or high-CTR hooks).
    unused = [ep for ep in catalog if ep["brand"] not in used_brands]
    if not unused:
        unused = list(catalog)

    non_repeating = [ep for ep in unused if ep["sector"] != last_sector] or unused
    pub_count = len(used_brands)
    strategy_mode = "explore_new_sector" if (pub_count % 3 == 2) else "exploit_high_retention"

    # Priority boost for high-CTR hook archetypes (rivalries, underdog bets, kitchen/garage accidents)
    high_ctr_order = ["01", "04", "10", "15", "05", "13", "08", "14", "02", "11", "09", "03", "06", "12", "07"]

    def rank_episode(ep: Dict[str, Any]) -> tuple:
        sec_score = sector_avg.get(ep["sector"], -1.0)
        untested_bonus = 1 if ep["sector"] not in sector_avg else 0
        ctr_rank = high_ctr_order.index(ep["episode_id"]) if ep["episode_id"] in high_ctr_order else 99
        if strategy_mode == "explore_new_sector":
            return (-untested_bonus, ctr_rank)
        return (-sec_score if sec_score >= 0 else 0.0, ctr_rank)

    ranked = sorted(non_repeating, key=rank_episode)
    next_ep = ranked[0]

    snapshot = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "published_count": len(published_metrics),
        "avg_viral_score": round(avg_viral, 2),
        "sector_avg_scores": sector_avg,
        "videos": published_metrics,
    }
    snapshots = list(history.get("snapshots", []))[-29:]  # keep last 30 days
    snapshots.append(snapshot)
    history["snapshots"] = snapshots
    history["updated_at"] = snapshot["timestamp_utc"]
    _save_json(HISTORY_PATH, history)

    plan = {
        "updated_at": snapshot["timestamp_utc"],
        "strategy_mode": strategy_mode,
        "target_benchmark_viral_score": round(avg_viral * 1.15, 2) if avg_viral > 0 else 1000.0,
        "recommended_next_episode_id": next_ep["episode_id"],
        "recommended_brand": next_ep["brand"],
        "recommended_sector": next_ep["sector"],
        "queue_next_5": [
            {"episode_id": e["episode_id"], "brand": e["brand"], "sector": e["sector"]}
            for e in ranked[:5]
        ],
        "incremental_levers": [
            "Apertura de acción concreta en <12 palabras con conflicto o apuesta improbable.",
            "Objeto físico ancla visible desde el segundo 0 en habitación 3D full-bleed.",
            "6–8 cortes rápidos 1-a-1 (1 beat = 1 escena) con Alter Ego Stickman 2.5D.",
            "Giro reservado al penúltimo beat + bucle narrativo que dispara rewatches.",
            "Rotación estricta de sectores (cero sectores consecutivos repetidos).",
        ],
    }
    _save_json(PLAN_PATH, plan)
    return plan


if __name__ == "__main__":
    from script_engine import PILOT_CATALOG

    result = build_incremental_growth_plan(PILOT_CATALOG)
    print(json.dumps(result, indent=2, ensure_ascii=False))
