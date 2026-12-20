# Estado Actual y Próximos Pasos — `Proyecto KronoBrand` (Proyecto #10)

**Última actualización:** 2026-12-20  
**Marca Oficial:** **`KronoBrand`** (`@kronobrand`)  
**Posicionamiento:** Canal global bilingüe (ES/EN) sobre cómo nacieron las marcas icónicas de **todas las industrias** (automotriz, moda/lujo, industria pesada/aviación/náutica, entretenimiento/tecnología y consumo masivo).  
**Formato:** Identidad Dual Cohesiva — **Avatar 3D Principal** + **Alter Ego Narrador 2.5D (hoja de 5 vistas)** + cortes técnicos 3D procedimentales (`estudio-stickman` + `shorts-3d-codigo` + `puente-visual-claude`).  
**Costo Fijo:** **\$0.00 USD** (arquitectura Cloud-Native 24/7 en `GitHub Actions`, Macs apagadas).

---

## 1. Completado (Fase Identidad + Fase Técnica y Piloto)
- [x] Verificación de disponibilidad de marca y handle `@kronobrand` + registro oficial como **Proyecto #10** en `Proyecto Factory AI/00_REGISTRO_MAESTRO_DOMINIOS_Y_URLS.md`.
- [x] Gobernanza constitucional instalada (`AGENTS.md`, `GEMINI.md`, `00_Directrices_Proyecto_KronoBrand.md`).
- [x] Manual completo de marca y marketing bilingüe ES/EN (`01_Identidad_y_Marketing/01_Manual_de_Marca_y_Marketing_KronoBrand.md`) y contrato visual Camino 1 (`01_Identidad_y_Marketing/blueprint_visual.json`).
- [x] Kit visual verificado en `01_Identidad_y_Marketing/assets/`:
  - `avatar_3d_kronobrand.jpg`
  - `personaje_25d_5_vistas_kronobrand.jpg` (recortado automáticamente en 5 vistas RGBA limpias)
  - `logo_kronobrand.jpg` y `logo_kronobrand.svg`
  - `banner_youtube_kronobrand.jpg`
  - `watermark_150x150.svg`
- [x] Motor completo construido en `pipeline/`:
  - `pipeline/requirements.txt`
  - `pipeline/script_engine.py` (rotación multi-industria + 4 reglas `@vivedelotuyo` + mínimo 2 fuentes verificadas + soporte Gemini Free Tier)
  - `pipeline/narrator_25d_engine.py` (5 vistas RGBA con preservación de camisa blanca y pin dorado `KB` + medalla Avatar 3D)
  - `pipeline/visual_3d_cutaway.py` (paleta oficial, Zona Segura `9:16` `x:[60,910], y:[220,1480]`, props físicos *in-world* y cortes 3D blueprint)
  - `pipeline/render_episode.py` (`edge-tts` en la nube + soundtrack cronográfico procedural sin copyright + FFmpeg H.264/AAC en GitHub Actions + fallback local offline)
  - `pipeline/qa_validator.py` (gate automático de resolución, duración, audio dB, sobreexposición, frame negro y retención)
  - `pipeline/upload_youtube.py` (YouTube Data API v3 con OAuth en GitHub Secrets y programación en horarios pico Ecuador UTC-5)
  - `pipeline/cloud_autopilot.py` (orquestador extremo a extremo + persistencia en `strategy/topic_ledger.json`)
- [x] Workflow Cloud-Native 24/7 actualizado en `.github/workflows/kronobrand_autopilot.yml` (FFmpeg + fuentes + Python 3.11 + `pipeline/requirements.txt` + auto-commit de `strategy/topic_ledger.json`).
- [x] **Sistema Visual Definitivo v2.0 de Claude integrado** (`01_Identidad_y_Marketing/blueprint_visual.json`, `03_Sistema_Visual_Definitivo_Claude.md`, `brand_system_preview.html`, `logo_kronobrand.svg` y `watermark_150x150.svg` unificados con cronógrafo + monograma `KB`).
- [x] **Motor `pipeline/visual_3d_cutaway.py` + `pipeline/script_engine.py` elevados a v2.0** con rotación matemática de **5 layouts no solapados (`A`–`E`)** × **5 sub-paletas WCAG verificadas** (`15/25` combinaciones únicas) dentro de la Zona Segura `9:16` (`x:[60,910], y:[220,1480]`).
- [x] **Short piloto local Ep #07 (Hyundai y el billete de 500 won)** re-renderizado con **Layout B (*Split Cronológico Antes/Después*) + `atardecer_portuario`** en `episodes/ep07_short/ep07_hyundai_short.mp4` (`1080x1920`, `39.25s`, audio `-10.38 dB`) y **APROBADO por `pipeline/qa_validator.py`** (`0` errores, 12 palabras en apertura, 2 números, 3 fuentes verificadas).

---

## 2. Próximos Pasos (Acciones Manuales de Lanzamiento de Christian)
1. **Crear el canal `@kronobrand` en YouTube Studio** subiendo `avatar_3d_kronobrand.jpg`, `banner_youtube_kronobrand.jpg`, marca de agua (`watermark_150x150.svg` / `logo_kronobrand.jpg`) y Bio + palabras clave SEO del Manual de Marca.
2. **Crear el repositorio privado/público en GitHub** (ej. `kronobrand-autopilot`) y subir esta carpeta `Proyecto KronoBrand`.
3. **Cargar los 4 GitHub Secrets** (`GEMINI_API_KEY`, `YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`, `YOUTUBE_REFRESH_TOKEN`) en `Settings → Secrets and variables → Actions`.
4. **Probar `workflow_dispatch`** en GitHub Actions (con `mode: short`, `episode: 07`) para validar render con voz neuronal `es-MX-JorgeNeural` + FFmpeg H.264 + subida programada.
5. **Descomentar el bloque `schedule` (`cron: "0 17 * * *"`)** en `.github/workflows/kronobrand_autopilot.yml` para dejar operando el canal **24/7 en la nube con las Mac apagadas (\$0.00 USD)**.
