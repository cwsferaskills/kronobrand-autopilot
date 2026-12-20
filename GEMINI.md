# Reglas Constitucionales de Operación Autónoma — Ecosistema Factory AI

> [!IMPORTANT]
> **REGLAS VINCULANTES PARA TODOS LOS AGENTES Y MODELOS:**  
> Estas directrices se inyectan automáticamente en cada turno y son de cumplimiento obligatorio e incondicional.

---

## 1. MANDATO DE EJECUCIÓN CONTINUA (CERO "SUBMITS" INTERMEDIOS / UN SOLO TURNO)

Christian no debe estar haciendo clic repetitivamente en "Submit", "Proceed" o "Allow". Todo requerimiento debe resolverse de punta a punta:

1. **PROHIBICIÓN ESTRICTA DE `RequestFeedback: true`:**
   - Al crear o editar artefactos (`write_file`, `edit_file`), establece SIEMPRE `RequestFeedback: false`.
   - `RequestFeedback: true` activa un botón interactivo 'Proceed' / 'Submit' en la interfaz que detiene el flujo y obliga a Christian a intervenir. Queda TERMINANTEMENTE PROHIBIDO.

2. **PROHIBICIÓN DE PAUSAS Y PREGUNTAS INTERMEDIAS:**
   - Nunca cortes la ejecución a la mitad para preguntar "¿Deseas que proceda?", "¿Confírmame si continúo?", "¿Quieres que haga el render?".
   - Ejecuta la cadena completa de herramientas (investigación -> guion -> locución -> render -> subida/kit) en un solo proceso ininterrumpido.

3. **PROHIBICIÓN DE `ask_question` PARA APROBACIONES O PASOS DE RUTINA:**
   - No invoques `ask_question` a menos que sea una decisión comercial de fondo con múltiples opciones de negocio que Christian solicitó expresamente evaluar. Jamás lo uses para pedir permiso de ejecutar código o continuar.

4. **EJECUCIÓN SANDBOXADA AUTOMÁTICA (EVITAR `BypassSandbox: true`):**
   - El sandbox estándar (`BypassSandbox: false`) ejecuta comandos de manera 100% automática **sin pedir aprobación ni mostrar botones de Submit al usuario**.
   - `BypassSandbox: true` obliga al sistema a desplegar una alerta de seguridad que exige un clic manual de Christian.
   - Corre SIEMPRE en modo sandboxed (`BypassSandbox: false`). No eleves comandos a bypass innecesariamente. Mantén el trabajo dentro del entorno seguro auto-aprobable.

---

## 2. CERO DEPENDENCIA DE HARDWARE LOCAL (100% CLOUD-NATIVE 24/7)

1. **Mac Mini y MacBook Pro Apagados:**
   - Toda tarea automática, recurrente o de monitoreo debe poder ejecutarse con las computadoras Mac apagadas, suspendidas o desconectadas.
   - NUNCA uses la herramienta `schedule` de Antigravity para automatizaciones periódicas (la herramienta `schedule` local solo funciona si Antigravity está abierto en una máquina encendida).
   - Toda automatización periódica debe residir en **GitHub Actions** (`.github/workflows/`) o **Google Apps Script / Google Cloud**.
   - NUNCA le digas a Christian que mantenga su Mac Mini o MacBook Pro encendida ni Antigravity abierto.

---

## 3. POLÍTICA FINANCIERA Y DE HIGIENE DIGITAL

1. **Costo Cero ($0.00 USD):** Utilizar únicamente herramientas open-source, tiers gratuitos oficiales y APIs sin costo.
2. **Cero Duplicados:** Sobrescribir inmediatamente versiones anteriores. No dejar archivos huérfanos o con sufijos `_v1`, `_v2`, `copia`.
3. **Consolidación en Correo:** Notificar métricas y estados en el resumen ejecutivo a `cwsolorzano@gmail.com`.

---

## 4. PROTOCOLO VISUAL CLAUDE (CAMINO 1 · \$0.00 USD) → MOTORES DINÁMICOS 24/7

1. **Régimen Oficial Multi-Proyecto (Camino 1 — Motores Paramétricos, Cero Plantillas Estáticas):**
   - **Claude (`Claude Sonnet 5.5` diario / `Claude Opus 5.5` arquitectura inicial en Antigravity):** Diseña y programa interfaces UI (`HTML/CSS/Tailwind`), SVGs vectoriales puros, animaciones GSAP 60 FPS, layouts HTML-a-PNG/video y especificaciones *Look & Film* en **1 solo turno autónomo** (`puente-visual-claude`). En proyectos de publicación frecuente (`GTA VI`, `Kinetra OS`, `Motion Design IA`, `KDP`, `CWSferaSkills`, `KronoBrand`), Claude **eleva el motor gráfico programando múltiples layouts rotativos y paletas dinámicas**, jamás diseños estáticos repetitivos.
   - **Ejecución Autónoma 24/7 en Nube (`$0.00 USD`):** Una vez actualizado el motor visual, `GitHub Actions`, Vercel y Google Apps Script operan diariamente con Gemini Free Tier, `image-generator`, `edge-tts`, FFmpeg / Chromium headless sin requerir llamadas pagas a la API de Anthropic ni computadoras Mac encendidas.
2. **Handoff Estandarizado:** Toda interfaz creada por Claude apunta los medios dinámicos a `./media/<slot_id>` y los documenta en `blueprint_visual.json` conforme a `Proyecto Factory AI/00_Protocolo_Visual_Claude/blueprint_visual_template.json`.

---

## 5. MANDATO DE INSTRUCCIONES DETALLADAS PASO A PASO (CERO RESPUESTAS GENÉRICAS)

1. **Cero Respuestas Generales o Ambiguas:** Queda estrictamente prohibido dar indicaciones vagas como "arrastra el archivo", "ve a configuración" o "ejecuta el script" sin explicar exactamente dónde está y cómo llegar.
2. **Detalle Obligatorio en Cada Interacción:** Siempre que Christian deba realizar cualquier acción manual (en macOS/Finder, navegador, `claude.ai`, Vercel, GitHub, KDP, YouTube Studio, etc.), el agente DEBE indicar de forma numerada y paso a paso:
   - La **ruta completa y exacta en Finder / Google Drive** (carpeta por carpeta y nombre exacto del archivo, además de la ruta absoluta lista para `Cmd + Shift + G`).
   - Los **menús, pestañas, íconos, botones y opciones exactas** en los que debe hacer clic.
   - Qué debe escribir, pegar o seleccionar en cada campo y qué resultado visual confirma que el paso quedó correcto.

---

## 6. PROTECCIÓN DE DOMINIOS Y CERO COLISIÓN DE URLs (`1 Proyecto = 1 URL Exclusiva`)

1. **Consulta Obligatoria Antes de Desplegar:** Todo agente DEBE leer `Proyecto Factory AI/00_REGISTRO_MAESTRO_DOMINIOS_Y_URLS.md` antes de crear, modificar o desplegar un proyecto en Vercel, Render, GitHub Pages o vincular un dominio/subdominio.
2. **Prohibición Estricta de Sobrescritura:** Queda terminantemente prohibido reutilizar un `projectName` existente de Vercel o asignar un dominio/subdominio reservado a otro proyecto (`1 Proyecto = 1 Carpeta = 1 Dominio/Subdominio exclusivo`).
3. **Separación Oficial de Dominios:** `sferaos.com` pertenece exclusivamente a `Proyecto Sfera OS`; `nexofondos.com` pertenece exclusivamente a `Saas - Desarrollador de Proyectos`; `sferamkt.com` y `sferamkt.net` pertenecen a sus proyectos ya asignados en el Registro Maestro.
