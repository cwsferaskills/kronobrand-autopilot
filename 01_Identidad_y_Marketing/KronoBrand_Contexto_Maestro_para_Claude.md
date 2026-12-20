# Contexto Maestro Consolidado — `Proyecto KronoBrand` (`@kronobrand`) para `claude.ai`

> **Propósito de este archivo:** Subirlo como adjunto a `claude.ai` junto con las 4 imágenes actuales de `01_Identidad_y_Marketing/assets/` para que Claude tenga el 100% del contexto del proyecto sin necesidad de acceso a disco.

---

## 1. Identidad Estratégica y Restricciones Técnicas
- **Proyecto:** `Proyecto KronoBrand` (Proyecto #10 del ecosistema Factory AI).
- **Marca Oficial y Handle:** **`KronoBrand`** (`@kronobrand`).
- **Promesa de Marca:**
  - *ES:* **"Antes del imperio, hubo un primer paso."**
  - *EN:* **"Before the empire, there was a first step."**
- **Idiomas:** Lanzamiento en Español (Fase 1, días 1–90) + expansión a Inglés (Fase 2, reutilizando exactamente la misma animación 2.5D/3D con pista de audio EN para RPM `\$8–\$20+`).
- **Arquitectura de Producción:** **\$0.00 USD fijo**, 100% Cloud-Native 24/7 en **GitHub Actions** (con Macs apagadas).
- **Motor de Render en la Nube:** Python + Pillow / SVG / FFmpeg + `edge-tts` (`es-MX-JorgeNeural` / `en-US-AndrewNeural`) + Gemini Free Tier. **Cero créditos IA por fotograma** y **cero APIs pagas de video** (ni HeyGen, ni Sora/Runway por frame).

---

## 2. Identidad Dual Cohesiva (Regla Central de Marca)
1. **Avatar 3D Principal (`avatar_3d_kronobrand.jpg`):**
   - Retrato 3D estilizado (estilo editorial Pixar premium) basado en el rostro de Christian.
   - **Anclas visuales obligatorias:** cabello corto oscuro, sonrisa segura, traje azul marino, camisa blanca, corbata azul marino y **pin circular metálico dorado `KB`** en la solapa izquierda.
   - **Dónde aparece:** Foto de perfil (`800x800+`), Banner YouTube (`2560x1440`), Miniaturas de **Documentales Largos (8–12 min, `1280x720`)** y medalla/sello de intro y cierre.
2. **Alter Ego Narrador 2.5D de 5 Vistas (`personaje_25d_5_vistas_kronobrand.jpg`):**
   - El **mismo personaje** traducido a estilo **2.5D minimalista editorial** (evolución premium de *Estudio Stickman 2.5D*) con hoja de 5 vistas horizontales sobre fondo claro uniforme para recorte limpio RGBA:
     1. `frontal` (apertura / presentación)
     2. `tres_cuartos` (explicación / contexto, gesticulando con la mano)
     3. `perfil_caminata` (transición entre épocas / cierre en bucle)
     4. `espalda` (observando escenario / plano / objeto)
     5. `revelacion` (clímax / giro narrativo, sosteniendo libreta/plano y señalando hacia arriba)
   - **Dónde aparece:** Narrador y anfitrión oficial dentro de **todos los Shorts (`9:16`) y Documentales Largos (`16:9`)**, interactuando con props físicos *in-world*.

---

## 3. Paleta Base, Tipografía y Zonas Seguras Obligatorias (`config.json`)
- **Paleta oficial base:**
  - Obsidiana Ejecutiva (Fondo cine/oscuro): `#0B1120`
  - Pergamino Técnico (Fondo diurno limpio — evita blancos quemados `>= 245`): `#F4EFE6`
  - Ámbar Crono (Acento primario / pin `KB` / foco CTR): `#F59E0B`
  - Cian Plano 3D (Cortes técnicos 3D / blueprints / patentes): `#06B6D4`
  - Rojo Revelación (Quiebras / vetos / conflicto / giro): `#EF4444`
  - Blanco texto: `#FFFFFF` / Gris técnico: `#CBD5E1`
- **Tipografía objetivo:**
  - Titulares / Miniaturas: `Montserrat ExtraBold` / `Oswald Bold` (máx. 2–4 palabras en miniatura).
  - Cuerpo / Subtítulos cinéticos: `Inter SemiBold`.
  - Fechas / Datos *In-World*: `JetBrains Mono` (`1947`, `1973`, `500 WON`).
- **Zona Segura `9:16` (`1080x1920`, YouTube Shorts / Reels / TikTok):**
  - Todo texto, cifra, placa, prop principal y acción del Narrador 2.5D debe permanecer estrictamente dentro de:
    - **`x ∈ [60, 910]`** (evita el 15% derecho tapado por botones de Like/Comentar/Compartir).
    - **`y ∈ [220, 1480]`** (evita barra superior y el 22% inferior tapado por título/descripción/audio).
- **Banner YouTube (`2560x1440`):** Zona segura móvil centrada de **`1546x423`**.
- **Documentales Largos (`1920x1080`) y Miniatura (`1280x720`):** Avatar 3D en tercio izquierdo + objeto físico protagonista + 1 fecha o cifra de alto contraste + máx. 3 palabras de titular.

---

## 4. Fórmula Editorial (`@vivedelotuyo`), Cortes 3D y Escudo de Monetización YouTube (2025–2026)
1. **Fórmula de 4 Reglas (Shorts ~40–50s):**
   - Beat 01 · Gancho (`0–4s`): acción concreta en **<15 palabras** (PROHIBIDO *"¿Sabías que...?"* o saludos).
   - Beat 02 · Contexto (`4–16s`): obstáculo real con **máx. 3 números en todo el Short**.
   - Beat 03 · Obstáculo/Giro (`16–36s`): objeto físico ancla *in-world* + corte técnico 3D/blueprint + giro reservado al clímax.
   - Beat 04 · Payoff + Bucle (`36–50s`): frase citable que enlaza con el inicio (*seamless loop*: último fotograma empata con el primero).
2. **Escudo *Inauthentic Content* (YouTube 2025–2026):**
   - Personaje original propietario de 5 vistas (nunca stickman genérico).
   - **Prohibido usar plantillas estáticas repetitivas:** el motor gráfico (`pipeline/visual_3d_cutaway.py`) debe rotar entre **al menos 5 layouts estructurales distintos** y **5 atmósferas lumínicas / horas del día** (*amanecer ámbar, estudio técnico diurno, atardecer portuario, bóveda obsidiana, archivo pergamino*).
   - Props físicos y fechas integrados *in-world* (placas metálicas, billetes, planos isométricos, sellos), nunca texto plano pegado sin contexto.
   - Mínimo 2–3 fuentes históricas verificadas en la descripción.
3. **Umbrales automáticos del Gate QA (`pipeline/qa_validator.py`):**
   - Sobreexposición: `<= 45%` de píxeles con luminancia `>= 245`.
   - Frame negro / fallo de render: `<= 96%` de píxeles con luminancia `<= 12`.
   - Duración Short: `20.0s–58.5s` · Audio medio `> -42.0 dB`.

---

## 5. Los 5 Pilares Multi-Industria y Calendario Piloto (15 Episodios)
1. **Motores y Velocidad:** 01 Lamborghini vs. Ferrari (*embrague roto*), 02 Mercedes-Benz (*auto contra muro 1959*), 03 Audi / Auto Union (*4 aros metálicos*).
2. **Moda, Calzado y Lujo:** 04 Nike (*waflera de cocina*), 05 Adidas vs. Puma (*taller dividido*), 06 Zara (*bata acolchada 1975*).
3. **Industria, Cielo y Mar:** 07 **Hyundai** (*billete de 500 won — Episodio Piloto*), 08 Caterpillar (*tablones con cadena*), 09 Boeing (*alas de abeto y lino*).
4. **Entretenimiento y Tecnología:** 10 Nintendo (*baraja Hanafuda 1889*), 11 LEGO (*pato de madera*), 12 Netflix (*sobre rojo de correo*).
5. **Imperios de Consumo:** 13 Coca-Cola (*vaso de farmacia 1886*), 14 Red Bull (*frasco tailandés*), 15 IKEA (*mesa sin patas*).

---

## 6. `blueprint_visual.json` Actual (Base a Elevar)
```json
{
  "schema_version": "1.0",
  "project_name": "Proyecto KronoBrand",
  "brand": "KronoBrand",
  "handle": "@kronobrand",
  "protocol": "Camino 1 — puente-visual-claude + estudio-stickman + shorts-3d-codigo",
  "cost_usd_fixed": 0.0,
  "languages": ["es", "en"],
  "palette": {
    "obsidian_primary": "#0B1120",
    "parchment_scene": "#F4EFE6",
    "amber_chrono": "#F59E0B",
    "cyan_blueprint": "#06B6D4",
    "crimson_twist": "#EF4444",
    "text_light": "#FFFFFF",
    "text_muted": "#CBD5E1"
  },
  "safe_zones": {
    "shorts_9_16": { "width": 1080, "height": 1920, "x_min": 60, "x_max": 910, "y_min": 220, "y_max": 1480 },
    "youtube_banner": { "width": 2560, "height": 1440, "mobile_safe_width": 1546, "mobile_safe_height": 423 }
  }
}
```
