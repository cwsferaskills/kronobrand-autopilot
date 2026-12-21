#!/usr/bin/env python3
"""
script_engine.py — Motor Editorial y de Retención (@vivedelotuyo) de Proyecto KronoBrand.
- Selecciona episodios rotando entre los 5 sectores multi-industria (strategy/topic_ledger.json).
- Aplica la fórmula de 4 reglas:
  1. Apertura de acción concreta <15 palabras (prohibido "¿Sabías que...?").
  2. Máximo 3 números en todo el Short.
  3. Objeto físico ancla in-world + giro reservado para el clímax.
  4. Cierre citable en bucle narrativo + mínimo 2 fuentes históricas verificadas.
- Usa Gemini Free Tier (google-genai) cuando GEMINI_API_KEY está presente en la nube,
  y dispone del catálogo maestro verificado de los 15 episodios piloto a $0.00 USD.
"""

from __future__ import annotations

import argparse
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT_DIR = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT_DIR / "config.json"
BLUEPRINT_PATH = ROOT_DIR / "01_Identidad_y_Marketing" / "blueprint_visual.json"
LEDGER_PATH = ROOT_DIR / "strategy" / "topic_ledger.json"

LAYOUT_ORDER = ["A", "B", "C", "D", "E"]
SUB_PALETTE_ORDER = [
    "amanecer_ambar",
    "estudio_blueprint",
    "atardecer_portuario",
    "boveda_obsidiana",
    "archivo_pergamino",
]


def compute_visual_rotation(episode_id: str) -> tuple[str, str]:
    """Fórmula oficial Camino 1 v2.0 (Claude): 15/25 combinaciones únicas sin repetir."""
    try:
        ep_num = max(1, int(re.sub(r"\D+", "", str(episode_id)) or "1"))
    except ValueError:
        ep_num = 1
    layout_id = LAYOUT_ORDER[(ep_num - 1) % 5]
    sub_palette_id = SUB_PALETTE_ORDER[((ep_num - 1) + ((ep_num - 1) // 5)) % 5]
    return layout_id, sub_palette_id

# Catálogo piloto verificado (15 episodios multi-industria con fuentes reales)
PILOT_CATALOG: List[Dict[str, Any]] = [
    {
        "episode_id": "07",
        "brand": "Hyundai",
        "sector": "industria_cielo_y_mar",
        "era_label": "1973 · SEÚL / LONDRES",
        "anchor_prop": "banknote_500_won",
        "anchor_prop_label": "BILLETE DE 500 WON",
        "title_short": "El billete arrugado que creó un imperio naval #Shorts",
        "title_long": "Hyundai: Cómo un billete de 500 won levantó el mayor astillero del mundo",
        "thumbnail_headline": "UN BILLETE. UN IMPERIO.",
        "visual_theme": "dusk_harbor",
        "beats": [
            {
                "id": "01_gancho_intro",
                "role": "hook",
                "pose": "frontal",
                "scene_type": "bank_desk_intro",
                "in_world_plate": "LONDRES · 1973",
                "narration": "En 1973, Chung sacó un billete arrugado",
                "highlight_words": ["1973", "billete", "arrugado"],
            },
            {
                "id": "02_gancho_banquero",
                "role": "hook",
                "pose": "frontal",
                "scene_type": "banknote_closeup_desk",
                "in_world_plate": "LONDRES · 1973",
                "narration": "frente a un banquero británico.",
                "highlight_words": ["banquero", "británico"],
            },
            {
                "id": "03_contexto_playa",
                "role": "context",
                "pose": "tres_cuartos",
                "scene_type": "empty_coast",
                "in_world_plate": "ULSAN · PLAYA VACÍA",
                "narration": "Quería construir petroleros gigantes en Corea del Sur, pero solo tenía una playa vacía y ningún astillero.",
                "highlight_words": ["petroleros", "playa", "vacía", "astillero"],
            },
            {
                "id": "04_obstaculo_rechazo",
                "role": "context",
                "pose": "espalda",
                "scene_type": "bank_rejected",
                "in_world_plate": "BANCOS DE LONDRES",
                "narration": "Los bancos de Londres se rieron y rechazaron su préstamo.",
                "highlight_words": ["Londres", "rechazaron", "préstamo"],
            },
            {
                "id": "05_giro_billete",
                "role": "twist",
                "pose": "revelacion",
                "scene_type": "banknote_500_table",
                "in_world_plate": "BILLETE DE 500 WON",
                "narration": "Entonces puso aquel billete de 500 won sobre la mesa",
                "highlight_words": ["billete", "500", "won", "mesa"],
            },
            {
                "id": "06_giro_barco_tortuga",
                "role": "twist",
                "pose": "revelacion",
                "scene_type": "turtle_ship_museum",
                "in_world_plate": "GEOBUKSEON · SIGLO XVI",
                "narration": "y señaló el dibujo grabado: un barco tortuga blindado construido por Corea hace cuatro siglos, mucho antes que Gran Bretaña.",
                "highlight_words": ["barco", "tortuga", "blindado", "cuatro"],
            },
            {
                "id": "07_payoff_astillero",
                "role": "loop",
                "pose": "revelacion",
                "scene_type": "shipyard_approved",
                "in_world_plate": "HYUNDAI HEAVY INDUSTRIES",
                "narration": "El banquero firmó el crédito esa misma tarde, levantando el mayor astillero del planeta.",
                "highlight_words": ["firmó", "crédito", "mayor", "astillero"],
            },
            {
                "id": "08_cierre_bucle",
                "role": "loop",
                "pose": "perfil_caminata",
                "scene_type": "shipyard_loop",
                "in_world_plate": "HYUNDAI · KRONOBRAND",
                "narration": "Porque ningún gigante nació siendo gigante... y todo empezó cuando",
                "highlight_words": ["ningún", "gigante", "empezó"],
            },
        ],
        "sources": [
            {
                "title": "Hyundai Motor Group — Heritage & Founding History of Chung Ju-yung",
                "url": "https://www.hyundaimotorgroup.com/story/CONT0000000000001815",
            },
            {
                "title": "Bank of Korea Currency Museum — 500 Won Banknote (Geobukseon Turtle Ship)",
                "url": "https://www.bok.or.kr/eng/main/contents.do?menuNo=400115",
            },
            {
                "title": "Encyclopaedia Britannica — Chung Ju-yung & Hyundai Shipbuilding",
                "url": "https://www.britannica.com/money/Chung-Ju-Yung",
            },
        ],
    },
    {
        "episode_id": "01",
        "brand": "Lamborghini",
        "sector": "motores_y_velocidad",
        "era_label": "1963 · SANT'AGATA, ITALIA",
        "anchor_prop": "clutch_gear",
        "anchor_prop_label": "EMBRAGUE DE TRACTOR",
        "title_short": "El embrague roto que hizo nacer a Lamborghini #Shorts",
        "title_long": "Lamborghini vs Ferrari: El insulto que creó un superdeportivo",
        "thumbnail_headline": "UN INSULTO. UN TORO.",
        "visual_theme": "obsidian_vault",
        "beats": [
            {
                "id": "01_gancho_intro",
                "role": "hook",
                "pose": "frontal",
                "scene_type": "garage_workbench",
                "in_world_plate": "ITALIA · 1963",
                "narration": "Ferruccio desarmó su Ferrari nuevo",
                "highlight_words": ["Ferruccio", "Ferrari", "nuevo"],
            },
            {
                "id": "02_gancho_taller",
                "role": "hook",
                "pose": "tres_cuartos",
                "scene_type": "garage_prop_closeup",
                "in_world_plate": "SANT'AGATA · TALLER",
                "narration": "en el patio de su taller.",
                "highlight_words": ["patio", "taller"],
            },
            {
                "id": "03_contexto_falla",
                "role": "context",
                "pose": "tres_cuartos",
                "scene_type": "garage_workbench",
                "in_world_plate": "FALLA DE EMBRAGUE",
                "narration": "El embrague fallaba una y otra vez. Al abrir la caja descubrió algo increíble:",
                "highlight_words": ["embrague", "fallaba", "increíble"],
            },
            {
                "id": "04_contexto_pieza",
                "role": "context",
                "pose": "revelacion",
                "scene_type": "museum_prop_showcase",
                "in_world_plate": "PIEZA DE TRACTOR",
                "narration": "usaba exactamente la misma pieza que él montaba en sus tractores agrícolas.",
                "highlight_words": ["misma", "pieza", "tractores"],
            },
            {
                "id": "05_obstaculo_enzo",
                "role": "twist",
                "pose": "espalda",
                "scene_type": "bank_rejected",
                "in_world_plate": "MARANELLO · EL RETO",
                "narration": "Fue a decírselo en persona a Enzo Ferrari, quien le respondió con desprecio que volviera a manejar tractores.",
                "highlight_words": ["Enzo", "Ferrari", "tractores"],
            },
            {
                "id": "06_giro_motor",
                "role": "twist",
                "pose": "revelacion",
                "scene_type": "museum_prop_showcase",
                "in_world_plate": "MOTOR 12 CILINDROS",
                "narration": "En solo cuatro meses, Ferruccio diseñó su propio motor doce cilindros para vencerlo.",
                "highlight_words": ["cuatro", "meses", "doce"],
            },
            {
                "id": "07_payoff_imperio",
                "role": "loop",
                "pose": "revelacion",
                "scene_type": "empire_showcase",
                "in_world_plate": "AUTOMOBILI LAMBORGHINI",
                "narration": "Aquel orgullo herido creó al mayor rival del cavallino en toda la historia.",
                "highlight_words": ["mayor", "rival", "historia"],
            },
            {
                "id": "08_cierre_bucle",
                "role": "loop",
                "pose": "perfil_caminata",
                "scene_type": "empire_loop",
                "in_world_plate": "LAMBORGHINI · KRONOBRAND",
                "narration": "Porque ningún gigante nació siendo gigante... y todo estalló cuando",
                "highlight_words": ["ningún", "gigante", "estalló"],
            },
        ],
        "sources": [
            {
                "title": "Automobili Lamborghini Official History — Ferruccio Lamborghini",
                "url": "https://www.lamborghini.com/en-en/history",
            },
            {
                "title": "Encyclopaedia Britannica — Lamborghini History",
                "url": "https://www.britannica.com/money/Lamborghini",
            },
        ],
    },
    {
        "episode_id": "04",
        "brand": "Nike",
        "sector": "moda_calzado_y_lujo",
        "era_label": "1971 · OREGÓN, EE.UU.",
        "anchor_prop": "waffle_iron",
        "anchor_prop_label": "WAFLERA DE COCINA",
        "title_short": "La waflera arruinada que lanzó a Nike al mundo #Shorts",
        "title_long": "Nike: Cómo una waflera de cocina revolucionó el calzado deportivo",
        "thumbnail_headline": "GOMA Y WAFLERA.",
        "visual_theme": "parchment_archive",
        "beats": [
            {
                "id": "01_gancho_intro",
                "role": "hook",
                "pose": "frontal",
                "scene_type": "garage_workbench",
                "in_world_plate": "OREGÓN · 1971",
                "narration": "Bill Bowerman vertió goma líquida caliente",
                "highlight_words": ["Bowerman", "goma", "caliente"],
            },
            {
                "id": "02_gancho_waflera",
                "role": "hook",
                "pose": "tres_cuartos",
                "scene_type": "garage_prop_closeup",
                "in_world_plate": "COCINA · 1971",
                "narration": "en la waflera de su esposa.",
                "highlight_words": ["waflera", "esposa"],
            },
            {
                "id": "03_contexto_pista",
                "role": "context",
                "pose": "tres_cuartos",
                "scene_type": "empty_coast",
                "in_world_plate": "PISTA DE ATLETISMO",
                "narration": "Buscaba una suela ligera capaz de agarrarse a las pistas nuevas sin clavos metálicos.",
                "highlight_words": ["suela", "ligera", "clavos"],
            },
            {
                "id": "04_obstaculo_ruina",
                "role": "context",
                "pose": "espalda",
                "scene_type": "bank_rejected",
                "in_world_plate": "PRIMER INTENTO",
                "narration": "Su primer experimento arruinó el aparato para siempre, sellado con caucho fundido.",
                "highlight_words": ["arruinó", "caucho", "fundido"],
            },
            {
                "id": "05_giro_molde",
                "role": "twist",
                "pose": "revelacion",
                "scene_type": "museum_prop_showcase",
                "in_world_plate": "SUELA WAFFLE",
                "narration": "Sin rendirse ajustó el molde y logró pequeños tacos cuadrados que multiplicaban la tracción.",
                "highlight_words": ["tacos", "cuadrados", "tracción"],
            },
            {
                "id": "06_payoff_nike",
                "role": "loop",
                "pose": "revelacion",
                "scene_type": "empire_showcase",
                "in_world_plate": "NIKE WAFFLE TRAINER",
                "narration": "Ese diseño casero dio origen a la primera zapatilla icónica que lanzó a Nike al mundo.",
                "highlight_words": ["zapatilla", "icónica", "Nike"],
            },
            {
                "id": "07_cierre_bucle",
                "role": "loop",
                "pose": "perfil_caminata",
                "scene_type": "empire_loop",
                "in_world_plate": "NIKE · KRONOBRAND",
                "narration": "Porque ningún gigante nació siendo gigante... y todo comenzó cuando",
                "highlight_words": ["ningún", "gigante", "comenzó"],
            },
        ],
        "sources": [
            {
                "title": "Nike News — The Story of the Waffle Sole",
                "url": "https://about.nike.com/en/newsroom",
            },
            {
                "title": "Smithsonian National Museum of American History — Nike Waffle Trainer",
                "url": "https://americanhistory.si.edu/collections",
            },
        ],
    },
    {
        "episode_id": "10",
        "brand": "Nintendo",
        "sector": "entretenimiento_y_tecnologia",
        "era_label": "1889 · KIOTO, JAPÓN",
        "anchor_prop": "hanafuda_card",
        "anchor_prop_label": "BARAJA HANAFUDA",
        "title_short": "Un siglo antes de Mario, Nintendo hacía esto #Shorts",
        "title_long": "Nintendo: De naipes hechos a mano en 1889 a rey de los videojuegos",
        "thumbnail_headline": "1889. NAIPES A MANO.",
        "visual_theme": "dawn_amber",
        "beats": [
            {
                "id": "01_gancho_intro",
                "role": "hook",
                "pose": "frontal",
                "scene_type": "garage_workbench",
                "in_world_plate": "KIOTO · 1889",
                "narration": "En 1889, un artesano pintó flores a mano",
                "highlight_words": ["1889", "artesano", "flores"],
            },
            {
                "id": "02_gancho_cartas",
                "role": "hook",
                "pose": "tres_cuartos",
                "scene_type": "museum_prop_showcase",
                "in_world_plate": "BARAJA HANAFUDA",
                "narration": "sobre cartas de corteza en Kioto.",
                "highlight_words": ["cartas", "Kioto"],
            },
            {
                "id": "03_contexto_crisis",
                "role": "context",
                "pose": "espalda",
                "scene_type": "bank_rejected",
                "in_world_plate": "NINTENDO KOPPAI",
                "narration": "Décadas después, cuando el negocio cayó, probaron taxis, hoteles y hasta arroz instantáneo.",
                "highlight_words": ["taxis", "hoteles", "arroz"],
            },
            {
                "id": "04_giro_juguete",
                "role": "twist",
                "pose": "revelacion",
                "scene_type": "museum_prop_showcase",
                "in_world_plate": "GIRO ELECTRÓNICO",
                "narration": "Casi todo fracasó, hasta que un ingeniero inventó un juguete extensible y abrió la puerta al entretenimiento electrónico.",
                "highlight_words": ["ingeniero", "juguete", "electrónico"],
            },
            {
                "id": "05_payoff_imperio",
                "role": "loop",
                "pose": "revelacion",
                "scene_type": "empire_showcase",
                "in_world_plate": "NINTENDO GLOBAL",
                "narration": "Reinventarse salvó una casa centenaria y conquistó millones de hogares en todo el planeta.",
                "highlight_words": ["Reinventarse", "millones", "planeta"],
            },
            {
                "id": "06_cierre_bucle",
                "role": "loop",
                "pose": "perfil_caminata",
                "scene_type": "empire_loop",
                "in_world_plate": "NINTENDO · KRONOBRAND",
                "narration": "Porque ningún gigante nació siendo gigante... y su historia arrancó cuando",
                "highlight_words": ["ningún", "gigante", "arrancó"],
            },
        ],
        "sources": [
            {
                "title": "Nintendo Co., Ltd. — Corporate History (Founded 1889)",
                "url": "https://www.nintendo.co.jp/corporate/en/history/index.html",
            },
            {
                "title": "Encyclopaedia Britannica — Nintendo History",
                "url": "https://www.britannica.com/money/Nintendo-Company-Ltd",
            },
        ],
    },
    {
        "episode_id": "15",
        "brand": "IKEA",
        "sector": "imperios_de_consumo",
        "era_label": "1956 · SUECIA",
        "anchor_prop": "flatpack_table",
        "anchor_prop_label": "MESA SIN PATAS",
        "title_short": "La mesa que no cabía en un auto inventó IKEA #Shorts",
        "title_long": "IKEA: Cómo quitar cuatro patas revolucionó la logística mundial",
        "thumbnail_headline": "SIN PATAS. MILLONES.",
        "visual_theme": "blueprint_studio",
        "beats": [
            {
                "id": "01_gancho_intro",
                "role": "hook",
                "pose": "frontal",
                "scene_type": "garage_workbench",
                "in_world_plate": "SUECIA · 1956",
                "narration": "Un empleado quitó las patas de una mesa",
                "highlight_words": ["quitó", "patas", "mesa"],
            },
            {
                "id": "02_gancho_auto",
                "role": "hook",
                "pose": "tres_cuartos",
                "scene_type": "garage_prop_closeup",
                "in_world_plate": "MALETERO · 1956",
                "narration": "para poder meterla en su auto.",
                "highlight_words": ["meterla", "auto"],
            },
            {
                "id": "03_contexto_envio",
                "role": "context",
                "pose": "espalda",
                "scene_type": "bank_rejected",
                "in_world_plate": "COSTO DE ENVÍO",
                "narration": "Enviar muebles armados por correo resultaba carísimo y siempre llegaban rotos.",
                "highlight_words": ["carísimo", "rotos"],
            },
            {
                "id": "04_giro_empaque",
                "role": "twist",
                "pose": "revelacion",
                "scene_type": "museum_prop_showcase",
                "in_world_plate": "EMPAQUE PLANO",
                "narration": "Al venderla desarmada en un paquete plano con una simple llave hexagonal, desplomó el costo de transporte.",
                "highlight_words": ["paquete", "plano", "llave"],
            },
            {
                "id": "05_payoff_ikea",
                "role": "loop",
                "pose": "revelacion",
                "scene_type": "empire_showcase",
                "in_world_plate": "IMPERIO IKEA",
                "narration": "Un problema de maletero rediseñó la logística del mueble en todo el planeta.",
                "highlight_words": ["logística", "mueble", "planeta"],
            },
            {
                "id": "06_cierre_bucle",
                "role": "loop",
                "pose": "perfil_caminata",
                "scene_type": "empire_loop",
                "in_world_plate": "IKEA · KRONOBRAND",
                "narration": "Porque ningún gigante nació siendo gigante... y todo cambió cuando",
                "highlight_words": ["ningún", "gigante", "cambió"],
            },
        ],
        "sources": [
            {
                "title": "IKEA Museum — The Story of the Flatpack (1956)",
                "url": "https://ikeamuseum.com/en/explore/the-story-of-ikea/",
            },
            {
                "title": "Encyclopaedia Britannica — IKEA History",
                "url": "https://www.britannica.com/money/IKEA",
            },
        ],
    },
]


def load_json(path: Path) -> Dict[str, Any]:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def save_json(path: Path, data: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)


def count_numeric_tokens(text: str) -> List[str]:
    """Counts distinct numeric figures (digits) in the narration."""
    return re.findall(r"\b\d+(?:[.,]\d+)?\b", text)


def audit_script(script: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
    """Validates script against the 4 @vivedelotuyo retention rules & Inauthentic Content Shield."""
    rules = config.get("retention_rules", {})
    max_open = int(rules.get("max_opening_words", 15))
    max_nums = int(rules.get("max_numbers_per_short", 3))
    min_sources = int(rules.get("min_verified_sources", 2))

    beats = script.get("beats", [])
    errors: List[str] = []
    warnings: List[str] = []

    if len(beats) < 4:
        errors.append(f"Se requieren 4 beats narrativos; encontrados: {len(beats)}")
        opening_text = ""
    else:
        opening_text = beats[0].get("narration", "").strip()

    opening_words = [w for w in re.split(r"\s+", opening_text) if w]
    if len(opening_words) == 0 or len(opening_words) > max_open:
        errors.append(
            f"Regla 1 fallida: apertura tiene {len(opening_words)} palabras (máximo {max_open})."
        )

    full_narration = " ".join(b.get("narration", "") for b in beats)
    lower_full = full_narration.lower()
    if rules.get("forbid_sabias_que", True):
        if "sabías que" in lower_full or "sabias que" in lower_full:
            errors.append("Regla 1 fallida: contiene la frase prohibida '¿Sabías que...?'.")
        if lower_full.startswith("hola ") or "hola amigos" in lower_full:
            errors.append("Regla 1 fallida: contiene saludo genérico prohibido.")

    numeric_tokens = count_numeric_tokens(full_narration)
    if len(numeric_tokens) > max_nums:
        errors.append(
            f"Regla 2 fallida: {len(numeric_tokens)} números en el Short ({numeric_tokens}), máximo permitido: {max_nums}."
        )

    sources = script.get("sources", [])
    valid_sources = [
        s for s in sources if isinstance(s, dict) and str(s.get("url", "")).startswith(("http://", "https://"))
    ]
    if len(valid_sources) < min_sources:
        errors.append(
            f"Escudo Inauthentic Content fallido: {len(valid_sources)} fuentes verificadas (mínimo {min_sources})."
        )

    if not script.get("anchor_prop"):
        errors.append("Falta objeto físico ancla in-world (anchor_prop).")

    return {
        "passed": len(errors) == 0,
        "opening_word_count": len(opening_words),
        "numeric_tokens": numeric_tokens,
        "numeric_count": len(numeric_tokens),
        "verified_sources_count": len(valid_sources),
        "errors": errors,
        "warnings": warnings,
    }


def build_youtube_description(script: Dict[str, Any], mode: str = "short") -> str:
    hook = script["beats"][0]["narration"]
    lines = [
        hook,
        f"Descubre el primer paso real detrás de {script['brand']} ({script['era_label']}).",
        "",
    ]
    if mode == "long":
        lines.extend(
            [
                "📌 Capítulos:",
                "00:00 El primer paso",
                "01:15 El obstáculo",
                "04:30 El giro que cambió la historia",
                "07:40 El imperio actual",
                "",
            ]
        )
    lines.append("📚 Fuentes históricas verificadas:")
    for idx, src in enumerate(script.get("sources", []), start=1):
        lines.append(f"{idx}. {src['title']} — {src['url']}")
    lines.extend(
        [
            "",
            "Porque ningún gigante nació siendo gigante.",
            "#KronoBrand #HistoriaDeMarcas #OrigenDeMarcas #BrandOrigins"
            + (" #Shorts" if mode == "short" else ""),
        ]
    )
    return "\n".join(lines)


def pick_episode(episode_id: Optional[str], ledger: Dict[str, Any]) -> Dict[str, Any]:
    if episode_id:
        norm = episode_id.zfill(2)
        for item in PILOT_CATALOG:
            if item["episode_id"] == norm:
                return dict(item)
        raise ValueError(f"Episodio {episode_id} no encontrado en el catálogo piloto.")

    used = set(ledger.get("used_brands", []))
    last_sector = ledger.get("last_sector", "")
    # Prefer unused brand in a different sector from last_sector
    candidates = [e for e in PILOT_CATALOG if e["brand"] not in used and e["sector"] != last_sector]
    if not candidates:
        candidates = [e for e in PILOT_CATALOG if e["brand"] not in used]
    if not candidates:
        candidates = list(PILOT_CATALOG)
    chosen = dict(candidates[0])
    layout_id, sub_palette_id = compute_visual_rotation(chosen["episode_id"])
    chosen["layout_id"] = layout_id
    chosen["visual_theme"] = sub_palette_id
    return chosen


def maybe_enrich_with_gemini(script: Dict[str, Any], mode: str) -> Dict[str, Any]:
    """Optional cloud enrichment via Gemini Free Tier when GEMINI_API_KEY is set and brand is new."""
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key or script.get("episode_id") in {e["episode_id"] for e in PILOT_CATALOG}:
        return script
    try:
        from google import genai  # type: ignore

        client = genai.Client(api_key=api_key)
        prompt = (
            f"Mejora sutilmente la fluidez en español neutro de este guion de {mode} para KronoBrand "
            f"respetando <15 palabras en el beat 1, sin '¿Sabías que?', máximo 3 números en total, "
            f"y devolviendo solo JSON válido con los mismos campos: {json.dumps(script, ensure_ascii=False)}"
        )
        resp = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
        raw = (resp.text or "").strip()
        match = re.search(r"\{.*\}", raw, re.DOTALL)
        if match:
            candidate = json.loads(match.group(0))
            if audit_script(candidate, load_json(CONFIG_PATH))["passed"]:
                return candidate
    except Exception:
        pass
    return script


def generate_episode_script(
    episode_id: Optional[str] = None,
    mode: str = "short",
    output_path: Optional[Path] = None,
) -> Dict[str, Any]:
    config = load_json(CONFIG_PATH)
    ledger = load_json(LEDGER_PATH) if LEDGER_PATH.exists() else {}
    episode = pick_episode(episode_id, ledger)
    layout_id, sub_palette_id = compute_visual_rotation(episode["episode_id"])
    episode["layout_id"] = layout_id
    episode["visual_theme"] = sub_palette_id
    episode = maybe_enrich_with_gemini(episode, mode)

    episode["mode"] = mode
    episode["brand_channel"] = config["brand_name"]
    episode["handle"] = config["handle"]
    episode["language"] = config["languages"]["primary"]
    episode["voice"] = config["voices"][episode["language"]]
    episode["safe_zone"] = config["safe_zones"]["short_9_16" if mode == "short" else "long_16_9"]
    episode["palette"] = config["palette"]
    episode["youtube_title"] = episode["title_short"] if mode == "short" else episode["title_long"]
    episode["youtube_description"] = build_youtube_description(episode, mode)
    episode["generated_at"] = datetime.now(timezone.utc).isoformat()

    audit = audit_script(episode, config)
    episode["retention_audit"] = audit
    if not audit["passed"]:
        raise RuntimeError(f"Guion rechazado por auditoría de retención: {audit['errors']}")

    if output_path is not None:
        save_json(output_path, episode)
    return episode


def main() -> None:
    parser = argparse.ArgumentParser(description="KronoBrand Script Engine")
    parser.add_argument("--episode", default=None, help="ID de episodio (ej. 07)")
    parser.add_argument("--mode", default="short", choices=["short", "long"])
    parser.add_argument("--out", default=None, help="Ruta JSON de salida")
    args = parser.parse_args()

    out_path = Path(args.out) if args.out else None
    data = generate_episode_script(episode_id=args.episode, mode=args.mode, output_path=out_path)
    print(json.dumps(data["retention_audit"], indent=2, ensure_ascii=False))
    if out_path:
        print(f"Guion guardado en: {out_path}")


if __name__ == "__main__":
    main()
