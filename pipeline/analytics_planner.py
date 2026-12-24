#!/usr/bin/env python3
"""
analytics_planner.py — Motor de Monitoreo Continuo y Estrategia Dinámica Incremental ($0.00 USD).
- Usa registros estructurados `published_videos` ({video_id, brand, sector, mode, url}) en
  strategy/topic_ledger.json (CERO desfase de índices entre marcas y URLs).
- Obtiene vistas, likes y comentarios exactos vía YouTube Data API v3 cuando las credenciales OAuth
  están presentes en GitHub Actions, con fallback HTML robusto.
- Prioriza arquetipos ganadores comprobados por datos reales (rivalidades, orgullo y apuestas
  imposibles con objeto físico ancla).
"""

from __future__ import annotations

import json
import os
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


def _fetch_batch_metrics_via_api(video_ids: List[str]) -> Dict[str, Dict[str, Any]]:
    """Uses YouTube Data API v3 videos().list(part='statistics') for 100% exact views, likes & comments."""
    client_id = os.getenv("YOUTUBE_CLIENT_ID", "").strip()
    client_secret = os.getenv("YOUTUBE_CLIENT_SECRET", "").strip()
    refresh_token = os.getenv("YOUTUBE_REFRESH_TOKEN", "").strip()
    if not (client_id and client_secret and refresh_token and video_ids):
        return {}
    try:
        from google.oauth2.credentials import Credentials  # type: ignore
        from googleapiclient.discovery import build  # type: ignore

        creds = Credentials(
            token=None,
            refresh_token=refresh_token,
            token_uri="https://oauth2.googleapis.com/token",
            client_id=client_id,
            client_secret=client_secret,
        )
        yt = build("youtube", "v3", credentials=creds)
        resp = yt.videos().list(part="statistics", id=",".join(video_ids[:50])).execute()
        out: Dict[str, Dict[str, Any]] = {}
        for item in resp.get("items", []):
            vid = item["id"]
            st = item.get("statistics", {})
            views = int(st.get("viewCount", 0))
            likes = int(st.get("likeCount", 0))
            comments = int(st.get("commentCount", 0))
            out[vid] = {
                "video_id": vid,
                "views": views,
                "likes": likes,
                "comments": comments,
                "engagement_pct": round((likes / float(views)) * 100.0, 2) if views > 0 else 0.0,
                "status": "ok_api",
            }
        return out
    except Exception:
        return {}


def fetch_public_video_metrics(video_id: str) -> Dict[str, Any]:
    """Fallback public HTML metrics fetcher when YouTube OAuth API is unavailable."""
    try:
        import requests  # type: ignore

        url = f"https://www.youtube.com/watch?v={video_id}"
        headers = {
            "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/126.0 Safari/537.36",
            "Accept-Language": "en-US,en;q=0.9",
        }
        resp = requests.get(url, headers=headers, timeout=12)
        if resp.status_code != 200:
            return {"video_id": video_id, "views": 0, "likes": 0, "comments": 0, "engagement_pct": 0.0, "status": f"http_{resp.status_code}"}
        html = resp.text

        views = 0
        m_v = re.search(r'"viewCount":"(\d+)"', html)
        if m_v:
            views = int(m_v.group(1))

        likes = 0
        for pat in (
            r'"likeCount":(\d+)',
            r'"likeCount":"(\d+)"',
            r'"accessibilityData":\{"label":"like this video along with ([\d,\.]+) other',
            r'"label":"([\d,\.]+)\s+likes"',
        ):
            m_l = re.search(pat, html, re.IGNORECASE)
            if m_l:
                likes = int(re.sub(r"[^\d]", "", m_l.group(1)) or "0")
                break

        eng_rate = round((likes / float(views)) * 100.0, 2) if views > 0 else 0.0
        return {
            "video_id": video_id,
            "views": views,
            "likes": likes,
            "comments": 0,
            "engagement_pct": eng_rate,
            "status": "ok_html",
        }
    except Exception as exc:
        return {"video_id": video_id, "views": 0, "likes": 0, "comments": 0, "engagement_pct": 0.0, "status": f"offline:{type(exc).__name__}"}


def build_incremental_growth_plan(catalog: List[Dict[str, Any]], target_mode: str = "short") -> Dict[str, Any]:
    ledger = _load_json(LEDGER_PATH, {})
    history = _load_json(HISTORY_PATH, {"snapshots": []})

    used_brands = list(ledger.get("used_brands", []))
    used_set = set(used_brands)
    last_sector = ledger.get("last_sector", "")
    brand_to_sector = {ep["brand"]: ep["sector"] for ep in catalog}

    # Prefer canonical structured `published_videos` (ZERO index mismatch!)
    published_records: List[Dict[str, Any]] = list(ledger.get("published_videos", []))
    if not published_records:
        for idx, url in enumerate(ledger.get("used_urls", [])):
            vid = _extract_video_id(url)
            if vid:
                b = used_brands[idx] if idx < len(used_brands) else f"Unknown_{vid}"
                published_records.append({
                    "video_id": vid,
                    "brand": b,
                    "sector": brand_to_sector.get(b, "motores_y_velocidad"),
                    "mode": "short",
                    "url": url,
                })

    api_metrics = _fetch_batch_metrics_via_api([r["video_id"] for r in published_records if r.get("video_id")])
    published_metrics: List[Dict[str, Any]] = []
    sector_scores: Dict[str, List[float]] = {}

    for rec in published_records:
        vid = rec.get("video_id") or _extract_video_id(rec.get("url", ""))
        if not vid:
            continue
        m = dict(api_metrics.get(vid) or fetch_public_video_metrics(vid))
        brand = rec.get("brand", "Unknown")
        sector = rec.get("sector") or brand_to_sector.get(brand, "motores_y_velocidad")
        m["brand"] = brand
        m["sector"] = sector
        m["mode"] = rec.get("mode", "short")
        m["viral_score"] = m["views"] + m["likes"] * 15 + m.get("comments", 0) * 30
        published_metrics.append(m)
        sector_scores.setdefault(sector, []).append(float(m["viral_score"]))

    avg_viral = (
        sum(m["viral_score"] for m in published_metrics) / float(len(published_metrics))
        if published_metrics
        else 0.0
    )
    sector_avg = {sec: round(sum(vals) / float(len(vals)), 2) for sec, vals in sector_scores.items() if vals}

    top_video = max(published_metrics, key=lambda x: x["viral_score"]) if published_metrics else None
    winning_sector = max(sector_avg.items(), key=lambda kv: kv[1])[0] if sector_avg else "motores_y_velocidad"

    unused = [ep for ep in catalog if ep["brand"] not in used_set]
    pub_count = len(used_brands)
    strategy_mode = "explore_new_sector" if (pub_count % 3 == 2) else "exploit_rivalry_and_impossible_bets"

    use_dynamic_gemini_topic = (len(unused) == 0) or (pub_count >= 10 and pub_count % 4 == 0)
    if winning_sector != last_sector:
        dynamic_target_sector = winning_sector
    else:
        others = [s for s in ALL_SECTORS if s != last_sector]
        dynamic_target_sector = others[pub_count % len(others)]

    # Prioritize proven high-retention rivalry, pride & impossible-bet stories first!
    high_ctr_order = ["05", "03", "12", "14", "06", "02", "13", "01", "07", "15", "11", "04", "10", "09", "08"]
    pool = [ep for ep in (unused or catalog) if ep["sector"] != last_sector] or (unused or catalog)

    def rank_ep(ep: Dict[str, Any]) -> tuple:
        sec_score = sector_avg.get(ep["sector"], -1.0)
        untested_bonus = 1 if ep["sector"] not in sector_avg else 0
        ctr_rank = high_ctr_order.index(ep["episode_id"]) if ep["episode_id"] in high_ctr_order else 99
        if strategy_mode == "explore_new_sector":
            return (-untested_bonus, ctr_rank)
        return (ctr_rank, -sec_score if sec_score >= 0 else 0.0)

    ranked = sorted(pool, key=rank_ep)
    next_ep = ranked[0]

    used_longs = set(ledger.get("used_long_brands", []))
    deep_dive_ep = next_ep
    if target_mode in ("medium", "long"):
        # Prefer top-performing rivalry/bet brand not yet published as long/medium
        for ep in ranked:
            if ep["brand"] not in used_longs:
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
        "queue_next_5": [{"episode_id": e["episode_id"], "brand": e["brand"], "sector": e["sector"]} for e in ranked[:5]],
    }
    _save_json(PLAN_PATH, plan)
    return plan


if __name__ == "__main__":
    from script_engine import PILOT_CATALOG

    print(json.dumps(build_incremental_growth_plan(PILOT_CATALOG), indent=2, ensure_ascii=False))
