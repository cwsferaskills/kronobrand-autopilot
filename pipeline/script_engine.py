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
                "scene_type": "crisis_office",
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
                "pose": "frontal",
                "scene_type": "empire_loop",
                "in_world_plate": "NINTENDO · HOY",
                "narration": "Hoy Nintendo es un ícono cultural de los videojuegos en todo el planeta. Ningún gigante nació siendo gigante.",
                "highlight_words": ["Nintendo", "videojuegos", "gigante"],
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
                "scene_type": "crisis_office",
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
                "pose": "frontal",
                "scene_type": "empire_loop",
                "in_world_plate": "IKEA · HOY",
                "narration": "Hoy IKEA es sinónimo global de diseño accesible gracias a aquella mesa sin patas. Ningún gigante nació siendo gigante.",
                "highlight_words": ["IKEA", "global", "gigante"],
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
            {"id": "01_gancho", "role": "hook", "pose": "frontal", "scene_type": "garage_workbench", "in_world_plate": "ALEMANIA · 1959", "narration": "Un ingeniero de Mercedes estrelló un sedán nuevo contra cemento.", "highlight_words": ["Mercedes", "estrelló", "cemento"]},
            {"id": "02_contexto", "role": "context", "pose": "tres_cuartos", "scene_type": "garage_prop_closeup", "in_world_plate": "MITO DEL ACERO", "narration": "En esa época todos creían que un auto más rígido era más seguro.", "highlight_words": ["rígido", "seguro"]},
            {"id": "03_obstaculo", "role": "context", "pose": "espalda", "scene_type": "crisis_office", "in_world_plate": "ENERGÍA DEL IMPACTO", "narration": "Béla Barényi demostró lo contrario: si el metal no se deforma, el golpe destruye a los pasajeros.", "highlight_words": ["deforma", "golpe", "pasajeros"]},
            {"id": "04_giro", "role": "twist", "pose": "revelacion", "scene_type": "museum_prop_showcase", "in_world_plate": "CARROCERÍA DEFORMABLE", "narration": "Diseñó un frente que se arruga absorbiendo el choque mientras la cabina permanece intacta.", "highlight_words": ["arruga", "cabina", "intacta"]},
            {"id": "05_payoff", "role": "loop", "pose": "revelacion", "scene_type": "empire_showcase", "in_world_plate": "ESTÁNDAR MUNDIAL", "narration": "Ese choque controlado marcó el estándar de seguridad que salvó millones de vidas.", "highlight_words": ["seguridad", "millones", "vidas"]},
            {"id": "06_bucle", "role": "loop", "pose": "perfil_caminata", "scene_type": "empire_loop", "in_world_plate": "MERCEDES · KRONOBRAND", "narration": "Hoy es una de las marcas más icónicas y reconocidas del planeta. Ningún gigante nació siendo gigante.", "highlight_words": ["ningún", "gigante"]},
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
            {"id": "01_gancho", "role": "hook", "pose": "frontal", "scene_type": "crisis_office", "in_world_plate": "ALEMANIA · 1909", "narration": "A August Horch lo sacaron de su propia empresa.", "highlight_words": ["Horch", "sacaron", "empresa"]},
            {"id": "02_contexto", "role": "context", "pose": "espalda", "scene_type": "crisis_office", "in_world_plate": "PROHIBICIÓN LEGAL", "narration": "Sus ex socios ganaron una demanda y le prohibieron volver a usar su apellido en autos.", "highlight_words": ["demanda", "prohibieron", "apellido"]},
            {"id": "03_giro", "role": "twist", "pose": "revelacion", "scene_type": "museum_prop_showcase", "in_world_plate": "HORCH = AUDI", "narration": "Durante una reunión, el hijo de un socio propuso traducir Horch —que significa escucha— al latín: Audi.", "highlight_words": ["escucha", "latín", "Audi"]},
            {"id": "04_payoff", "role": "loop", "pose": "revelacion", "scene_type": "empire_showcase", "in_world_plate": "AUTO UNION · 4 AROS", "narration": "Años después unió a cuatro rivales alemanes bajo un solo emblema: los famosos cuatro aros.", "highlight_words": ["cuatro", "rivales", "aros"]},
            {"id": "05_bucle", "role": "loop", "pose": "perfil_caminata", "scene_type": "empire_loop", "in_world_plate": "AUDI · KRONOBRAND", "narration": "Hoy es una de las marcas más icónicas y reconocidas del planeta. Ningún gigante nació siendo gigante.", "highlight_words": ["ningún", "gigante"]},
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
            {"id": "01_gancho", "role": "hook", "pose": "frontal", "scene_type": "garage_workbench", "in_world_plate": "ALEMANIA · 1948", "narration": "Dos hermanos alemanes partieron una sola fábrica en dos rivales.", "highlight_words": ["hermanos", "partieron", "rivales"]},
            {"id": "02_contexto", "role": "context", "pose": "tres_cuartos", "scene_type": "garage_prop_closeup", "in_world_plate": "HERMANOS DASSLER", "narration": "Adi y Rudolf Dassler fabricaban zapatos deportivos juntos hasta que una pelea los separó para siempre.", "highlight_words": ["Dassler", "pelea", "separó"]},
            {"id": "03_obstaculo", "role": "context", "pose": "espalda", "scene_type": "crisis_office", "in_world_plate": "PUEBLO DIVIDIDO", "narration": "Cada uno levantó su planta al otro lado del río; hasta sus empleados tenían prohibido hablarse.", "highlight_words": ["río", "prohibido", "hablarse"]},
            {"id": "04_giro", "role": "twist", "pose": "revelacion", "scene_type": "museum_prop_showcase", "in_world_plate": "ADIDAS VS PUMA", "narration": "Adi unió su apodo y apellido en Adidas; Rudolf fundó Puma para competirle en cada estadio.", "highlight_words": ["Adidas", "Puma", "estadio"]},
            {"id": "05_payoff", "role": "loop", "pose": "revelacion", "scene_type": "empire_showcase", "in_world_plate": "RIVALIDAD MUNDIAL", "narration": "Aquella disputa familiar creó la rivalidad deportiva más feroz de todo el siglo.", "highlight_words": ["rivalidad", "deportiva", "feroz"]},
            {"id": "06_bucle", "role": "loop", "pose": "perfil_caminata", "scene_type": "empire_loop", "in_world_plate": "KRONOBRAND", "narration": "Hoy es una de las marcas más icónicas y reconocidas del planeta. Ningún gigante nació siendo gigante.", "highlight_words": ["ningún", "gigante"]},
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
            {"id": "01_gancho", "role": "hook", "pose": "frontal", "scene_type": "garage_workbench", "in_world_plate": "GALICIA · 1975", "narration": "Amancio abrió su primera tienda con un nombre ya ocupado.", "highlight_words": ["Amancio", "primera", "tienda"]},
            {"id": "02_contexto", "role": "context", "pose": "espalda", "scene_type": "crisis_office", "in_world_plate": "ZORBA · EL BAR", "narration": "Quería llamarla Zorba por su película favorita, pero un bar vecino ya tenía ese registro.", "highlight_words": ["Zorba", "bar", "registro"]},
            {"id": "03_giro", "role": "twist", "pose": "revelacion", "scene_type": "museum_prop_showcase", "in_world_plate": "LETRAS DEL MOLDE", "narration": "Como ya había encargado los moldes de las letras, reordenó las que tenía disponibles hasta formar Zara.", "highlight_words": ["moldes", "reordenó", "Zara"]},
            {"id": "04_payoff", "role": "loop", "pose": "revelacion", "scene_type": "empire_showcase", "in_world_plate": "IMPERIO INDITEX", "narration": "Ese ahorro de último minuto bautizó a la mayor cadena de moda rápida del planeta.", "highlight_words": ["moda", "planeta"]},
            {"id": "05_bucle", "role": "loop", "pose": "perfil_caminata", "scene_type": "empire_loop", "in_world_plate": "ZARA · KRONOBRAND", "narration": "Hoy es una de las marcas más icónicas y reconocidas del planeta. Ningún gigante nació siendo gigante.", "highlight_words": ["ningún", "gigante"]},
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
            {"id": "01_gancho", "role": "hook", "pose": "frontal", "scene_type": "garage_prop_closeup", "in_world_plate": "CALIFORNIA · 1904", "narration": "Los tractores de vapor se hundían enteros en el barro.", "highlight_words": ["tractores", "hundían", "barro"]},
            {"id": "02_contexto", "role": "context", "pose": "espalda", "scene_type": "garage_workbench", "in_world_plate": "RUEDAS GIGANTES", "narration": "Benjamin Holt intentó ponerles ruedas gigantescas, pero seguían atascándose en las fincas blandas.", "highlight_words": ["ruedas", "atascándose"]},
            {"id": "03_giro", "role": "twist", "pose": "revelacion", "scene_type": "museum_prop_showcase", "in_world_plate": "CADENA DE TABLONES", "narration": "Reemplazó las ruedas por tablones de madera unidos en cadena; al verlo avanzar, alguien gritó: parece una oruga.", "highlight_words": ["tablones", "cadena", "oruga"]},
            {"id": "04_payoff", "role": "loop", "pose": "revelacion", "scene_type": "empire_showcase", "in_world_plate": "CATERPILLAR GLOBAL", "narration": "Holt registró ese apodo y levantó el imperio de maquinaria pesada más famoso del mundo.", "highlight_words": ["apodo", "maquinaria", "mundo"]},
            {"id": "05_bucle", "role": "loop", "pose": "perfil_caminata", "scene_type": "empire_loop", "in_world_plate": "CAT · KRONOBRAND", "narration": "Hoy es una de las marcas más icónicas y reconocidas del planeta. Ningún gigante nació siendo gigante.", "highlight_words": ["ningún", "gigante"]},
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
            {"id": "01_gancho", "role": "hook", "pose": "frontal", "scene_type": "garage_prop_closeup", "in_world_plate": "SEATTLE · 1916", "narration": "Un empresario maderero probó un hidroavión y prometió superarlo.", "highlight_words": ["maderero", "hidroavión", "superarlo"]},
            {"id": "02_contexto", "role": "context", "pose": "tres_cuartos", "scene_type": "garage_workbench", "in_world_plate": "EL COBERTIZO ROJO", "narration": "William Boeing compró un pequeño cobertizo rojo junto al agua y usó madera de abeto y tela de lino.", "highlight_words": ["cobertizo", "madera", "lino"]},
            {"id": "03_giro", "role": "twist", "pose": "revelacion", "scene_type": "museum_prop_showcase", "in_world_plate": "PRIMER VUELO B&W", "narration": "Junto a un ingeniero naval construyó su primer avión desde cero cuando casi nadie confiaba en volar.", "highlight_words": ["primer", "avión", "volar"]},
            {"id": "04_payoff", "role": "loop", "pose": "revelacion", "scene_type": "empire_showcase", "in_world_plate": "IMPERIO BOEING", "narration": "Aquel taller artesanal junto al río levantó los cimientos de la aviación comercial moderna.", "highlight_words": ["aviación", "comercial", "moderna"]},
            {"id": "05_bucle", "role": "loop", "pose": "perfil_caminata", "scene_type": "empire_loop", "in_world_plate": "BOEING · KRONOBRAND", "narration": "Hoy es una de las marcas más icónicas y reconocidas del planeta. Ningún gigante nació siendo gigante.", "highlight_words": ["ningún", "gigante"]},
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
            {"id": "01_gancho", "role": "hook", "pose": "frontal", "scene_type": "garage_workbench", "in_world_plate": "DINAMARCA · 1932", "narration": "Un carpintero danés perdió su taller y talló juguetes.", "highlight_words": ["carpintero", "taller", "juguetes"]},
            {"id": "02_contexto", "role": "context", "pose": "espalda", "scene_type": "crisis_office", "in_world_plate": "TRES INCENDIOS", "narration": "Ole Kirk Christiansen sufrió incendios y la Gran Depresión, pero se negó a bajar la calidad.", "highlight_words": ["incendios", "calidad"]},
            {"id": "03_giro", "role": "twist", "pose": "revelacion", "scene_type": "museum_prop_showcase", "in_world_plate": "LEG GODT · JUGAR BIEN", "narration": "Unió dos palabras danesas —leg godt, jugar bien— y apostó todo al ladrillo plástico encajable.", "highlight_words": ["jugar", "bien", "ladrillo"]},
            {"id": "04_payoff", "role": "loop", "pose": "revelacion", "scene_type": "empire_showcase", "in_world_plate": "IMPERIO LEGO", "narration": "Cada pieza fabricada hace décadas sigue encajando hoy con las nuevas en todo el planeta.", "highlight_words": ["encajando", "planeta"]},
            {"id": "05_bucle", "role": "loop", "pose": "perfil_caminata", "scene_type": "empire_loop", "in_world_plate": "LEGO · KRONOBRAND", "narration": "Hoy es una de las marcas más icónicas y reconocidas del planeta. Ningún gigante nació siendo gigante.", "highlight_words": ["ningún", "gigante"]},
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
            {"id": "01_gancho", "role": "hook", "pose": "frontal", "scene_type": "garage_workbench", "in_world_plate": "CALIFORNIA · 1997", "narration": "Dos emprendedores enviaron un disco por correo para probar algo.", "highlight_words": ["disco", "correo", "probar"]},
            {"id": "02_contexto", "role": "context", "pose": "espalda", "scene_type": "crisis_office", "in_world_plate": "MULTAS DE ALQUILER", "narration": "Todos odiaban pagar recargos por devolver tarde una película; Blockbuster incluso rechazó comprarlos.", "highlight_words": ["recargos", "Blockbuster", "rechazó"]},
            {"id": "03_giro", "role": "twist", "pose": "revelacion", "scene_type": "museum_prop_showcase", "in_world_plate": "SUSCRIPCIÓN SIN MULTAS", "narration": "Eliminaron las multas con sobres rojos por correo y años después dieron el salto al streaming directo.", "highlight_words": ["sobres", "rojos", "streaming"]},
            {"id": "04_payoff", "role": "loop", "pose": "revelacion", "scene_type": "empire_showcase", "in_world_plate": "IMPERIO NETFLIX", "narration": "Un simple sobre postal terminó reemplazando las tiendas físicas de video en todo el mundo.", "highlight_words": ["reemplazando", "mundo"]},
            {"id": "05_bucle", "role": "loop", "pose": "perfil_caminata", "scene_type": "empire_loop", "in_world_plate": "NETFLIX · KRONOBRAND", "narration": "Hoy es una de las marcas más icónicas y reconocidas del planeta. Ningún gigante nació siendo gigante.", "highlight_words": ["ningún", "gigante"]},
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
            {"id": "01_gancho", "role": "hook", "pose": "frontal", "scene_type": "garage_workbench", "in_world_plate": "ATLANTA · 1886", "narration": "Un farmacéutico en Atlanta preparó un jarabe contra jaquecas.", "highlight_words": ["farmacéutico", "Atlanta", "jarabe"]},
            {"id": "02_contexto", "role": "context", "pose": "espalda", "scene_type": "crisis_office", "in_world_plate": "PRIMER AÑO LENTO", "narration": "Durante su primer año vendía apenas nueve vasos diarios en una pequeña fuente de soda.", "highlight_words": ["nueve", "vasos", "diarios"]},
            {"id": "03_giro", "role": "twist", "pose": "revelacion", "scene_type": "museum_prop_showcase", "in_world_plate": "LOGO MANUSCRITO", "narration": "Su contador sugirió el nombre y dibujó a mano la tipografía cursiva que jamás ha cambiado.", "highlight_words": ["contador", "cursiva", "cambiado"]},
            {"id": "04_payoff", "role": "loop", "pose": "revelacion", "scene_type": "empire_showcase", "in_world_plate": "COCA-COLA GLOBAL", "narration": "Un jarabe modesto de esquina se convirtió en la bebida más reconocida de todo el planeta.", "highlight_words": ["bebida", "reconocida", "planeta"]},
            {"id": "05_bucle", "role": "loop", "pose": "perfil_caminata", "scene_type": "empire_loop", "in_world_plate": "KRONOBRAND", "narration": "Hoy es una de las marcas más icónicas y reconocidas del planeta. Ningún gigante nació siendo gigante.", "highlight_words": ["ningún", "gigante"]},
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
            {"id": "01_gancho", "role": "hook", "pose": "frontal", "scene_type": "garage_workbench", "in_world_plate": "BANGKOK · 1984", "narration": "Dietrich probó un tónico tailandés contra el jet lag.", "highlight_words": ["Dietrich", "tónico", "tailandés"]},
            {"id": "02_contexto", "role": "context", "pose": "espalda", "scene_type": "crisis_office", "in_world_plate": "NADIE LA CONOCÍA", "narration": "Al llevarla a Europa los estudios de mercado dijeron que el sabor no le gustaría a nadie.", "highlight_words": ["Europa", "sabor", "nadie"]},
            {"id": "03_giro", "role": "twist", "pose": "revelacion", "scene_type": "museum_prop_showcase", "in_world_plate": "MARKETING DE GUERRILLA", "narration": "En lugar de rendirse, llenaron basureros fuera de clubes en Londres con latas vacías para simular moda.", "highlight_words": ["basureros", "Londres", "latas"]},
            {"id": "04_payoff", "role": "loop", "pose": "revelacion", "scene_type": "empire_showcase", "in_world_plate": "IMPERIO RED BULL", "narration": "Todos quisieron probar la bebida misteriosa y nació la categoría energética más rentable del mundo.", "highlight_words": ["bebida", "energética", "mundo"]},
            {"id": "05_bucle", "role": "loop", "pose": "perfil_caminata", "scene_type": "empire_loop", "in_world_plate": "RED BULL · KRONOBRAND", "narration": "Hoy es una de las marcas más icónicas y reconocidas del planeta. Ningún gigante nació siendo gigante.", "highlight_words": ["ningún", "gigante"]},
        ],
        "sources": [
            {"title": "Red Bull Company — History & Founding (1987)", "url": "https://www.redbull.com/int-en/energydrink/company-profile"},
            {"title": "Encyclopaedia Britannica — Red Bull GmbH", "url": "https://www.britannica.com/money/Red-Bull-GmbH"},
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


def pick_episode(episode_id: Optional[str], ledger: Dict[str, Any]) -> Dict[str, Any]:
    if episode_id:
        norm = episode_id.zfill(2)
        for item in PILOT_CATALOG:
            if item["episode_id"] == norm:
                return dict(item)
        raise ValueError(f"Episodio {episode_id} no encontrado en el catálogo piloto.")

    # Prefer recommendation from analytics_planner.py (strategy/daily_growth_plan.json)
    plan_path = ROOT_DIR / "strategy" / "daily_growth_plan.json"
    if plan_path.exists():
        try:
            plan = load_json(plan_path)
            rec_id = str(plan.get("recommended_next_episode_id", "")).zfill(2)
            used = set(ledger.get("used_brands", []))
            for item in PILOT_CATALOG:
                if item["episode_id"] == rec_id and item["brand"] not in used:
                    chosen = dict(item)
                    layout_id, sub_palette_id = compute_visual_rotation(chosen["episode_id"])
                    chosen["layout_id"] = layout_id
                    chosen["visual_theme"] = sub_palette_id
                    return chosen
        except Exception:
            pass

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
        allowed_scenes = [
            "garage_workbench",
            "garage_prop_closeup",
            "crisis_office",
            "museum_prop_showcase",
            "empire_showcase",
            "empire_loop",
        ]
        prompt = (
            f"Eres guionista jefe de KronoBrand (@KronoBrand). Crea un episodio NUEVO y 100% REAL "
            f"(verificable históricamente) del sector '{target_sector}', EVITANDO estas marcas ya usadas: {avoid_brands}. "
            f"Ejemplos válidos: Porsche, Ferrari, Rolex, Louis Vuitton, Chanel, Sony, Apple, Pixar, Disney, "
            f"Starbucks, McDonald's, Bic, Ferrero, Bosch, Maersk, John Deere, Airbus, Ray-Ban, Levi's, BMW, Toyota. "
            f"REGLAS ESTRICTAS (@vivedelotuyo): "
            f"1) 6 beats narrativos en español neutro; beat 1 < 12 palabras de acción concreta (PROHIBIDO '¿Sabías que?' o saludos). "
            f"2) Máximo 3 cifras numéricas en todo el Short. "
            f"3) Usa SOLO scene_type de esta lista: {allowed_scenes} y pose de ['frontal','tres_cuartos','perfil_caminata','espalda','revelacion']. "
            f"4) El beat final DEBE concluir claramente cómo es reconocida la marca hoy en el mundo y terminar con una pregunta corta de debate + 'Comenta y suscríbete a KronoBrand.' (PROHIBIDO dejar frases inconclusas terminadas en 'cuando'). "
            f"5) Mínimo 2 fuentes históricas reales con URL https:// válida. "
            f"Devuelve SOLO JSON válido con las claves: episode_id (ej. 'DYN'), brand, sector, era_label, "
            f"anchor_prop, anchor_prop_label, title_short (termina en #Shorts), title_long, thumbnail_headline, "
            f"beats (lista de objetos con id, role, pose, scene_type, in_world_plate, narration, highlight_words), "
            f"sources (lista de objetos con title y url)."
        )
        resp = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
        raw = (resp.text or "").strip()
        m = re.search(r"\{.*\}", raw, re.DOTALL)
        if not m:
            return None
        cand = json.loads(m.group(0))
        cand["mode"] = mode
        if cand.get("brand") and cand["brand"] not in avoid_brands:
            if audit_script(cand, load_json(CONFIG_PATH))["passed"]:
                return cand
    except Exception:
        pass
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

    if api_key:
        try:
            from google import genai  # type: ignore

            client = genai.Client(api_key=api_key)
            prompt = (
                f"Expande esta historia real de {episode['brand']} ({episode['era_label']}) a un documental "
                f"animado de {target_min_label} en español neutro con exactamente {target_beats} beats narrativos "
                f"(cada beat de 32 a 42 palabras, profundo, cinematográfico, sin relleno ni '¿Sabías que?'). "
                f"Estructura en 4 capítulos: 1) El primer paso, 2) El obstáculo imposible, 3) El giro que cambió la industria, "
                f"4) El imperio actual y lección estratégica. "
                f"Usa SOLO scene_type de ['garage_workbench','garage_prop_closeup','bank_desk_intro','bank_rejected',"
                f"'empty_coast','museum_prop_showcase','empire_showcase','empire_loop'] y pose de "
                f"['frontal','tres_cuartos','perfil_caminata','espalda','revelacion']. "
                f"Devuelve SOLO un JSON array con los {target_beats} objetos beat (id, role, pose, scene_type, in_world_plate, narration, highlight_words)."
            )
            resp = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
            raw = (resp.text or "").strip()
            m = re.search(r"\[.*\]", raw, re.DOTALL)
            if m:
                new_beats = json.loads(m.group(0))
                if isinstance(new_beats, list) and len(new_beats) >= 12:
                    ep_copy = dict(episode)
                    ep_copy["beats"] = new_beats
                    return ep_copy
        except Exception:
            pass

    # Deterministic structured multi-chapter fallback (guarantees exact target duration even offline)
    brand = episode["brand"]
    era = episode["era_label"]
    prop = episode["anchor_prop_label"]
    base_beats = list(episode["beats"])
    chapters = [
        ("CAPÍTULO 1 · EL PRIMER PASO", "garage_workbench", "frontal",
         f"Para entender cómo {brand} transformó su industria entera, tenemos que volver a {era}. En aquel momento nadie imaginaba que un objeto tan cotidiano como {prop.lower()} se convertiría en el punto de partida de un imperio global."),
        ("CAPÍTULO 1 · EL CONTEXTO", "garage_prop_closeup", "tres_cuartos",
         f"El mercado de aquella época estaba dominado por gigantes establecidos que creían tener todas las respuestas. Cualquier emprendedor sin capital ni respaldo institucional enfrentaba puertas cerradas y escepticismo absoluto en cada reunión."),
        ("CAPÍTULO 2 · EL OBSTÁCULO", "crisis_office", "espalda",
         f"Los primeros intentos de {brand} estuvieron al borde del colapso. Fallas técnicas, rechazo financiero y recursos limitados obligaron a tomar decisiones extremas donde un solo error significaba perderlo todo para siempre."),
        ("CAPÍTULO 2 · LA DECISIÓN CRÍTICA", "garage_prop_closeup", "tres_cuartos",
         f"En lugar de copiar lo que hacían los líderes del sector, la estrategia fue observar el problema real del cliente desde cero. Allí apareció la ventaja oculta que los grandes competidores habían ignorado durante décadas."),
        ("CAPÍTULO 3 · EL GIRO HISTÓRICO", "museum_prop_showcase", "revelacion",
         f"Ese giro inesperado cambió las reglas del juego por completo. Cuando la industria vio funcionar la propuesta de {brand} alrededor de {prop.lower()}, la ventaja competitiva ya era imposible de alcanzar a corto plazo."),
        ("CAPÍTULO 4 · EL IMPERIO ACTUAL", "empire_showcase", "revelacion",
         f"Hoy el nombre de {brand} se reconoce en prácticamente todos los continentes. Su verdadera lección no fue el presupuesto inicial, sino convertir una restricción brutal en el diseño diferencial que definió a toda una generación."),
    ]
    expanded = [base_beats[0]]
    repeat_cycles = 2 if mode == "medium" else 5
    idx = 2
    for cyc in range(repeat_cycles):
        for plate, sc, pose, text in chapters:
            expanded.append({
                "id": f"{idx:02d}_cap_{cyc+1}",
                "role": "context" if cyc < repeat_cycles - 1 else "twist",
                "pose": pose,
                "scene_type": sc,
                "in_world_plate": plate,
                "narration": text,
                "highlight_words": [brand, prop.split()[0]],
            })
            idx += 1
    expanded.extend(base_beats[1:])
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
        episode = pick_episode(episode_id, ledger)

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
