#!/usr/bin/env python3
"""
community_manager.py — Gestor Autónomo de Comentarios e Interacciones de @KronoBrand ($0.00 USD).
- Resuelve la marca EXACTA por video_id desde `published_videos` en strategy/topic_ledger.json
  (jamás usa "KronoBrand" ni mezcla marcas entre videos).
- Auto-repara cualquier comentario propio previo con nombre de marca equivocado ("KronoBrand" o
  marca de otro episodio) usando youtube.comments().update().
- Responde comentarios de espectadores con mensajes cortos y naturales vía Gemini Free Tier.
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


def _craft_reply(comment_text: str, brand: str) -> str:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if api_key:
        try:
            from google import genai  # type: ignore

            client = genai.Client(api_key=api_key)
            prompt = (
                f"Eres el anfitrión de KronoBrand (@KronoBrand), un canal de historia de marcas. "
                f"Un espectador comentó esto en el video sobre {brand}: \"{comment_text}\". "
                f"Redacta UNA respuesta corta en español (máximo 22 palabras), cercana, inteligente, "
                f"que valide su punto mencionando a {brand} (NUNCA digas 'sobre KronoBrand') y termine "
                f"con una pregunta rápida para invitarlo a sugerir la próxima marca. Sin hashtags."
            )
            resp = client.models.generate_content(model="gemini-3.5-flash-lite", contents=prompt)
            text = (resp.text or "").strip().strip('"')
            if 10 <= len(text) <= 220 and "sobre kronobrand" not in text.lower():
                return text
        except Exception:
            pass
    return f"¡Excelente punto sobre {brand}! ¿Qué otra marca o rivalidad histórica quieres ver en el próximo episodio? 🔥"


def _expected_debate_comment(brand: str) -> str:
    return (
        f"¿Conocías este origen real de {brand}? 👇 "
        f"Comenta qué marca o rivalidad histórica quieres ver mañana y suscríbete a KronoBrand 🔥"
    )


def post_debate_comment(youtube, video_id: str, brand: str) -> bool:
    if youtube is None or not video_id or not brand or brand.lower() == "kronobrand":
        return False
    try:
        youtube.commentThreads().insert(
            part="snippet",
            body={
                "snippet": {
                    "videoId": video_id,
                    "topLevelComment": {"snippet": {"textOriginal": _expected_debate_comment(brand)}},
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

    records: List[Dict[str, Any]] = list(ledger.get("published_videos", []))[-15:]
    replies_sent = 0
    comments_repaired = 0

    for rec in records:
        vid = rec.get("video_id") or _extract_video_id(rec.get("url", ""))
        brand = str(rec.get("brand", "")).strip()
        if not vid or not brand or brand.lower() == "kronobrand":
            continue
        try:
            resp = youtube.commentThreads().list(
                part="snippet,replies", videoId=vid, maxResults=25, order="time"
            ).execute()
        except Exception as exc:
            err_txt = str(exc).lower()
            if "videonotfound" in err_txt or "404" in err_txt or "commentsdisabled" in err_txt:
                continue
            return {
                "status": "scope_pending",
                "reason": f"Requiere scope youtube.force-ssl ({type(exc).__name__})",
                "replies_sent": replies_sent,
                "comments_repaired": comments_repaired,
            }

        items = resp.get("items", [])
        has_own_comment = False
        for item in items:
            cid = item["id"]
            top_comment = item["snippet"]["topLevelComment"]
            top = top_comment["snippet"]
            author = top.get("authorDisplayName", "")
            text = top.get("textOriginal", "")

            # Auto-repair any own comment that had the wrong brand name (e.g. "KronoBrand" or "Nike" on Hyundai)
            if "kronobrand" in author.lower():
                has_own_comment = True
                replied_set.add(cid)
                expected = _expected_debate_comment(brand)
                if "origen real de" in text.lower() and brand.lower() not in text.lower():
                    try:
                        youtube.comments().update(
                            part="snippet",
                            body={"id": top_comment["id"], "snippet": {"textOriginal": expected}},
                        ).execute()
                        comments_repaired += 1
                    except Exception:
                        pass
                continue

            # Also repair any own reply in this thread that mistakenly said "sobre KronoBrand"
            for rep in item.get("replies", {}).get("comments", []):
                r_snip = rep.get("snippet", {})
                if "kronobrand" in r_snip.get("authorDisplayName", "").lower():
                    r_txt = r_snip.get("textOriginal", "")
                    if "sobre kronobrand" in r_txt.lower():
                        fixed_reply = re.sub(r"sobre\s+KronoBrand", f"sobre {brand}", r_txt, flags=re.IGNORECASE)
                        try:
                            youtube.comments().update(
                                part="snippet",
                                body={"id": rep["id"], "snippet": {"textOriginal": fixed_reply}},
                            ).execute()
                            comments_repaired += 1
                        except Exception:
                            pass

            if cid in replied_set:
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

            for kw in ["ferrari", "porsche", "adidas", "puma", "apple", "sony", "rolex", "toyota", "bmw", "ford", "pepsi", "mcdonald", "starbucks", "disney", "samsung", "tesla"]:
                if kw in text.lower() and kw.capitalize() not in requests_data["requested_brands"]:
                    requests_data["requested_brands"].append(kw.capitalize())

        if not has_own_comment:
            post_debate_comment(youtube, vid, brand)

    replied["replied_ids"] = list(replied_set)[-500:]
    replied["updated_at"] = datetime.now(timezone.utc).isoformat()
    _save_json(REPLIED_PATH, replied)

    requests_data["updated_at"] = replied["updated_at"]
    _save_json(REQUESTS_PATH, requests_data)
    return {
        "status": "ok",
        "replies_sent": replies_sent,
        "comments_repaired": comments_repaired,
        "audience_requests": requests_data["requested_brands"],
    }


if __name__ == "__main__":
    print(json.dumps(run_community_sync(), indent=2, ensure_ascii=False))
