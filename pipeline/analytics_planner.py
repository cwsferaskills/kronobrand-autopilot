#!/usr/bin/env python3
"""
analytics_planner.py — Motor Autónomo de Monitoreo y Auto-Adaptación en Bucle Cerrado ($0.00 USD).
No solo elige el siguiente tema: mide vistas reales, likes, comentarios, suscriptores y velocidad
de los últimos 3 Shorts vs. promedio histórico, y AJUSTA AUTOMÁTICAMENTE los parámetros de producción
(`adaptive_controls` en strategy/daily_growth_plan.json) antes de cada generación:
- Si detecta caída de tracción (momentum < 0.75x): activa modo RECOVERY_HIGH_RETENTION
  (ritmo de voz +12%, pausas mínimas 0.10s, Shorts compactos 22-26s, micro-cortes cada 2.2s,
  gancho de máximo conflicto).
- Pausa automáticamente videos largos 16:9 mientras el canal tenga < 100 suscriptores para no
  diluir impresiones algorítmicas.
"""

from __future__ import annotations

import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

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


def _fetch_channel_and_video_metrics_via_api(video_ids: List[str]) -> Tuple[int, Dict[str, Dict[str, Any]]]:
    """Fetches channel subscriberCount + exact per-video views/likes/comments via YouTube Data API v3."""
    client_id = os.getenv("YOUTUBE_CLIENT_ID", "").strip()
    client_secret = os.getenv("YOUTUBE_CLIENT_SECRET", "").strip()
    refresh_token = os.getenv("YOUTUBE_REFRESH_TOKEN", "").strip()
    if not (client_id and client_secret and refresh_token):
        return 0, {}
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

        subs = 0
        try:
            ch = yt.channels().list(mine=True, part="statistics").execute()
            if ch.get("items"):
                subs = int(ch["items"][0].get("statistics", {}).get("subscriberCount", 0))
        except Exception:
            subs = 0

        out: Dict[str, Dict[str, Any]] = {}
        if video_ids:
            resp = yt.videos().list(part="statistics", id=",".join(video_ids[:50])).execute()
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
        return subs, out
    except Exception:
        return 0, {}


def fetch_public_video_metrics(video_id: str) -> Dict[str, Any]:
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
        m_v = re.search(r'"viewCount":"(\d+)"', html)
        views = int(m_v.group(1)) if m_v else 0
        likes = 0
        for pat in (r'"likeCount":(\d+)', r'"likeCount":"(\d+)"', r'"label":"([\d,\.]+)\s+likes"'):
            m_l = re.search(pat, html, re.IGNORECASE)
            if m_l:
                likes = int(re.sub(r"[^\d]", "", m_l.group(1)) or "0")
                break
        return {
            "video_id": video_id,
            "views": views,
            "likes": likes,
            "comments": 0,
            "engagement_pct": round((likes / float(views)) * 100.0, 2) if views > 0 else 0.0,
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

    published_records: List[Dict[str, Any]] = list(ledger.get("published_videos", []))
    subs_count, api_metrics = _fetch_channel_and_video_metrics_via_api(
        [r["video_id"] for r in published_records if r.get("video_id")]
    )

    published_metrics: List[Dict[str, Any]] = []
    sector_scores: Dict[str, List[float]] = {}
    short_views_series: List[int] = []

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
        if m["mode"] == "short":
            short_views_series.append(m["views"])

    avg_viral = sum(m["viral_score"] for m in published_metrics) / float(len(published_metrics)) if published_metrics else 0.0
    avg_short_views = sum(short_views_series) / float(len(short_views_series)) if short_views_series else 0.0
    recent_3_views = short_views_series[-3:] if short_views_series else []
    recent_3_avg = sum(recent_3_views) / float(len(recent_3_views)) if recent_3_views else 0.0
    momentum_ratio = round(recent_3_avg / avg_short_views, 2) if avg_short_views > 0 else 1.0

    # CLOSED-LOOP SELF-ADAPTIVE CONTROLS (automatically adjusts production parameters before each run!)
    recovery_mode = (len(short_views_series) >= 4 and momentum_ratio < 0.75) or (recent_3_avg > 0 and recent_3_avg < 350)
    adaptive_controls = {
        "regime": "RECOVERY_HIGH_RETENTION" if recovery_mode else "SCALE_WINNING_FORMULA",
        "momentum_ratio": momentum_ratio,
        "avg_short_views": round(avg_short_views, 1),
        "recent_3_avg_views": round(recent_3_avg, 1),
        "channel_subscribers": subs_count,
        "voice_rate": "+12%" if recovery_mode else "+9%",
        "beat_gap_sec": 0.10 if recovery_mode else 0.14,
        "micro_cut_interval_sec": 2.2,
        "hook_intensity": "max_conflict_shock" if recovery_mode else "high_curiosity",
        "allow_long_form_auto": subs_count >= 100,
    }

    sector_avg = {sec: round(sum(vals) / float(len(vals)), 2) for sec, vals in sector_scores.items() if vals}
    top_video = max(published_metrics, key=lambda x: x["viral_score"]) if published_metrics else None
    winning_sector = max(sector_avg.items(), key=lambda kv: kv[1])[0] if sector_avg else "motores_y_velocidad"

    unused = [ep for ep in catalog if ep["brand"] not in used_set]
    pub_count = len(used_brands)
    strategy_mode = "recovery_ultra_tight_24s" if recovery_mode else "exploit_rivalry_and_impossible_bets"

    # Prefer verified catalog brands (with bespoke props) first; only use dynamic Gemini when catalog < 3 left
    use_dynamic_gemini_topic = len(unused) == 0
    dynamic_target_sector = winning_sector if winning_sector != last_sector else ALL_SECTORS[pub_count % len(ALL_SECTORS)]

    # Prioritize highest-curiosity rivalry & shock stories (Porsche, Rolex, Apple, Disney, McDonald's, Ferrari, etc.)
    high_ctr_order = [
        "17", "26", "18", "24", "19", "23", "21", "22", "20", "25", "27", "28", "29", "30", "16",
        "05", "03", "12", "14", "06", "02", "13", "01", "07", "15", "11", "04", "10", "09", "08",
    ]
    pool = [ep for ep in (unused or catalog) if ep["sector"] != last_sector] or (unused or catalog)

    def rank_ep(ep: Dict[str, Any]) -> tuple:
        ctr_rank = high_ctr_order.index(ep["episode_id"]) if ep["episode_id"] in high_ctr_order else 99
        sec_score = sector_avg.get(ep["sector"], 0.0)
        return (ctr_rank, -sec_score)

    ranked = sorted(pool, key=rank_ep)
    next_ep = ranked[0]

    used_longs = set(ledger.get("used_long_brands", []))
    deep_dive_ep = next_ep
    if target_mode in ("medium", "long"):
        for ep in ranked:
            if ep["brand"] not in used_longs:
                deep_dive_ep = ep
                break

    snapshot = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "target_mode": target_mode,
        "channel_subscribers": subs_count,
        "published_count": len(published_metrics),
        "avg_viral_score": round(avg_viral, 2),
        "momentum_ratio": momentum_ratio,
        "adaptive_regime": adaptive_controls["regime"],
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
        "adaptive_controls": adaptive_controls,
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
