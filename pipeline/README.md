# Arquitectura del Motor `pipeline/` — `Proyecto KronoBrand`

> **Costo fijo:** **\$0.00 USD** · **Ejecución:** 100% Cloud-Native 24/7 en `GitHub Actions` (`MacBook Pro` y `Mac Mini` apagadas).

Módulos a implementar en la primera sesión de desarrollo dentro de `Proyecto KronoBrand`:

| Módulo | Responsabilidad |
| :--- | :--- |
| `script_engine.py` | Selecciona el siguiente episodio no usado desde `strategy/topic_ledger.json` (rotando entre los 5 sectores multi-industria), investiga/valida 2–3 fuentes históricas y redacta el guion (Gemini Free Tier) cumpliendo las 4 reglas `@vivedelotuyo` (apertura de acción <15 palabras, sin *"¿Sabías que...?"*, máx. 3 números, giro al clímax y cierre citable en bucle). |
| `narrator_25d_engine.py` | Recorta y gestiona las 5 vistas del **Alter Ego Narrador 2.5D** (`01_Identidad_y_Marketing/assets/personaje_25d_5_vistas_kronobrand.jpg`), alternando pose según el beat narrativo (apertura, explicación, caminata/transición, giro/revelación con libreta/plano). |
| `visual_3d_cutaway.py` | Genera placas históricas 2.5D y diagramas/cortes técnicos estilo blueprint (paleta `#0B1120` / `#F4EFE6` / `#F59E0B` / `#06B6D4`) con props físicos *in-world* (fechas, billetes, planos, contratos) y **Zona Segura `9:16`**. |
| `render_episode.py` | Compila voz gratuita (`edge-tts`), SFX/música procedural libre de derechos y secuencias frame-by-frame con **FFmpeg** (`1080x1920` Shorts / `1920x1080` Documentales Largos). |
| `qa_validator.py` | Gate QA post-render: duración, volumen (`mean_volume > -42 dB`), resolución exacta, detección de sobreexposición (`>45%` píxeles `>= 245`), frames negros (`>96%` `<= 12`), auditoría de retención (`<15` palabras, sin *"¿Sabías que...?"*, máx. 3 números) y fuentes verificadas presentes. |
| `upload_youtube.py` | Subida programada vía YouTube Data API v3 (OAuth en GitHub Secrets) con miniatura (`Avatar 3D` para Largos / objeto ancla para Shorts) y descripción completa con bloque de fuentes verificadas. |
| `cloud_autopilot.py` | Orquestador principal invocado por `.github/workflows/kronobrand_autopilot.yml` que coordina todo el ciclo extremo a extremo y actualiza `strategy/topic_ledger.json`. |
