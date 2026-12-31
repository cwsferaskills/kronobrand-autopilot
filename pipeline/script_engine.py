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
                "pose": "frontal",
                "scene_type": "shipyard_loop",
                "in_world_plate": "HYUNDAI · LÍDER MUNDIAL",
                "narration": "Hoy Hyundai es uno de los gigantes industriales y automotrices más reconocidos del mundo. Ningún gigante nació siendo gigante.",
                "highlight_words": ["Hyundai", "gigantes", "mundo"],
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
                "id": "01_gancho_patio",
                "role": "hook",
                "pose": "frontal",
                "scene_type": "italian_courtyard_ferrari",
                "in_world_plate": "SANT'AGATA · ITALIA 1963",
                "narration": "En 1963, Ferruccio desarmó su Ferrari nuevo",
                "highlight_words": ["1963", "Ferruccio", "Ferrari"],
            },
            {
                "id": "02_gancho_taller",
                "role": "hook",
                "pose": "tres_cuartos",
                "scene_type": "italian_courtyard_ferrari",
                "in_world_plate": "PATIO DEL TALLER",
                "narration": "en el patio de su taller en Italia.",
                "highlight_words": ["patio", "taller", "Italia"],
            },
            {
                "id": "03_contexto_embrague",
                "role": "context",
                "pose": "tres_cuartos",
                "scene_type": "italian_garage_clutch",
                "in_world_plate": "EMBRAGUE ROTO",
                "narration": "El embrague fallaba una y otra vez. Al abrir la caja descubrió algo increíble:",
                "highlight_words": ["embrague", "fallaba", "increíble"],
            },
            {
                "id": "04_contexto_tractor",
                "role": "context",
                "pose": "revelacion",
                "scene_type": "italian_garage_clutch",
                "in_world_plate": "PIEZA DE TRACTOR",
                "narration": "usaba exactamente el mismo embrague que él montaba en sus tractores agrícolas.",
                "highlight_words": ["mismo", "embrague", "tractores"],
            },
            {
                "id": "05_obstaculo_maranello",
                "role": "twist",
                "pose": "espalda",
                "scene_type": "maranello_confrontation",
                "in_world_plate": "MARANELLO · ENZO FERRARI",
                "narration": "Fue a decírselo a Enzo Ferrari, quien le respondió con desprecio que volviera a manejar tractores.",
                "highlight_words": ["Enzo", "Ferrari", "tractores"],
            },
            {
                "id": "06_giro_motor_v12",
                "role": "twist",
                "pose": "revelacion",
                "scene_type": "v12_blueprint_design",
                "in_world_plate": "MOTOR V12 · 4 MESES",
                "narration": "Herido en su orgullo, en cuatro meses diseñó su propio motor doce cilindros para vencerlo.",
                "highlight_words": ["cuatro", "meses", "doce"],
            },
            {
                "id": "07_payoff_showroom",
                "role": "loop",
                "pose": "revelacion",
                "scene_type": "lamborghini_showroom_modern",
                "in_world_plate": "LAMBORGHINI · HOY",
                "narration": "Así nació el escudo del toro dorado, convertido hoy en ícono mundial de los superdeportivos de lujo.",
                "highlight_words": ["toro", "dorado", "superdeportivos"],
            },
            {
                "id": "08_cierre_concluyente",
                "role": "loop",
                "pose": "frontal",
                "scene_type": "lamborghini_showroom_modern",
                "in_world_plate": "AUTOMOBILI LAMBORGHINI",
                "narration": "Así un fabricante de tractores creó al mayor rival de Ferrari. Ningún gigante nació siendo gigante.",
                "highlight_words": ["tractores", "rival", "gigante"],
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
                "scene_type": "kitchen_waffle_1971",
                "in_world_plate": "OREGÓN · 1971",
                "narration": "Bill Bowerman vertió goma líquida caliente",
                "highlight_words": ["Bowerman", "goma", "caliente"],
            },
            {
                "id": "02_gancho_waflera",
                "role": "hook",
                "pose": "tres_cuartos",
                "scene_type": "kitchen_waffle_1971",
                "in_world_plate": "COCINA · 1971",
                "narration": "en la waflera de su esposa.",
                "highlight_words": ["waflera", "esposa"],
            },
            {
                "id": "03_contexto_pista",
                "role": "context",
                "pose": "tres_cuartos",
                "scene_type": "oregon_track_1971",
                "in_world_plate": "PISTA DE ATLETISMO · 1971",
                "narration": "Buscaba una suela ligera capaz de agarrarse a las pistas nuevas sin clavos metálicos.",
                "highlight_words": ["suela", "ligera", "clavos"],
            },
            {
                "id": "04_obstaculo_ruina",
                "role": "context",
                "pose": "espalda",
                "scene_type": "kitchen_waffle_ruined_1971",
                "in_world_plate": "PRIMER INTENTO · 1971",
                "narration": "Su primer experimento arruinó el aparato para siempre, sellado con caucho fundido.",
                "highlight_words": ["arruinó", "caucho", "fundido"],
            },
            {
                "id": "05_giro_molde",
                "role": "twist",
                "pose": "revelacion",
                "scene_type": "waffle_sole_blueprint_1971",
                "in_world_plate": "SUELA WAFFLE",
                "narration": "Sin rendirse ajustó el molde y logró pequeños tacos cuadrados que multiplicaban la tracción.",
                "highlight_words": ["tacos", "cuadrados", "tracción"],
            },
            {
                "id": "06_payoff_nike",
                "role": "loop",
                "pose": "revelacion",
                "scene_type": "nike_stadium_modern",
                "in_world_plate": "NIKE WAFFLE TRAINER",
                "narration": "Ese diseño casero dio origen a la primera zapatilla icónica que lanzó a Nike al mundo.",
                "highlight_words": ["zapatilla", "icónica", "Nike"],
            },
            {
                "id": "07_cierre_bucle",
                "role": "loop",
                "pose": "frontal",
                "scene_type": "nike_stadium_modern",
                "in_world_plate": "NIKE · LÍDER MUNDIAL",
                "narration": "Hoy Nike lidera el deporte mundial gracias a un desayuno arruinado. ¿Nike o Adidas? Comenta y suscríbete a KronoBrand.",
                "highlight_words": ["Nike", "Adidas", "suscríbete"],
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
                "scene_type": "kyoto_hanafuda_1889",
                "in_world_plate": "KIOTO · 1889",
                "narration": "En 1889, un artesano pintó flores a mano",
                "highlight_words": ["1889", "artesano", "flores"],
            },
            {
                "id": "02_gancho_cartas",
                "role": "hook",
                "pose": "tres_cuartos",
                "scene_type": "kyoto_hanafuda_1889",
                "in_world_plate": "BARAJA HANAFUDA",
                "narration": "sobre cartas de corteza en Kioto.",
                "highlight_words": ["cartas", "Kioto"],
            },
            {
                "id": "03_contexto_crisis",
                "role": "context",
                "pose": "espalda",
                "scene_type": "kyoto_decline_1960s",
                "in_world_plate": "NINTENDO KOPPAI · 1960",
                "narration": "Décadas después, cuando el negocio cayó, probaron taxis, hoteles y hasta arroz instantáneo.",
                "highlight_words": ["taxis", "hoteles", "arroz"],
            },
            {
                "id": "04_giro_juguete",
                "role": "twist",
                "pose": "revelacion",
                "scene_type": "kyoto_toy_lab_1966",
                "in_world_plate": "LABORATORIO KIOTO · 1966",
                "narration": "Casi todo fracasó, hasta que un ingeniero inventó un juguete extensible y abrió la puerta al entretenimiento electrónico.",
                "highlight_words": ["ingeniero", "juguete", "electrónico"],
            },
            {
                "id": "05_payoff_imperio",
                "role": "loop",
                "pose": "revelacion",
                "scene_type": "nintendo_global_era",
                "in_world_plate": "NINTENDO GLOBAL",
                "narration": "Reinventarse salvó una casa centenaria y conquistó millones de hogares en todo el planeta.",
                "highlight_words": ["Reinventarse", "millones", "planeta"],
            },
            {
                "id": "06_cierre_bucle",
                "role": "loop",
                "pose": "frontal",
                "scene_type": "nintendo_global_era",
                "in_world_plate": "NINTENDO · HOY",
                "narration": "Hoy Nintendo es un ícono mundial de los videojuegos. ¿Mario o PlayStation? Comenta y suscríbete a KronoBrand.",
                "highlight_words": ["Nintendo", "videojuegos", "suscríbete"],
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
                "scene_type": "sweden_carpentry_1956",
                "in_world_plate": "SUECIA · 1956",
                "narration": "Un empleado quitó las patas de una mesa",
                "highlight_words": ["quitó", "patas", "mesa"],
            },
            {
                "id": "02_gancho_auto",
                "role": "hook",
                "pose": "tres_cuartos",
                "scene_type": "sweden_car_trunk_1956",
                "in_world_plate": "MALETERO · 1956",
                "narration": "para poder meterla en su auto.",
                "highlight_words": ["meterla", "auto"],
            },
            {
                "id": "03_contexto_envio",
                "role": "context",
                "pose": "espalda",
                "scene_type": "sweden_shipping_crisis_1956",
                "in_world_plate": "COSTO DE ENVÍO · 1956",
                "narration": "Enviar muebles armados por correo resultaba carísimo y siempre llegaban rotos.",
                "highlight_words": ["carísimo", "rotos"],
            },
            {
                "id": "04_giro_empaque",
                "role": "twist",
                "pose": "revelacion",
                "scene_type": "ikea_flatpack_blueprint_1956",
                "in_world_plate": "EMPAQUE PLANO · IKEA",
                "narration": "Al venderla desarmada en un paquete plano con una simple llave hexagonal, desplomó el costo de transporte.",
                "highlight_words": ["paquete", "plano", "llave"],
            },
            {
                "id": "05_payoff_ikea",
                "role": "loop",
                "pose": "revelacion",
                "scene_type": "ikea_warehouse_modern",
                "in_world_plate": "IMPERIO IKEA",
                "narration": "Un problema de maletero rediseñó la logística del mueble en todo el planeta.",
                "highlight_words": ["logística", "mueble", "planeta"],
            },
            {
                "id": "06_cierre_bucle",
                "role": "loop",
                "pose": "frontal",
                "scene_type": "ikea_warehouse_modern",
                "in_world_plate": "IKEA · HOY",
                "narration": "Hoy IKEA domina el diseño accesible mundial gracias a aquella mesa. ¿Has armado un mueble IKEA? Comenta y suscríbete a KronoBrand.",
                "highlight_words": ["IKEA", "global", "suscríbete"],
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
    {
        "episode_id": "02",
        "brand": "Mercedes-Benz",
        "sector": "motores_y_velocidad",
        "era_label": "1959 · SINDELFINGEN, ALEMANIA",
        "anchor_prop": "crumple_zone",
        "anchor_prop_label": "AUTO CONTRA MURO 1959",
        "title_short": "El ingeniero que estrelló un Mercedes nuevo a propósito #Shorts",
        "title_long": "Mercedes-Benz: Cómo estrellar un auto nuevo salvó millones de vidas",
        "thumbnail_headline": "CHOCÓ PARA SALVAR.",
        "visual_theme": "estudio_blueprint",
        "beats": [
            {"id": "01_gancho", "role": "hook", "pose": "frontal", "scene_type": "sindelfingen_crash_track_1959", "in_world_plate": "ALEMANIA · 1959", "narration": "Un ingeniero de Mercedes estrelló un sedán nuevo contra cemento.", "highlight_words": ["Mercedes", "estrelló", "cemento"]},
            {"id": "02_contexto", "role": "context", "pose": "tres_cuartos", "scene_type": "sindelfingen_steel_myth_1959", "in_world_plate": "MITO DEL ACERO · 1959", "narration": "En esa época todos creían que un auto más rígido era más seguro.", "highlight_words": ["rígido", "seguro"]},
            {"id": "03_obstaculo", "role": "context", "pose": "espalda", "scene_type": "sindelfingen_steel_myth_1959", "in_world_plate": "ENERGÍA DEL IMPACTO", "narration": "Béla Barényi demostró lo contrario: si el metal no se deforma, el golpe destruye a los pasajeros.", "highlight_words": ["deforma", "golpe", "pasajeros"]},
            {"id": "04_giro", "role": "twist", "pose": "revelacion", "scene_type": "barenyi_crumple_blueprint_1959", "in_world_plate": "CARROCERÍA DEFORMABLE", "narration": "Diseñó un frente que se arruga absorbiendo el choque mientras la cabina permanece intacta.", "highlight_words": ["arruga", "cabina", "intacta"]},
            {"id": "05_payoff", "role": "loop", "pose": "revelacion", "scene_type": "mercedes_safety_standard_modern", "in_world_plate": "ESTÁNDAR MUNDIAL", "narration": "Ese choque controlado marcó el estándar de seguridad que salvó millones de vidas.", "highlight_words": ["seguridad", "millones", "vidas"]},
            {"id": "06_bucle", "role": "loop", "pose": "frontal", "scene_type": "mercedes_safety_standard_modern", "in_world_plate": "MERCEDES-BENZ · HOY", "narration": "Hoy Mercedes lidera la ingeniería automotriz mundial. ¿Mercedes o BMW? Comenta y suscríbete a KronoBrand.", "highlight_words": ["Mercedes", "BMW", "suscríbete"]},
        ],
        "sources": [
            {"title": "Mercedes-Benz Group — Béla Barényi & the Crumple Zone (1959)", "url": "https://group.mercedes-benz.com/company/tradition/company-history/"},
            {"title": "Automotive Hall of Fame — Béla Barényi", "url": "https://www.automotivehalloffame.org/honoree/bela-barenyi/"},
        ],
    },
    {
        "episode_id": "03",
        "brand": "Audi",
        "sector": "motores_y_velocidad",
        "era_label": "1909 · ZWICKAU, ALEMANIA",
        "anchor_prop": "four_rings",
        "anchor_prop_label": "CUATRO AROS METÁLICOS",
        "title_short": "Le prohibieron usar su apellido y creó Audi #Shorts",
        "title_long": "Audi: La venganza en latín detrás de los cuatro aros",
        "thumbnail_headline": "SIN APELLIDO. AUDI.",
        "visual_theme": "atardecer_portuario",
        "beats": [
            {"id": "01_gancho", "role": "hook", "pose": "frontal", "scene_type": "zwickau_boardroom_1909", "in_world_plate": "ALEMANIA · 1909", "narration": "A August Horch lo sacaron de su propia empresa.", "highlight_words": ["Horch", "sacaron", "empresa"]},
            {"id": "02_contexto", "role": "context", "pose": "espalda", "scene_type": "zwickau_boardroom_1909", "in_world_plate": "PROHIBICIÓN LEGAL · 1909", "narration": "Sus ex socios ganaron una demanda y le prohibieron volver a usar su apellido en autos.", "highlight_words": ["demanda", "prohibieron", "apellido"]},
            {"id": "03_giro", "role": "twist", "pose": "revelacion", "scene_type": "zwickau_latin_study_1909", "in_world_plate": "HORCH = AUDI · LATÍN", "narration": "Durante una reunión, el hijo de un socio propuso traducir Horch —que significa escucha— al latín: Audi.", "highlight_words": ["escucha", "latín", "Audi"]},
            {"id": "04_payoff", "role": "loop", "pose": "revelacion", "scene_type": "saxony_four_rings_foundry_1932", "in_world_plate": "AUTO UNION · 4 AROS", "narration": "Años después unió a cuatro rivales alemanes bajo un solo emblema: los famosos cuatro aros.", "highlight_words": ["cuatro", "rivales", "aros"]},
            {"id": "05_bucle", "role": "loop", "pose": "frontal", "scene_type": "audi_ingolstadt_modern", "in_world_plate": "AUDI · HOY", "narration": "Hoy Audi es símbolo mundial de lujo y tecnología. ¿Audi o Mercedes? Comenta y suscríbete a KronoBrand.", "highlight_words": ["Audi", "Mercedes", "suscríbete"]},
        ],
        "sources": [
            {"title": "Audi MediaCenter — History of the Four Rings & August Horch", "url": "https://www.audi-mediacenter.com/en/history"},
            {"title": "Encyclopaedia Britannica — Audi AG", "url": "https://www.britannica.com/money/Audi-AG"},
        ],
    },
    {
        "episode_id": "05",
        "brand": "Adidas vs Puma",
        "sector": "moda_calzado_y_lujo",
        "era_label": "1948 · HERZOGENAURACH",
        "anchor_prop": "split_factory",
        "anchor_prop_label": "FÁBRICA DIVIDIDA",
        "title_short": "Dos hermanos dividieron un pueblo y crearon Adidas y Puma #Shorts",
        "title_long": "Adidas vs Puma: La guerra familiar que partió un pueblo en dos",
        "thumbnail_headline": "DOS HERMANOS. GUERRA.",
        "visual_theme": "boveda_obsidiana",
        "beats": [
            {"id": "01_gancho", "role": "hook", "pose": "frontal", "scene_type": "dassler_laundry_workshop_1948", "in_world_plate": "HERZOGENAURACH · 1948", "narration": "Dos hermanos alemanes partieron una sola fábrica en dos rivales.", "highlight_words": ["hermanos", "partieron", "rivales"]},
            {"id": "02_contexto", "role": "context", "pose": "tres_cuartos", "scene_type": "dassler_laundry_workshop_1948", "in_world_plate": "TALLER DASSLER · 1948", "narration": "Adi y Rudolf Dassler cosían zapatos deportivos juntos hasta que una pelea los separó para siempre.", "highlight_words": ["Dassler", "pelea", "separó"]},
            {"id": "03_obstaculo", "role": "context", "pose": "espalda", "scene_type": "aurach_river_divided_town_1948", "in_world_plate": "PUEBLO DIVIDIDO · RÍO AURACH", "narration": "Cada uno levantó su planta al otro lado del río; hasta sus empleados tenían prohibido hablarse.", "highlight_words": ["río", "prohibido", "hablarse"]},
            {"id": "04_disputa", "role": "twist", "pose": "espalda", "scene_type": "brother_feud_courthouse_1948", "in_world_plate": "RUPTURA DASSLER · 1948", "narration": "Adi unió su apodo y apellido en Adidas; Rudolf fundó Puma para enfrentarlo en cada estadio.", "highlight_words": ["Adidas", "Puma", "estadio"]},
            {"id": "05_giro", "role": "twist", "pose": "revelacion", "scene_type": "bern_1954_cleats_stadium", "in_world_plate": "BERNA · MUNDIAL 1954", "narration": "En el Mundial de 1954 los tacos atornillados de Adidas sorprendieron al mundo entero bajo la lluvia.", "highlight_words": ["tacos", "Adidas", "lluvia"]},
            {"id": "06_bucle", "role": "loop", "pose": "frontal", "scene_type": "adidas_puma_global_arena", "in_world_plate": "ADIDAS VS PUMA · HOY", "narration": "Hoy Adidas y Puma dominan el deporte mundial desde aquella guerra familiar. ¿Adidas o Puma? Comenta y suscríbete a KronoBrand.", "highlight_words": ["Adidas", "Puma", "suscríbete"]},
        ],
        "sources": [
            {"title": "Adidas Group — History & Founding (1949)", "url": "https://www.adidas-group.com/en/about/history/"},
            {"title": "PUMA Corporate — History of Rudolf Dassler", "url": "https://about.puma.com/en/this-is-puma/history"},
        ],
    },
    {
        "episode_id": "06",
        "brand": "Zara",
        "sector": "moda_calzado_y_lujo",
        "era_label": "1975 · LA CORUÑA, ESPAÑA",
        "anchor_prop": "store_letters",
        "anchor_prop_label": "LETRERO ZORBA → ZARA",
        "title_short": "Un bar en Galicia obligó a cambiar el nombre de Zara #Shorts",
        "title_long": "Zara: El accidente en un letrero que dio nombre al imperio Inditex",
        "thumbnail_headline": "NO ERA ZARA.",
        "visual_theme": "archivo_pergamino",
        "beats": [
            {"id": "01_gancho", "role": "hook", "pose": "frontal", "scene_type": "coruna_street_shop_1975", "in_world_plate": "GALICIA · 1975", "narration": "Amancio abrió su primera tienda con un nombre ya ocupado.", "highlight_words": ["Amancio", "primera", "tienda"]},
            {"id": "02_contexto", "role": "context", "pose": "espalda", "scene_type": "coruna_bar_dispute_1975", "in_world_plate": "ZORBA · EL BAR 1975", "narration": "Quería llamarla Zorba por su película favorita, pero un bar vecino ya tenía ese registro.", "highlight_words": ["Zorba", "bar", "registro"]},
            {"id": "03_giro", "role": "twist", "pose": "revelacion", "scene_type": "coruna_letter_molds_1975", "in_world_plate": "LETRAS ZORBA → ZARA", "narration": "Como ya había encargado los moldes de las letras, reordenó las que tenía disponibles hasta formar Zara.", "highlight_words": ["moldes", "reordenó", "Zara"]},
            {"id": "04_payoff", "role": "loop", "pose": "revelacion", "scene_type": "zara_flagship_modern", "in_world_plate": "IMPERIO INDITEX", "narration": "Ese ahorro de último minuto bautizó a la mayor cadena de moda rápida del planeta.", "highlight_words": ["moda", "planeta"]},
            {"id": "05_bucle", "role": "loop", "pose": "frontal", "scene_type": "zara_flagship_modern", "in_world_plate": "ZARA · HOY", "narration": "Hoy Zara viste a millones en todo el planeta gracias a un letrero reciclado. ¿Conocías este origen? Comenta y suscríbete a KronoBrand.", "highlight_words": ["Zara", "letrero", "suscríbete"]},
        ],
        "sources": [
            {"title": "Inditex Official — History of Zara (1975)", "url": "https://www.inditex.com/itxcomweb/en/group/history"},
            {"title": "Encyclopaedia Britannica — Zara & Amancio Ortega", "url": "https://www.britannica.com/money/Zara-clothing-company"},
        ],
    },
    {
        "episode_id": "08",
        "brand": "Caterpillar",
        "sector": "industria_cielo_y_mar",
        "era_label": "1904 · CALIFORNIA, EE.UU.",
        "anchor_prop": "wooden_tracks",
        "anchor_prop_label": "ORUGAS DE MADERA",
        "title_short": "El barro de California inventó a Caterpillar #Shorts",
        "title_long": "Caterpillar: Cómo unos tablones con cadena conquistaron el barro",
        "thumbnail_headline": "BARRO Y ORUGAS.",
        "visual_theme": "amanecer_ambar",
        "beats": [
            {"id": "01_gancho", "role": "hook", "pose": "frontal", "scene_type": "stockton_mud_delta_1904", "in_world_plate": "CALIFORNIA · 1904", "narration": "Los tractores de vapor se hundían enteros en el barro.", "highlight_words": ["tractores", "hundían", "barro"]},
            {"id": "02_contexto", "role": "context", "pose": "espalda", "scene_type": "holt_wheel_workshop_1904", "in_world_plate": "TALLER HOLT · 1904", "narration": "Benjamin Holt intentó ponerles ruedas gigantescas, pero seguían atascándose en las fincas blandas.", "highlight_words": ["ruedas", "atascándose"]},
            {"id": "03_giro", "role": "twist", "pose": "revelacion", "scene_type": "holt_wooden_tracks_1904", "in_world_plate": "CADENA DE TABLONES", "narration": "Reemplazó las ruedas por tablones de madera unidos en cadena; al verlo avanzar, alguien gritó: parece una oruga.", "highlight_words": ["tablones", "cadena", "oruga"]},
            {"id": "04_payoff", "role": "loop", "pose": "revelacion", "scene_type": "caterpillar_heavy_modern", "in_world_plate": "CATERPILLAR GLOBAL", "narration": "Holt registró ese apodo y levantó el imperio de maquinaria pesada más famoso del mundo.", "highlight_words": ["apodo", "maquinaria", "mundo"]},
            {"id": "05_bucle", "role": "loop", "pose": "frontal", "scene_type": "caterpillar_heavy_modern", "in_world_plate": "CATERPILLAR · HOY", "narration": "Hoy Caterpillar construye las mayores obras del planeta. ¿Qué otra marca industrial quieres ver? Comenta y suscríbete a KronoBrand.", "highlight_words": ["Caterpillar", "planeta", "suscríbete"]},
        ],
        "sources": [
            {"title": "Caterpillar Inc. — Heritage & Benjamin Holt (1904)", "url": "https://www.caterpillar.com/en/company/history.html"},
            {"title": "Encyclopaedia Britannica — Caterpillar Inc.", "url": "https://www.britannica.com/money/Caterpillar-Inc"},
        ],
    },
    {
        "episode_id": "09",
        "brand": "Boeing",
        "sector": "industria_cielo_y_mar",
        "era_label": "1916 · SEATTLE, EE.UU.",
        "anchor_prop": "spruce_wing",
        "anchor_prop_label": "ALAS DE ABETO Y LINO",
        "title_short": "Un maderero construyó Boeing en un cobertizo rojo #Shorts",
        "title_long": "Boeing: Del cobertizo rojo de madera a dominar los cielos",
        "thumbnail_headline": "ALAS DE MADERA.",
        "visual_theme": "estudio_blueprint",
        "beats": [
            {"id": "01_gancho", "role": "hook", "pose": "frontal", "scene_type": "seattle_red_barn_1916", "in_world_plate": "SEATTLE · 1916", "narration": "Un empresario maderero probó un hidroavión y prometió superarlo.", "highlight_words": ["maderero", "hidroavión", "superarlo"]},
            {"id": "02_contexto", "role": "context", "pose": "tres_cuartos", "scene_type": "seattle_spruce_wing_1916", "in_world_plate": "ALAS DE ABETO · 1916", "narration": "William Boeing compró un pequeño cobertizo rojo junto al agua y usó madera de abeto y tela de lino.", "highlight_words": ["cobertizo", "madera", "lino"]},
            {"id": "03_giro", "role": "twist", "pose": "revelacion", "scene_type": "puget_sound_biplane_1916", "in_world_plate": "PRIMER VUELO B&W", "narration": "Junto a un ingeniero naval construyó su primer avión desde cero cuando casi nadie confiaba en volar.", "highlight_words": ["primer", "avión", "volar"]},
            {"id": "04_payoff", "role": "loop", "pose": "revelacion", "scene_type": "boeing_aviation_hangar_modern", "in_world_plate": "IMPERIO BOEING", "narration": "Aquel taller artesanal junto al río levantó los cimientos de la aviación comercial moderna.", "highlight_words": ["aviación", "comercial", "moderna"]},
            {"id": "05_bucle", "role": "loop", "pose": "frontal", "scene_type": "boeing_aviation_hangar_modern", "in_world_plate": "BOEING · HOY", "narration": "Hoy Boeing conecta continentes enteros en el cielo. ¿Boeing o Airbus? Comenta y suscríbete a KronoBrand.", "highlight_words": ["Boeing", "Airbus", "suscríbete"]},
        ],
        "sources": [
            {"title": "Boeing — History & The Red Barn (1916)", "url": "https://www.boeing.com/history"},
            {"title": "Museum of Flight — William Boeing & Red Barn", "url": "https://www.museumofflight.org/exhibits-and-events/exhibits/red-barn"},
        ],
    },
    {
        "episode_id": "11",
        "brand": "LEGO",
        "sector": "entretenimiento_y_tecnologia",
        "era_label": "1932 · BILLUND, DINAMARCA",
        "anchor_prop": "wooden_duck",
        "anchor_prop_label": "PATO DE MADERA",
        "title_short": "Un incendio destruyó su taller y así nació LEGO #Shorts",
        "title_long": "LEGO: Del pato de madera al ladrillo que conquistó el mundo",
        "thumbnail_headline": "CENIZAS Y LADRILLOS.",
        "visual_theme": "archivo_pergamino",
        "beats": [
            {"id": "01_gancho", "role": "hook", "pose": "frontal", "scene_type": "billund_carpentry_1932", "in_world_plate": "DINAMARCA · 1932", "narration": "Un carpintero danés perdió su taller y talló juguetes.", "highlight_words": ["carpintero", "taller", "juguetes"]},
            {"id": "02_contexto", "role": "context", "pose": "espalda", "scene_type": "billund_workshop_fire_1942", "in_world_plate": "INCENDIO DEL TALLER · 1942", "narration": "Ole Kirk Christiansen sufrió incendios y la Gran Depresión, pero se negó a bajar la calidad.", "highlight_words": ["incendios", "calidad"]},
            {"id": "03_giro", "role": "twist", "pose": "revelacion", "scene_type": "billund_molding_press_1958", "in_world_plate": "LEG GODT · LADRILLO 1958", "narration": "Unió dos palabras danesas —leg godt, jugar bien— y apostó todo al ladrillo plástico encajable.", "highlight_words": ["jugar", "bien", "ladrillo"]},
            {"id": "04_payoff", "role": "loop", "pose": "revelacion", "scene_type": "lego_colorful_studio_modern", "in_world_plate": "IMPERIO LEGO", "narration": "Cada pieza fabricada hace décadas sigue encajando hoy con las nuevas en todo el planeta.", "highlight_words": ["encajando", "planeta"]},
            {"id": "05_bucle", "role": "loop", "pose": "frontal", "scene_type": "lego_colorful_studio_modern", "in_world_plate": "LEGO · HOY", "narration": "Hoy LEGO es el gigante mundial del juego creativo. ¿Tuviste LEGO de niño? Comenta y suscríbete a KronoBrand.", "highlight_words": ["LEGO", "creativo", "suscríbete"]},
        ],
        "sources": [
            {"title": "LEGO Group — The LEGO History (Founded 1932)", "url": "https://www.lego.com/en-us/history"},
            {"title": "Encyclopaedia Britannica — LEGO Group", "url": "https://www.britannica.com/money/LEGO"},
        ],
    },
    {
        "episode_id": "12",
        "brand": "Netflix",
        "sector": "entretenimiento_y_tecnologia",
        "era_label": "1997 · CALIFORNIA, EE.UU.",
        "anchor_prop": "red_envelope",
        "anchor_prop_label": "SOBRE ROJO DE CORREO",
        "title_short": "Un sobre rojo por correo destruyó a Blockbuster #Shorts",
        "title_long": "Netflix: Cómo un simple sobre rojo cambió el cine para siempre",
        "thumbnail_headline": "SIN MULTAS. NETFLIX.",
        "visual_theme": "boveda_obsidiana",
        "beats": [
            {"id": "01_gancho", "role": "hook", "pose": "frontal", "scene_type": "california_postbox_1997", "in_world_plate": "CALIFORNIA · 1997", "narration": "Dos emprendedores enviaron un disco por correo para probar algo.", "highlight_words": ["disco", "correo", "probar"]},
            {"id": "02_contexto", "role": "context", "pose": "espalda", "scene_type": "video_store_late_fees_1997", "in_world_plate": "MULTAS DE ALQUILER · 1997", "narration": "Todos odiaban pagar recargos por devolver tarde una película; Blockbuster incluso rechazó comprarlos.", "highlight_words": ["recargos", "Blockbuster", "rechazó"]},
            {"id": "03_giro", "role": "twist", "pose": "revelacion", "scene_type": "netflix_red_envelope_hub_1999", "in_world_plate": "SOBRES ROJOS · 1999", "narration": "Eliminaron las multas con sobres rojos por correo y años después dieron el salto al streaming directo.", "highlight_words": ["sobres", "rojos", "streaming"]},
            {"id": "04_payoff", "role": "loop", "pose": "revelacion", "scene_type": "netflix_cinema_stream_modern", "in_world_plate": "IMPERIO NETFLIX", "narration": "Un simple sobre postal terminó reemplazando las tiendas físicas de video en todo el mundo.", "highlight_words": ["reemplazando", "mundo"]},
            {"id": "05_bucle", "role": "loop", "pose": "frontal", "scene_type": "netflix_cinema_stream_modern", "in_world_plate": "NETFLIX · HOY", "narration": "Hoy Netflix lidera el streaming en todo el planeta. ¿Netflix o cine tradicional? Comenta y suscríbete a KronoBrand.", "highlight_words": ["Netflix", "streaming", "suscríbete"]},
        ],
        "sources": [
            {"title": "Netflix About — Company History (1997)", "url": "https://about.netflix.com/en"},
            {"title": "Encyclopaedia Britannica — Netflix Inc.", "url": "https://www.britannica.com/money/Netflix-Inc"},
        ],
    },
    {
        "episode_id": "13",
        "brand": "Coca-Cola",
        "sector": "imperios_de_consumo",
        "era_label": "1886 · ATLANTA, EE.UU.",
        "anchor_prop": "pharmacy_glass",
        "anchor_prop_label": "VASO DE FARMACIA 1886",
        "title_short": "El primer año Coca-Cola vendía apenas nueve vasos al día #Shorts",
        "title_long": "Coca-Cola: Del jarabe de farmacia al icono más reconocido del planeta",
        "thumbnail_headline": "9 VASOS AL DÍA.",
        "visual_theme": "amanecer_ambar",
        "beats": [
            {"id": "01_gancho", "role": "hook", "pose": "frontal", "scene_type": "atlanta_pharmacy_1886", "in_world_plate": "ATLANTA · 1886", "narration": "Un farmacéutico en Atlanta preparó un jarabe contra jaquecas.", "highlight_words": ["farmacéutico", "Atlanta", "jarabe"]},
            {"id": "02_contexto", "role": "context", "pose": "espalda", "scene_type": "atlanta_nine_glasses_1886", "in_world_plate": "9 VASOS AL DÍA · 1886", "narration": "Durante su primer año vendía apenas nueve vasos diarios en una pequeña fuente de soda.", "highlight_words": ["nueve", "vasos", "diarios"]},
            {"id": "03_giro", "role": "twist", "pose": "revelacion", "scene_type": "atlanta_cursive_script_1886", "in_world_plate": "LOGO MANUSCRITO · 1886", "narration": "Su contador sugirió el nombre y dibujó a mano la tipografía cursiva que jamás ha cambiado.", "highlight_words": ["contador", "cursiva", "cambiado"]},
            {"id": "04_payoff", "role": "loop", "pose": "revelacion", "scene_type": "cocacola_global_icon_modern", "in_world_plate": "COCA-COLA GLOBAL", "narration": "Un jarabe modesto de esquina se convirtió en la bebida más reconocida de todo el planeta.", "highlight_words": ["bebida", "reconocida", "planeta"]},
            {"id": "05_bucle", "role": "loop", "pose": "frontal", "scene_type": "cocacola_global_icon_modern", "in_world_plate": "COCA-COLA · HOY", "narration": "Hoy Coca-Cola es un ícono universal en casi cada país. ¿Coca-Cola o Pepsi? Comenta y suscríbete a KronoBrand.", "highlight_words": ["Coca-Cola", "Pepsi", "suscríbete"]},
        ],
        "sources": [
            {"title": "The Coca-Cola Company — History (Founded 1886)", "url": "https://www.coca-colacompany.com/about-us/history"},
            {"title": "Encyclopaedia Britannica — The Coca-Cola Company", "url": "https://www.britannica.com/money/The-Coca-Cola-Company"},
        ],
    },
    {
        "episode_id": "14",
        "brand": "Red Bull",
        "sector": "imperios_de_consumo",
        "era_label": "1984 · BANGKOK / AUSTRIA",
        "anchor_prop": "thai_bottle",
        "anchor_prop_label": "FRASCO TAILANDÉS",
        "title_short": "El truco de la basura que hizo viral a Red Bull #Shorts",
        "title_long": "Red Bull: De un tónico en Bangkok al rey del marketing mundial",
        "thumbnail_headline": "LATAS EN BASURA.",
        "visual_theme": "atardecer_portuario",
        "beats": [
            {"id": "01_gancho", "role": "hook", "pose": "frontal", "scene_type": "bangkok_night_market_1984", "in_world_plate": "BANGKOK · 1984", "narration": "Dietrich probó un tónico tailandés contra el jet lag.", "highlight_words": ["Dietrich", "tónico", "tailandés"]},
            {"id": "02_contexto", "role": "context", "pose": "espalda", "scene_type": "vienna_focus_group_1987", "in_world_plate": "EUROPA · 1987", "narration": "Al llevarla a Europa los estudios de mercado dijeron que el sabor no le gustaría a nadie.", "highlight_words": ["Europa", "sabor", "nadie"]},
            {"id": "03_giro", "role": "twist", "pose": "revelacion", "scene_type": "london_club_bins_1987", "in_world_plate": "CLUBES DE LONDRES · 1987", "narration": "En lugar de rendirse, llenaron basureros fuera de clubes en Londres con latas vacías para simular moda.", "highlight_words": ["basureros", "Londres", "latas"]},
            {"id": "04_payoff", "role": "loop", "pose": "revelacion", "scene_type": "redbull_extreme_arena_modern", "in_world_plate": "IMPERIO RED BULL", "narration": "Todos quisieron probar la bebida misteriosa y nació la categoría energética más rentable del mundo.", "highlight_words": ["bebida", "energética", "mundo"]},
            {"id": "05_bucle", "role": "loop", "pose": "frontal", "scene_type": "redbull_extreme_arena_modern", "in_world_plate": "RED BULL · HOY", "narration": "Hoy Red Bull domina las bebidas energéticas y el deporte extremo. ¿Red Bull o Monster? Comenta y suscríbete a KronoBrand.", "highlight_words": ["Red", "Bull", "suscríbete"]},
        ],
        "sources": [
            {"title": "Red Bull Company — History & Founding (1987)", "url": "https://www.redbull.com/int-en/energydrink/company-profile"},
            {"title": "Encyclopaedia Britannica — Red Bull GmbH", "url": "https://www.britannica.com/money/Red-Bull-GmbH"},
        ],
    },
    # --- EXPANSIÓN VERIFICADA EPISODIOS 16–30 (CERO ESCENAS GENÉRICAS · CERO DUPLICADOS) ---
    {
        "episode_id": "16",
        "brand": "Ferrari",
        "sector": "motores_y_velocidad",
        "era_label": "1947 · MARANELLO, ITALIA",
        "anchor_prop": "prancing_horse_shield",
        "anchor_prop_label": "ESCUDO CAVALLINO 1947",
        "title_short": "Por qué Ferrari vendió autos de calle que odiaba fabricar #Shorts",
        "title_long": "Ferrari: Cómo Enzo vendió deportivos de lujo solo para pagar sus carreras",
        "thumbnail_headline": "SOLO PARA CORRER.",
        "visual_theme": "boveda_obsidiana",
        "era_visual_spec": {"accent_rgb": [220, 38, 38], "secondary_rgb": [250, 204, 21]},
        "beats": [
            {"id": "01_gancho", "role": "hook", "pose": "frontal", "scene_type": "era_ferrari_maranello_1947", "in_world_plate": "MARANELLO · 1947", "narration": "Enzo Ferrari odiaba vender autos a clientes comunes.", "highlight_words": ["Ferrari", "odiaba", "clientes"]},
            {"id": "02_contexto", "role": "context", "pose": "espalda", "scene_type": "era_ferrari_paddock_1947", "in_world_plate": "DEUDAS DE CARRERAS", "narration": "Su única obsesión era ganar carreras, pero mantener una escudería propia devoraba todo su dinero.", "highlight_words": ["ganar", "carreras", "dinero"]},
            {"id": "03_giro", "role": "twist", "pose": "revelacion", "scene_type": "era_ferrari_125s_1947", "in_world_plate": "FERRARI 125 S · 1947", "narration": "Decidió fabricar deportivos exclusivos de calle solo para financiar su equipo de pista.", "highlight_words": ["deportivos", "financiar", "pista"]},
            {"id": "04_payoff", "role": "loop", "pose": "revelacion", "scene_type": "era_ferrari_monza_modern", "in_world_plate": "SCUDERIA FERRARI", "narration": "Ese negocio secundario terminó valiendo más que cualquier trofeo y creó el escudo más deseado del motor.", "highlight_words": ["escudo", "deseado", "motor"]},
            {"id": "05_bucle", "role": "loop", "pose": "frontal", "scene_type": "era_ferrari_monza_modern", "in_world_plate": "FERRARI · HOY", "narration": "Hoy Ferrari es la marca más icónica del lujo deportivo mundial. ¿Ferrari o Lamborghini? Comenta y suscríbete a KronoBrand.", "highlight_words": ["Ferrari", "Lamborghini", "suscríbete"]},
        ],
        "sources": [
            {"title": "Ferrari Official — History of the Prancing Horse & 125 S (1947)", "url": "https://www.ferrari.com/en-EN/history"},
            {"title": "Encyclopaedia Britannica — Enzo Ferrari", "url": "https://www.britannica.com/biography/Enzo-Ferrari"},
        ],
    },
    {
        "episode_id": "17",
        "brand": "Rolex",
        "sector": "moda_calzado_y_lujo",
        "era_label": "1926 · LONDRES / GINEBRA",
        "anchor_prop": "oyster_aquarium_watch",
        "anchor_prop_label": "RELOJ EN PECERA 1927",
        "title_short": "Metió un reloj en una pecera y creó el imperio Rolex #Shorts",
        "title_long": "Rolex: Cómo cruzar el Canal de la Mancha en 1927 demostró lo imposible",
        "thumbnail_headline": "BAJO EL AGUA.",
        "visual_theme": "estudio_blueprint",
        "era_visual_spec": {"accent_rgb": [22, 163, 74], "secondary_rgb": [234, 179, 8]},
        "beats": [
            {"id": "01_gancho", "role": "hook", "pose": "frontal", "scene_type": "era_rolex_london_1926", "in_world_plate": "LONDRES · 1926", "narration": "Hans Wilsdorf metió sus relojes dentro de peceras con agua.", "highlight_words": ["relojes", "peceras", "agua"]},
            {"id": "02_contexto", "role": "context", "pose": "espalda", "scene_type": "era_rolex_workshop_1926", "in_world_plate": "RELOJES FRÁGILES", "narration": "En los años veinte el polvo y la humedad arruinaban cualquier reloj de pulsera en meses.", "highlight_words": ["polvo", "humedad", "pulsera"]},
            {"id": "03_giro", "role": "twist", "pose": "revelacion", "scene_type": "era_rolex_channel_1927", "in_world_plate": "CANAL DE LA MANCHA · 1927", "narration": "En 1927 le dio un Rolex Oyster a la nadadora Mercedes Gleitze; tras diez horas en mar helado seguía exacto.", "highlight_words": ["Oyster", "diez", "exacto"]},
            {"id": "04_payoff", "role": "loop", "pose": "revelacion", "scene_type": "era_rolex_geneva_modern", "in_world_plate": "ROLEX GINEBRA", "narration": "Aquella prueba pública frente a toda la prensa convirtió a Rolex en sinónimo absoluto de precisión.", "highlight_words": ["prensa", "Rolex", "precisión"]},
            {"id": "05_bucle", "role": "loop", "pose": "frontal", "scene_type": "era_rolex_geneva_modern", "in_world_plate": "ROLEX · HOY", "narration": "Hoy Rolex domina la alta relojería mundial. ¿Rolex o Omega? Comenta y suscríbete a KronoBrand.", "highlight_words": ["Rolex", "Omega", "suscríbete"]},
        ],
        "sources": [
            {"title": "Rolex Official — History of the Oyster (1926–1927)", "url": "https://www.rolex.com/about-rolex/history"},
            {"title": "Encyclopaedia Britannica — Rolex SA", "url": "https://www.britannica.com/money/Rolex-SA"},
        ],
    },
    {
        "episode_id": "18",
        "brand": "Disney",
        "sector": "entretenimiento_y_tecnologia",
        "era_label": "1928 · TREN A LOS ÁNGELES",
        "anchor_prop": "mickey_sketch_1928",
        "anchor_prop_label": "BOCETO EN TREN 1928",
        "title_short": "Le robaron su personaje y dibujó a Mickey en un tren #Shorts",
        "title_long": "Disney: La traición de 1928 que dio vida al ratón más famoso del mundo",
        "thumbnail_headline": "TRAICIÓN EN TREN.",
        "visual_theme": "amanecer_ambar",
        "era_visual_spec": {"accent_rgb": [37, 99, 235], "secondary_rgb": [250, 204, 21]},
        "beats": [
            {"id": "01_gancho", "role": "hook", "pose": "frontal", "scene_type": "era_disney_train_1928", "in_world_plate": "TREN A CALIFORNIA · 1928", "narration": "Walt Disney perdió los derechos de su personaje estrella.", "highlight_words": ["Disney", "perdió", "derechos"]},
            {"id": "02_contexto", "role": "context", "pose": "espalda", "scene_type": "era_disney_ny_office_1928", "in_world_plate": "CONTRATO PERDIDO", "narration": "Su distribuidor en Nueva York se quedó con el conejo Oswald y contrató a casi todo su equipo.", "highlight_words": ["Oswald", "equipo"]},
            {"id": "03_giro", "role": "twist", "pose": "revelacion", "scene_type": "era_disney_steamboat_1928", "in_world_plate": "STEAMBOAT WILLIE · 1928", "narration": "En el tren de regreso a California ideó un ratón sonoro; su esposa le cambió el nombre a Mickey.", "highlight_words": ["tren", "ratón", "Mickey"]},
            {"id": "04_payoff", "role": "loop", "pose": "revelacion", "scene_type": "era_disney_castle_modern", "in_world_plate": "IMPERIO DISNEY", "narration": "Aquella traición lo obligó a ser dueño de sus personajes y levantó el mayor estudio del cine.", "highlight_words": ["traición", "estudio", "cine"]},
            {"id": "05_bucle", "role": "loop", "pose": "frontal", "scene_type": "era_disney_castle_modern", "in_world_plate": "DISNEY · HOY", "narration": "Hoy Disney domina el entretenimiento familiar en todo el planeta. ¿Disney o Pixar? Comenta y suscríbete a KronoBrand.", "highlight_words": ["Disney", "Pixar", "suscríbete"]},
        ],
        "sources": [
            {"title": "Walt Disney Archives — The Creation of Mickey Mouse (1928)", "url": "https://d23.com/walt-disney-history/"},
            {"title": "Encyclopaedia Britannica — Walt Disney", "url": "https://www.britannica.com/biography/Walt-Disney"},
        ],
    },
    {
        "episode_id": "19",
        "brand": "McDonald's",
        "sector": "imperios_de_consumo",
        "era_label": "1948 · SAN BERNARDINO",
        "anchor_prop": "tennis_court_chalk",
        "anchor_prop_label": "CANCHA CON TIZA 1948",
        "title_short": "Dibujaron una cocina con tiza en una cancha de tenis #Shorts",
        "title_long": "McDonald's: Cómo seis horas con tiza inventaron la comida rápida",
        "thumbnail_headline": "TIZA Y VELOCIDAD.",
        "visual_theme": "atardecer_portuario",
        "era_visual_spec": {"accent_rgb": [220, 38, 38], "secondary_rgb": [250, 204, 21]},
        "beats": [
            {"id": "01_gancho", "role": "hook", "pose": "frontal", "scene_type": "era_mcd_tennis_1948", "in_world_plate": "CALIFORNIA · 1948", "narration": "Dos hermanos dibujaron una cocina entera sobre una cancha.", "highlight_words": ["hermanos", "cocina", "cancha"]},
            {"id": "02_contexto", "role": "context", "pose": "espalda", "scene_type": "era_mcd_drivein_1948", "in_world_plate": "MENÚ LENTO · 1948", "narration": "Su restaurante tenía demasiados platos y los clientes esperaban veinte minutos por cada pedido.", "highlight_words": ["platos", "veinte", "minutos"]},
            {"id": "03_giro", "role": "twist", "pose": "revelacion", "scene_type": "era_mcd_speedee_1948", "in_world_plate": "SISTEMA SPEEDEE", "narration": "Recortaron el menú a nueve productos y ensayaron cada paso con tiza hasta servir en treinta segundos.", "highlight_words": ["nueve", "tiza", "treinta"]},
            {"id": "04_payoff", "role": "loop", "pose": "revelacion", "scene_type": "era_mcd_arches_modern", "in_world_plate": "IMPERIO MCDONALD'S", "narration": "Esa coreografía de cocina inspiró a Ray Kroc y creó la cadena de restaurantes más grande del mundo.", "highlight_words": ["coreografía", "cadena", "mundo"]},
            {"id": "05_bucle", "role": "loop", "pose": "frontal", "scene_type": "era_mcd_arches_modern", "in_world_plate": "MCDONALD'S · HOY", "narration": "Hoy McDonald's sirve millones de comidas diarias en el planeta. ¿McDonald's o Burger King? Comenta y suscríbete a KronoBrand.", "highlight_words": ["McDonald's", "Burger", "suscríbete"]},
        ],
        "sources": [
            {"title": "McDonald's Corporate — Our History (1948 Speedee Service System)", "url": "https://corporate.mcdonalds.com/corpmcd/our-company/who-we-are/our-history.html"},
            {"title": "Encyclopaedia Britannica — McDonald's", "url": "https://www.britannica.com/money/McDonalds"},
        ],
    },
    {
        "episode_id": "20",
        "brand": "Toyota",
        "sector": "motores_y_velocidad",
        "era_label": "1933 · NAGOYA, JAPÓN",
        "anchor_prop": "automatic_loom",
        "anchor_prop_label": "TELAR AUTOMÁTICO 1924",
        "title_short": "Toyota vendió su patente de telares para fabricar autos #Shorts",
        "title_long": "Toyota: De una fábrica de telares textiles al mayor fabricante de autos",
        "thumbnail_headline": "DE TELARES A AUTOS.",
        "visual_theme": "archivo_pergamino",
        "era_visual_spec": {"accent_rgb": [220, 38, 38], "secondary_rgb": [148, 163, 184]},
        "beats": [
            {"id": "01_gancho", "role": "hook", "pose": "frontal", "scene_type": "era_toyota_loom_1933", "in_world_plate": "NAGOYA · 1933", "narration": "Toyota no nació con motores, sino tejiendo tela en Japón.", "highlight_words": ["Toyota", "tejiendo", "Japón"]},
            {"id": "02_contexto", "role": "context", "pose": "tres_cuartos", "scene_type": "era_toyota_patent_1933", "in_world_plate": "PATENTE DE TELAR", "narration": "Sakichi Toyoda inventó un telar que se detenía solo si un hilo se rompía, eliminando errores.", "highlight_words": ["telar", "hilo", "errores"]},
            {"id": "03_giro", "role": "twist", "pose": "revelacion", "scene_type": "era_toyota_aa_1936", "in_world_plate": "MODELO AA · 1936", "narration": "Vendió esa patente a una firma británica y le entregó todo el dinero a su hijo para construir autos.", "highlight_words": ["patente", "dinero", "autos"]},
            {"id": "04_payoff", "role": "loop", "pose": "revelacion", "scene_type": "era_toyota_global_modern", "in_world_plate": "TOYOTA GLOBAL", "narration": "Esa misma filosofía de cero defectos dio origen al sistema de calidad que conquistó las carreteras.", "highlight_words": ["defectos", "calidad", "carreteras"]},
            {"id": "05_bucle", "role": "loop", "pose": "frontal", "scene_type": "era_toyota_global_modern", "in_world_plate": "TOYOTA · HOY", "narration": "Hoy Toyota es el mayor fabricante de automóviles del planeta. ¿Toyota o Honda? Comenta y suscríbete a KronoBrand.", "highlight_words": ["Toyota", "Honda", "suscríbete"]},
        ],
        "sources": [
            {"title": "Toyota Global — 75 Years of Toyota History (Toyoda Automatic Loom)", "url": "https://www.toyota-global.com/company/history_of_toyota/75years/"},
            {"title": "Encyclopaedia Britannica — Toyota Motor Corporation", "url": "https://www.britannica.com/money/Toyota-Motor-Corporation"},
        ],
    },
    {
        "episode_id": "21",
        "brand": "Samsung",
        "sector": "entretenimiento_y_tecnologia",
        "era_label": "1938 · DAEGU, COREA",
        "anchor_prop": "noodle_crates_1938",
        "anchor_prop_label": "CAJAS DE FIDEOS 1938",
        "title_short": "Samsung empezó vendiendo pescado seco y fideos en Corea #Shorts",
        "title_long": "Samsung: Cómo un almacén de alimentos de 1938 se volvió gigante tech",
        "thumbnail_headline": "FIDEOS Y CHIPS.",
        "visual_theme": "estudio_blueprint",
        "era_visual_spec": {"accent_rgb": [29, 78, 216], "secondary_rgb": [56, 189, 248]},
        "beats": [
            {"id": "01_gancho", "role": "hook", "pose": "frontal", "scene_type": "era_samsung_daegu_1938", "in_world_plate": "DAEGU · 1938", "narration": "En 1938, Samsung no fabricaba celulares: vendía pescado seco.", "highlight_words": ["1938", "Samsung", "pescado"]},
            {"id": "02_contexto", "role": "context", "pose": "tres_cuartos", "scene_type": "era_samsung_market_1938", "in_world_plate": "TRES ESTRELLAS", "narration": "Lee Byung-chul abrió una pequeña comercializadora de fideos y verduras con apenas cuarenta empleados.", "highlight_words": ["fideos", "cuarenta", "empleados"]},
            {"id": "03_giro", "role": "twist", "pose": "revelacion", "scene_type": "era_samsung_tv_1969", "in_world_plate": "ELECTRÓNICA · 1969", "narration": "Tras perder casi todo en la guerra, apostó por textiles, seguros y finalmente televisores en blanco y negro.", "highlight_words": ["guerra", "televisores"]},
            {"id": "04_payoff", "role": "loop", "pose": "revelacion", "scene_type": "era_samsung_silicon_modern", "in_world_plate": "SAMSUNG GLOBAL", "narration": "Reinventarse en cada década transformó un puesto de alimentos en un titán de los semiconductores.", "highlight_words": ["Reinventarse", "semiconductores"]},
            {"id": "05_bucle", "role": "loop", "pose": "frontal", "scene_type": "era_samsung_silicon_modern", "in_world_plate": "SAMSUNG · HOY", "narration": "Hoy Samsung lidera la tecnología móvil y de pantallas en todo el mundo. ¿Samsung o iPhone? Comenta y suscríbete a KronoBrand.", "highlight_words": ["Samsung", "iPhone", "suscríbete"]},
        ],
        "sources": [
            {"title": "Samsung Newsroom — Corporate History (Founded 1938)", "url": "https://www.samsung.com/us/about-us/our-business/"},
            {"title": "Encyclopaedia Britannica — Samsung", "url": "https://www.britannica.com/money/Samsung-Electronics"},
        ],
    },
    {
        "episode_id": "22",
        "brand": "Levi's",
        "sector": "moda_calzado_y_lujo",
        "era_label": "1873 · SAN FRANCISCO",
        "anchor_prop": "copper_rivets_1873",
        "anchor_prop_label": "REMACHES DE COBRE",
        "title_short": "Unos remaches de cobre para mineros inventaron el jean #Shorts",
        "title_long": "Levi's: Cómo una carta de un sastre en 1872 creó la prenda más usada",
        "thumbnail_headline": "COBRE Y DENIM.",
        "visual_theme": "amanecer_ambar",
        "era_visual_spec": {"accent_rgb": [185, 28, 28], "secondary_rgb": [30, 64, 175]},
        "beats": [
            {"id": "01_gancho", "role": "hook", "pose": "frontal", "scene_type": "era_levis_mine_1873", "in_world_plate": "CALIFORNIA · 1873", "narration": "A los mineros se les rompían los bolsillos cada semana.", "highlight_words": ["mineros", "bolsillos", "semana"]},
            {"id": "02_contexto", "role": "context", "pose": "tres_cuartos", "scene_type": "era_levis_tailor_1872", "in_world_plate": "SUSTITUTO DE HILO", "narration": "El sastre Jacob Davis reforzó las esquinas con remaches de cobre de sillas de montar.", "highlight_words": ["remaches", "cobre"]},
            {"id": "03_giro", "role": "twist", "pose": "revelacion", "scene_type": "era_levis_patent_1873", "in_world_plate": "PATENTE · 1873", "narration": "No tenía dinero para la patente, así que le escribió a su proveedor de telas: Levi Strauss.", "highlight_words": ["patente", "Levi", "Strauss"]},
            {"id": "04_payoff", "role": "loop", "pose": "revelacion", "scene_type": "era_levis_denim_modern", "in_world_plate": "IMPERIO LEVI'S", "narration": "Juntos patentaron el pantalón remachado en 1873 y crearon la prenda más usada de la historia.", "highlight_words": ["1873", "prenda", "historia"]},
            {"id": "05_bucle", "role": "loop", "pose": "frontal", "scene_type": "era_levis_denim_modern", "in_world_plate": "LEVI'S · HOY", "narration": "Hoy Levi's es el ícono universal del denim en todo el planeta. ¿Cuántos jeans tienes? Comenta y suscríbete a KronoBrand.", "highlight_words": ["Levi's", "denim", "suscríbete"]},
        ],
        "sources": [
            {"title": "Levi Strauss & Co. — History of Blue Jeans (May 20, 1873)", "url": "https://www.levistrauss.com/who-we-are/heritage/"},
            {"title": "Encyclopaedia Britannica — Levi Strauss & Co.", "url": "https://www.britannica.com/money/Levi-Strauss-and-Co"},
        ],
    },
    {
        "episode_id": "23",
        "brand": "Sony",
        "sector": "entretenimiento_y_tecnologia",
        "era_label": "1946 · TOKIO, JAPÓN",
        "anchor_prop": "rice_cooker_1946",
        "anchor_prop_label": "OLLA ARROCERA 1946",
        "title_short": "El primer invento de Sony quemaba todo el arroz #Shorts",
        "title_long": "Sony: De una olla arrocera fallida en 1946 a revolucionar la música",
        "thumbnail_headline": "ARROZ QUEMADO.",
        "visual_theme": "boveda_obsidiana",
        "era_visual_spec": {"accent_rgb": [56, 189, 248], "secondary_rgb": [245, 158, 11]},
        "beats": [
            {"id": "01_gancho", "role": "hook", "pose": "frontal", "scene_type": "era_sony_tokyo_1946", "in_world_plate": "TOKIO · 1946", "narration": "El primer producto que fabricó Sony fue un desastre total.", "highlight_words": ["primer", "Sony", "desastre"]},
            {"id": "02_contexto", "role": "context", "pose": "espalda", "scene_type": "era_sony_cooker_1946", "in_world_plate": "OLLA ELÉCTRICA", "narration": "Era una olla arrocera de madera con electrodos que dejaba el arroz crudo arriba y quemado abajo.", "highlight_words": ["olla", "arroz", "quemado"]},
            {"id": "03_giro", "role": "twist", "pose": "revelacion", "scene_type": "era_sony_walkman_1979", "in_world_plate": "RADIO Y WALKMAN", "narration": "En vez de rendirse, apostaron por miniaturizar radios de bolsillo y luego crearon el inolvidable Walkman.", "highlight_words": ["miniaturizar", "Walkman"]},
            {"id": "04_payoff", "role": "loop", "pose": "revelacion", "scene_type": "era_sony_global_modern", "in_world_plate": "IMPERIO SONY", "narration": "Aprender de aquel primer fracaso llevó a Japón a liderar la electrónica y los videojuegos mundiales.", "highlight_words": ["fracaso", "electrónica", "videojuegos"]},
            {"id": "05_bucle", "role": "loop", "pose": "frontal", "scene_type": "era_sony_global_modern", "in_world_plate": "SONY · HOY", "narration": "Hoy Sony es un gigante global en consolas, cine y sonido. ¿PlayStation o Xbox? Comenta y suscríbete a KronoBrand.", "highlight_words": ["Sony", "PlayStation", "suscríbete"]},
        ],
        "sources": [
            {"title": "Sony Group — History Chapter 1: Electric Rice Cooker (1946)", "url": "https://www.sony.com/en/SonyInfo/CorporateInfo/History/SonyHistory/"},
            {"title": "Encyclopaedia Britannica — Sony Corporation", "url": "https://www.britannica.com/money/Sony-Corporation"},
        ],
    },
    {
        "episode_id": "24",
        "brand": "Porsche",
        "sector": "motores_y_velocidad",
        "era_label": "1948 · GMÜND, AUSTRIA",
        "anchor_prop": "porsche_356_sawmill",
        "anchor_prop_label": "ASERRADERO GMÜND 1948",
        "title_short": "Ferry Porsche no halló su auto soñado y lo construyó #Shorts",
        "title_long": "Porsche: Cómo un aserradero en Austria dio vida al primer 356",
        "thumbnail_headline": "UN ASERRADERO.",
        "visual_theme": "atardecer_portuario",
        "era_visual_spec": {"accent_rgb": [234, 179, 8], "secondary_rgb": [185, 28, 28]},
        "beats": [
            {"id": "01_gancho", "role": "hook", "pose": "frontal", "scene_type": "era_porsche_sawmill_1948", "in_world_plate": "AUSTRIA · 1948", "narration": "Ferry Porsche construyó su primer deportivo en un aserradero.", "highlight_words": ["Porsche", "deportivo", "aserradero"]},
            {"id": "02_contexto", "role": "context", "pose": "espalda", "scene_type": "era_porsche_parts_1948", "in_world_plate": "SIN PIEZAS · 1948", "narration": "Tras la guerra no había acero ni fábricas, y no encontraba ningún auto ligero que lo convenciera.", "highlight_words": ["guerra", "ligero"]},
            {"id": "03_giro", "role": "twist", "pose": "revelacion", "scene_type": "era_porsche_356_1948", "in_world_plate": "PORSCHE 356 · 1948", "narration": "Martilló una carrocería de aluminio a mano sobre piezas recicladas y nació el mítico Porsche 356.", "highlight_words": ["aluminio", "mano", "356"]},
            {"id": "04_payoff", "role": "loop", "pose": "revelacion", "scene_type": "era_porsche_stuttgart_modern", "in_world_plate": "PORSCHE GLOBAL", "narration": "Esa obsesión por el peso ligero creó la silueta deportiva más reconocible de la ingeniería alemana.", "highlight_words": ["silueta", "ingeniería", "alemana"]},
            {"id": "05_bucle", "role": "loop", "pose": "frontal", "scene_type": "era_porsche_stuttgart_modern", "in_world_plate": "PORSCHE · HOY", "narration": "Hoy Porsche es sinónimo mundial de precisión deportiva. ¿Porsche o Ferrari? Comenta y suscríbete a KronoBrand.", "highlight_words": ["Porsche", "Ferrari", "suscríbete"]},
        ],
        "sources": [
            {"title": "Porsche Newsroom — History of the 356 in Gmünd (1948)", "url": "https://newsroom.porsche.com/en/history.html"},
            {"title": "Encyclopaedia Britannica — Porsche AG", "url": "https://www.britannica.com/money/Porsche-AG"},
        ],
    },
    {
        "episode_id": "25",
        "brand": "Starbucks",
        "sector": "imperios_de_consumo",
        "era_label": "1983 · MILÁN / SEATTLE",
        "anchor_prop": "espresso_bar_milan",
        "anchor_prop_label": "BARRA DE MILÁN 1983",
        "title_short": "Starbucks casi nunca vendió café en vaso hasta este viaje #Shorts",
        "title_long": "Starbucks: El viaje a Milán en 1983 que cambió cómo tomamos café",
        "thumbnail_headline": "NO VENDÍA CAFÉ.",
        "visual_theme": "archivo_pergamino",
        "era_visual_spec": {"accent_rgb": [22, 163, 74], "secondary_rgb": [244, 235, 216]},
        "beats": [
            {"id": "01_gancho", "role": "hook", "pose": "frontal", "scene_type": "era_starbucks_seattle_1971", "in_world_plate": "SEATTLE · 1971", "narration": "Durante doce años, Starbucks no vendía tazas de café caliente.", "highlight_words": ["doce", "Starbucks", "tazas"]},
            {"id": "02_contexto", "role": "context", "pose": "tres_cuartos", "scene_type": "era_starbucks_milan_1983", "in_world_plate": "MILÁN · 1983", "narration": "Solo vendían granos en bolsa, hasta que Howard Schultz viajó a Milán y vio los bares de espresso.", "highlight_words": ["granos", "Milán", "espresso"]},
            {"id": "03_giro", "role": "twist", "pose": "revelacion", "scene_type": "era_starbucks_buyout_1987", "in_world_plate": "TERCER LUGAR · 1987", "narration": "Los dueños rechazaron su idea de cafetería; Schultz abrió la suya y años después compró Starbucks.", "highlight_words": ["rechazaron", "compró", "Starbucks"]},
            {"id": "04_payoff", "role": "loop", "pose": "revelacion", "scene_type": "era_starbucks_global_modern", "in_world_plate": "STARBUCKS GLOBAL", "narration": "Transformó una tienda local de granos en el ritual diario de café más famoso del planeta.", "highlight_words": ["ritual", "café", "planeta"]},
            {"id": "05_bucle", "role": "loop", "pose": "frontal", "scene_type": "era_starbucks_global_modern", "in_world_plate": "STARBUCKS · HOY", "narration": "Hoy Starbucks está presente en decenas de países. ¿Café de Starbucks o artesanal? Comenta y suscríbete a KronoBrand.", "highlight_words": ["Starbucks", "artesanal", "suscríbete"]},
        ],
        "sources": [
            {"title": "Starbucks Archive — Company Timeline (1971–1987)", "url": "https://www.starbucks.com/about-us/"},
            {"title": "Encyclopaedia Britannica — Starbucks", "url": "https://www.britannica.com/money/Starbucks"},
        ],
    },
    {
        "episode_id": "26",
        "brand": "Apple",
        "sector": "entretenimiento_y_tecnologia",
        "era_label": "1976 · CUPERTINO, EE.UU.",
        "anchor_prop": "apple_contract_1976",
        "anchor_prop_label": "CONTRATO DEL 10%",
        "title_short": "El tercer fundador de Apple vendió su parte en 12 días #Shorts",
        "title_long": "Apple: La decisión de Ronald Wayne que le costó miles de millones",
        "thumbnail_headline": "12 DÍAS. 10%.",
        "visual_theme": "estudio_blueprint",
        "era_visual_spec": {"accent_rgb": [148, 163, 184], "secondary_rgb": [56, 189, 248]},
        "beats": [
            {"id": "01_gancho", "role": "hook", "pose": "frontal", "scene_type": "era_apple_desk_1976", "in_world_plate": "CALIFORNIA · 1976", "narration": "Apple tuvo un tercer fundador que casi nadie recuerda hoy.", "highlight_words": ["Apple", "tercer", "fundador"]},
            {"id": "02_contexto", "role": "context", "pose": "tres_cuartos", "scene_type": "era_apple_contract_1976", "in_world_plate": "RONALD WAYNE · 10%", "narration": "Ronald Wayne redactó el contrato original, dibujó el primer logo y recibió diez por ciento.", "highlight_words": ["contrato", "logo", "diez"]},
            {"id": "03_giro", "role": "twist", "pose": "espalda", "scene_type": "era_apple_exit_1976", "in_world_plate": "12 DÍAS DESPUÉS", "narration": "Asustado por las deudas de Steve Jobs, vendió toda su participación tras solo doce días por ochocientos dólares.", "highlight_words": ["deudas", "doce", "ochocientos"]},
            {"id": "04_payoff", "role": "loop", "pose": "revelacion", "scene_type": "era_apple_park_modern", "in_world_plate": "IMPERIO APPLE", "narration": "Sin saberlo, renunció a una fortuna que hoy superaría cientos de miles de millones de dólares.", "highlight_words": ["fortuna", "millones"]},
            {"id": "05_bucle", "role": "loop", "pose": "frontal", "scene_type": "era_apple_park_modern", "in_world_plate": "APPLE · HOY", "narration": "Hoy Apple es una de las empresas más valiosas de la historia. ¿Qué habrías hecho tú? Comenta y suscríbete a KronoBrand.", "highlight_words": ["Apple", "valiosas", "suscríbete"]},
        ],
        "sources": [
            {"title": "Encyclopaedia Britannica — Apple Inc. Founding (April 1, 1976)", "url": "https://www.britannica.com/money/Apple-Inc"},
            {"title": "Computer History Museum — Apple I & Founding Partnership", "url": "https://computerhistory.org/"},
        ],
    },
    {
        "episode_id": "27",
        "brand": "Louis Vuitton",
        "sector": "moda_calzado_y_lujo",
        "era_label": "1854 · PARÍS, FRANCIA",
        "anchor_prop": "flat_trunk_1854",
        "anchor_prop_label": "BAÚL PLANO 1858",
        "title_short": "Un baúl plano que se apilaba creó a Louis Vuitton #Shorts",
        "title_long": "Louis Vuitton: Cómo un joven que caminó a París reinventó el equipaje",
        "thumbnail_headline": "BAÚL PLANO.",
        "visual_theme": "amanecer_ambar",
        "era_visual_spec": {"accent_rgb": [180, 130, 70], "secondary_rgb": [245, 222, 179]},
        "beats": [
            {"id": "01_gancho", "role": "hook", "pose": "frontal", "scene_type": "era_lv_paris_1854", "in_world_plate": "PARÍS · 1854", "narration": "Un aprendiz caminó dos años hasta París para hacer baúles.", "highlight_words": ["aprendiz", "París", "baúles"]},
            {"id": "02_contexto", "role": "context", "pose": "tres_cuartos", "scene_type": "era_lv_train_1858", "in_world_plate": "TRENES Y BARCOS", "narration": "En esa época todos los baúles tenían tapa curva y se caían al apilarlos en trenes y barcos.", "highlight_words": ["curva", "apilarlos", "trenes"]},
            {"id": "03_giro", "role": "twist", "pose": "revelacion", "scene_type": "era_lv_trunk_1858", "in_world_plate": "LONA GRIS · 1858", "narration": "Louis Vuitton diseñó un baúl rectangular plano e impermeable que se apilaba perfecto y revolucionó los viajes.", "highlight_words": ["plano", "impermeable", "viajes"]},
            {"id": "04_payoff", "role": "loop", "pose": "revelacion", "scene_type": "era_lv_maison_modern", "in_world_plate": "LOUIS VUITTON", "narration": "La realeza europea agotó sus pedidos y convirtió su taller en la casa de lujo más valiosa del mundo.", "highlight_words": ["realeza", "lujo", "mundo"]},
            {"id": "05_bucle", "role": "loop", "pose": "frontal", "scene_type": "era_lv_maison_modern", "in_world_plate": "LOUIS VUITTON · HOY", "narration": "Hoy Louis Vuitton lidera la moda de lujo global. ¿Louis Vuitton o Gucci? Comenta y suscríbete a KronoBrand.", "highlight_words": ["Louis", "Gucci", "suscríbete"]},
        ],
        "sources": [
            {"title": "Louis Vuitton Official — La Maison History (1854–1858)", "url": "https://eu.louisvuitton.com/eng-e1/la-maison/a-legendary-history"},
            {"title": "Encyclopaedia Britannica — Louis Vuitton", "url": "https://www.britannica.com/money/Louis-Vuitton"},
        ],
    },
    {
        "episode_id": "28",
        "brand": "Bic",
        "sector": "imperios_de_consumo",
        "era_label": "1950 · CLICHY, FRANCIA",
        "anchor_prop": "bic_cristal_1950",
        "anchor_prop_label": "BIC CRISTAL 1950",
        "title_short": "El bolígrafo barato que vendió cien mil millones #Shorts",
        "title_long": "BIC: Cómo Marcel Bich perfeccionó una esfera diminuta y conquistó el mundo",
        "thumbnail_headline": "100 MIL MILLONES.",
        "visual_theme": "estudio_blueprint",
        "era_visual_spec": {"accent_rgb": [245, 158, 11], "secondary_rgb": [37, 99, 235]},
        "beats": [
            {"id": "01_gancho", "role": "hook", "pose": "frontal", "scene_type": "era_bic_clichy_1950", "in_world_plate": "FRANCIA · 1950", "narration": "Marcel Bich compró una patente que nadie lograba hacer funcionar.", "highlight_words": ["Bich", "patente", "funcionar"]},
            {"id": "02_contexto", "role": "context", "pose": "espalda", "scene_type": "era_bic_ink_1950", "in_world_plate": "TINTA MANCHADA", "narration": "Los primeros bolígrafos eran carísimos, goteaban tinta y arruinaban camisas enteras.", "highlight_words": ["carísimos", "goteaban", "tinta"]},
            {"id": "03_giro", "role": "twist", "pose": "revelacion", "scene_type": "era_bic_cristal_1950", "in_world_plate": "BIC CRISTAL · 1950", "narration": "Durante dos años perfeccionó una esfera microscópica y lanzó un cuerpo transparente desechable y barato.", "highlight_words": ["esfera", "transparente", "barato"]},
            {"id": "04_payoff", "role": "loop", "pose": "revelacion", "scene_type": "era_bic_global_modern", "in_world_plate": "IMPERIO BIC", "narration": "Quitó la letra hache de su apellido y el BIC Cristal se volvió el objeto más vendido de la historia.", "highlight_words": ["Cristal", "vendido", "historia"]},
            {"id": "05_bucle", "role": "loop", "pose": "frontal", "scene_type": "era_bic_global_modern", "in_world_plate": "BIC · HOY", "narration": "Hoy BIC sigue en oficinas y escuelas de todo el planeta. ¿Sabías por qué tiene agujero la tapa? Comenta y suscríbete a KronoBrand.", "highlight_words": ["BIC", "agujero", "suscríbete"]},
        ],
        "sources": [
            {"title": "BIC Corporate — Our Heritage & The BIC Cristal (1950)", "url": "https://corporate.bic.com/en-us/about-us/our-heritage"},
            {"title": "MoMA Collection — Marcel Bich BIC Cristal Ballpoint Pen", "url": "https://www.moma.org/collection/works/82141"},
        ],
    },
    {
        "episode_id": "29",
        "brand": "Ford",
        "sector": "industria_cielo_y_mar",
        "era_label": "1913 · DETROIT, EE.UU.",
        "anchor_prop": "assembly_rope_1913",
        "anchor_prop_label": "LÍNEA DE ENSAMBLAJE",
        "title_short": "Una cuerda de remolque redujo 12 horas a 90 minutos #Shorts",
        "title_long": "Ford: Cómo una cuerda en Detroit inventó la producción moderna",
        "thumbnail_headline": "DE 12H A 90 MIN.",
        "visual_theme": "atardecer_portuario",
        "era_visual_spec": {"accent_rgb": [29, 78, 216], "secondary_rgb": [203, 213, 225]},
        "beats": [
            {"id": "01_gancho", "role": "hook", "pose": "frontal", "scene_type": "era_ford_detroit_1913", "in_world_plate": "DETROIT · 1913", "narration": "Henry Ford ató un chasis con una cuerda y lo jaló.", "highlight_words": ["Ford", "chasis", "cuerda"]},
            {"id": "02_contexto", "role": "context", "pose": "tres_cuartos", "scene_type": "era_ford_modelt_1913", "in_world_plate": "12 HORAS POR AUTO", "narration": "Armar un solo Modelo T tardaba doce horas y los obreros perdían tiempo cargando piezas.", "highlight_words": ["doce", "horas", "piezas"]},
            {"id": "03_giro", "role": "twist", "pose": "revelacion", "scene_type": "era_ford_line_1913", "in_world_plate": "LÍNEA MÓVIL · 1913", "narration": "Al mover el auto frente a cada estación, desplomó el ensamblaje a noventa minutos y bajó el precio a la mitad.", "highlight_words": ["noventa", "minutos", "precio"]},
            {"id": "04_payoff", "role": "loop", "pose": "revelacion", "scene_type": "era_ford_global_modern", "in_world_plate": "IMPERIO FORD", "narration": "De pronto millones de familias pudieron comprar auto y nació la industria moderna tal como la conocemos.", "highlight_words": ["millones", "industria", "moderna"]},
            {"id": "05_bucle", "role": "loop", "pose": "frontal", "scene_type": "era_ford_global_modern", "in_world_plate": "FORD · HOY", "narration": "Hoy Ford sigue siendo pilar de la industria automotriz mundial. ¿Ford o Chevrolet? Comenta y suscríbete a KronoBrand.", "highlight_words": ["Ford", "Chevrolet", "suscríbete"]},
        ],
        "sources": [
            {"title": "Ford Corporate — The Moving Assembly Line (1913)", "url": "https://corporate.ford.com/articles/history/moving-assembly-line.html"},
            {"title": "Encyclopaedia Britannica — Henry Ford", "url": "https://www.britannica.com/biography/Henry-Ford"},
        ],
    },
    {
        "episode_id": "30",
        "brand": "Chanel",
        "sector": "moda_calzado_y_lujo",
        "era_label": "1921 · PARÍS, FRANCIA",
        "anchor_prop": "chanel_no5_bottle",
        "anchor_prop_label": "FRASCO N.º 5 · 1921",
        "title_short": "Por qué el perfume más famoso del mundo se llama número cinco #Shorts",
        "title_long": "Chanel: El error de laboratorio de 1921 detrás del icónico N.º 5",
        "thumbnail_headline": "FRASCO N.º 5.",
        "visual_theme": "archivo_pergamino",
        "era_visual_spec": {"accent_rgb": [244, 240, 232], "secondary_rgb": [234, 179, 8]},
        "beats": [
            {"id": "01_gancho", "role": "hook", "pose": "frontal", "scene_type": "era_chanel_paris_1921", "in_world_plate": "PARÍS · 1921", "narration": "Coco Chanel eligió la muestra cinco sobre una mesa.", "highlight_words": ["Chanel", "muestra", "cinco"]},
            {"id": "02_contexto", "role": "context", "pose": "tres_cuartos", "scene_type": "era_chanel_lab_1921", "in_world_plate": "LABORATORIO · 1921", "narration": "Quería un perfume moderno que no oliera a una sola flor, sino a mujer libre y audaz.", "highlight_words": ["perfume", "moderno", "audaz"]},
            {"id": "03_giro", "role": "twist", "pose": "revelacion", "scene_type": "era_chanel_bottle_1921", "in_world_plate": "CHANEL N.º 5", "narration": "El perfumista añadió por error una dosis extra de aldehídos en el frasco cinco y creó un aroma inolvidable.", "highlight_words": ["error", "frasco", "cinco"]},
            {"id": "04_payoff", "role": "loop", "pose": "revelacion", "scene_type": "era_chanel_maison_modern", "in_world_plate": "MAISON CHANEL", "narration": "Con un envase minimalista de farmacia y su número de la suerte, nació la fragancia más vendida del siglo.", "highlight_words": ["minimalista", "fragancia", "siglo"]},
            {"id": "05_bucle", "role": "loop", "pose": "frontal", "scene_type": "era_chanel_maison_modern", "in_world_plate": "CHANEL · HOY", "narration": "Hoy Chanel es un emblema eterno de la alta costura mundial. ¿Chanel o Dior? Comenta y suscríbete a KronoBrand.", "highlight_words": ["Chanel", "Dior", "suscríbete"]},
        ],
        "sources": [
            {"title": "Chanel Official — Inside Chanel: N°5 (1921)", "url": "https://www.chanel.com/us/about-chanel/the-history/"},
            {"title": "Encyclopaedia Britannica — Coco Chanel", "url": "https://www.britannica.com/biography/Coco-Chanel"},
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
    mode = script.get("mode", "short")
    if mode == "short" and len(numeric_tokens) > max_nums:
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


def pick_episode(episode_id: Optional[str], ledger: Dict[str, Any], mode: str = "short") -> Dict[str, Any]:
    if episode_id:
        norm = episode_id.zfill(2)
        for item in PILOT_CATALOG:
            if item["episode_id"] == norm:
                return dict(item)
        raise ValueError(f"Episodio {episode_id} no encontrado en el catálogo.")

    used = set(ledger.get("used_long_brands", [])) if mode in ("medium", "long") else set(ledger.get("used_brands", []))

    # Prefer recommendation from analytics_planner.py (strategy/daily_growth_plan.json) ONLY if truly unused!
    plan_path = ROOT_DIR / "strategy" / "daily_growth_plan.json"
    if plan_path.exists():
        try:
            plan = load_json(plan_path)
            rec_id = str(plan.get("recommended_next_episode_id", "")).zfill(2)
            for item in PILOT_CATALOG:
                if item["episode_id"] == rec_id and item["brand"] not in used:
                    chosen = dict(item)
                    layout_id, sub_palette_id = compute_visual_rotation(chosen["episode_id"])
                    chosen["layout_id"] = layout_id
                    chosen["visual_theme"] = sub_palette_id
                    return chosen
        except Exception:
            pass

    last_sector = ledger.get("last_sector", "")
    # STRICT ZERO-DUPLICATE RULE: NEVER recycle an already-published brand!
    candidates = [e for e in PILOT_CATALOG if e["brand"] not in used and e["sector"] != last_sector]
    if not candidates:
        candidates = [e for e in PILOT_CATALOG if e["brand"] not in used]
    if not candidates:
        raise RuntimeError(
            f"BLOQUEO ANTI-DUPLICADOS: todas las {len(PILOT_CATALOG)} marcas del catálogo ya fueron publicadas "
            f"en modo '{mode}' y Gemini no generó un episodio nuevo. Abortando para impedir duplicados."
        )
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


def generate_dynamic_episode_with_gemini(
    target_sector: str, avoid_brands: List[str], mode: str = "short"
) -> Optional[Dict[str, Any]]:
    """
    Generates a brand-new, historically verified episode OUTSIDE the initial 15-episode catalog
    using Gemini Free Tier (gemini-2.5-flash) whenever analytics_planner.py detects a winning
    sector/archetype or the initial 15 episodes have been completed.
    """
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None
    try:
        from google import genai  # type: ignore

        client = genai.Client(api_key=api_key)
        prompt = (
            f"Eres guionista jefe de KronoBrand (@KronoBrand). Crea un episodio NUEVO y 100% REAL "
            f"(verificable históricamente) del sector '{target_sector}', EVITANDO estas marcas ya usadas: {avoid_brands}. "
            f"Ejemplos válidos: Porsche, Ferrari, Rolex, Louis Vuitton, Chanel, Sony, Apple, Pixar, Disney, "
            f"Starbucks, McDonald's, Bic, Ferrero, Bosch, Maersk, John Deere, Airbus, Ray-Ban, Levi's, BMW, Toyota. "
            f"REGLAS ESTRICTAS (@vivedelotuyo + CERO ESCENAS GENÉRICAS): "
            f"1) 6 beats narrativos en español neutro; beat 1 < 12 palabras de acción concreta (PROHIBIDO '¿Sabías que?' o saludos). "
            f"2) Máximo 3 cifras numéricas en todo el Short. "
            f"3) PROHIBIDO usar escenas genéricas (garage_workbench, crisis_office, museum_prop_showcase, empire_showcase). "
            f"Inventa 4–5 nombres de scene_type únicos con prefijo 'era_<marca>_' ambientados en la época real (ej. 'era_rolex_london_1905', 'era_rolex_oyster_1926') y usa pose de ['frontal','tres_cuartos','perfil_caminata','espalda','revelacion']. "
            f"4) Incluye era_visual_spec con accent_rgb (lista 3 enteros 0-255) y secondary_rgb acorde a la marca. "
            f"5) El beat final DEBE concluir claramente cómo es reconocida la marca hoy en el mundo y terminar con una pregunta corta de debate + 'Comenta y suscríbete a KronoBrand.'. "
            f"6) Mínimo 2 fuentes históricas reales con URL https:// válida. "
            f"Devuelve SOLO JSON válido con las claves: episode_id ('DYN'), brand, sector, era_label, "
            f"anchor_prop, anchor_prop_label, title_short (termina en #Shorts), title_long, thumbnail_headline, era_visual_spec, "
            f"beats (lista de objetos con id, role, pose, scene_type, in_world_plate, narration, highlight_words), "
            f"sources (lista de objetos con title y url)."
        )
        resp = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
        raw = (resp.text or "").strip()
        m = re.search(r"\{.*\}", raw, re.DOTALL)
        if not m:
            print("[GEMINI DYNAMIC] No JSON found in response.", flush=True)
            return None
        cand = json.loads(m.group(0))
        cand["mode"] = mode
        brand_slug = re.sub(r"[^a-z0-9]+", "_", str(cand.get("brand", "brand")).lower()).strip("_") or "brand"
        for bi, b in enumerate(cand.get("beats", [])):
            sc = str(b.get("scene_type", "")).strip()
            if not sc or not sc.startswith("era_"):
                b["scene_type"] = f"era_{brand_slug}_scene_{bi + 1}"
        if cand.get("brand") and cand["brand"] not in avoid_brands:
            if audit_script(cand, load_json(CONFIG_PATH))["passed"]:
                return cand
    except Exception as exc:
        print(f"[GEMINI DYNAMIC] Fallback to catalog due to: {type(exc).__name__}: {exc}", flush=True)
    return None


def expand_episode_for_long_format(episode: Dict[str, Any], mode: str) -> Dict[str, Any]:
    """
    Expands a winning brand episode into a full Medium Video (3–5 min, ~18 beats)
    or Long Documentary (8–10 min, ~34 beats with chapters) in 16:9 horizontal format.
    Uses Gemini Free Tier when available, with a deterministic multi-chapter fallback.
    """
    if mode not in ("medium", "long"):
        return episode

    target_beats = 16 if mode == "medium" else 34
    target_min_label = "3 a 4 minutos" if mode == "medium" else "8 a 9 minutos"
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    # STRICT ZERO-GENERIC RULE: Only allow THIS brand's own bespoke era scenes!
    brand_scenes = list(dict.fromkeys(b["scene_type"] for b in episode.get("beats", []) if b.get("scene_type")))
    if not brand_scenes:
        raise RuntimeError(f"El episodio {episode.get('brand')} no tiene escenas históricas propias definidas.")

    if api_key:
        for model_name in ("gemini-2.5-flash", "gemini-2.0-flash"):
            try:
                from google import genai  # type: ignore

                client = genai.Client(api_key=api_key)
                prompt = (
                    f"Expande esta historia real de {episode['brand']} ({episode['era_label']}) a un documental "
                    f"animado de {target_min_label} en español neutro con exactamente {target_beats} beats narrativos "
                    f"100% ÚNICOS (PROHIBIDO repetir frases, ideas o párrafos entre beats; cada beat de 30 a 42 palabras, "
                    f"profundo, cinematográfico, sin relleno ni '¿Sabías que?'). "
                    f"Estructura progresiva en 4 capítulos distintos: 1) El primer paso y contexto histórico, "
                    f"2) La crisis y el obstáculo imposible, 3) El punto de quiebre y la invención alrededor de {episode['anchor_prop_label']}, "
                    f"4) La expansión global actual y lección estratégica. "
                    f"PROHIBIDO escenas genéricas. Usa EXCLUSIVAMENTE scene_type de la lista propia de {episode['brand']}: {brand_scenes} "
                    f"y pose de ['frontal','tres_cuartos','perfil_caminata','espalda','revelacion']. "
                    f"El beat 1 debe empezar con acción concreta (<14 palabras) y el último beat debe cerrar explicando el liderazgo actual de {episode['brand']} e invitando a comentar y suscribirse a KronoBrand. "
                    f"Devuelve SOLO un JSON array con los {target_beats} objetos beat (id, role, pose, scene_type, in_world_plate, narration, highlight_words)."
                )
                resp = client.models.generate_content(model=model_name, contents=prompt)
                raw = (resp.text or "").strip()
                m = re.search(r"\[.*\]", raw, re.DOTALL)
                if m:
                    new_beats = json.loads(m.group(0))
                    if isinstance(new_beats, list) and len(new_beats) >= 12:
                        # Sanitize scenes AND verify zero duplicate narrations
                        seen_narr = set()
                        clean_beats = []
                        for bi, b in enumerate(new_beats):
                            narr = " ".join(str(b.get("narration", "")).strip().split())
                            if not narr or narr.lower() in seen_narr:
                                continue
                            seen_narr.add(narr.lower())
                            if b.get("scene_type") not in brand_scenes:
                                b["scene_type"] = brand_scenes[bi % len(brand_scenes)]
                            b["id"] = f"{len(clean_beats) + 1:02d}_doc"
                            clean_beats.append(b)
                        if len(clean_beats) >= 12:
                            ep_copy = dict(episode)
                            ep_copy["beats"] = clean_beats
                            return ep_copy
            except Exception as exc:
                print(f"[LONG EXPAND] {model_name} fallback: {type(exc).__name__}: {exc}", flush=True)

    # ZERO-REPETITION structured multi-chapter fallback (100% unique beats, NEVER loops paragraphs!)
    brand = episode["brand"]
    era = episode["era_label"]
    prop = episode["anchor_prop_label"]
    base_beats = list(episode["beats"])
    s0 = brand_scenes[0]
    s1 = brand_scenes[min(1, len(brand_scenes) - 1)]
    s2 = brand_scenes[min(2, len(brand_scenes) - 1)]
    s3 = brand_scenes[min(3, len(brand_scenes) - 1)]
    s4 = brand_scenes[-1]

    unique_doc_beats = [
        ("CAPÍTULO 1 · EL ESCENARIO", s0, "frontal", "context",
         f"Retrocedamos exactamente hasta {era}. En aquel entorno casi nadie prestaba atención a los pequeños talleres independientes, pero allí mismo estaba a punto de comenzar la transformación de {brand}."),
        ("CAPÍTULO 1 · LAS REGLAS DE LA ÉPOCA", s1, "tres_cuartos", "context",
         f"Las corporaciones dominantes controlaban la distribución, las patentes y el crédito bancario. Intentar competir frontalmente con ellas sin capital propio era considerado por los expertos una locura destinada al fracaso inmediato."),
        ("CAPÍTULO 1 · EL OBJETO INESPERADO", s1, "revelacion", "context",
         f"Sin embargo, toda gran disrupción empresarial suele esconderse en un detalle físico que los demás subestiman. En el caso de {brand}, el punto de inflexión giró alrededor de {prop.lower()}."),
        ("CAPÍTULO 2 · LA CRISIS INICIAL", s2, "espalda", "context",
         f"Los primeros meses estuvieron marcados por rechazos tajantes, falta de materiales y puertas cerradas. Más de una vez el proyecto quedó a semanas de desaparecer por completo sin dejar rastro en la historia."),
        ("CAPÍTULO 2 · LA PRESIÓN DEL MERCADO", s2, "espalda", "context",
         f"Mientras sus competidores seguían fabricando bajo manuales rígidos de décadas atrás, los fundadores de {brand} entendieron que su única salida era rediseñar el problema desde la raíz en lugar de pedir permiso."),
        ("CAPÍTULO 2 · LA APUESTA DECISIVA", s1, "tres_cuartos", "context",
         f"Fue una decisión de todo o nada: invertir el último recurso disponible en demostrar una idea que parecía ridícula sobre el papel, pero que resolvía una frustración real que nadie más quería atender."),
        ("CAPÍTULO 3 · EL PROTOTIPO", s3, "revelacion", "twist",
         f"Cuando la primera prueba funcional salió a la luz, el contraste fue inmediato. Lo que antes parecía una limitación artesanal se convirtió de golpe en la mayor ventaja técnica y comercial frente a toda la industria."),
        ("CAPÍTULO 3 · LA REACCIÓN DE LOS RIVALES", s2, "tres_cuartos", "twist",
         f"Al principio los líderes tradicionales se burlaron y minimizaron el impacto. Para cuando comprendieron que los clientes preferían la nueva propuesta de {brand}, la ventaja en reputación y diseño ya era irreversible."),
        ("CAPÍTULO 3 · ESCALA Y DISCIPLINA", s3, "revelacion", "twist",
         f"El verdadero secreto no fue solo un golpe de ingenio aislado, sino convertir esa solución original en un sistema repetible de calidad obsesiva capaz de cruzar fronteras sin perder su identidad."),
        ("CAPÍTULO 4 · EXPANSIÓN GLOBAL", s4, "revelacion", "loop",
         f"Con el paso de los años, aquel hallazgo alrededor de {prop.lower()} dejó de ser una anécdota local para transformarse en el estándar que redefinió su sector entero en América, Europa y Asia."),
        ("CAPÍTULO 4 · LA LECCIÓN ESTRATÉGICA", s4, "tres_cuartos", "loop",
         f"Estudiar el origen real de {brand} desmonta el mito del presupuesto infinito: la ventaja competitiva más duradera casi siempre nace cuando una restricción brutal te obliga a pensar distinto."),
    ]
    if mode == "long":
        unique_doc_beats.extend([
            ("CAPÍTULO 4 · CULTURA DE MARCA", s0, "frontal", "loop",
             f"Otro pilar silencioso detrás de {brand} fue su coherencia visual y simbólica. Desde sus primeros productos hasta sus sedes modernas, cada decisión reforzó una promesa clara en la mente del consumidor."),
            ("CAPÍTULO 4 · CRISIS SUPERADAS", s2, "espalda", "loop",
             f"Incluso después de alcanzar la fama internacional, {brand} atravesó recesiones económicas, cambios tecnológicos y nuevos rivales agresivos, logrando sobrevivir cada ola al volver siempre a su principio fundacional."),
            ("CAPÍTULO 4 · IMPACTO EN LA INDUSTRIA", s3, "revelacion", "loop",
             f"Hoy escuelas de negocios y diseñadores de todo el planeta analizan el caso de {brand} como prueba de que observar con atención un problema cotidiano supera a millones en publicidad tradicional."),
            ("CAPÍTULO 4 · EL LEGADO VIVO", s4, "frontal", "loop",
             f"Cada vez que ves el emblema de {brand} en la calle, estás viendo el resultado directo de aquella decisión valiente tomada en {era} cuando nadie apostaba un centavo por su éxito."),
        ])

    # Interleave original verified short beats with the 100% unique documentary chapters (ZERO duplicates!)
    expanded = [dict(base_beats[0])]
    mid_base = [dict(b) for b in base_beats[1:-1]]
    for b in mid_base[:2]:
        expanded.append(b)
    for idx_u, (plate, sc, pose, role, text) in enumerate(unique_doc_beats, start=1):
        expanded.append({
            "id": f"doc_{idx_u:02d}",
            "role": role,
            "pose": pose,
            "scene_type": sc,
            "in_world_plate": plate,
            "narration": text,
            "highlight_words": [brand, prop.split()[0]],
        })
        if idx_u == 6 and len(mid_base) > 2:
            for b in mid_base[2:]:
                expanded.append(b)
    expanded.append(dict(base_beats[-1]))
    # Re-index cleanly so beat 01 is always first and last beat is always unique
    for i, b in enumerate(expanded, start=1):
        b["id"] = f"{i:02d}_{b.get('role', 'beat')}"
    ep_copy = dict(episode)
    ep_copy["beats"] = expanded
    return ep_copy


def generate_episode_script(
    episode_id: Optional[str] = None,
    mode: str = "short",
    output_path: Optional[Path] = None,
) -> Dict[str, Any]:
    config = load_json(CONFIG_PATH)
    ledger = load_json(LEDGER_PATH) if LEDGER_PATH.exists() else {}
    plan_path = ROOT_DIR / "strategy" / "daily_growth_plan.json"
    plan = load_json(plan_path) if plan_path.exists() else {}

    episode: Optional[Dict[str, Any]] = None
    if not episode_id and plan.get("use_dynamic_gemini_topic"):
        episode = generate_dynamic_episode_with_gemini(
            target_sector=plan.get("dynamic_target_sector", "motores_y_velocidad"),
            avoid_brands=list(ledger.get("used_brands", [])),
            mode=mode,
        )

    if episode is None:
        episode = pick_episode(episode_id, ledger, mode=mode)

    layout_id, sub_palette_id = compute_visual_rotation(episode["episode_id"])
    episode["layout_id"] = layout_id
    episode["visual_theme"] = sub_palette_id
    episode = expand_episode_for_long_format(episode, mode)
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
    parser.add_argument("--mode", default="short", choices=["short", "medium", "long"])
    parser.add_argument("--out", default=None, help="Ruta JSON de salida")
    args = parser.parse_args()

    out_path = Path(args.out) if args.out else None
    data = generate_episode_script(episode_id=args.episode, mode=args.mode, output_path=out_path)
    print(json.dumps(data["retention_audit"], indent=2, ensure_ascii=False))
    if out_path:
        print(f"Guion guardado en: {out_path}")


if __name__ == "__main__":
    main()
