#!/usr/bin/env python3
"""
upload_youtube.py — Publicador Programado YouTube Data API v3 de Proyecto KronoBrand.
- Usa OAuth2 Refresh Token desde GitHub Secrets (YOUTUBE_CLIENT_ID,
  YOUTUBE_CLIENT_SECRET, YOUTUBE_REFRESH_TOKEN) a $0.00 USD.
- Programa publicación en horarios pico de Ecuador (UTC-5: 12:30 / 19:30).
- Adjunta miniatura (Avatar 3D para Largos / Objeto Ancla para Shorts) y descripción
  con bloque obligatorio de fuentes verificadas (Escudo Inauthentic Content).
"""

from __future__ import annotations

import argparse
import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, Optional

from script_engine import CONFIG_PATH, load_json


def next_peak_publish_iso(config: Dict[str, Any]) -> str:
    """Computes next Ecuador UTC-5 peak slot (12:30 or 19:30) in ISO-8601 UTC."""
    ecuador_tz = timezone(timedelta(hours=-5))
    now_ec = datetime.now(ecuador_tz)
    slots = config.get("cadence", {}).get("peak_hours_ecuador_utc5", [[12, 30], [19, 30]])
    candidates = []
    for day_offset in (0, 1):
        base = now_ec + timedelta(days=day_offset)
        for hh, mm in slots:
            dt = base.replace(hour=hh, minute=mm, second=0, microsecond=0)
            if dt > now_ec + timedelta(minutes=20):
                candidates.append(dt)
    target = min(candidates) if candidates else (now_ec + timedelta(hours=2))
    return target.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def upload_to_youtube(
    video_path: Path,
    script_path: Path,
    thumbnail_path: Optional[Path] = None,
    dry_run: bool = False,
) -> Dict[str, Any]:
    config = load_json(CONFIG_PATH)
    script = load_json(script_path)
    publish_at = next_peak_publish_iso(config)

    client_id = os.getenv("YOUTUBE_CLIENT_ID", "").strip()
    client_secret = os.getenv("YOUTUBE_CLIENT_SECRET", "").strip()
    refresh_token = os.getenv("YOUTUBE_REFRESH_TOKEN", "").strip()

    tags = [
        "KronoBrand",
        script["brand"],
        "historia de marcas",
        "origen de marcas",
        "documental animado",
        "brand origins",
    ]
    if script.get("mode") == "short":
        tags.append("Shorts")

    body = {
        "snippet": {
            "title": script["youtube_title"][:100],
            "description": script["youtube_description"],
            "tags": tags,
            "categoryId": "27",  # Education
            "defaultLanguage": script.get("language", "es"),
        },
        "status": {
            "privacyStatus": "private",
            "publishAt": publish_at,
            "selfDeclaredMadeForKids": False,
        },
    }

    if dry_run or not (client_id and client_secret and refresh_token):
        return {
            "uploaded": False,
            "dry_run": True,
            "reason": "dry_run activo o credenciales YouTube OAuth pendientes en Secrets",
            "scheduled_publish_utc": publish_at,
            "title": body["snippet"]["title"],
        }

    from google.oauth2.credentials import Credentials  # type: ignore
    from googleapiclient.discovery import build  # type: ignore
    from googleapiclient.http import MediaFileUpload  # type: ignore

    creds = Credentials(
        token=None,
        refresh_token=refresh_token,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=client_id,
        client_secret=client_secret,
        scopes=[
            "https://www.googleapis.com/auth/youtube.upload",
            "https://www.googleapis.com/auth/youtube.force-ssl",
        ],
    )
    youtube = build("youtube", "v3", credentials=creds)

    # LAYER 3 LIVE YOUTUBE ANTI-DUPLICATE CHECK: query actual live uploads on @KronoBrand!
    target_title_norm = " ".join(body["snippet"]["title"].lower().split())
    try:
        ch_resp = youtube.channels().list(mine=True, part="contentDetails").execute()
        uploads_pl = ch_resp["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
        pl_resp = youtube.playlistItems().list(part="snippet", playlistId=uploads_pl, maxResults=50).execute()
        live_titles = {
            " ".join(it["snippet"].get("title", "").lower().split())
            for it in pl_resp.get("items", [])
        }
        if target_title_norm in live_titles:
            raise RuntimeError(
                f"BLOQUEO YOUTUBE API ANTI-DUPLICADOS: ya existe un video publicado en vivo con el título '{body['snippet']['title']}'."
            )
    except RuntimeError:
        raise
    except Exception:
        pass

    media = MediaFileUpload(str(video_path), mimetype="video/mp4", resumable=True)
    request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)
    response = request.execute()
    video_id = response.get("id")

    thumb_uploaded = False
    if video_id and thumbnail_path and thumbnail_path.exists():
        try:
            youtube.thumbnails().set(
                videoId=video_id,
                media_body=MediaFileUpload(str(thumbnail_path), mimetype="image/jpeg"),
            ).execute()
            thumb_uploaded = True
        except Exception:
            thumb_uploaded = False

    return {
        "uploaded": True,
        "video_id": video_id,
        "url": f"https://www.youtube.com/watch?v={video_id}",
        "scheduled_publish_utc": publish_at,
        "thumbnail_uploaded": thumb_uploaded,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="KronoBrand YouTube Uploader")
    parser.add_argument("--video", required=True)
    parser.add_argument("--script", required=True)
    parser.add_argument("--thumbnail", default=None)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    res = upload_to_youtube(
        video_path=Path(args.video),
        script_path=Path(args.script),
        thumbnail_path=Path(args.thumbnail) if args.thumbnail else None,
        dry_run=args.dry_run,
    )
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
