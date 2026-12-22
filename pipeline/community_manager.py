#!/usr/bin/env python3
"""
community_manager.py — Gestor Autónomo de Comentarios e Interacciones de @KronoBrand ($0.00 USD).
- Lee comentarios nuevos en los Shorts y Videos del canal vía YouTube Data API v3
  (requiere scope youtube.force-ssl en YOUTUBE_REFRESH_TOKEN; si aún no está habilitado,
  sale limpiamente sin romper el pipeline).
- Responde con mensajes cortos, naturales y con contra-pregunta generados por Gemini Free Tier
  (cero respuestas genéricas de bot) para multiplicar la retención y conversión a suscriptores.
- Publica un comentario inicial de debate en cada video recién publicado invitando a votar y
  sugerir la siguiente marca.
- Extrae marcas solicitadas por la audiencia y las guarda en strategy/audience_requests.json
  para que analytics_planner.py priorice lo que piden los suscriptores.
"""

from __future__ import annotations

import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

ROOT_DIR = Path(__file__).resolve().parent.parent
LEDGER_PATH = ROOT_DIR / "strategy" / "topic_ledger.json"
REPLIED_PATH = ROOT_DIR / "strategy" / "replied_comments.json"
REQUESTS_PATH = ROOT_DIR / "strategy" / "audience_requests.json"


def _load_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def _save_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)


def _extract_video_id(url: str) -> str:
    m = re.search(r"(?:v=|shorts/|youtu\.be/)([A-Za-z0-9_-]{11})", url)
    return m.group(1) if m else ""


def _craft_reply(comment_text: str, brand: str) -> str:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if api_key:
        try:
            from google import genai  # type: ignore

            client = genai.Client(api_key=api_key)
            prompt = (
                f"Eres el anfitrión de KronoBrand (@KronoBrand), un canal de historia de marcas. "
                f"Un espectador comentó esto en el video de {brand}: \"{comment_text}\". "
                f"Redacta UNA respuesta corta en español (máximo 22 palabras), cercana, inteligente, "
                f"que valide su punto y termine con una pregunta rápida para invitarlo a seguir comentando "
                f"o sugerir la próxima marca. Sin hashtags, sin sonar a bot."
            )
            resp = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
            text = (resp.text or "").strip().strip('"')
            if 10 <= len(text) <= 220:
                return text
        except Exception:
            pass
    return f"¡Buen punto sobre {brand}! ¿Qué otra marca o rivalidad histórica te gustaría ver en el próximo episodio? 🔥"


def _build_youtube_client():
    client_id = os.getenv("YOUTUBE_CLIENT_ID", "").strip()
    client_secret = os.getenv("YOUTUBE_CLIENT_SECRET", "").strip()
    refresh_token = os.getenv("YOUTUBE_REFRESH_TOKEN", "").strip()
    if not (client_id and client_secret and refresh_token):
        return None
    from google.oauth2.credentials import Credentials  # type: ignore
    from googleapiclient.discovery import build  # type: ignore

    creds = Credentials(
        token=None,
        refresh_token=refresh_token,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=client_id,
        client_secret=client_secret,
        scopes=["https://www.googleapis.com/auth/youtube.force-ssl"],
    )
    return build("youtube", "v3", credentials=creds)


def post_debate_comment(video_id: str, brand: str) -> bool:
    """Posts an engaging opening debate comment on a newly published Short/Video."""
    youtube = _build_youtube_client()
    if youtube is None or not video_id:
        return False
    try:
        text = (
            f"¿Conocías este origen real de {brand}? 👇 "
            f"Comenta qué marca o rivalidad histórica quieres ver mañana y suscríbete a KronoBrand 🔥"
        )
        youtube.commentThreads().insert(
            part="snippet",
            body={
                "snippet": {
                    "videoId": video_id,
                    "topLevelComment": {"snippet": {"textOriginal": text}},
                }
            },
        ).execute()
        return True
    except Exception:
        return False


def run_community_sync() -> Dict[str, Any]:
    youtube = _build_youtube_client()
    if youtube is None:
        return {"status": "skipped", "reason": "No YouTube OAuth credentials"}

    ledger = _load_json(LEDGER_PATH, {})
    replied = _load_json(REPLIED_PATH, {"replied_ids": []})
    requests_data = _load_json(REQUESTS_PATH, {"requested_brands": []})

    replied_set = set(replied.get("replied_ids", []))
    urls = list(ledger.get("used_urls", []))[-10:]
    brands = list(ledger.get("used_brands", []))
    replies_sent = 0

    for idx, url in enumerate(urls):
        vid = _extract_video_id(url)
        if not vid:
            continue
        brand = brands[idx] if idx < len(brands) else "KronoBrand"
        try:
            resp = youtube.commentThreads().list(
                part="snippet", videoId=vid, maxResults=20, order="time"
            ).execute()
        except Exception as exc:
            err_txt = str(exc).lower()
            if "videonotfound" in err_txt or "404" in err_txt or "commentsdisabled" in err_txt:
                continue
            return {
                "status": "scope_pending",
                "reason": f"Requiere scope youtube.force-ssl en YOUTUBE_REFRESH_TOKEN ({type(exc).__name__})",
                "replies_sent": replies_sent,
            }

        items = resp.get("items", [])
        # If no comment from KronoBrand exists yet on this live video, post the opening debate comment!
        has_own_comment = any(
            "kronobrand" in it["snippet"]["topLevelComment"]["snippet"].get("authorDisplayName", "").lower()
            for it in items
        )
        if not has_own_comment:
            post_debate_comment(vid, brand)

        for item in items:
            cid = item["id"]
            if cid in replied_set:
                continue
            top = item["snippet"]["topLevelComment"]["snippet"]
            author = top.get("authorDisplayName", "")
            text = top.get("textOriginal", "")
            if "kronobrand" in author.lower():
                replied_set.add(cid)
                continue
            reply_text = _craft_reply(text, brand)
            try:
                youtube.comments().insert(
                    part="snippet",
                    body={"snippet": {"parentId": cid, "textOriginal": reply_text}},
                ).execute()
                replied_set.add(cid)
                replies_sent += 1
            except Exception:
                continue

            # Capture brand suggestions mentioned in comments
            for kw in ["ferrari", "porsche", "adidas", "puma", "apple", "sony", "rolex", "toyota", "bmw", "ford", "pepsi", "mcdonald", "starbucks", "disney", "samsung", "tesla"]:
                if kw in text.lower() and kw.capitalize() not in requests_data["requested_brands"]:
                    requests_data["requested_brands"].append(kw.capitalize())

    replied["replied_ids"] = list(replied_set)[-500:]
    replied["updated_at"] = datetime.now(timezone.utc).isoformat()
    _save_json(REPLIED_PATH, replied)

    requests_data["updated_at"] = replied["updated_at"]
    _save_json(REQUESTS_PATH, requests_data)
    return {"status": "ok", "replies_sent": replies_sent, "audience_requests": requests_data["requested_brands"]}


if __name__ == "__main__":
    print(json.dumps(run_community_sync(), indent=2, ensure_ascii=False))
